import logging
import os
from logging.handlers import RotatingFileHandler

from flask import Flask, g, render_template, session

from app.config import Config
from app.database import close_db, init_db
from app.routes import admin, auth, main
from app.security.csrf import init_csrf
from app.services import auth_service


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(config_overrides or {})

    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    _setup_file_logging(app)
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()

    init_csrf(app)
    app.before_request(_load_current_user)
    app.after_request(_add_security_headers)
    for blueprint in (auth.bp, main.bp, admin.bp):
        app.register_blueprint(blueprint)
    _register_error_pages(app)
    return app


def _setup_file_logging(app):
    os.makedirs(app.config["LOG_DIR"], exist_ok=True)
    handler = RotatingFileHandler(
        os.path.join(app.config["LOG_DIR"], "security.log"), maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    logger = logging.getLogger("security")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        logger.addHandler(handler)


def _load_current_user():
    """Cada petición se autentica contra la sesión guardada en el servidor."""
    token = session.get("sid")
    g.user = auth_service.user_from_token(token) if token else None
    if token and g.user is None:
        session.pop("sid")  # sesión expirada, cerrada o cuenta desactivada


def _add_security_headers(response):
    response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Cache-Control"] = "no-store"  # el botón "atrás" no muestra páginas tras cerrar sesión
    return response


def _register_error_pages(app):
    messages = {
        400: "Solicitud no válida o formulario caducado. Vuelve a intentarlo.",
        403: "No tienes permisos para acceder a este recurso.",
        404: "La página que buscas no existe.",
        413: "La solicitud es demasiado grande.",
        500: "Ocurrió un error interno. Inténtalo más tarde.",
    }
    for code, message in messages.items():
        app.register_error_handler(
            code, lambda _e, code=code, message=message: (render_template("error.html", code=code, message=message), code)
        )
