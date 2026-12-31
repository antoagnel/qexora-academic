import re
import secrets
from urllib.parse import urlsplit, parse_qs
import pytest
from services import ai_mapping
from routes import auth
from models.user import User


def test_csrf_and_local_login(app, client):
    app.config['WTF_CSRF_ENABLED'] = True
    creds = {'email': 'faculty@example.invalid', 'password': secrets.token_hex(10)}
    assert client.post('/auth/register', data=creds).status_code == 400
    def token(path):
        return re.search(rb'name="csrf_token" value="([^"]+)"', client.get(path).data)[1].decode()
    res = client.post('/auth/register', data={**creds, 'name':'Faculty',
                      'csrf_token':token('/auth/register')})
    assert res.location.endswith('/login')
    assert client.post('/auth/login', data={**creds, 'csrf_token':token('/auth/login')}).location == '/'
    assert client.get('/').status_code == 200
    assert client.get('/auth/logout').status_code == 405
    assert client.post('/auth/logout', data={'csrf_token':token('/')}).status_code == 302
    assert '/auth/login' in client.get('/').location


@pytest.mark.parametrize('role,expected', [('faculty',302), ('admin',302), ('superadmin',200)])
def test_explicit_developer_access(faculty, db, role, expected):
    db.users.update_one({}, {'$set': {'role':role}})
    assert faculty.get('/dev/').status_code == expected


def test_reset_flow(client, db, monkeypatch):
    sent = []
    monkeypatch.setattr(auth, 'send_otp_email', lambda e,n,code: sent.append(code) or True)
    email = 'reset@example.invalid'
    User.create('Example', email)
    client.post('/auth/forgot-password', data={'email': email})
    assert len(sent) == 1 and 'otp' not in db.users.find_one()
    ok = client.post('/auth/verify-otp', data={'otp':sent[0]})
    assert ok.location.endswith('/reset-password')
    assert not User.verify_otp(email, sent[0])[0]
    new = secrets.token_hex(12)
    client.post('/auth/reset-password', data={'password':new, 'confirm_password':new})
    assert client.post('/auth/login', data={'email':email, 'password':new}).location == '/'


def test_oauth_state_and_verified_email(client, app, monkeypatch):
    app.config.update(GOOGLE_CLIENT_ID='test-only', GOOGLE_CLIENT_SECRET=secrets.token_hex(12))
    class Fake:
        def __init__(self, data):
            self.data = data
        def json(self):
            return self.data
    monkeypatch.setattr(auth.req, 'post', lambda *a,**k: Fake({'access_token':'fake'}))
    monkeypatch.setattr(auth.req, 'get', lambda *a,**k: Fake(
        {'name':'Example','id':'1','email':'example@example.invalid','verified_email':True}))
    assert client.get('/auth/google/callback?code=test').location.endswith('/login')
    state = parse_qs(urlsplit(client.get('/auth/google').location).query)['state'][0]
    assert client.get('/auth/google/callback?code=test&state='+state).location == '/'
    assert client.get('/').status_code == 200


def test_mapping_fallback(monkeypatch, app):
    def offline(*args):
        raise RuntimeError('Test provider unavailable')
    for provider in ('GROQ_API_KEY', 'GEMINI_API_KEY', 'GEMINI_MODEL'):
        monkeypatch.setattr(ai_mapping, provider, 'test')
    monkeypatch.setattr(ai_mapping, '_call_groq', offline)
    monkeypatch.setattr(ai_mapping, '_call_gemini', offline)
    assert ai_mapping.suggest_mapping('Define a queue.')['source'] == 'keyword_fallback'
    assert 'error' in ai_mapping.suggest_mapping('')
