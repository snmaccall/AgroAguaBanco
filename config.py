"""Configuração local e de produção do AgroÁgua."""

import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")


def database_url():
    return os.getenv("DATABASE_URL", "").strip()


def session_config():
    return {
        "SECRET_KEY": os.getenv("SECRET_KEY") or os.urandom(32),
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": os.getenv("COOKIE_SECURE") == "1",
    }
