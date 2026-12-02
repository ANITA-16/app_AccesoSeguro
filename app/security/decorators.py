from functools import wraps

from flask import abort, g, redirect, request, url_for

from app.security.validators import ROLES
from app.services import audit_service


def role_required(*roles):
    """RBAC: solo deja pasar a usuarios autenticados cuyo rol esté en `roles`."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("auth.login"))
            if g.user["role"] not in roles:
                audit_service.log("ACCESS_DENIED", f"Acceso no autorizado a {request.path}", g.user["id"])
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator


login_required = role_required(*ROLES)
