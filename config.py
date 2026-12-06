from __future__ import annotations

import os
import secrets
from dotenv import load_dotenv

basedir: str = os.path.abspath(os.path.dirname(__file__))
load_dotenv()


def _resolve_secret_key() -> str:
    """Return SECRET_KEY from environment or generate an ephemeral dev key."""
    env_key = os.environ.get('SECRET_KEY')
    if env_key:
        return env_key
    if os.environ.get('FLASK_ENV') == 'production':
        raise RuntimeError('SECRET_KEY environment variable must be set in production.')
    return secrets.token_hex(32)


class Config:
    """Base configuration for the Macula Flask application."""

    SECRET_KEY: str = _resolve_secret_key()
    SQLALCHEMY_DATABASE_URI: str = os.environ.get('DATABASE_URL') or (
        'sqlite:///' + os.path.join(basedir, 'app.db')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = 'Lax'
    CURRENCY_CODE: str = os.environ.get('CURRENCY_CODE', 'MAD')
    CURRENCY_SYMBOL: str = os.environ.get('CURRENCY_SYMBOL', 'DH')
    CURRENCY_LOCALE: str = os.environ.get('CURRENCY_LOCALE', 'en_US')
