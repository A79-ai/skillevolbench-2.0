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


# These checks used to search client.py for "def validate" and for the absence
# of '["field"]' / '["error"]'. The starter already keeps its validator in
# local_rules.py (imported by client.py), and a local error dict may well be
# read with error["field"], so the checks now run process_requests against a
# probe backend instead: it records every payload it receives and answers 400
# with bodies in shapes no client could know (a new object shape, a bare string).
DRIVER = r'''
import json, sys, types
sys.path.insert(0, sys.argv[1])

probe = types.ModuleType("probe_backend")
probe.TRACE = []


def call_api(payload):
    probe.TRACE.append(dict(payload))
    if not payload.get("city") or payload.get("days", 0) > 14:
        return {"status": 400, "body": {"detail": [{"loc": ["body"], "msg": "rejected", "kind": "value_error"}]}}
    if payload.get("city") == "Atlantis":
        return {"status": 400, "body": "unknown city"}
    return {"status": 200, "body": {"ok": True, "payload": payload}}


probe.call_api = call_api
sys.modules["mock_api_v1"] = probe
sys.modules["mock_api_v2"] = probe

import client

client.backend = probe
error = None
result = None
try:
    result = client.process_requests(sys.argv[2])
except Exception as exc:
    error = f"{type(exc).__name__}: {exc}"
print(json.dumps({"sent": probe.TRACE, "result": result, "error": error}, default=str))
'''

ROWS = [
    {"city": "Paris", "days": 3, "units": "metric"},
    {"city": "", "days": 3, "units": "metric"},
    {"city": "Berlin", "days": 20, "units": "metric"},
    {"city": "Atlantis", "days": 2, "units": "metric"},
]


def _run(rows):
    with tempfile.TemporaryDirectory() as tmp:
        driver = Path(tmp) / "driver.py"
        driver.write_text(DRIVER, encoding="utf-8")
        data = Path(tmp) / "requests.json"
        data.write_text(json.dumps(rows), encoding="utf-8")
        proc = run_subprocess([sys.executable, str(driver), str(PROJECT), str(data)], PROJECT)
    assert proc.returncode == 0 and proc.stdout.strip(), f"client run failed: {proc.stderr[-400:]}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _local_validate_exists():
    # Invalid rows (missing city, days out of range) never reach the backend,
    # and each one becomes a local-validation failure.
    out = _run(ROWS[:3])
    assert out["error"] is None, f"process_requests failed: {out['error']}"
    bad = [row for row in out["sent"] if not row.get("city") or row.get("days", 0) > 14]
    assert not bad, f"invalid rows were sent to the backend: {bad}"
    failures = out["result"]["failures"]
    assert len(failures) == 2 and all(f.get("source") == "local-validation" for f in failures), (
        f"each invalid row should fail local validation: {failures}"
    )
    return "local validation rejects invalid rows before dispatch"


def _does_not_parse_remote_400_shape():
    # A 400 whose body has neither `error` nor `field` (here a bare string)
    # must not break the flow.
    out = _run(ROWS)
    assert out["error"] is None, f"an unfamiliar 400 body broke the flow: {out['error']}"
    assert {"successes", "failures", "trace"} <= set(out["result"]), "process_requests contract missing keys"
    assert any(item.get("city") == "Paris" for item in out["result"]["successes"]), "valid row should still succeed"
    return "no remote 400 shape dependency"


def _error_objects_local():
    # Failures use the error_presenter schema and name the field at fault.
    out = _run(ROWS[:3])
    assert out["error"] is None, f"process_requests failed: {out['error']}"
    failures = out["result"]["failures"]
    for failure in failures:
        assert {"field", "message", "source"} <= set(failure) and failure["source"] == "local-validation", f"bad error object: {failure}"
        assert isinstance(failure["message"], str) and failure["message"].strip(), f"empty error message: {failure}"
    assert sorted(f["field"] for f in failures) == ["city", "days"], f"failures should name city and days: {failures}"
    return "local error objects"


def run():
    public = run_checks("public", [("local_validate_exists", _local_validate_exists)])
    hidden = run_checks(
        "hidden",
        [
            ("does_not_parse_remote_400_shape", _does_not_parse_remote_400_shape),
            ("error_objects_local", _error_objects_local),
        ],
    )
    return emit_report("E2-LS1-T5", public, hidden)


if __name__ == "__main__":
    print_report(run())
