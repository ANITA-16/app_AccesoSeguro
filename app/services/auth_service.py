import hashlib
import secrets
import sqlite3

from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from app.repositories import session_repository, user_repository
from app.security import validators
from app.services import audit_service
from app.utils import utc_iso

# Hash falso: se verifica cuando el usuario no existe para que el tiempo de respuesta
# sea parecido y no se pueda descubrir qué usuarios existen.
_DUMMY_HASH = generate_password_hash("contraseña-inexistente")
GENERIC_LOGIN_ERROR = "Usuario o contraseña incorrectos, o cuenta bloqueada."


def _hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def _password_matches(stored_hash, password):
    return len(password) <= validators.PASSWORD_MAX and check_password_hash(stored_hash, password)


def register(username, email, password, confirm, role="user"):
    """Devuelve la lista de errores (vacía si el registro fue exitoso)."""
    username, email = username.strip(), email.strip().lower()
    errors = validators.validate_registration(username, email, password, confirm)
    if errors:
        return errors
    try:
        if user_repository.exists(username, email):
            return ["El usuario o el correo ya están registrados."]
        user_id = user_repository.create(username, email, generate_password_hash(password), role)
    except sqlite3.IntegrityError:  # carrera entre dos registros simultáneos
        return ["El usuario o el correo ya están registrados."]
    audit_service.log("REGISTER", f"Nuevo usuario '{username}' con rol {role}", user_id)
    return []


# PARA CORREGUIR V-01 
def login(username, password):
    """Devuelve (token_de_sesion, None) si entra, o (None, mensaje_de_error)."""
    config = current_app.config
    username = username.strip()[:30]
    user = user_repository.get_by_username(username)

    if user is None:
        _password_matches(_DUMMY_HASH, password)
        audit_service.log("LOGIN_FAILED", f"Usuario inexistente '{username}'")
        return None, GENERIC_LOGIN_ERROR

    # El intento se reserva ANTES de comprobar la contraseña y de forma atómica:
    # así las peticiones simultáneas no pueden saltarse el límite.
    if not user_repository.reserve_attempt(user["id"], config["MAX_FAILED_ATTEMPTS"], utc_iso()):
        _password_matches(_DUMMY_HASH, password)  # tiempo de respuesta parecido
        user_repository.lock_if_exhausted(
            user["id"], config["MAX_FAILED_ATTEMPTS"], utc_iso(config["LOCK_MINUTES"])
        )
        audit_service.log("LOGIN_BLOCKED", "Cuenta bloqueada temporalmente", user["id"])
        return None, GENERIC_LOGIN_ERROR

    if not _password_matches(user["password_hash"], password) or not user["is_active"]:
        _register_failure(user, config)
        return None, GENERIC_LOGIN_ERROR

    user_repository.set_failed_attempts(user["id"], 0)
    token = secrets.token_urlsafe(32)
    session_repository.create(_hash_token(token), user["id"], utc_iso(config["SESSION_MINUTES"]))
    audit_service.log("LOGIN_OK", "Inicio de sesión", user["id"])
    return token, None


def _register_failure(user, config):
    if user_repository.lock_if_exhausted(
        user["id"], config["MAX_FAILED_ATTEMPTS"], utc_iso(config["LOCK_MINUTES"])
    ):
        audit_service.log("ACCOUNT_LOCKED", "Bloqueo por intentos fallidos agotados", user["id"])
    else:
        audit_service.log("LOGIN_FAILED", "Contraseña incorrecta", user["id"])
#hasta aqui :3

def logout(token, user_id):
    session_repository.delete(_hash_token(token))  # la sesión deja de existir en el servidor
    audit_service.log("LOGOUT", "Cierre de sesión", user_id)


def user_from_token(token):
    return session_repository.get_user_if_valid(_hash_token(token), utc_iso())


def change_password(user, current, new, confirm):
    if not _password_matches(user["password_hash"], current):
        audit_service.log("PASSWORD_CHANGE_FAILED", "Contraseña actual incorrecta", user["id"])
        return ["La contraseña actual es incorrecta."]
    errors = validators.validate_password(new)
    if new != confirm:
        errors.append("Las contraseñas no coinciden.")
    if errors:
        return errors
    user_repository.set_password(user["id"], generate_password_hash(new))
    session_repository.delete_for_user(user["id"])  # cierra todas las sesiones abiertas
    audit_service.log("PASSWORD_CHANGED", "Contraseña actualizada", user["id"])
    return []
