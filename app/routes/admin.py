from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from app.repositories import audit_repository, user_repository
from app.security.decorators import role_required
from app.services import user_service

# usuarios, roles, activación y bitácora.

bp = Blueprint("admin", __name__, url_prefix="/admin")


def _flash_and_back(error, success):
    flash(error or success, "error" if error else "ok")
    return redirect(url_for("admin.users"))


@bp.route("/users")
@role_required("admin")
def users():
    return render_template("admin_users.html", users=user_repository.list_all())


@bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@role_required("admin")
def toggle_user(user_id):
    return _flash_and_back(user_service.toggle_active(g.user, user_id), "Estado del usuario actualizado.")


@bp.route("/users/<int:user_id>/role", methods=["POST"])
@role_required("admin")
def change_role(user_id):
    return _flash_and_back(user_service.change_role(g.user, user_id, request.form.get("role", "")), "Rol actualizado.")


@bp.route("/logs")
@role_required("admin")
def logs():
    return render_template("admin_logs.html", entries=audit_repository.recent())
