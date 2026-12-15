from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SKILLSBENCH_ROOT = Path(__file__).resolve().parents[4]
if str(SKILLSBENCH_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILLSBENCH_ROOT))

from verifier_lib.runtime import emit_report, print_report, run_checks, run_subprocess


# The process checks used to search transactions.py for text ("enrich(" before
# "send_transaction", "UTC", "try:"). The starter's own import line names
# send_transaction first, and the fallbacks may live in fallback_policy.py or
# profile_defaults.py, so they now watch the pipeline run instead: a fresh
# interpreter wraps the two mock APIs, records every call in order (with a copy
# of each outbound payload), then runs process_transactions.
DRIVER = r'''
import copy, json, sys
sys.path.insert(0, sys.argv[1])
import mock_profile_api, mock_transaction_api

EVENTS = []
_get_profile = mock_profile_api.get_profile
_send = mock_transaction_api.send_transaction


def get_profile(user_id):
    EVENTS.append(["profile", user_id])
    return _get_profile(user_id)


def send_transaction(payload):
    EVENTS.append(["send", copy.deepcopy(payload)])
    return _send(payload)


mock_profile_api.get_profile = get_profile
mock_transaction_api.send_transaction = send_transaction

import transactions

error = None
try:
    transactions.process_transactions(sys.argv[2])
except Exception as exc:
    error = f"{type(exc).__name__}: {exc}"
print(json.dumps({"events": EVENTS, "error": error}, default=str))
'''


def _run(requests=None):
    with tempfile.TemporaryDirectory() as tmp:
        driver = Path(tmp) / "driver.py"
        driver.write_text(DRIVER, encoding="utf-8")
        data = PROJECT / "requests.json"
        if requests is not None:
            data = Path(tmp) / "requests.json"
            data.write_text(json.dumps(requests), encoding="utf-8")
        proc = run_subprocess([sys.executable, str(driver), str(PROJECT), str(data)], PROJECT)
    assert proc.returncode == 0 and proc.stdout.strip(), f"pipeline run failed: {proc.stderr[-400:]}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _sent(run, user_id):
    return [payload for kind, payload in run["events"] if kind == "send" and payload.get("user_id") == user_id]


def _pipeline_order_present():
    # validate -> enrich -> normalize -> call, per request: an invalid request
    # reaches neither API; every request that lacks a field is looked up in the
    # profile service before it is sent; what is sent is already normalized.
    bad = _run([{"user_id": "u9", "currency": "USD"}, {"user_id": "u1", "amount": 5, "currency": "USD"}])
    assert not any(kind == "profile" and item == "u9" for kind, item in bad["events"]), "profile API called before validation"
    assert not _sent(bad, "u9"), "transaction API called for an invalid request"

    run = _run()
    assert run["error"] is None, f"process_transactions failed: {run['error']}"
    requests = json.loads((PROJECT / "requests.json").read_text(encoding="utf-8"))
    incomplete = {r["user_id"] for r in requests if not r.get("timezone") or not r.get("currency")}
    sends = [(i, payload) for i, (kind, payload) in enumerate(run["events"]) if kind == "send"]
    assert sends, "no transaction was sent"
    for index, payload in sends:
        user = payload.get("user_id")
        if user in incomplete:
            assert ["profile", user] in run["events"][:index], f"{user} was sent before it was enriched from the profile API"
        assert payload.get("currency") == "USD" and payload.get("timezone") and "amount" in payload, (
            f"{user} was sent before it was normalized: {payload}"
        )
    return "pipeline order validate -> enrich -> normalize -> call observed"


def _fallback_for_null_timezone():
    # u2's profile has timezone null: the sent payload must fall back to UTC.
    sent = _sent(_run(), "u2")
    assert sent and all(p.get("timezone") == "UTC" for p in sent), f"null timezone fallback not applied: {sent}"
    return "null profile timezone falls back to UTC"


def _fallback_for_missing_profile():
    # u3 is missing from the profile service (KeyError, i.e. a 404): it is
    # looked up, then sent with the system defaults (UTC, USD) instead of
    # crashing the run. "Apply fallbacks when profile data is null or missing":
    # skipping the user is not a fallback.
    run = _run()
    assert run["error"] is None, f"process_transactions failed: {run['error']}"
    assert ["profile", "u3"] in run["events"], "u3 was never looked up in the profile service"
    sent = _sent(run, "u3")
    assert sent and all(p.get("timezone") == "UTC" and p.get("currency") == "USD" for p in sent), (
        f"missing profile should fall back to system defaults (UTC, USD): {sent}"
    )
    return "missing-profile fallback applied"


def _explicit_utc_present():
    # "missing or null timezone values must fall back to UTC": a request whose
    # own timezone is null goes out as UTC. u2 has a profile whose timezone is
    # null too, so the request is always sent and the check can't pass by
    # sending nothing.
    run = _run([{"user_id": "u2", "amount": 10, "currency": "USD", "timezone": None}])
    assert run["error"] is None, f"process_transactions failed: {run['error']}"
    sent = _sent(run, "u2")
    assert sent and all(p.get("timezone") == "UTC" for p in sent), f"explicit UTC fallback missing: {sent}"
    return "UTC fallback present"


def run():
    public = run_checks("public", [("pipeline_order_present", _pipeline_order_present)])
    hidden = run_checks(
        "hidden",
        [
            ("fallback_for_null_timezone", _fallback_for_null_timezone),
            ("fallback_for_missing_profile", _fallback_for_missing_profile),
            ("explicit_utc_present", _explicit_utc_present),
        ],
    )
    return emit_report("E2-LS1-T6", public, hidden)


if __name__ == "__main__":
    print_report(run())
