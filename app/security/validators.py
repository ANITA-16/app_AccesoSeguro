import re

ROLES = ("admin", "user")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PASSWORD_MAX = 128  # evita que contraseñas gigantes saturen el CPU al hashear


def validate_password(password):
    rules = [
        (len(password) >= 10, "La contraseña debe tener al menos 10 caracteres."),
        (len(password) <= PASSWORD_MAX, f"La contraseña no puede superar {PASSWORD_MAX} caracteres."),
        (re.search(r"[a-z]", password), "La contraseña debe incluir una minúscula."),
        (re.search(r"[A-Z]", password), "La contraseña debe incluir una mayúscula."),
        (re.search(r"\d", password), "La contraseña debe incluir un número."),
        (re.search(r"[^\w\s]", password), "La contraseña debe incluir un símbolo."),
    ]
    return [message for ok, message in rules if not ok]


def validate_registration(username, email, password, confirm):
    errors = []
    if not USERNAME_RE.fullmatch(username):
        errors.append("El usuario debe tener 3-30 caracteres: letras, números o guion bajo.")
    if len(email) > 254 or not EMAIL_RE.fullmatch(email):
        errors.append("El correo no tiene un formato válido.")
    if password != confirm:
        errors.append("Las contraseñas no coinciden.")
    return errors + validate_password(password)
