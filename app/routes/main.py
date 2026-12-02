from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from app.security.decorators import login_required
from app.services import auth_service

bp = Blueprint("main", __name__)

#inicio, panel y cambio de contraseña.

@bp.route("/")
def index():
    return redirect(url_for("main.dashboard" if g.user else "auth.login"))


@bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        errors = auth_service.change_password(
            g.user,
            request.form.get("current", ""),
            request.form.get("new", ""),
            request.form.get("confirm", ""),
        )
        if not errors:
            session.clear()
            flash("Contraseña actualizada. Inicia sesión de nuevo.", "ok")
            return redirect(url_for("auth.login"))
        for error in errors:
            flash(error, "error")
    return render_template("profile.html")
