import logging

from flask import has_request_context, request

from app.repositories import audit_repository

logger = logging.getLogger("security")


def log(event, detail="", user_id=None):
    """Registra el evento en la BD (consultable por el admin) y en logs/security.log."""
    detail = " ".join(detail.split())[:200]  # sin saltos de línea: evita inyección en logs
    ip = request.remote_addr if has_request_context() else "cli"
    audit_repository.add(user_id, event, detail, ip)
    logger.info("event=%s user_id=%s ip=%s detail=%s", event, user_id, ip, detail)
