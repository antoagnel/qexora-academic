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
