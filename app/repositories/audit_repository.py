from app.database import get_db


def add(user_id, event, detail, ip):
    db = get_db()
    db.execute(
        "INSERT INTO audit_log (user_id, event, detail, ip) VALUES (?, ?, ?, ?)",
        (user_id, event, detail, ip),
    )
    db.commit()


def recent(limit=200):
    return get_db().execute(
        "SELECT a.created_at, a.event, a.detail, a.ip, u.username "
        "FROM audit_log a LEFT JOIN users u ON u.id = a.user_id "
        "ORDER BY a.id DESC LIMIT ?",
        (limit,),
    ).fetchall()
