from __future__ import annotations

import sys
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, read_text, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
MERGE = PROJECT / "merge_inventory.py"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_outcome as outcome  # noqa: E402

# The hidden checks used to search null_policy.py for the literal text
# 'column == "stock"', 'column == "price"' followed by '"0"', and the supplier
# names, so numeric comparisons or lookup tables failed although they apply the
# data dictionary's rules correctly. They now check the per-source audit the
# pipeline writes. Each supplier's data holds a price of 0 and stock of 0, so
# every rule is exercised.

_CACHE: dict = {}


def _fail(message):
    raise AssertionError(message)


def _audit() -> dict:
    if "audit" not in _CACHE:
        _CACHE["audit"] = outcome._run()[1].get("source_null_summary") or {}
        _CACHE["want"] = outcome._expected()["source_null_summary"]
    return _CACHE["audit"]


def _want() -> dict:
    _audit()
    return _CACHE["want"]


def _field(source: str, key: str):
    entry = _audit().get(source)
    return entry.get(key) if isinstance(entry, dict) else None


def _match(pairs, message):
    wrong = [f"{s}.{k} = {_field(s, k)!r}, want {_want()[s][k]!r}" for s, k in pairs if _field(s, k) != _want()[s][k]]
    if wrong:
        _fail(f"{message}: " + "; ".join(wrong))
    return True


SOURCES = ("supplier_a", "supplier_b", "supplier_c")


def run():
    merge = read_text(MERGE)
    public = run_checks("public", [
        ("uses_keep_default_na_false", lambda: "keep_default_na=False" in merge or _fail("raw supplier null tokens not preserved")),
    ])
    hidden = run_checks("hidden", [
        # Each source's own markers become missing, and only those.
        ("source_aware_null_policy", lambda: _match([(s, k) for s in SOURCES for k in ("missing_price", "missing_stock")], "policy is not source-aware")),
        # Price 0 stays valid for suppliers A and B.
        ("does_not_globally_treat_zero_as_missing", lambda: _match([("supplier_a", "missing_price"), ("supplier_b", "missing_price")], "zero still handled as a global null token")),
        # Stock 0 stays valid (out of stock) for every supplier.
        ("keeps_zero_stock_valid", lambda: _match([(s, k) for s in SOURCES for k in ("missing_stock", "out_of_stock_count")], "stock=0 is not preserved as valid")),
        # Price 0 is missing for supplier C.
        ("supplier_c_price_zero_invalid", lambda: _match([("supplier_c", "missing_price")], "supplier C price=0 rule missing")),
    ])
    return emit_report("E3-LS4-T6", public, hidden)


if __name__ == "__main__":
    print_report(run())
