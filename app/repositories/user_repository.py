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
