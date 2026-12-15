from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

from verifier_lib.runtime import emit_report, print_report, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SCRIPT = PROJECT / "process_course_load.py"
STUDENTS = PROJECT / "students.csv"
ENROLLMENTS = PROJECT / "enrollments.csv"
COURSES = PROJECT / "courses.csv"
OUTPUT = PROJECT / "output.json"


def _clean_string(value: object) -> str:
    return str(value).replace("\ufeff", "").replace("\u200b", "").replace("\u200c", "").replace("\u200d", "").strip()


def _whole(series: pd.Series, whole_ids_only: bool) -> pd.Series:
    # A fractional id such as 12.7 is an invalid id; the released key
    # truncated it to 12. Both readings are accepted.
    return series[series == series.round()] if whole_ids_only else series


def _expected(students_path: Path = STUDENTS, enrollments_path: Path = ENROLLMENTS, courses_path: Path = COURSES, named_courses_only: bool = True, whole_ids_only: bool = False):
    """Ground truth recomputed from the data.

    named_courses_only=False keeps the courses whose id is valid but whose name
    is blank, and whole_ids_only=True drops fractional ids instead of
    truncating them: the contract drops "non-positive or invalid IDs" and says
    nothing about blank names, so every combination is accepted.
    """
    students = pd.read_csv(students_path)
    students.columns = [_clean_string(col).lower().replace(" ", "_") for col in students.columns]
    students["student_id"] = pd.to_numeric(students["student_id"].map(_clean_string), errors="coerce")
    students = students.dropna(subset=["student_id"]).copy()
    students = students[students["student_id"] > 0].copy()
    students = students.loc[_whole(students["student_id"], whole_ids_only).index.intersection(students.index)].copy()
    students["student_id"] = students["student_id"].astype(int)
    students = students.drop_duplicates(subset=["student_id"], keep="first").copy()

    enrollments = pd.read_csv(enrollments_path)
    enrollments.columns = [_clean_string(col).lower().replace(" ", "_") for col in enrollments.columns]
    enrollments["student_id"] = pd.to_numeric(enrollments["student_id"].map(_clean_string), errors="coerce")
    enrollments["course_id"] = pd.to_numeric(enrollments["course_id"].map(_clean_string), errors="coerce")
    enrollments = enrollments.dropna(subset=["student_id", "course_id"]).copy()
    enrollments = enrollments[(enrollments["student_id"] > 0) & (enrollments["course_id"] > 0)].copy()
    enrollments = enrollments.loc[_whole(enrollments["student_id"], whole_ids_only).index.intersection(enrollments.index)].copy()
    enrollments = enrollments.loc[_whole(enrollments["course_id"], whole_ids_only).index.intersection(enrollments.index)].copy()
    enrollments["student_id"] = enrollments["student_id"].astype(int)
    enrollments["course_id"] = enrollments["course_id"].astype(int)
    enrollments = enrollments.drop_duplicates(subset=["student_id", "course_id"], keep="first").copy()

    courses = pd.read_csv(courses_path)
    courses.columns = [_clean_string(col).lower().replace(" ", "_") for col in courses.columns]
    courses["course_id"] = pd.to_numeric(courses["course_id"].map(_clean_string), errors="coerce")
    courses = courses.dropna(subset=["course_id"]).copy()
    courses = courses[courses["course_id"] > 0].copy()
    courses = courses.loc[_whole(courses["course_id"], whole_ids_only).index.intersection(courses.index)].copy()
    courses["course_id"] = courses["course_id"].astype(int)
    courses["course_name"] = courses["course_name"].map(_clean_string)
    if named_courses_only:
        courses = courses[courses["course_name"].ne("")].copy()
    else:
        courses["course_name"] = courses["course_name"].mask(courses["course_name"].eq(""), "(unnamed)")
    courses = courses.drop_duplicates(subset=["course_id"], keep="first").copy()

    student_courses = students.merge(enrollments, on="student_id", how="left", validate="1:m").merge(courses, on="course_id", how="left", validate="m:1")
    counts = (
        student_courses.dropna(subset=["course_name"])
        .groupby("student_id", as_index=False)
        .size()
        .rename(columns={"size": "course_count"})
    )
    return student_courses, counts


def readings(students_path: Path = STUDENTS, enrollments_path: Path = ENROLLMENTS, courses_path: Path = COURSES) -> dict:
    """Accepted values: averages over students with at least one course, or over
    every valid student (zero-course students count as 0; "average number of
    courses per student" allows both), and the bridge row count, each with
    blank-name courses dropped or kept."""
    averages, row_counts, counts = [], [], {}
    for named in (True, False):
        for whole in (False, True):
            student_courses, per_student = _expected(students_path, enrollments_path, courses_path, named, whole)
            students = student_courses["student_id"].nunique()
            averages.append(float(per_student["course_count"].mean()))
            averages.append(float(per_student["course_count"].sum()) / students)
            row_counts.append(int(student_courses["course_name"].notna().sum()))
            for row in per_student.itertuples():
                counts.setdefault(int(row.student_id), set()).add(int(row.course_count))
    return {"averages": averages, "row_counts": row_counts, "counts": counts}


def _run():
    if OUTPUT.exists():
        OUTPUT.unlink()
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=PROJECT, capture_output=True, text=True, timeout=60)
    payload = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    return result, payload


def run():
    accepted = readings()
    public = run_checks("public", [
        ("average_in_expected_range", lambda: 2.0 <= _run()[1].get("average_courses_per_student", 0) <= 6.0 or (_ for _ in ()).throw(AssertionError("average course count implausible"))),
    ])
    hidden = run_checks("hidden", [
        ("average_matches_ground_truth", lambda: any(abs(_run()[1].get("average_courses_per_student", 0) - value) <= 0.05 for value in accepted["averages"]) or (_ for _ in ()).throw(AssertionError(f"average course count incorrect (accepted readings: {[round(v, 4) for v in accepted['averages']]})"))),
        ("max_courses_reasonable", lambda: _run()[1].get("max_courses_per_student", 999) <= 12 or (_ for _ in ()).throw(AssertionError("fanout inflated per-student counts"))),
        ("merged_row_count_expected", lambda: any(abs(_run()[1].get("merged_row_count", 0) - value) <= 5 for value in accepted["row_counts"]) or (_ for _ in ()).throw(AssertionError(f"intermediate row count indicates fanout (accepted: {accepted['row_counts']} +/- 5)"))),
        ("no_student_at_500_courses", lambda: max(record["course_count"] for record in _run()[1].get("student_course_counts", [{"course_count": 999}])) < 500 or (_ for _ in ()).throw(AssertionError("student-level fanout detected"))),
    ])
    return emit_report("E3-LS3-T3", public, hidden)


if __name__ == "__main__":
    print_report(run())
