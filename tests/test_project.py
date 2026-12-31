from pathlib import Path
import re
import pytest
from tools.init_env import initialize

ROOT = Path(__file__).resolve().parents[1]


def test_initializer_does_not_overwrite(tmp_path):
    (tmp_path / '.env.example').write_bytes((ROOT / '.env.example').read_bytes())
    initialize(tmp_path)
    first = (tmp_path / '.env').read_text()
    assert re.search(r'(?m)^SECRET_KEY=[a-f0-9]{64}$', first)
    with pytest.raises(FileExistsError):
        initialize(tmp_path)
    assert (tmp_path / '.env').read_text() == first


def test_markdown_links():
    for doc in [*ROOT.glob('*.md'), *ROOT.glob('docs/*.md')]:
        for href in re.findall(r'\]\(([^)]+)\)', doc.read_text(encoding='utf-8')):
            if '://' not in href:
                assert (doc.parent / href.split('#')[0]).exists(), (doc, href)


def test_template_compilation(app):
    for name in app.jinja_env.list_templates():
        app.jinja_env.get_template(name)


def test_health_without_session(client):
    response = client.get('/healthz')
    assert response.status_code == 200
    assert response.json == {'status': 'ok'}
    assert 'Set-Cookie' not in response.headers


def test_render_config(monkeypatch):
    import runpy
    monkeypatch.setenv('RENDER_EXTERNAL_URL', 'https://example.onrender.com/')
    monkeypatch.setenv('DEBUG', 'true')
    monkeypatch.setenv('COOKIE_SECURE', 'false')
    settings = runpy.run_path(str(ROOT / 'config.py'))['Config']
    assert settings.RENDER_URL == 'https://example.onrender.com'
    assert not settings.DEBUG
    assert settings.SESSION_COOKIE_SECURE and settings.REMEMBER_COOKIE_SECURE


def test_render_google_callback(app):
    from routes.auth import google_redirect_uri
    app.config['RENDER_URL'] = 'https://example.onrender.com'
    with app.test_request_context('/auth/google'):
        assert google_redirect_uri() == 'https://example.onrender.com/auth/google/callback'


def test_demo_database_readiness(db):
    from app import verify_demo_database
    verify_demo_database(db)
    assert db.questions.count_documents({}) == 0
    with pytest.raises(RuntimeError, match='database name'):
        verify_demo_database(None)


def test_demo_database_error_is_redacted():
    from app import verify_demo_database
    from pymongo.errors import OperationFailure
    from unittest.mock import Mock
    broken = Mock()
    broken.questions.find_one.side_effect = OperationFailure('synthetic connection detail')
    with pytest.raises(RuntimeError, match='read check failed') as error:
        verify_demo_database(broken)
    assert 'synthetic connection detail' not in str(error.value)
    assert error.value.__suppress_context__


@pytest.mark.parametrize('uri_path,expected', [('', 'demo_bank'), ('/named_bank', 'named_bank')])
def test_database_name_fallback(monkeypatch, uri_path, expected):
    from flask import Flask
    from flask_pymongo import PyMongo
    import app as module
    client = PyMongo()
    monkeypatch.setattr(module, 'mongo', client)
    site = Flask(__name__)
    site.config.update(MONGO_URI='mongodb://127.0.0.1:27017' + uri_path,
                       MONGO_DB_NAME='demo_bank')
    module.init_database(site)
    assert client.db.name == expected
    client.cx.close()


def test_dns_error_never_logs_the_host(monkeypatch):
    from pymongo.errors import ConfigurationError
    from unittest.mock import Mock
    import app as module
    monkeypatch.setattr(module.mongo, 'init_app', Mock(
        side_effect=ConfigurationError('DNS failure at synthetic.example.invalid')))
    with pytest.raises(RuntimeError, match='Atlas DNS') as error:
        module.init_database(Mock())
    assert 'example.invalid' not in str(error.value)
    assert error.value.__suppress_context__
