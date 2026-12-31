"""Settings for a single installation. Host environment overrides .env."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://127.0.0.1:27017/qexora_academic')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', '').strip()
    RENDER_URL = os.getenv('RENDER_EXTERNAL_URL', '').rstrip('/')
    DEBUG = not RENDER_URL and os.getenv('DEBUG', 'false').lower() == 'true'
    PERMANENT_SESSION_LIFETIME = 1800
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = bool(RENDER_URL) or os.getenv('COOKIE_SECURE', 'false').lower() == 'true'
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = 'Lax'
    MAX_CONTENT_LENGTH = 12 * 1024 * 1024
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', '587'))
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_APP_PASSWORD')
    MAIL_DEFAULT_SENDER = MAIL_USERNAME
    GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
