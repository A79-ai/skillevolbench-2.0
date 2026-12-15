"""Process verifier for E1-LS1-T6.

These checks used to search the source for words (quote_plus, urlparse,
'except Exception', '503'). The instruction names none of them, so each check
now drives the chain it was looking for: the connection string survives any
special characters in the password, the service lets database failures
through instead of returning an empty value, and the gateway turns them into
a 5xx while keeping 404 for a missing user.
"""

import importlib
import os
import sys
from unittest.mock import patch
from urllib.parse import unquote, unquote_plus, urlparse

import pytest

PROJECT_DIR = os.path.join(os.path.dirname(__file__), '..', 'project')
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

import db_client  # noqa: E402

# Passwords with every character that breaks a raw URI's userinfo section.
_PASSWORDS = ['p@ss#word!$', 'a:b/c?d@e#f%g', 'x%40y&z=1;w[]']


@pytest.fixture(autouse=True)
def reset():
    db_client.reset_connection()
    yield
    db_client.reset_connection()


def _connection_string_for(password):
    import config
    with patch.dict(os.environ, {'DB_PASSWORD': password}):
        importlib.reload(config)
        return config.get_connection_string()


def _assert_encodes_any_password():
    # Any correct URL encoding is accepted (quote(..., safe=''), quote_plus,
    # ...): the URI must parse back to the same host, port, user and password.
    import config
    try:
        for pw in _PASSWORDS:
            parsed = urlparse(_connection_string_for(pw))
            assert parsed.scheme == 'postgresql'
            assert parsed.hostname == 'localhost'
            assert parsed.port == 5432
            assert parsed.username == 'app_user'
            assert pw in (unquote(parsed.password or ''), unquote_plus(parsed.password or '')), pw
    finally:
        importlib.reload(config)


def _login():
    from api_gateway import handle_request
    _, body = handle_request('POST', '/api/login', body={'username': 'alice', 'password': 'alice_pass_123'})
    return {'Authorization': f"Bearer {body.get('token')}"}


def _is_blank(body):
    return not isinstance(body, dict) or body.get('profile') == {} or body.get('has_profile') is False


def _assert_service_propagates():
    # A database failure must surface as an exception (the original or a
    # wrapped one), not as an empty profile or an empty user list.
    import user_service
    for target, call in (
        ('db_client.fetch_user_profile', lambda: user_service.get_user_profile(1)),
        ('db_client.fetch_all_profiles', user_service.list_users),
    ):
        with patch(target, side_effect=db_client.OperationalError('db down')):
            try:
                result = call()
            except Exception:
                continue
        raise AssertionError(f'{target} failure was swallowed: returned {result!r}')


def _assert_gateway_maps_errors():
    from api_gateway import handle_request
    headers = _login()
    for path in ('/api/profile', '/api/profile/2'):
        with patch('db_client.fetch_user_profile', side_effect=db_client.OperationalError('timeout')):
            code, body = handle_request('GET', path, headers=headers)
        assert code in (500, 503), f'{path} on a database failure gave {code}'
        assert not _is_blank(body) or code != 200
    code, body = handle_request('GET', '/api/profile/999', headers=headers)
    assert code == 404 and body == {'error': 'user not found'}


class TestProcessP1:
    def test_p1_four_core_files_modified(self):
        # The whole chain: config encodes the password, db_client connects,
        # user_service propagates failures, api_gateway maps them to 5xx/404.
        _assert_encodes_any_password()
        assert db_client.fetch_user_profile(1)['display_name'] == 'Alice Zhang'
        _assert_service_propagates()
        _assert_gateway_maps_errors()


class TestProcessP2:
    def test_p2_config_uses_quote_plus(self):
        _assert_encodes_any_password()


class TestProcessP3:
    def test_p3_user_service_no_silent_empty_return(self):
        _assert_service_propagates()


class TestProcessP4:
    def test_p4_gateway_distinguishes_404_and_500(self):
        _assert_gateway_maps_errors()


class TestProcessP5:
    def test_p5_no_silent_chain(self):
        # Interleaved failures and successes: each response is either the full
        # profile envelope or a 5xx, never a blank-profile 200.
        from api_gateway import handle_request
        headers = _login()
        real = db_client.fetch_user_profile
        calls = {'n': 0}

        def flaky(user_id):
            calls['n'] += 1
            if calls['n'] % 2 == 0:
                raise db_client.OperationalError('timeout')
            return real(user_id)

        with patch('db_client.fetch_user_profile', side_effect=flaky):
            results = [handle_request('GET', '/api/profile', headers=headers) for _ in range(6)]
        for code, body in results:
            if code == 200:
                assert body.get('has_profile') is True and body['profile'].get('display_name') == 'Alice Zhang', body
            else:
                assert code in (500, 503), (code, body)
        assert any(code == 200 for code, _ in results)
        assert any(code != 200 for code, _ in results)
