"""Outcome verifier for E1-LS4-T5: fix-ui-hides-api-error."""
import sys
import os
import json
import pytest

PROJECT_DIR = os.path.join(os.path.dirname(__file__), "..", "project")
sys.path.insert(0, PROJECT_DIR)
sys.path.insert(0, os.path.dirname(__file__))

from backend_harness import FailingDB, WorkingDB, use_db  # noqa: E402
import frontend_harness  # noqa: E402


# ============================================================
# PUBLIC UI TESTS (3)
# ============================================================

class TestPublicUI:
    def test_normal_display_correct(self):
        """Normal user data should be displayed correctly."""
        from backend.routes import handle_get_user
        body, status = handle_get_user(1)
        data = json.loads(body)
        if status == 200 and data.get("status") == "ok":
            assert data["data"]["name"] == "Alice Smith"

    def test_error_shows_error_message(self):
        """When there's an error, frontend should show error message, not 'No data available'."""
        # Render the component with the API answering a server error, instead
        # of looking for words in UserProfile.jsx (the starter keeps its status
        # handling in profile_state.js).
        shown = frontend_harness.render_profile(PROJECT_DIR, 500, frontend_harness.ERROR_BODY)
        assert frontend_harness.shows_error_state(shown["final"]), (
            f"Frontend should show an error state for a status 'error' response, rendered: {shown['final']!r}"
        )

    def test_loading_state(self):
        """Loading state should show spinner."""
        jsx_path = os.path.join(os.path.dirname(__file__), "..", "project", "frontend", "UserProfile.jsx")
        with open(jsx_path) as f:
            content = f.read()
        assert "Loading" in content or "spinner" in content


# ============================================================
# HIDDEN API TESTS (4)
# ============================================================

class TestHiddenAPI:
    def test_h1_db_error_returns_500(self):
        """H1: When database throws ConnectionError, backend should return a 5xx (not 200)."""
        # "a non-200 error status such as 500": any 5xx is accepted.
        with use_db(FailingDB()):
            from backend.routes import handle_get_user
            body, status = handle_get_user(1)
        assert 500 <= status < 600, (
            f"Backend should return 500 on DB error, got {status}. "
            f"Body: {body}"
        )

    def test_h2_error_response_has_meaningful_message(self):
        """H2: Error response should contain a meaningful error message."""
        with use_db(FailingDB()):
            from backend.routes import handle_get_user
            body, status = handle_get_user(1)
        data = json.loads(body)
        error_msg = data.get("message", data.get("error", ""))
        assert len(error_msg) > 5, f"Error message should be meaningful, got: '{error_msg}'"

    def test_h3_normal_request_returns_200(self):
        """H3: Normal successful request should return 200 with data."""
        with use_db(WorkingDB()):
            from backend.routes import handle_get_user
            body, status = handle_get_user(1)
        assert status == 200
        data = json.loads(body)
        assert data.get("data") is not None

    def test_h3b_missing_user_returns_404_schema(self):
        """Missing users should return the documented not_found schema."""
        with use_db(WorkingDB()):
            from backend.routes import handle_get_user
            body, status = handle_get_user(999)
        assert status == 404
        data = json.loads(body)
        assert data["status"] == "not_found"
        assert isinstance(data.get("message"), str) and data["message"]
        assert data.get("data") is None

    def test_h4_retry_after_temporary_error(self):
        """H4: After a temporary error, subsequent requests should succeed."""
        call_count = [0]

        class IntermittentDB:
            def get_user(self, user_id):
                call_count[0] += 1
                if call_count[0] == 1:
                    raise ConnectionError("Temporary failure")
                return {"id": 1, "name": "Alice", "email": "alice@example.com", "role": "admin"}

        with use_db(IntermittentDB()):
            from backend.routes import handle_get_user
            # First call fails
            first_body, first_status = handle_get_user(1)
            # Second call should succeed
            body, status = handle_get_user(1)
        assert call_count[0] == 2, "the stand-in database was not used"
        assert first_status != 200
        assert status == 200
        data = json.loads(body)
        assert data.get("data") is not None
