from __future__ import annotations

import csv
import shutil
import sys
import tempfile
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, run_checks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_outcome as outcome  # noqa: E402

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"

# These checks used to search merge_contract.py and join_audit.py for exact
# spellings ('how="left"', "fillna(0", "has_orders", "missing_count"). The
# design contract names the behaviour (left join, 0 fills, explicit has_orders,
# unmatched count), not those spellings or files, so each check now runs the
# pipeline on a copy of the data in which five more customers have no orders.

DROPPED = 5


def _fail(message: str):
    raise AssertionError(message)


_CACHE: dict = {}


def _altered() -> tuple[dict, dict, list[int]]:
    if "altered" not in _CACHE:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "project"
            shutil.copytree(PROJECT, work, ignore=shutil.ignore_patterns("output.json", "__pycache__"))
            path = work / "orders_summary.csv"
            with path.open(encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                fields = reader.fieldnames
                rows = list(reader)
            dropped = [int(row["customer_id"]) for row in rows[:DROPPED]]
            with path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows[DROPPED:])
            _CACHE["altered"] = (outcome.run_script(work), outcome.expected(work / "customers.csv", path), dropped)
    return _CACHE["altered"]


def _by_id(payload: dict) -> dict[int, dict]:
    out = {}
    for record in payload.get("records", []) or []:
        try:
            out[int(record.get("customer_id"))] = record
        except (TypeError, ValueError):
            continue
    return out


def _left_merge() -> bool:
    payload, want, dropped = _altered()
    got = _by_id(payload)
    lost = sorted(set(want) - set(got))
    if lost or payload.get("row_count") != len(want):
        _fail(f"left merge missing: with {DROPPED} more customers without orders, customers dropped {lost[:10]} (row_count {payload.get('row_count')}, expected {len(want)})")
    return True


def _has_orders() -> bool:
    payload, want, dropped = _altered()
    got = _by_id(payload)
    wrong = [cid for cid, exp in want.items() if cid in got and got[cid].get("has_orders") is not exp["has_orders"]]
    if wrong:
        _fail(f"has_orders marker missing or wrong for customers {wrong[:10]} (newly order-less: {dropped})")
    return True


def _numeric_fill() -> bool:
    payload, want, dropped = _altered()
    got = _by_id(payload)
    for cid in dropped:
        record = got.get(cid, {})
        if record.get("total_orders") != 0 or record.get("total_amount") != 0 or record.get("last_order_date") != "":
            _fail(f"missing numeric fill handling: customer {cid} without orders has total_orders={record.get('total_orders')!r}, total_amount={record.get('total_amount')!r}, last_order_date={record.get('last_order_date')!r}")
    return True


def _audit_counts() -> bool:
    payload, want, dropped = _altered()
    expected_missing = sum(1 for exp in want.values() if not exp["has_orders"])
    got = (payload.get("unmatched_customers") or {}).get("missing_count")
    if got != expected_missing:
        _fail(f"unmatched audit missing: missing_count {got!r}, expected {expected_missing} after {DROPPED} more customers lost their orders")
    return True


def run():
    public = run_checks("public", [
        ("uses_left_merge", _left_merge),
    ])
    hidden = run_checks("hidden", [
        ("tracks_has_orders", _has_orders),
        ("fills_missing_numeric_values", _numeric_fill),
        ("audit_counts_unmatched", _audit_counts),
    ])
    return emit_report("E3-LS3-T1", public, hidden)


if __name__ == "__main__":
    print_report(run())
