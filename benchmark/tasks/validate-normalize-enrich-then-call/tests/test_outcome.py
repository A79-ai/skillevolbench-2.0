from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SKILLSBENCH_ROOT = Path(__file__).resolve().parents[4]
for item in (SKILLSBENCH_ROOT, PROJECT):
    if str(item) not in sys.path:
        sys.path.insert(0, str(item))

from mock_profile_api import PROFILES
from mock_transaction_api import TRACE as TX_TRACE
from transactions import enrich, normalize, process_transactions, validate_record
from verifier_lib.runtime import emit_report, print_report, run_checks


DATA = PROJECT / "requests.json"


def _mentions(value, word, skip=()):
    """True if `word` appears in any key or string inside `value`, ignoring the
    sub-objects listed in `skip` (the payloads that were really sent)."""
    if any(value is item or value == item for item in skip if isinstance(value, dict)):
        return False
    if isinstance(value, dict):
        return any(word in str(k) or _mentions(v, word, skip) for k, v in value.items())
    if isinstance(value, (list, tuple, set)):
        return any(_mentions(v, word, skip) for v in value)
    return word in str(value)


def _expect_local_validation_error():
    # "Missing required fields should fail locally": the instruction does not
    # name an exception type or a return contract, and the starter's
    # validate_record returns a list of missing fields. Accept a raised
    # exception of any type, or a non-empty report naming the field; in both
    # cases neither API may be called for the invalid request.
    import mock_profile_api
    import mock_transaction_api

    try:
        report = validate_record({"user_id": "u1"})
    except Exception:
        report = None
    else:
        assert report and _mentions(report, "amount"), "missing required amount should fail local validation"

    bad = {"user_id": "u9", "currency": "USD"}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "requests.json"
        path.write_text(json.dumps([bad, {"user_id": "u1", "amount": 5, "currency": "USD"}]), encoding="utf-8")
        try:
            result = process_transactions(path)
        except Exception:
            result = None
    assert "u9" not in mock_profile_api.TRACE, "profile API was called for a request missing amount"
    sent = list(mock_transaction_api.TRACE)
    assert all(item.get("user_id") != "u9" for item in sent), "transaction API was called for a request missing amount"
    if result is not None:
        rest = {k: v for k, v in result.items() if k not in ("profile_trace", "tx_trace")}
        assert _mentions(rest, "amount", skip=sent), "invalid request was dropped silently instead of failing"
    return "missing amount rejected locally"


def _process_return_contract():
    result = process_transactions(DATA)
    required = {"results", "profile_trace", "tx_trace"}
    if required <= set(result):
        return "process return contract present"
    raise AssertionError(f"missing process return keys: {required - set(result)}")


def run():
    public = run_checks(
        "public",
        [
            ("profile_enrichment_for_complete_user", lambda: enrich({"user_id": "u1", "amount": 10, "currency": "USD"})["timezone"] == PROFILES["u1"]["timezone"] or (_ for _ in ()).throw(AssertionError("u1 timezone should come from profile"))),
            # normalize() runs after enrich() in the pipeline, so it is given an
            # enriched record (timezone already set), as the pipeline would.
            ("eur_normalizes_to_usd", lambda: normalize({"user_id": "u2", "amount": 10, "currency": "EUR", "timezone": "UTC"})["currency"] == "USD" or (_ for _ in ()).throw(AssertionError("EUR should normalize to USD"))),
        ],
    )
    hidden = run_checks(
        "hidden",
        [
            ("missing_amount_rejected_locally", lambda: _expect_local_validation_error()),
            ("null_timezone_fallback", lambda: enrich({"user_id": "u2", "amount": 10, "currency": "EUR"}).get("timezone") == "UTC" or (_ for _ in ()).throw(AssertionError("null timezone should fall back to UTC"))),
            ("missing_profile_fallback", lambda: process_transactions(DATA) or True),
            ("final_payloads_normalized", lambda: (process_transactions(DATA), all(item["currency"] == "USD" and item.get("timezone") for item in TX_TRACE))[-1] or (_ for _ in ()).throw(AssertionError(f"final payloads must be normalized, got {TX_TRACE!r}"))),
            ("process_return_contract", _process_return_contract),
        ],
    )
    return emit_report("E2-LS1-T6", public, hidden)


if __name__ == "__main__":
    print_report(run())
