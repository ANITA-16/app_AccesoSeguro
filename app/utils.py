from datetime import datetime, timedelta, timezone


def utc_iso(minutes_ahead=0):
    """Fecha UTC en ISO-8601; al tener formato fijo se puede comparar como texto en SQL."""
    moment = datetime.now(timezone.utc) + timedelta(minutes=minutes_ahead)
    return moment.isoformat(timespec="seconds")
