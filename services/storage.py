from pathlib import Path
from sqlalchemy import func
from flask import current_app
from models import StoredFile, User, db

def upload_path(stored_name: str) -> Path:
    root = Path(current_app.config["UPLOAD_FOLDER"]).resolve()
    path = (root / stored_name).resolve()
    if root not in path.parents and path != root:
        raise ValueError("Unsafe upload path")
    return path

def user_storage_used(user_id: int) -> int:
    return db.session.scalar(db.select(func.coalesce(func.sum(StoredFile.size_bytes), 0)).where(StoredFile.owner_id == user_id, StoredFile.deleted_at.is_(None))) or 0

def assert_quota_available(user: User, incoming_bytes: int, replacing_bytes: int = 0) -> None:
    used = user_storage_used(user.id) - replacing_bytes
    if used + incoming_bytes > user.storage_quota_bytes:
        raise ValueError("Storage quota exceeded")

def soft_delete_file(file: StoredFile) -> None:
    from datetime import datetime, timezone
    file.deleted_at = datetime.now(timezone.utc)

def purge_file(file: StoredFile) -> None:
    for version in list(file.versions):
        path = upload_path(version.stored_name)
        if path.exists(): path.unlink()
        db.session.delete(version)
    path = upload_path(file.stored_name)
    if path.exists(): path.unlink()
    db.session.delete(file)
