import os
import secrets

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class Config:
    # En producción define SECRET_KEY como variable de entorno (si no, se genera una por arranque).
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DATABASE = os.path.join(BASE_DIR, "instance", "app.db")
    LOG_DIR = os.path.join(BASE_DIR, "logs")

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SECURE_COOKIES") == "1"  # activar al usar HTTPS

    SESSION_MINUTES = 30
    MAX_FAILED_ATTEMPTS = 5
    LOCK_MINUTES = 15
    MAX_CONTENT_LENGTH = 16 * 1024  # los formularios nunca necesitan más
