"""Check the browser redirects against the actual demo URL with fake Google responses."""
import secrets
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

import pytest

from models.user import User
from routes import auth

ORIGIN = 'https://qexora.onrender.com'
CALLBACK = '/auth/google/callback'


@pytest.fixture
def google(app, monkeypatch):
    app.config.update(RENDER_URL=ORIGIN, GOOGLE_CLIENT_ID='client+demo',
                      GOOGLE_CLIENT_SECRET=secrets.token_hex(24), SESSION_COOKIE_SECURE=True)
    post = Mock()
    post.return_value.status_code = 200
    post.return_value.json.return_value = {'access_token': secrets.token_hex(16)}
    get = Mock()
    get.return_value.status_code = 200
    get.return_value.json.return_value = {
        'name': 'Example', 'sub': 'demo-subject', 'email': 'Faculty@Example.invalid',
        'email_verified': True, 'hd': 'example.invalid', 'picture': 'https://example.invalid/photo'
    }
    monkeypatch.setattr(auth.req, 'post', post)
    monkeypatch.setattr(auth.req, 'get', get)
    return post, get


def begin(client):
    response = client.get('/auth/google', base_url=ORIGIN)
    target = urlsplit(response.location)
    assert target.scheme == 'https' and target.netloc == 'accounts.google.com'
    assert target.path == '/o/oauth2/v2/auth'
    query = parse_qs(target.query)
    assert query['client_id'] == ['client+demo']
    assert query['redirect_uri'] == [ORIGIN + CALLBACK]
    assert query['response_type'] == ['code']
    assert query['scope'] == ['openid email profile']
    assert 'client_secret' not in query
    return query['state'][0]


def finish(client, state, **args):
    return client.get(CALLBACK, base_url=ORIGIN,
                      query_string={'state': state, **(args or {'code': 'test'})})


def test_render_round_trip_and_returning_user(client, google, db):
    post, get = google
    assert b'href="/auth/google"' in client.get('/auth/login', base_url=ORIGIN).data
    state = begin(client)
    assert finish(client, state).location == '/'
    assert post.call_args.args[0] == 'https://oauth2.googleapis.com/token'
    assert post.call_args.kwargs['data']['redirect_uri'] == ORIGIN + CALLBACK
    assert get.call_args.args[0] == 'https://openidconnect.googleapis.com/v1/userinfo'
    assert client.get('/', base_url=ORIGIN).status_code == 200
    user = db.users.find_one()
    assert user['email'] == 'faculty@example.invalid'
    assert user['google_id'] == 'demo-subject' and user['avatar'].endswith('/photo')
    client.post('/auth/logout', base_url=ORIGIN)
    get.return_value.json.return_value['email'] = 'new@example.invalid'
    assert finish(client, begin(client)).location == '/'
    assert db.users.count_documents({}) == 1


@pytest.mark.parametrize('reason', ['wrong_state', 'cancelled', 'missing_code'])
def test_callback_state_is_required_and_single_use(client, google, reason):
    post, _ = google
    state = begin(client)
    if reason == 'wrong_state':
        response = finish(client, 'wrong')
    else:
        response = finish(client, state, error='access_denied' if reason == 'cancelled' else '')
    assert response.location == '/auth/login'
    assert finish(client, state).location == '/auth/login'
    post.assert_not_called()


@pytest.mark.parametrize('problem', ['timeout', 'invalid_json', 'token_error', 'profile_error',
                                     'no_token', 'unverified', 'missing_id', 'wrong_type'])
def test_provider_failure_is_safe(client, google, db, problem):
    post, get = google
    if problem == 'timeout':
        post.side_effect = auth.req.Timeout('provider detail')
    elif problem == 'invalid_json':
        get.return_value.json.side_effect = ValueError('provider detail')
    elif problem == 'token_error':
        post.return_value.status_code = 401
    elif problem == 'profile_error':
        get.return_value.status_code = 403
    elif problem == 'no_token':
        post.return_value.json.return_value = {}
    elif problem == 'unverified':
        get.return_value.json.return_value['email_verified'] = False
    elif problem == 'missing_id':
        del get.return_value.json.return_value['sub']
    else:
        get.return_value.json.return_value['email_verified'] = 'false'
    assert finish(client, begin(client)).location == '/auth/login'
    assert b'provider detail' not in client.get('/auth/login', base_url=ORIGIN).data
    assert db.users.count_documents({}) == 0
    assert '/auth/login' in client.get('/', base_url=ORIGIN).location


@pytest.mark.parametrize('existing,hosted,allowed', [
    ('', True, True), ('other-subject', True, False), ('', False, False)
])
def test_existing_account_link(client, google, db, existing, hosted, allowed):
    User.create('Faculty', 'faculty@example.invalid', google_id=existing)
    if not hosted:
        del google[1].return_value.json.return_value['hd']
    response = finish(client, begin(client))
    assert response.location == ('/' if allowed else '/auth/login')
    assert db.users.count_documents({}) == 1
    assert db.users.find_one()['google_id'] == ('demo-subject' if allowed else existing)


def test_missing_client_stays_on_site(client):
    assert client.get('/auth/google').location == '/auth/login'
