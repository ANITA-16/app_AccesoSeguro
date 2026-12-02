from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from app.security.decorators import login_required
from app.services import auth_service

bp = Blueprint("auth", __name__)

# registro, login y logout.

@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        errors = auth_service.register(
            request.form.get("username", ""),
            request.form.get("email", ""),
            request.form.get("password", ""),
            request.form.get("confirm", ""),
        )
        if not errors:
            flash("Cuenta creada. Ya puedes iniciar sesión.", "ok")
            return redirect(url_for("auth.login"))
        for error in errors:
            flash(error, "error")
    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        token, error = auth_service.login(request.form.get("username", ""), request.form.get("password", ""))
        if token:
            session.clear()  # sesión nueva en cada login: evita la fijación de sesión
            session["sid"] = token
            return redirect(url_for("main.dashboard"))
        flash(error, "error")
    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    auth_service.logout(session["sid"], g.user["id"])
    session.clear()
    flash("Sesión cerrada.", "ok")
    return redirect(url_for("auth.login"))
