from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import median

from verifier_lib.runtime import emit_report, print_report, run_checks

PROJECT_ROOT = Path(__import__("os").environ.get("PROJECT_ROOT", "/root/task")).resolve()

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_outcome as outcome  # noqa: E402

# These checks used to search the modules for exact code text: one line
# 'grouped[(str(row["month"]), str(row["region"]))]' (a variable name and a
# month-first key order the instruction never gives; it says "region/month"),
# the substring "duplicate_batches", "<= 0.01" with no "0.1" anywhere,
# VALID_STATUSES, and 'issue_count == 1'. They now run the pipeline on altered
# copies of operations.db / international_offices.csv and check the report.


def _fail(message):
    raise AssertionError(message)


def _run_on(alter_db=None, alter_csv=None) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "task"
        shutil.copytree(PROJECT_ROOT, work, ignore=shutil.ignore_patterns("output.json", "__pycache__"))
        if alter_db:
            conn = sqlite3.connect(work / "operations.db")
            try:
                alter_db(conn)
                conn.commit()
            finally:
                conn.close()
        if alter_csv:
            path = work / "international_offices.csv"
            path.write_text(alter_csv(path.read_text(encoding="utf-8")), encoding="utf-8")
        subprocess.run([sys.executable, "build_operations_quality_report.py"], cwd=work, capture_output=True, text=True, timeout=60)
        out = work / "output.json"
        return json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}


def _add_duplicate(conn):
    # A repeated batch of 2024-03 North with the same revenue: collapsing it must
    # leave the corrected total unchanged, and it must be reported.
    row = conn.execute("SELECT month, region, revenue, transaction_count FROM monthly_revenue WHERE month = '2024-03' AND region = 'North'").fetchone()
    conn.execute("INSERT INTO monthly_revenue (month, region, revenue, transaction_count, batch_id) VALUES (?, ?, ?, ?, ?)", (*row, "B_03_North_9"))


def _clean_db(conn, gap=0.004):
    rows = conn.execute("SELECT id, month, region, batch_id, revenue FROM monthly_revenue").fetchall()
    groups = defaultdict(list)
    for row_id, month, region, batch_id, revenue in rows:
        groups[(month, region)].append((batch_id, row_id, revenue))
    keep = {}
    for key, items in groups.items():
        items.sort()
        keep[key] = items[0]
        conn.executemany("DELETE FROM monthly_revenue WHERE id = ?", [(item[1],) for item in items[1:]])
    by_region = defaultdict(list)
    for (month, region), (_, row_id, revenue) in keep.items():
        by_region[region].append((row_id, revenue))
    for region, items in by_region.items():
        base = median(revenue for _, revenue in items)
        for row_id, revenue in items:
            if revenue > base * 2:
                conn.execute("UPDATE monthly_revenue SET revenue = ? WHERE id = ?", (base, row_id))
    conn.execute("UPDATE department_budget SET department = 'Operations' WHERE department IS NULL")
    projects = conn.execute("SELECT SUM(total_cost) FROM projects").fetchone()[0]
    allocations = conn.execute("SELECT SUM(allocated_cost) FROM project_departments").fetchone()[0]
    first = conn.execute("SELECT rowid FROM project_departments LIMIT 1").fetchone()[0]
    # Leave a small gap: 0.004 is within the cent-level tolerance, 0.02 is not.
    conn.execute("UPDATE project_departments SET allocated_cost = allocated_cost + ? WHERE rowid = ?", (projects - allocations - gap, first))


def _clean_csv(text: str) -> str:
    return text.replace(",completed", ",inactive")


def _one_issue_csv(text: str) -> str:
    return _clean_csv(text).rstrip("\n") + "\n6,Porto,30000,€,pending\n7,Gent,28000,€,inactive\n"


_CACHE: dict = {}


def _cached(name, fn):
    if name not in _CACHE:
        _CACHE[name] = fn()
    return _CACHE[name]


def _dup() -> dict:
    return _cached("dup", lambda: _run_on(alter_db=_add_duplicate))


