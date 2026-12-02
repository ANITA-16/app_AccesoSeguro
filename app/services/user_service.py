from app.repositories import session_repository, user_repository
from app.security.validators import ROLES
from app.services import audit_service


def _target_or_error(actor, target_id):
    """Un admin no puede modificarse a sí mismo (evita dejar el sistema sin administradores)."""
    target = user_repository.get_by_id(target_id)
    if target is None:
        return None, "El usuario no existe."
    if target["id"] == actor["id"]:
        return None, "No puedes modificar tu propia cuenta."
    return target, None


def toggle_active(actor, target_id):
    target, error = _target_or_error(actor, target_id)
    if error:
        return error
    new_state = not target["is_active"]
    user_repository.set_active(target["id"], new_state)
    if not new_state:
        session_repository.delete_for_user(target["id"])
    audit_service.log("USER_ACTIVE_CHANGED", f"'{target['username']}' activo={new_state}", actor["id"])
    return None


def change_role(actor, target_id, role):
    if role not in ROLES:
        return "Rol no válido."
    target, error = _target_or_error(actor, target_id)
    if error:
        return error
    user_repository.set_role(target["id"], role)
    audit_service.log("ROLE_CHANGED", f"'{target['username']}' ahora es {role}", actor["id"])
    return None
