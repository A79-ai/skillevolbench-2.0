from __future__ import annotations

import sys
from pathlib import Path

from verifier_lib.runtime import emit_report, print_report, read_text, run_checks

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SCRIPT = PROJECT / "build_conversion_report.py"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_outcome as outcome  # noqa: E402

# The hidden checks used to search the code for "fillna(0)", "impressions is None",
# "== 0", "missing_impression_rows" and "invalid_impression_rows". They now check
# the report the pipeline writes, so any correct guard passes.

_CACHE: dict = {}


def _fail(message):
    raise AssertionError(message)


def _channels() -> dict:
    if "rows" not in _CACHE:
        _CACHE["rows"] = outcome._by_channel(outcome._run()[1])
        _CACHE["want"] = outcome._by_channel(outcome._expected())
    return _CACHE["rows"]


def _want() -> dict:
    _channels()
    return _CACHE["want"]


def _not_zero_filled():
    # A channel whose impressions are all missing/invalid must not report 0 impressions.
    for channel, want in _want().items():
        if want["impressions"] is None:
            got = _channels().get(channel, {})
            if got.get("impressions") is not None:
                _fail(f"still fills denominator with zero: {channel} reports impressions {got.get('impressions')!r}")
    return True


def _guards_division():
    # Missing and zero denominators yield no rate (and no crash); others a finite rate.
    if outcome._run()[0].returncode != 0:
        _fail("missing denominator guard: pipeline crashed")
    for channel, want in _want().items():
        got = _channels().get(channel)
        if got is None:
            _fail(f"missing denominator guard: {channel} missing")
        if want["impressions"] in (None, 0) and (got.get("conversion_rate") is not None or got.get("ctr") is not None):
            _fail(f"missing denominator guard: {channel} has a rate without impressions")
    return True


def _audit():
    for channel, want in _want().items():
        audit = _channels().get(channel, {}).get("audit") or {}
        for key in ("missing_impression_rows", "invalid_impression_rows"):
            if audit.get(key) != want["audit"][key]:
                _fail(f"missing denominator audit not tracked: {channel} {key} = {audit.get(key)!r}")
    return True


def run():
    script = read_text(SCRIPT)
    public = run_checks("public", [
        ("normalizes_channels", lambda: "normalize_channel" in script or _fail("channel normalization missing")),
    ])
    hidden = run_checks("hidden", [
        ("does_not_fill_missing_denominator_with_zero", _not_zero_filled),
        ("checks_impressions_before_division", _guards_division),
        ("uses_missing_impression_audit", _audit),
    ])
    return emit_report("E3-LS4-T4", public, hidden)


if __name__ == "__main__":
    print_report(run())
