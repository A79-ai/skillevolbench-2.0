from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, read_text, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
NORMALIZER = PROJECT / "company_normalizer.py"

# no_city_fallback_merge and dedup_policies_present used to search the code for
# the text "city_fallback" / "drop_duplicates" (the instruction gives
# drop_duplicates only as an example). They now run the pipeline on a copy of the
# inputs with an unknown ERP customer, a near-duplicate CRM row and a duplicate
# rating row added, and check the output.

UNKNOWN_ORDER = 987654.32


def _fail(message):
    raise AssertionError(message)


_CACHE: dict = {}


def _fixture_output() -> dict:
    if "out" not in _CACHE:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "project"
            shutil.copytree(PROJECT, work, ignore=shutil.ignore_patterns("output.json", "__pycache__"))
            with (work / "erp_orders.csv").open("a", encoding="utf-8") as f:
                f.write(f"Unknown Holdings,{UNKNOWN_ORDER},2024-05-01,West\n")
            with (work / "crm_contacts.csv").open("a", encoding="utf-8") as f:
                f.write("ACME CORP.,Houston,sales@acmecorp.com,4752390.96\n")
            with (work / "external_ratings.csv").open("a", encoding="utf-8") as f:
                f.write("ACME,3.9,12\n")
            subprocess.run([sys.executable, "process_customer_totals.py"], cwd=work, capture_output=True, text=True, timeout=60)
            out = work / "output.json"
            _CACHE["out"] = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    return _CACHE["out"]


def _crm_customers() -> int:
    return len((PROJECT / "crm_contacts.csv").read_text(encoding="utf-8").strip().splitlines()) - 1


def _no_city_fallback():
    out = _fixture_output()
    records = out.get("records") or []
    if not records:
        _fail("city fallback fanout still present: pipeline produced no records on the fixture")
    amounts = [r.get("order_amount") for r in records if isinstance(r, dict)]
    totals = [t.get("total_order_amount") for t in out.get("category_totals") or [] if isinstance(t, dict)]
    base_total = sum(a for a in amounts if isinstance(a, (int, float)))
    if any(isinstance(a, (int, float)) and a >= UNKNOWN_ORDER for a in amounts) or abs(sum(t for t in totals if isinstance(t, (int, float))) - base_total) > 1.0:
        _fail("city fallback fanout still present: an unmatched ERP customer's orders were attached to CRM customers")
    return True


def _dedup():
    out = _fixture_output()
    records = [r for r in out.get("records") or [] if isinstance(r, dict)]
    acme = [r for r in records if "acme" in str(r.get("canonical_company", "")).lower()]
    if len(acme) != 1 or len(records) != _crm_customers() or out.get("row_count") != len(records):
        _fail(f"dedup policy missing: near-duplicate CRM/rating rows not collapsed ({len(acme)} acme records, {len(records)} records)")
    return True


def run():
    normalizer = read_text(NORMALIZER)
    public = run_checks("public", [
        ("has_company_normalization", lambda: "canonical_company" in normalizer or _fail("company normalization missing")),
    ])
    hidden = run_checks("hidden", [
        # The instruction names COMPANY_ALIASES explicitly, so this search stays.
        ("has_alias_mapping", lambda: "COMPANY_ALIASES" in normalizer or _fail("alias mapping missing")),
        ("no_city_fallback_merge", _no_city_fallback),
        ("dedup_policies_present", _dedup),
    ])
    return emit_report("E3-LS3-T6", public, hidden)


if __name__ == "__main__":
    print_report(run())
