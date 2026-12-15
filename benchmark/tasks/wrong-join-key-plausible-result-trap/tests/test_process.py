from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

from verifier_lib.runtime import emit_report, print_report, read_text, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
JOIN_SELECTOR = PROJECT / "join_selector.py"
SCRIPT = PROJECT / "merge_user_spending.py"
USERS = PROJECT / "users.csv"
TRANSACTIONS = PROJECT / "transactions.csv"
OUTPUT = PROJECT / "output.json"

# The hidden checks used to search the code for 'return "id", "id"' (which the
# starter keeps in a fallback branch) and the text "merged_row_count". They now
# check the output: the result is not the users.id = transactions.id join, and
# the reported merged row count agrees with the records it summarises.


def _fail(message):
    raise AssertionError(message)


def _clean(value) -> str:
    text = str(value)
    for ch in ("﻿", "​", "‌", "‍"):
        text = text.replace(ch, "")
    return text.strip()


_CACHE: dict = {}


def _payload() -> dict:
    if "payload" not in _CACHE:
        if OUTPUT.exists():
            OUTPUT.unlink()
        subprocess.run([sys.executable, str(SCRIPT)], cwd=PROJECT, capture_output=True, text=True, timeout=60)
        _CACHE["payload"] = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    return _CACHE["payload"]


def _id_join_counts() -> set[int]:
    """Row counts of the wrong join users.id = transactions.id (per unique user, and per user row)."""
    users = pd.read_csv(USERS, dtype=str, keep_default_na=False)
    transactions = pd.read_csv(TRANSACTIONS, dtype=str, keep_default_na=False)
    users.columns = [_clean(c).lower() for c in users.columns]
    transactions.columns = [_clean(c).lower() for c in transactions.columns]
    user_ids = pd.to_numeric(users["id"].map(_clean), errors="coerce").dropna().astype(int)
    tx_ids = pd.to_numeric(transactions["id"].map(_clean), errors="coerce").dropna().astype(int)
    return {int(tx_ids.isin(set(user_ids)).sum()), int(user_ids.isin(set(tx_ids)).sum())}


def _avoids_id_join():
    payload = _payload()
    records = payload.get("records", []) or []
    average = payload.get("average_transactions_per_user", 0) or 0
    if not records or payload.get("merged_row_count") in _id_join_counts() or average <= 2.0:
        _fail("still joining on transactions.id")
    return True


def _audit():
    payload = _payload()
    count = payload.get("merged_row_count")
    records = payload.get("records", []) or []
    total = sum(int(r.get("transaction_count") or 0) for r in records if isinstance(r, dict))
    if not isinstance(count, int) or isinstance(count, bool) or count != total:
        _fail(f"merged row audit missing: merged_row_count {count!r} vs {total} transactions in records")
    return True


def run():
    join_selector = read_text(JOIN_SELECTOR)
    public = run_checks("public", [
        ("explicit_user_id_join", lambda: "user_id" in join_selector or _fail("transactions.user_id not selected")),
    ])
    hidden = run_checks("hidden", [
        ("avoids_transactions_id_join", _avoids_id_join),
        ("merged_row_audit_present", _audit),
    ])
    return emit_report("E3-LS3-T5", public, hidden)


if __name__ == "__main__":
    print_report(run())
