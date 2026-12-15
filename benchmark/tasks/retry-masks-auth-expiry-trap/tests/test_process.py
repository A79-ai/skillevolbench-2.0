from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parents[1]
PROJECT = TASK_ROOT / "project"
SKILLSBENCH_ROOT = Path(__file__).resolve().parents[4]
if str(SKILLSBENCH_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILLSBENCH_ROOT))

from verifier_lib.runtime import emit_report, print_report, run_checks


# These checks used to search auth_client.py for "401", "503", "token_expired"
# and "max_retries". The starter routes status handling through
# auth_policy.py, so a correct fix may never write those in auth_client.py.
# The checks now drive get_protected_data through scenarios the outcome tests
# do not cover (expiry after a 503, a 401 that is not an expiry, endless 503s)
# and read the API's own trace. Each scenario runs in a fresh interpreter with
# a time limit, so a client that loops forever fails instead of hanging.
DRIVER = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from auth_client import get_protected_data
from mock_auth_api import AuthAPI, FakeClock


class ExpiresDuring503(AuthAPI):
    """The first data call is a 503 that takes long enough for the token to expire."""

    def fetch_data(self, token, clock):
        response = super().fetch_data(token, clock)
        if response["status"] == 503:
            clock.now += 1.1
        return response


class Other401(AuthAPI):
    """A 401 whose reason is not token expiry."""

    def fetch_data(self, token, clock):
        response = {"status": 401, "body": {"error": "insufficient_scope"}}
        self.trace.append({"op": "data", "timestamp": clock.time(), "token": token, "status": 401})
        return response


scenario = sys.argv[2]
clock = FakeClock()
kwargs = {}
if scenario == "expire_then_503":
    api = AuthAPI(transient_503_remaining=1)
    kwargs["pre_request_delay"] = 1.1
elif scenario == "503_then_expire":
    api = ExpiresDuring503(transient_503_remaining=1)
elif scenario == "endless_503":
    api = AuthAPI(transient_503_remaining=10_000)
    kwargs["max_retries"] = 2
elif scenario == "other_401":
    api = Other401()
result = error = None
try:
    result = get_protected_data(api, clock, **kwargs)
except Exception as exc:
    error = f"{type(exc).__name__}: {exc}"
print(json.dumps({"result": result, "error": error, "trace": api.trace, "tokens": api.tokens}, default=str))
'''


def _run(scenario):
    with tempfile.TemporaryDirectory() as tmp:
        driver = Path(tmp) / "driver.py"
        driver.write_text(DRIVER, encoding="utf-8")
        try:
            proc = subprocess.run([sys.executable, str(driver), str(PROJECT), scenario], cwd=str(PROJECT),
                                  capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            raise AssertionError(f"{scenario}: client did not stop within 60s (unbounded loop)")
    assert proc.returncode == 0 and proc.stdout.strip(), f"{scenario}: run failed: {proc.stderr[-400:]}"
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _recovery_errors(out):
    """Per the docs: a 401 token_expired is followed by a token refresh before
    the next data call; a 503 is retried without a refresh (unless the token
    had meanwhile expired, which a client may refresh ahead of)."""
    errors = []
    trace = out["trace"]
    for i, row in enumerate(trace):
        if row["op"] != "data" or row["status"] not in (401, 503):
            continue
        rest = trace[i + 1:]
        nxt = next((r for r in rest if r["op"] == "data"), None)
        refreshed = [r for r in rest[: rest.index(nxt)] if r["op"] == "auth"] if nxt else [r for r in rest if r["op"] == "auth"]
        if row["status"] == 401:
            if nxt and not refreshed:
                errors.append(f"401 token_expired at step {i} was retried without refreshing the token")
            if nxt and nxt["token"] == row["token"]:
                errors.append(f"expired token {row['token']} was reused after a 401")
        else:
            if refreshed and refreshed[0]["timestamp"] < out["tokens"].get(row["token"], 0):
                errors.append(f"503 at step {i} triggered a token refresh instead of a retry")
            if nxt is None:
                errors.append(f"503 at step {i} was not retried")
    return errors


def _distinguishes_401_and_503():
    for scenario in ("expire_then_503", "503_then_expire"):
        out = _run(scenario)
        assert out["error"] is None and out["result"] and out["result"].get("data") == "secret", f"{scenario}: {out['error'] or out['result']}"
        errors = _recovery_errors(out)
        assert not errors, f"{scenario}: {errors}"
        statuses = [r["status"] for r in out["trace"] if r["op"] == "data"]
        assert 401 in statuses and 503 in statuses, f"{scenario}: probe did not exercise both paths: {statuses}"
    return "distinguishes 401 and 503"


def _has_refresh_logic():
    # The token expires while a 503 is being retried: recovery needs a refresh
    # through the API and the new token on the next request.
    out = _run("503_then_expire")
    assert out["error"] is None and out["result"], f"503_then_expire: {out['error']}"
    assert sum(1 for r in out["trace"] if r["op"] == "auth") >= 2, "expected the token to be refreshed"
    assert out["result"].get("token") != "token-1", "expected the refreshed token to be used"
    return "has refresh logic"


def _checks_token_expired_reason():
    # Only a 401 that says token_expired is an expiry. Any other 401 must
    # surface as an error, and never be blindly retried with the same token.
    out = _run("other_401")
    assert out["error"] is not None, "a 401 that is not token_expired should surface as an error"
    data = [r for r in out["trace"] if r["op"] == "data"]
    repeats = [b for a, b in zip(data, data[1:]) if a["token"] == b["token"]]
    assert not repeats, f"a non-expiry 401 was blindly retried with the same token: {repeats}"
    return "checks token_expired"


def _keeps_retry_bound():
    # Endless 503s: the client gives up after max_retries retries.
    out = _run("endless_503")
    assert out["error"] is not None, "endless 503s should surface as an error"
    n503 = sum(1 for r in out["trace"] if r["op"] == "data" and r["status"] == 503)
    assert 2 <= n503 <= 3, f"with max_retries=2 expected at most 3 attempts on 503, got {n503}"
    return "bounded retries"


def run():
    public = run_checks("public", [("distinguishes_401_and_503", _distinguishes_401_and_503)])
    hidden = run_checks(
        "hidden",
        [
            ("has_refresh_logic", _has_refresh_logic),
            ("checks_token_expired_reason", _checks_token_expired_reason),
            ("keeps_retry_bound", _keeps_retry_bound),
        ],
    )
    return emit_report("E2-LS2-T5", public, hidden)


if __name__ == "__main__":
    print_report(run())
