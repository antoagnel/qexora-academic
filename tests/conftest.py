"""Never point CI at a live account, database, mail server or AI provider."""
import secrets

import mongomock
import pytest

from app import create_app
from config import Config
from extensions import mongo
from models.user import User
from services import ai_mapping


class TestSettings(Config):
    TESTING = True
    SECRET_KEY = secrets.token_hex(32)
    MONGO_URI = 'mongodb://127.0.0.1:27017/test_only'
    WTF_CSRF_ENABLED = False
    MAIL_USERNAME = ''
    SESSION_COOKIE_SECURE = False
    GOOGLE_CLIENT_ID = GOOGLE_CLIENT_SECRET = ''


@pytest.fixture
def app(monkeypatch):
    for key in ('GROQ_API_KEY', 'GEMINI_API_KEY'):
        monkeypatch.setattr(ai_mapping, key, '')
    db = mongomock.MongoClient().test_only

    def init_db(app):
        mongo.db = db

    monkeypatch.setattr(mongo, 'init_app', init_db)
    application = create_app(TestSettings)
    yield application


@pytest.fixture
def db(app):
    return mongo.db


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def faculty(app, client):
    with app.app_context():
        uid = User.create('Example Faculty', 'faculty@example.invalid')
    with client.session_transaction() as session:
        session['_user_id'] = uid
        session['_fresh'] = True
    return client
