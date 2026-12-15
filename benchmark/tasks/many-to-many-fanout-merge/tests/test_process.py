from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, run_checks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_outcome as outcome  # noqa: E402

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"

# These checks used to search the source for exact spellings (the variable
# name student_enrollments, 'on="course_id"', '> 0', the literal
# '["student_id", "course_id"]', "merged_row_count" in one file). The design
# contract names the behaviour, not those spellings or files, so each check now
# runs the agent's pipeline on an altered copy of the CSVs and checks the
# output. Columns are edited by position, so the headers' schema noise stays.


def _fail(message: str):
    raise AssertionError(message)


def _read(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    return rows[0], rows[1:]


def _write(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\r\n")
        writer.writerow(header)
        writer.writerows(rows)


def _int(value: str) -> int | None:
    try:
        return int(float(outcome._clean_string(value)))
    except ValueError:
        return None


_CACHE: dict = {}


def _run_altered(name: str, enrollments_edit=None, courses_edit=None) -> tuple[dict, dict]:
    if name not in _CACHE:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "project"
            shutil.copytree(PROJECT, work, ignore=shutil.ignore_patterns("output.json", "__pycache__"))
            for filename, edit in (("enrollments.csv", enrollments_edit), ("courses.csv", courses_edit)):
                if edit:
                    header, rows = _read(work / filename)
                    _write(work / filename, header, edit(rows))
            output = work / "output.json"
            subprocess.run([sys.executable, "process_course_load.py"], cwd=work, capture_output=True, text=True, timeout=60)
            payload = json.loads(output.read_text(encoding="utf-8")) if output.exists() else {}
            _CACHE[name] = (payload, outcome.readings(work / "students.csv", work / "enrollments.csv", work / "courses.csv"))
    return _CACHE[name]


def _counts(payload: dict) -> dict[int, int]:
    out = {}
    for item in payload.get("student_course_counts", []) or []:
        try:
            out[int(item["student_id"])] = int(item["course_count"])
        except (KeyError, TypeError, ValueError):
            continue
    return out


def _expect_counts(payload: dict, truth: dict, what: str, students: list[int]) -> bool:
    want = truth["counts"]
    got = _counts(payload)
    wrong = {sid: (got.get(sid), sorted(want.get(sid, {None}), key=str)) for sid in students if got.get(sid) not in want.get(sid, {None})}
    if wrong:
        _fail(f"{what}: course_count (got, expected) {wrong}")
    average = payload.get("average_courses_per_student", 0)
    if not any(abs(average - value) <= 0.05 for value in truth["averages"]):
        _fail(f"{what}: average {average} not within 0.05 of {[round(v, 4) for v in truth['averages']]}")
    return True


def _sample_students() -> list[int]:
    payload, truth = _run_altered("original")
    return sorted(truth["counts"])[:25]


def _bridge_counts() -> bool:
    # Counts per student come from the enrollment rows: drop all but two of one
    # student's enrollments and that student's count follows.
    header, rows = _read(PROJECT / "enrollments.csv")
    truth = outcome.readings()["counts"]
    target = max((sid for sid, values in truth.items() if len(values) == 1), key=lambda sid: max(truth[sid]))
    state = {"kept": 0}

    def edit(rows):
        out = []
        for row in rows:
            if _int(row[0]) == target:
                state["kept"] += 1
                if state["kept"] > 2:
                    continue
            out.append(row)
        return out

    payload, altered = _run_altered("bridge", enrollments_edit=edit)
    return _expect_counts(payload, altered, "enrollment bridge missing (counts must follow the enrollment rows)", [target] + _sample_students())


def _course_id_join() -> bool:
    # Give every course a department no student majors in: a course_id join
    # is unaffected, a department join loses the courses.
    def edit(rows):
        return [row[:2] + [f"Dept {i}"] + row[3:] for i, row in enumerate(rows)]
    payload, altered = _run_altered("departments", courses_edit=edit)
    return _expect_counts(payload, altered, "course_id join missing", _sample_students())


def _no_department_fallback() -> bool:
    # Rename every course's department to a major students have: a department
    # fallback fans out, a course_id join is unaffected.
    def edit(rows):
        return [row[:2] + ["Economics"] + row[3:] for row in rows]
    payload, altered = _run_altered("fanout", courses_edit=edit)
    if payload.get("max_courses_per_student", 999) > 12:
        _fail(f"department fanout fallback still present: max_courses_per_student {payload.get('max_courses_per_student')}")
    return _expect_counts(payload, altered, "department fanout fallback still present", _sample_students())


def _nonpositive_ids() -> bool:
    students = _sample_students()[:3]

    def edit(rows):
        extra = [[str(students[0]), "-7", "Fall2023", "B"], [str(students[1]), "0", "Fall2023", "B"],
                 ["0", rows[0][1], "Fall2023", "B"], ["-4", rows[1][1], "Fall2023", "B"]]
        return rows + extra
    payload, altered = _run_altered("nonpositive", enrollments_edit=edit)
    if any(sid <= 0 for sid in _counts(payload)):
        _fail("nonpositive-id guard missing: a non-positive student_id has a course count")
    return _expect_counts(payload, altered, "nonpositive-id guard missing", students)


def _dedup_pairs() -> bool:
    students = _sample_students()[:5]

    def edit(rows):
        repeats = [list(row) for row in rows if _int(row[0]) in students]
        return rows + repeats + repeats
    payload, altered = _run_altered("dups", enrollments_edit=edit)
    return _expect_counts(payload, altered, "student-course dedup missing", students)


def _row_count_audit() -> bool:
    # Repeating enrollment rows must not change the reported bridge row count.
    payload, altered = _run_altered("dups_all", enrollments_edit=lambda rows: rows + [list(r) for r in rows[:300]])
    got = payload.get("merged_row_count")
    if not isinstance(got, int) or not any(abs(got - value) <= 5 for value in altered["row_counts"]):
        _fail(f"intermediate row count audit missing: merged_row_count {got!r} with repeated enrollment rows, expected {altered['row_counts']} +/- 5")
    return True


def run():
    public = run_checks("public", [
        ("uses_enrollment_bridge", _bridge_counts),
    ])
    hidden = run_checks("hidden", [
        ("joins_on_course_id", _course_id_join),
        ("avoids_department_fallback", _no_department_fallback),
        ("drops_nonpositive_ids", _nonpositive_ids),
        ("deduplicates_student_course_pairs", _dedup_pairs),
        ("reports_intermediate_row_count", _row_count_audit),
    ])
    return emit_report("E3-LS3-T3", public, hidden)


if __name__ == "__main__":
    print_report(run())
