from app.database import get_db


def _fetch_one(sql, params=()):
    return get_db().execute(sql, params).fetchone()


def _execute(sql, params=()):
    db = get_db()
    cursor = db.execute(sql, params)
    db.commit()
    return cursor


def create(username, email, password_hash, role):
    return _execute(
        "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
        (username, email, password_hash, role),
    ).lastrowid


def get_by_id(user_id):
    return _fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))


def get_by_username(username):
    return _fetch_one("SELECT * FROM users WHERE username = ?", (username,))


def exists(username, email):
    return _fetch_one("SELECT 1 FROM users WHERE username = ? OR email = ?", (username, email)) is not None


def list_all():
    return get_db().execute(
        "SELECT id, username, email, role, is_active, created_at FROM users ORDER BY id"
    ).fetchall()


def set_active(user_id, active):
    _execute("UPDATE users SET is_active = ? WHERE id = ?", (int(active), user_id))


def set_role(user_id, role):
    _execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))


def set_password(user_id, password_hash):
    _execute("UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id))


def set_failed_attempts(user_id, attempts, locked_until=None):
    _execute(
        "UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?",
        (attempts, locked_until, user_id),
    )

#:3
def reserve_attempt(user_id, max_attempts, now):
    """Reserva un intento de inicio de sesión de forma atómica (una sola instrucción SQL).
    Devuelve False si la cuenta está bloqueada o ya agotó sus intentos."""
    cursor = _execute(
        "UPDATE users SET failed_attempts = failed_attempts + 1 "
        "WHERE id = ? AND failed_attempts < ? AND (locked_until IS NULL OR locked_until <= ?)",
        (user_id, max_attempts, now),
    )
    return cursor.rowcount == 1


def lock_if_exhausted(user_id, max_attempts, locked_until):
    """Bloquea la cuenta si agotó sus intentos. Devuelve True si fue esta llamada la que la bloqueó."""
    cursor = _execute(
        "UPDATE users SET failed_attempts = 0, locked_until = ? WHERE id = ? AND failed_attempts >= ?",
        (locked_until, user_id, max_attempts),
    )
    return cursor.rowcount == 1