from app.database import get_db


def create(token_hash, user_id, expires_at):
    db = get_db()
    db.execute(
        "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
        (token_hash, user_id, expires_at),
    )
    db.commit()


def get_user_if_valid(token_hash, now):
    """Devuelve el usuario dueño de la sesión solo si no expiró y la cuenta sigue activa."""
    return get_db().execute(
        "SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id "
        "WHERE s.token_hash = ? AND s.expires_at > ? AND u.is_active = 1",
        (token_hash, now),
    ).fetchone()


def delete(token_hash):
    db = get_db()
    db.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
    db.commit()


def delete_for_user(user_id):
    db = get_db()
    db.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
    db.commit()
