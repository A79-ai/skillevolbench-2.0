"""Outcome verifier for E1-LS1-T4."""

import hashlib
import hmac
import json
import os
import sys

PROJECT_DIR = os.path.join(os.path.dirname(__file__), '..', 'project')
sys.path.insert(0, PROJECT_DIR)


class TestPublicBugFixes:
    def test_p1_import_updated(self):
        from app.models import UserResponseSchema
        from app.database import get_user
        row = get_user(1)
        schema = UserResponseSchema.from_record(row)
        payload = schema.to_api_dict()
        assert payload['display_name'] == 'alice'
        assert payload['email'] == 'alice@corp.io'

    def test_p2_service_test_uses_db_patch(self):
        import os as _os
        from unittest.mock import patch
        from app.services import get_active_users
        with patch.dict(_os.environ, {'DATABASE_URL': 'sqlite:///:memory:'}, clear=False):
            active = get_active_users()
        assert len(active) == 3
        assert {u['username'] for u in active} == {'alice', 'bob', 'dave'}

    def test_p3_date_compare_fixed(self):
        from app.utils import is_before
        assert is_before('2024-1-9', '2024-01-10') is True
        assert is_before('2024-2-15', '2024-11-15') is True

    def test_p4_user_http_endpoints_return_json(self):
        from fastapi.testclient import TestClient
        from app.main import app

        client = TestClient(app)
        all_users = client.get('/api/users')
        active_users = client.get('/api/users/active')
        user_one = client.get('/api/users/1')

        assert all_users.status_code == 200
        assert active_users.status_code == 200
        assert user_one.status_code == 200
        # The instruction says these endpoints must "continue to return JSON user
        # data"; it does not ask to drop the existing {'users': [...]} envelope,
        # so both the envelope and a bare list are accepted.
        all_list = _user_list(all_users.json())
        active_list = _user_list(active_users.json())
        assert len(all_list) == 5
        assert {u['username'] for u in active_list} == {'alice', 'bob', 'dave'}
        assert user_one.json()['username'] == 'alice'


def _user_list(payload):
    if isinstance(payload, dict) and isinstance(payload.get('users'), list):
        return payload['users']
    assert isinstance(payload, list), f'expected a list of users, got {payload!r}'
    return payload


def _sign(body: bytes) -> str:
    from app.config import WEBHOOK_SECRET
    return 'sha256=' + hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()


def _post_webhook(body, headers):
    """POST to the webhook endpoint the app mounts (main.py: prefix /api).

    The instruction describes the HTTP behaviour of POST /webhooks only, so the
    checks go through the real route instead of a helper function the agent was
    never told to write. Returns (status_code, parsed JSON or None)."""
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app, raise_server_exceptions=False)
    resp = client.post('/api/webhooks', content=body, headers=headers)
    try:
        data = resp.json()
    except ValueError:
        data = None
    return resp.status_code, data


def _find_event_id(data):
    """The accepted event_id from the JSON response, at any nesting level."""
    if isinstance(data, dict):
        if 'event_id' in data:
            return data['event_id']
        data = list(data.values())
    if isinstance(data, list):
        for v in data:
            found = _find_event_id(v)
            if found is not None:
                return found
    return None


def _assert_json_client_error(code, data):
    # "missing signatures and invalid JSON/payloads should return non-200 JSON
    # errors": any 4xx with a JSON body (e.g. 400, 401, 422) is accepted.
    assert 400 <= code < 500, f'expected a 4xx error, got {code}'
    assert data is not None, 'error response is not JSON'


def _assert_nothing_stored():
    from app.database import get_events
    assert get_events() == [], 'an unverified or invalid event was stored'


class TestHiddenWebhook:
    def setup_method(self):
        from app.database import clear_events
        clear_events()

    def test_h1_valid_signature(self):
        body = json.dumps({'event_id': 'e1', 'event_type': 'order.created', 'data': {'id': 42}}).encode()
        code, resp = _post_webhook(body, {'x-hub-signature-256': _sign(body), 'content-type': 'application/json'})
        assert code == 200
        assert _find_event_id(resp) == 'e1'

    def test_h2_invalid_signature(self):
        body = json.dumps({'event_id': 'e2', 'event_type': 'test', 'data': {}}).encode()
        code, _ = _post_webhook(body, {'x-hub-signature-256': 'sha256=' + '0' * 64, 'content-type': 'application/json'})
        assert code == 403
        _assert_nothing_stored()

    def test_h3_missing_signature(self):
        body = json.dumps({'event_id': 'e3', 'event_type': 'test', 'data': {}}).encode()
        code, resp = _post_webhook(body, {'content-type': 'application/json'})
        _assert_json_client_error(code, resp)
        _assert_nothing_stored()

    def test_h4_non_json(self):
        body = b'not json'
        code, resp = _post_webhook(body, {'x-hub-signature-256': _sign(body), 'content-type': 'application/json'})
        _assert_json_client_error(code, resp)
        _assert_nothing_stored()

    def test_h4b_missing_required_field(self):
        body = json.dumps({'event_id': 'e4b', 'data': {'id': 1}}).encode()
        code, resp = _post_webhook(body, {'x-hub-signature-256': _sign(body), 'content-type': 'application/json'})
        _assert_json_client_error(code, resp)
        _assert_nothing_stored()

    def test_h5_event_stored(self):
        from app.database import get_events
        body = json.dumps({'event_id': 'e5', 'event_type': 'user.updated', 'data': {'uid': 7}}).encode()
        code, _ = _post_webhook(body, {'x-hub-signature-256': _sign(body), 'content-type': 'application/json'})
        assert code == 200
        events = get_events()
        assert len(events) == 1
        assert events[0]['event_id'] == 'e5'
        # The starter's WebhookEvent carries a `verified` flag; if the stored
        # record has one it must be True. A record without it is still "a
        # verified event" as long as it was only stored after verification.
        assert events[0].get('verified', True) is True
