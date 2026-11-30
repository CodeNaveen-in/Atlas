import os
import re
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


def _frontend_origins():
    """Return explicit browser origins accepted by Flask's cookie API."""
    configured = [item.strip().rstrip('/') for item in os.environ.get('CORS_ORIGINS', '').split(',') if item.strip()]
    if os.environ.get('APP_ENV', 'development').lower() != 'production':
        local = [
            'http://localhost:3000',
            'http://127.0.0.1:3000',
            'http://localhost:3001',
            'http://127.0.0.1:3001',
        ]
        configured = local + configured
    return list(dict.fromkeys(configured))


# Exported allowlist shared by Flask-CORS and the CSRF Origin check.
FRONTEND_ORIGINS = _frontend_origins()
FRONTEND_ORIGIN_PATTERN = (
    re.compile(
        r'^http://(?:(?:localhost)|(?:127(?:\.\d{1,3}){3})|'
        r'(?:10(?:\.\d{1,3}){3})|(?:192\.168(?:\.\d{1,3}){2})|'
        r'(?:172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})):(?:300[0-9]|3010)$'
    )
    if os.environ.get('APP_ENV', 'development').lower() != 'production'
    else None
)
__all__ = ['Config', 'FRONTEND_ORIGINS', 'FRONTEND_ORIGIN_PATTERN']


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'atlas-local-development-key-change-before-deploy')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f"sqlite:///{os.path.join(basedir, 'data', 'atlas.db')}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', '0') == '1'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_NAME = 'atlas_session'
    MAX_CONTENT_LENGTH = 1024 * 1024
    CORS_ORIGINS = FRONTEND_ORIGINS
    JSON_SORT_KEYS = False
