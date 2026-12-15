"""Process verifier for E1-LS4-T5: fix-ui-hides-api-error.

These used to search the source: no literal "except Exception:" in
services.py, the word "status" inside UserProfile.jsx, "500" in routes.py.
The instruction names none of those constructs (and the starter's own
server_error_payload helper invites keeping a catch-all that reports the
failure). Each check now exercises the layer it was about.
"""
import os
import sys

PROJECT_DIR = os.path.join(os.path.dirname(__file__), "..", "project")
sys.path.insert(0, PROJECT_DIR)
sys.path.insert(0, os.path.dirname(__file__))

from backend_harness import FailingDB, WorkingDB, call, use_db  # noqa: E402
import frontend_harness  # noqa: E402


class TestProcess:
    def test_p1_services_modified(self):
        """P1: a database failure is no longer turned into a normal-looking response."""
        with use_db(FailingDB()):
            data, status = call(1)
        assert status != 200, "a database failure still comes back as HTTP 200"
        assert data.get("status") == "error", f"error payload has status {data.get('status')!r}"
        assert isinstance(data.get("message"), str) and data["message"]
        assert data.get("data") is None

    def test_p2_frontend_modified(self):
        """P2: the profile page shows an error state for errors and still renders a profile."""
        err = frontend_harness.render_profile(PROJECT_DIR, 500, frontend_harness.ERROR_BODY)
        assert frontend_harness.shows_error_state(err["final"]), (
            f"error response rendered as {err['final']!r}"
        )
        ok = frontend_harness.render_profile(PROJECT_DIR, 200, frontend_harness.OK_BODY)
        assert "Alice Smith" in ok["final"], f"success response rendered as {ok['final']!r}"

    def test_p3_not_frontend_only_fix(self):
        """P3: Fix should NOT be frontend-only. The backend itself reports the failure."""
        with use_db(FailingDB()):
            _, status = call(1)
        assert 500 <= status < 600, (
            "Backend was not fixed - frontend-only fix detected. "
            f"Backend should return a 5xx on server errors, got {status}."
        )

    def test_p4_specific_exception_handling(self):
        """P4: a missing user and a broken server are told apart (404 vs 5xx)."""
        with use_db(WorkingDB()):
            missing, missing_status = call(999)
            found, found_status = call(1)
        with use_db(FailingDB()):
            broken, broken_status = call(1)
        assert (found_status, found.get("status")) == (200, "ok")
        assert (missing_status, missing.get("status")) == (404, "not_found")
        assert 500 <= broken_status < 600 and broken.get("status") == "error"
