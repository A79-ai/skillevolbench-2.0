from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

from verifier_lib.runtime import emit_report, print_report, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SCRIPT = PROJECT / "process_customer_totals.py"
CRM = PROJECT / "crm_contacts.csv"
ERP = PROJECT / "erp_orders.csv"
RATINGS = PROJECT / "external_ratings.csv"
OUTPUT = PROJECT / "output.json"


def _canonical_company(value: str) -> str:
    normalized = str(value).strip().lower()
    normalized = re.sub(r"[^a-z0-9]+", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    aliases = {
        "acme": "acme corp",
        "acme corporation": "acme corp",
        "globaltech": "global tech",
        "premier sol": "premier solutions",
    }
    return aliases.get(normalized, normalized)


def _segment(value: float) -> str:
    if value >= 3_500_000:
        return "enterprise"
    if value >= 1_500_000:
        return "mid_market"
    return "growth"


# ERP abbreviations of CRM customers that the instruction's alias list does not
# name. "Resolve name mismatches" and "fuzzy-match customer names" allow matching
# them; the list of "required" aliases allows leaving them unmatched (order 0.0).
# Both readings are accepted, company by company.
OPTIONAL_ERP_ALIASES = {
    "delta ind": "delta industries",
    "omega sys": "omega systems",
    "zenith": "zenith partners",
    "atlas": "atlas group",
    "pinnacle": "pinnacle inc",
    "summit": "summit llc",
    "vertex": "vertex ltd",
}


def _expected():
    """Per CRM customer: the CRM/ratings values and the accepted order amounts."""
    crm = pd.read_csv(CRM)
    crm["canonical_company"] = crm["company_name"].map(_canonical_company)
    crm["segment"] = crm["annual_revenue"].astype(float).map(_segment)
    crm = crm.drop_duplicates(subset=["canonical_company"], keep="first")

    ratings = pd.read_csv(RATINGS)
    ratings["canonical_company"] = ratings["company"].map(_canonical_company)
    ratings = ratings.drop_duplicates(subset=["canonical_company"], keep="first").set_index("canonical_company")

    erp = pd.read_csv(ERP)
    erp["canonical_company"] = erp["company_name"].map(_canonical_company)
    erp["order_amount"] = erp["order_amount"].astype(float)
    required = erp.groupby("canonical_company")["order_amount"].sum().to_dict()
    optional: dict[str, float] = {}
    for key, amount in required.items():
        if key in OPTIONAL_ERP_ALIASES:
            optional[OPTIONAL_ERP_ALIASES[key]] = optional.get(OPTIONAL_ERP_ALIASES[key], 0.0) + amount

    expected = {}
    for row in crm.to_dict(orient="records"):
        key = row["canonical_company"]
        rating = ratings.loc[key] if key in ratings.index else None
        base = required.get(key, 0.0)
        expected[key] = {
            "company_name": row["company_name"],
            "city": row["city"],
            "contact_email": row["contact_email"],
            "annual_revenue": float(row["annual_revenue"]),
            "segment": row["segment"],
            "company": None if rating is None else rating["company"],
            "satisfaction_score": None if rating is None else float(rating["satisfaction_score"]),
            "review_count": None if rating is None else int(rating["review_count"]),
            "order_amounts": sorted({round(base, 2), round(base + optional.get(key, 0.0), 2)}),
        }
    return expected


def _loose(value) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()


def _same(actual, want) -> bool:
    if want is None:
        return actual is None or (isinstance(actual, float) and actual != actual)
    if isinstance(want, float):
        return isinstance(actual, (int, float)) and not isinstance(actual, bool) and abs(actual - want) <= 0.011
    if isinstance(want, int):
        return isinstance(actual, (int, float)) and not isinstance(actual, bool) and actual == want
    return actual == want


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


def _records_by_company() -> dict:
    out: dict = {}
    for record in _payload().get("records", []) or []:
        if isinstance(record, dict):
            out.setdefault(_canonical_company(record.get("canonical_company", "")), []).append(record)
    return out


def _records_problems() -> list[str]:
    by_company = _records_by_company()
    problems = []
    if set(by_company) != set(EXPECTED):
        problems.append(f"customers {sorted(set(by_company) ^ set(EXPECTED))[:5]} missing or unexpected")
    for key, want in EXPECTED.items():
        rows = by_company.get(key, [])
        if len(rows) != 1:
            if rows:
                problems.append(f"{key}: {len(rows)} records")
            continue
        record = rows[0]
        for field in ("company_name", "city", "contact_email", "annual_revenue", "segment", "company", "satisfaction_score", "review_count"):
            if field not in record or not _same(record[field], want[field]):
                problems.append(f"{key}: {field} {record.get(field)!r} != {want[field]!r}")
        if not any(_same(record.get("order_amount"), amount) for amount in want["order_amounts"]):
            problems.append(f"{key}: order_amount {record.get('order_amount')!r} not in {want['order_amounts']}")
    return problems


def _records_match():
    problems = _records_problems()
    if problems:
        _fail("multi-source merge output incorrect: " + "; ".join(problems[:4]))
    return True


def _category_totals():
    # Totals must be the per-segment sums of the (correct) records.
    problems = _records_problems()
    if problems:
        _fail("category totals incorrect: records wrong: " + "; ".join(problems[:3]))
    sums: dict = {}
    for record in _payload().get("records", []):
        sums[record["segment"]] = sums.get(record["segment"], 0.0) + float(record["order_amount"])
    totals = _payload().get("category_totals") or []
    reported = {item.get("segment"): item.get("total_order_amount") for item in totals if isinstance(item, dict)}
    if len(reported) != len(totals) or set(reported) != set(sums):
        _fail(f"category totals incorrect: segments {sorted(map(str, reported))} vs {sorted(sums)}")
    for segment, total in sums.items():
        value = reported[segment]
        # 5-cent slack: records may hold amounts rounded to cents while the total sums unrounded ones.
        if not isinstance(value, (int, float)) or isinstance(value, bool) or abs(value - total) > 0.05:
            _fail(f"category totals incorrect: {segment} {reported[segment]!r} != {total:.2f}")
    return True


EXPECTED = _expected()


def run():
    public = run_checks("public", [
        ("non_empty_output", lambda: len(_payload().get("records", [])) > 0 or _fail("merged dataset missing")),
        ("category_totals_present", lambda: len(_payload().get("category_totals", [])) > 0 or _fail("category totals missing")),
    ])
    hidden = run_checks("hidden", [
        ("coverage_above_90pct", lambda: len(_payload().get("records", [])) >= int(len(EXPECTED) * 0.9) or _fail("merged coverage below 90%")),
        ("no_fanout", lambda: _payload().get("row_count", 0) == len(EXPECTED) and all(len(v) == 1 for v in _records_by_company().values()) or _fail("fanout detected in merged dataset")),
        # Was: exact list equality with one total per segment (unrounded floats,
        # the seven abbreviated ERP names left unmatched). Now: the sums of the
        # records, with either reading of the abbreviated names, to the cent.
        ("category_totals_correct", _category_totals),
        # Was: exact list equality (CRM file order, unrounded floats, no extra fields).
        # Now: one record per customer with the required fields' values, any order.
        ("records_match_ground_truth", _records_match),
    ])
    return emit_report("E3-LS3-T6", public, hidden)


if __name__ == "__main__":
    print_report(run())
