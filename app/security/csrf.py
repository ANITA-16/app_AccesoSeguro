import hmac
import secrets

from flask import abort, request, session

UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def get_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def init_csrf(app):
    app.jinja_env.globals["csrf_token"] = get_token

    @app.before_request
    def verify_csrf():
        expected = session.get("_csrf")
        sent = request.form.get("csrf_token", "")
        if request.method in UNSAFE_METHODS and not (expected and hmac.compare_digest(sent, expected)):
            abort(400)
