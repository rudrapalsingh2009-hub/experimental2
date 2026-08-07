from __future__ import annotations
import logging
from flask import request
from flask_login import current_user
from models import db, LogEntry

logger = logging.getLogger("rtcloud")

def log_event(event: str, message: str, user_id: int | None = None) -> None:
    uid = user_id
    if uid is None and hasattr(current_user, "is_authenticated") and current_user.is_authenticated:
        uid = current_user.id
    entry = LogEntry(user_id=uid, event=event, message=message, ip_address=getattr(request, "remote_addr", None))
    db.session.add(entry)
    db.session.commit()
    logger.info("%s: %s", event, message)
