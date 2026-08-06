import shutil
from sqlalchemy import func
from models import db, StoredFile, User

def storage_stats(upload_root):
    total, used, free = shutil.disk_usage(upload_root)
    active = StoredFile.deleted_at.is_(None)
    total_files = db.session.scalar(db.select(func.count(StoredFile.id)).where(active)) or 0
    total_bytes = db.session.scalar(db.select(func.coalesce(func.sum(StoredFile.size_bytes), 0)).where(active)) or 0
    per_user = db.session.execute(
        db.select(User.username, func.count(StoredFile.id), func.coalesce(func.sum(StoredFile.size_bytes), 0))
        .join(StoredFile, (StoredFile.owner_id == User.id) & active, isouter=True).group_by(User.id)
    ).all()
    largest = db.session.execute(db.select(StoredFile).where(active).order_by(StoredFile.size_bytes.desc()).limit(10)).scalars().all()
    return {"disk_total": total, "disk_used": used, "disk_free": free, "file_count": total_files, "file_bytes": total_bytes, "per_user": per_user, "largest": largest}
