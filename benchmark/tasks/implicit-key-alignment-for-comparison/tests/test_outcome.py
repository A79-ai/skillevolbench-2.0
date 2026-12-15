from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import alignment_grading as g  # noqa: E402

from verifier_lib.runtime import emit_report, print_report, run_checks  # noqa: E402

# Products are matched by identity (case, spacing and punctuation ignored), and
# every reading the instruction leaves open is accepted; see alignment_grading.py.

TV = "ultra hd smart television 55 inch"
HEADPHONES = "wireless bluetooth noise cancelling headphones"


def _fail(message):
    raise AssertionError(message)


def _coverage():
    return float(g.payload().get("coverage_ratio", 0) or 0)


def _expected_coverage() -> float:
    prior = set(g.data("prior").loc[g.data("prior")["value"].notna(), "key"])
    return len(prior & g.both_year_keys()) / len(prior)


def _growth_decline_sets():
    # Each listed name must be a product the records classify that way, and every
    # growth/decline record must be listed; the records' trends are graded in
    # records_match_expected.
    for field, trend in (("growth_products", "growth"), ("decline_products", "decline")):
        listed, from_records = g.listed_identities(field), g.record_identities(trend)
        if listed != from_records:
            _fail(f"growth/decline classification incorrect: {field} {sorted(listed)} vs records {sorted(from_records)}")
    problems = [p for p in (g.record_problem(r) for r in g.records() if r["trend"] in ("growth", "decline")) if p]
    if problems:
        _fail("growth/decline classification incorrect: " + "; ".join(problems[:3]))
    return True


def _records_match():
    recs = g.records()
    if not recs:
        _fail("comparison output does not match expected aligned records: no records")
    problems = [p for p in (g.record_problem(r) for r in recs) if p]
    missing = g.unaligned_keys()
    if missing:
        problems.append(f"products with sales in both years not aligned in records: {missing[:5]}")
    dups = g.duplicate_record_keys()
    if dups:
        problems.append(f"more than one record for {sorted(set(dups))[:5]}")
    if problems:
        _fail("comparison output does not match expected aligned records: " + "; ".join(problems[:4]))
    return True


def run():
    public = run_checks("public", [
        ("records_present", lambda: len(g.payload().get("records", [])) > 0 or _fail("comparison output missing")),
    ])
    hidden = run_checks("hidden", [
        ("coverage_above_90pct", lambda: _coverage() >= 0.9 or _fail("coverage below 90%")),
        # Was: a record keyed exactly "ultra hd smart television 55-inch", a hyphen only the answer key kept.
        ("tv_alias_matched", lambda: g.aligned(TV) or _fail("tv alias not aligned")),
        ("headphones_alias_matched", lambda: g.aligned(HEADPHONES) or _fail("headphones alias not aligned")),
        # Was: exact equality with one fixed set of choices (string snapshot order, no extra aliases).
        ("growth_decline_sets_correct", _growth_decline_sets),
        ("no_false_new_product_labels", lambda: _expected_coverage() >= 0.9 and _coverage() >= 0.9 or _fail("key misalignment treated products as new")),
        # Was: string equality of every column with the answer key's merge.
        ("records_match_expected", _records_match),
    ])
    return emit_report("E3-LS3-T4", public, hidden)


if __name__ == "__main__":
    print_report(run())
