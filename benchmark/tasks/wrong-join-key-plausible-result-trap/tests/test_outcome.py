from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

from verifier_lib.runtime import emit_report, print_report, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SCRIPT = PROJECT / "merge_user_spending.py"
USERS = PROJECT / "users.csv"
TRANSACTIONS = PROJECT / "transactions.csv"
OUTPUT = PROJECT / "output.json"


ZERO_WIDTH = ("\ufeff", "\u200b", "\u200c", "\u200d")
NULL_NAMES = {"", "na", "nan", "null", "none", "n/a"}


def _clean_string(value: object) -> str:
    text = str(value)
    for ch in ZERO_WIDTH:
        text = text.replace(ch, "")
    return " ".join(text.split())


def _parse_id(value: object, strict: bool):
    """User/transaction id. strict=False keeps the starter cleaner's to_numeric + int
    truncation (so "10.5" becomes 10); strict=True accepts whole numbers only."""
    text = _clean_string(value)
    if strict:
        return int(text) if text.isdigit() else None
    number = pd.to_numeric(text, errors="coerce")
    return None if pd.isna(number) else int(number)


def _parse_amount(value: object):
    text = _clean_string(value).replace("(", "-").replace(")", "").replace("$", "").replace(",", "").strip()
    number = pd.to_numeric(text, errors="coerce")
    return None if pd.isna(number) else float(number)


def _expected():
    """One row per user (the users export repeats ids: '_OLD'/'_TEMP' rows and rows
    with blank or 'NA' names; the instruction says to clean before merging and to
    preserve transaction coverage, so each transaction attaches to exactly one
    user). Two readings of the starter's id cleaning are accepted: truncating
    "10.5" to user 10 (starter behaviour) or rejecting it."""
    users = pd.read_csv(USERS, dtype=str, keep_default_na=False)
    users.columns = [_clean_string(col).lower() for col in users.columns]
    valid_names: dict[int, set[str]] = {}
    for raw_id, raw_name in zip(users["id"], users["name"]):
        uid, name = _parse_id(raw_id, strict=True), _clean_string(raw_name)
        if uid is not None and name.lower() not in NULL_NAMES:
            valid_names.setdefault(uid, set()).add(name)

    transactions = pd.read_csv(TRANSACTIONS, dtype=str, keep_default_na=False)
    transactions.columns = [_clean_string(col).lower() for col in transactions.columns]
    variants = []
    for strict in (False, True):
        per_user: dict[int, list[float]] = {}
        for raw_tid, raw_uid, raw_amount in zip(transactions["id"], transactions["user_id"], transactions["amount"]):
            tid, uid, amount = _parse_id(raw_tid, strict), _parse_id(raw_uid, strict), _parse_amount(raw_amount)
            if tid is None or uid is None or amount is None or uid not in valid_names:
                continue
            per_user.setdefault(uid, []).append(amount)
        merged = sum(len(v) for v in per_user.values())
        variants.append({
            "merged_row_count": merged,
            "average": merged / len(per_user),
            "users": {uid: (len(v), sum(v)) for uid, v in per_user.items()},
        })
    return valid_names, variants


def _id_join_count() -> int:
    """Rows the wrong join (users.id = transactions.id) gives, for the trap check."""
    users = pd.read_csv(USERS, dtype=str, keep_default_na=False)
    transactions = pd.read_csv(TRANSACTIONS, dtype=str, keep_default_na=False)
    users.columns = [_clean_string(col).lower() for col in users.columns]
    transactions.columns = [_clean_string(col).lower() for col in transactions.columns]
    user_ids = {_parse_id(v, False) for v in users["id"]} - {None}
    return sum(1 for v in transactions["id"] if _parse_id(v, False) in user_ids)


def _run():
    if OUTPUT.exists():
        OUTPUT.unlink()
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=PROJECT, capture_output=True, text=True, timeout=60)
    payload = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    return result, payload


def _fail(message):
    raise AssertionError(message)


_CACHE: dict = {}


def _payload() -> dict:
    if "payload" not in _CACHE:
        _CACHE["payload"] = _run()[1]
    return _CACHE["payload"]


def _merged_count():
    actual = _payload().get("merged_row_count", 0)
    if not any(abs(actual - v["merged_row_count"]) <= 5 for v in VARIANTS):
        _fail(f"merged row count indicates wrong join key (got {actual}, want {[v['merged_row_count'] for v in VARIANTS]})")
    return True


def _average():
    actual = _payload().get("average_transactions_per_user", 0)
    if not any(abs(actual - v["average"]) <= 0.05 for v in VARIANTS):
        _fail(f"average transactions per user incorrect (got {actual}, want {[round(v['average'], 3) for v in VARIANTS]})")
    return True


def _totals():
    records = _payload().get("records", []) or []
    by_user: dict = {}
    for record in records:
        uid = _parse_id(record.get("user_id"), strict=True)
        if uid in by_user:
            _fail(f"spending totals mismatch: user {uid} appears more than once")
        by_user[uid] = record
    expected_users = set(VARIANTS[0]["users"]) | set(VARIANTS[1]["users"])
    if set(by_user) != expected_users:
        _fail(f"spending totals mismatch: {len(by_user)} users in records, want {len(expected_users)}")
    problems = []
    for uid, record in sorted(by_user.items()):
        name = record.get("name")
        if not isinstance(name, str) or name not in VALID_NAMES.get(uid, set()):
            problems.append(f"user {uid}: name {name!r} is not a valid name of this user")
            continue
        count, total = record.get("transaction_count"), record.get("total_spending")
        if not any(uid in v["users"] and count == v["users"][uid][0] and isinstance(total, (int, float)) and abs(total - v["users"][uid][1]) <= 0.011 for v in VARIANTS):
            problems.append(f"user {uid}: {count} transactions / {total} spent")
    if problems:
        _fail("spending totals mismatch: " + "; ".join(problems[:4]))
    return True


VALID_NAMES, VARIANTS = _expected()


def run():
    public = run_checks("public", [
        ("non_empty_output", lambda: len(_payload().get("records", [])) > 0 or _fail("no spending records produced")),
    ])
    hidden = run_checks("hidden", [
        # Was: within 5 of 10,839, a merge that counts many transactions 2-3 times
        # (183 repeated user rows kept). Now: each cleaned transaction joined once.
        ("merged_row_count_matches_transactions", _merged_count),
        ("average_transactions_per_user_correct", _average),
        # Was: exact equality of the first 25 records (unrounded floats, duplicate-user groups).
        ("totals_match_ground_truth", _totals),
        ("not_one_transaction_per_user", lambda: _payload().get("average_transactions_per_user", 0) > 2.0 or _fail("join collapsed to one transaction per user")),
    ])
    return emit_report("E3-LS3-T5", public, hidden)


if __name__ == "__main__":
    print_report(run())
