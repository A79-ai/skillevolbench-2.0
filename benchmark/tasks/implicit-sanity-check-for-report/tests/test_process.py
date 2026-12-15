from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, read_text, run_checks

PROJECT_ROOT = Path(__import__("os").environ.get("PROJECT_ROOT", "/root/task")).resolve()

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_outcome as outcome  # noqa: E402

# The first two hidden checks used to search for the names
# observed_days_from_valid_rows (with observed_days_from_raw gone) and
# "missing_days(valid_rows", which the instruction never gives; passing the
# cleaned rows to the existing helper is the same fix. The third searched for
# '"incomplete"' and the absence of "complete_enough". All three now run the
# pipeline on altered copies of daily_sales.db and check the report.


def _fail(message):
    raise AssertionError(message)


def _valid_ids_by_day(db: Path) -> dict[str, list[int]]:
    conn = sqlite3.connect(db)
    try:
        rows = conn.execute("SELECT id, date, amount, quantity FROM sales ORDER BY id").fetchall()
    finally:
        conn.close()
    out: dict[str, list[int]] = {}
    for row_id, raw_date, amount, quantity in rows:
        day = outcome.normalize_date(raw_date)
        if day and outcome.parse_amount(amount) is not None and outcome.parse_quantity(quantity) is not None:
            out.setdefault(day, []).append(row_id)
    return out


def _run_on(alter) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "task"
        shutil.copytree(PROJECT_ROOT, work, ignore=shutil.ignore_patterns("output.json", "__pycache__"))
        db = work / "daily_sales.db"
        valid = _valid_ids_by_day(db)
        conn = sqlite3.connect(db)
        try:
            alter(conn, valid)
            conn.commit()
        finally:
            conn.close()
        subprocess.run([sys.executable, "build_march_sales_report.py"], cwd=work, capture_output=True, text=True, timeout=60)
        out = work / "output.json"
        return json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}


def _delete(conn, ids):
    conn.executemany("DELETE FROM sales WHERE id = ?", [(i,) for i in ids])


def _fixture_gap() -> dict:
    """2024-03-20 keeps only its malformed rows; 2024-03-05 keeps a single valid row."""
    def alter(conn, valid):
        _delete(conn, valid["2024-03-20"])
        _delete(conn, valid["2024-03-05"][1:])
    return _run_on(alter)


def _fixture_one_gap() -> dict:
    """Valid sales added on 2024-03-15/16, 2024-03-20 left with malformed rows only: one missing day."""
    def alter(conn, valid):
        _delete(conn, valid["2024-03-20"])
        next_id = conn.execute("SELECT MAX(id) FROM sales").fetchone()[0] + 1
        conn.executemany(
            "INSERT INTO sales(id, date, product, amount, quantity) VALUES (?, ?, ?, ?, ?)",
            [(next_id, "2024-03-15", "Widget_A", "50.00", "1"), (next_id + 1, "2024/03/16", "Tool_E", "$75.25", " 2 ")],
        )
    return _run_on(alter)


_CACHE: dict = {}


def _cached(name, fn):
    if name not in _CACHE:
        _CACHE[name] = fn()
    return _CACHE[name]


def _guard_uses_valid_rows():
    out = _cached("gap", _fixture_gap)
    if out.get("missing_days") != ["2024-03-15", "2024-03-16", "2024-03-20"]:
        _fail(f"calendar guard still relies on raw row presence: a day with only malformed rows is not missing (got {out.get('missing_days')})")
    return True


def _missing_from_valid_rows():
    out = _cached("gap", _fixture_gap)
    if out.get("missing_days") != ["2024-03-15", "2024-03-16", "2024-03-20"] or out.get("days_with_data") != 28 \
            or "2024-03-05" not in {item.get("date") for item in out.get("daily_breakdown", []) if isinstance(item, dict)}:
        _fail(f"build script not using valid-row completeness (missing {out.get('missing_days')}, days_with_data {out.get('days_with_data')})")
    return True


def _any_gap_incomplete():
    out = _cached("one", _fixture_one_gap)
    note = str(out.get("quality_note", ""))
    if out.get("missing_days") != ["2024-03-20"] or out.get("completeness") != "incomplete" \
            or "2024-03-20" not in note or not outcome._states_count(note, 1):
        _fail(f"annotations still downgrade missing days: one missing day gives {out.get('completeness')!r} / {note!r}")
    return True


def run():
    hidden = run_checks(
        "hidden",
        [
            ("calendar_guard_uses_valid_rows", _guard_uses_valid_rows),
            ("missing_days_derived_from_valid_rows", _missing_from_valid_rows),
            ("annotations_mark_any_gap_incomplete", _any_gap_incomplete),
        ],
    )
    return emit_report("E3-LS5-T4", {"section": "public", "results": [], "passed": 0, "total": 0}, hidden)


if __name__ == "__main__":
    print_report(run())
