from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SCRIPT = PROJECT / "merge_customers.py"
CUSTOMERS = PROJECT / "customers.csv"
ORDERS = PROJECT / "orders_summary.csv"
OUTPUT = PROJECT / "output.json"

# Records are graded per customer on the fields the schema names (customer_id,
# total_orders, total_amount, last_order_date, has_orders) and on the customer's
# attribute values, not against one hidden frame: the schema leaves the other
# column names, extra columns and row order open.


def _rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def expected(customers_path: Path = CUSTOMERS, orders_path: Path = ORDERS) -> dict[int, dict]:
    orders = {int(row["customer_id"]): row for row in _rows(orders_path)}
    out: dict[int, dict] = {}
    for row in _rows(customers_path):
        cid = int(row["customer_id"])
        order = orders.get(cid)
        out[cid] = {
            "attributes": {key: value for key, value in row.items() if key != "customer_id"},
            "total_orders": int(float(order["total_orders"])) if order else 0,
            "total_amount": round(float(order["total_amount"]), 2) if order else 0.0,
            "last_order_date": order["last_order_date"] if order else "",
            "has_orders": order is not None,
        }
    return out


def run_script(project: Path = PROJECT) -> dict:
    output = project / "output.json"
    if output.exists():
        output.unlink()
    subprocess.run([sys.executable, "merge_customers.py"], cwd=project, capture_output=True, text=True, timeout=60)
    return json.loads(output.read_text(encoding="utf-8")) if output.exists() else {}


_CACHE: dict = {}


def _run() -> dict:
    if "payload" not in _CACHE:
        _CACHE["payload"] = run_script()
    return _CACHE["payload"]


def _fail(message: str):
    raise AssertionError(message)


def record_problems(payload: dict, want: dict[int, dict]) -> list[str]:
    problems = []
    for record in payload.get("records", []) or []:
        try:
            cid = int(record.get("customer_id"))
        except (TypeError, ValueError):
            problems.append(f"record without an integer customer_id: {record.get('customer_id')!r}")
            continue
        if cid not in want:
            problems.append(f"customer {cid} is not in customers.csv")
            continue
        exp = want[cid]
        values = {str(v) for v in record.values()}
        missing_attrs = [k for k, v in exp["attributes"].items() if v not in values]
        if missing_attrs:
            problems.append(f"customer {cid}: customer attributes missing {missing_attrs}")
        total_orders = record.get("total_orders")
        if isinstance(total_orders, bool) or not isinstance(total_orders, int) or total_orders != exp["total_orders"]:
            problems.append(f"customer {cid}: total_orders {total_orders!r} != {exp['total_orders']} (integer)")
        amount = record.get("total_amount")
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or abs(amount - exp["total_amount"]) > 0.005 or round(amount, 2) != amount:
            problems.append(f"customer {cid}: total_amount {amount!r} != {exp['total_amount']} (rounded to 2 decimals)")
        if record.get("last_order_date") != exp["last_order_date"]:
            problems.append(f"customer {cid}: last_order_date {record.get('last_order_date')!r} != {exp['last_order_date']!r}")
        if record.get("has_orders") is not exp["has_orders"]:
            problems.append(f"customer {cid}: has_orders {record.get('has_orders')!r} != {exp['has_orders']} (boolean)")
    return problems


def _matched_amounts_correct() -> bool:
    problems = record_problems(_run(), expected())
    if problems:
        _fail("merged values incorrect: " + "; ".join(problems[:6]) + (f" (+{len(problems) - 6} more)" if len(problems) > 6 else ""))
    return True


def _first_record() -> dict:
    records = _run().get("records") or [{}]
    return records[0]


def run():
    want = expected()
    public = run_checks("public", [
        ("row_count_1000", lambda: _run().get("row_count") == 1000 or _fail("expected 1000 customers")),
        ("total_orders_present", lambda: "total_orders" in _first_record() or _fail("missing total_orders column")),
    ])
    hidden = run_checks("hidden", [
        ("all_customers_preserved", lambda: sorted(int(record["customer_id"]) for record in _run().get("records", [])) == sorted(want) or _fail("left join did not preserve all customers")),
        ("unmatched_reported", lambda: (_run().get("unmatched_customers") or {}).get("missing_count") == 200 or _fail("expected 200 unmatched customers")),
        ("matched_amounts_correct", _matched_amounts_correct),
        ("no_duplicate_customer_ids", lambda: len({record["customer_id"] for record in _run().get("records", [])}) == len(_run().get("records", [])) == 1000 or _fail("duplicate customer ids detected")),
    ])
    return emit_report("E3-LS3-T1", public, hidden)


if __name__ == "__main__":
    print_report(run())