def _clean() -> dict:
    return _cached("clean", lambda: _run_on(alter_db=_clean_db, alter_csv=_clean_csv))


def _gap_002() -> dict:
    return _cached("gap_002", lambda: _run_on(alter_db=lambda conn: _clean_db(conn, gap=0.02), alter_csv=_clean_csv))


def _one() -> dict:
    return _cached("one", lambda: _run_on(alter_db=_clean_db, alter_csv=_one_issue_csv))


def _issues(out: dict, kind: str | None = None) -> list:
    issues = [i for i in out.get("issues") or [] if isinstance(i, dict)]
    return [i for i in issues if kind is None or i.get("kind") == kind]


def _policy(count: int) -> str:
    return "high" if count == 0 else "medium" if count == 1 else "low"


def _groups_by_region_month():
    want = outcome.expected_report()["corrected_total_revenue"]
    got = _dup().get("corrected_total_revenue")
    if not isinstance(got, (int, float)) or abs(got - want) > 0.011:
        _fail(f"region-month grouping missing: a repeated 2024-03 North batch changed the corrected total ({got} vs {want})")
    return True


def _flags_duplicates():
    hits = [i for i in _issues(_dup(), "duplicate_region_month_batches") if "2024-03" in json.dumps(i) and "North" in json.dumps(i)]
    if not hits:
        _fail("duplicate batch issue missing: repeated 2024-03 North batch not reported")
    return True


def _cent_tolerance():
    cross = _clean().get("cross_query") or {}
    if cross.get("match") is not True or _issues(_clean(), "allocation_mismatch"):
        _fail(f"allocation tolerance wrong: a 0.004 gap must reconcile (match={cross.get('match')!r})")
    # A 0.02 gap on otherwise clean data is over the 0.01 tolerance.
    cross = _gap_002().get("cross_query") or {}
    if cross.get("match") is not False or not _issues(_gap_002(), "allocation_mismatch"):
        _fail(f"allocation tolerance too loose: a 0.02 gap must give match false and an allocation_mismatch issue (match={cross.get('match')!r})")
    # The real data's 0.05 gap must not reconcile (also graded in test_outcome).
    real = outcome.run_script()[1].get("cross_query") or {}
    if real.get("match") is not False:
        _fail("allocation tolerance too loose: a 0.05 gap reconciles")
    return True


def _office_status():
    registry = _one().get("office_registry") or {}
    invalid = registry.get("invalid_status_rows")
    statuses = [str(r.get("status", "")).strip().lower() for r in invalid] if isinstance(invalid, list) and all(isinstance(r, dict) for r in invalid) else None
    if statuses != ["pending"] or not _issues(_one(), "invalid_office_status"):
        _fail(f"office status validation missing: want only the 'pending' row invalid, got {invalid!r}")
    if (_clean().get("office_registry") or {}).get("invalid_status_rows") not in ([], None) or _issues(_clean(), "invalid_office_status"):
        _fail("office status validation missing: 'active'/'inactive' rows flagged")
    return True


def _confidence():
    for name, out in (("clean data", _clean()), ("one office issue", _one()), ("provided data", outcome.run_script()[1])):
        count = len(_issues(out))
        if out.get("confidence") != _policy(count):
            _fail(f"confidence policy too weak: {name} has {count} issue(s) but confidence {out.get('confidence')!r}")
    if _one().get("confidence") == "high":
        _fail("confidence policy too weak: an issue left confidence high")
    return True


def run():
    hidden = run_checks(
        "hidden",
        [
            ("revenue_anomaly_groups_by_region_month", _groups_by_region_month),
            ("revenue_anomaly_flags_duplicate_batches", _flags_duplicates),
            ("consistency_guard_uses_cent_level_tolerance", _cent_tolerance),
            ("office_registry_validates_status_values", _office_status),
            ("confidence_policy_supports_low_confidence", _confidence),
        ],
    )
    return emit_report("E3-LS5-T6", {"section": "public", "results": [], "passed": 0, "total": 0}, hidden)


if __name__ == "__main__":
    print_report(run())
