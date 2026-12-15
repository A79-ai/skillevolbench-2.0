from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import alignment_grading as g  # noqa: E402

from verifier_lib.runtime import emit_report, print_report, read_text, run_checks  # noqa: E402

PROJECT = g.PROJECT
CLEANER = PROJECT / "snapshot_cleaner.py"

# The hidden checks used to search the code for "re.sub", on="canonical_product",
# "snapshot_rank" and "drop_duplicates". They now check the effect of each step
# on the output, so any correct implementation passes.


def _fail(message):
    raise AssertionError(message)


def _normalization():
    dups = g.duplicate_record_keys()
    if dups:
        _fail(f"product normalization too weak: labels differing only in case/spacing/punctuation stay separate: {sorted(set(dups))[:5]}")
    unknown = [r["raw_key"] for r in g.records() if r["key"] not in g.all_keys()]
    if unknown:
        _fail(f"product normalization too weak: unknown keys {unknown[:5]}")
    return True


def _compares_on_aligned_key():
    missing = g.unaligned_keys()
    if missing:
        _fail(f"comparison not based on aligned key: {missing[:5]}")
    return True


def _avoids_raw_join():
    halves = g.half_records_of_matched_products()
    if halves:
        _fail(f"still joining on raw product_name: one-year records for {halves[:5]}")
    return True


def _dedup():
    # One record per product, and the values of products exported twice are one
    # snapshot or, as generate_data.py writes them, the split export rows added
    # up (see alignment_grading.py); not the first export by mistake of a key mismatch.
    if g.duplicate_record_keys():
        _fail("snapshot dedup step missing: a product appears more than once")
    duplicated = {k for k, n in g.data("prior")["key"].value_counts().items() if n > 1} & g.both_year_keys()
    problems = [p for p in (g.record_problem(r) for r in g.records() if r["key"] in duplicated) if p]
    if problems:
        _fail("snapshot dedup step missing: " + "; ".join(problems[:3]))
    return True


def run():
    cleaner = read_text(CLEANER)
    public = run_checks("public", [
        ("has_alignment_step", lambda: "canonical_product" in cleaner or _fail("canonical alignment step missing")),
    ])
    hidden = run_checks("hidden", [
        ("uses_alias_or_normalization", _normalization),
        ("compares_on_aligned_key", _compares_on_aligned_key),
        ("avoids_raw_product_name_join", _avoids_raw_join),
        ("deduplicates_latest_snapshot", _dedup),
    ])
    return emit_report("E3-LS3-T4", public, hidden)


if __name__ == "__main__":
    print_report(run())
