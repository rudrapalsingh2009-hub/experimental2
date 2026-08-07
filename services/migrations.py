from sqlalchemy import inspect, text
from models import db

COLUMN_MIGRATIONS = {
    "users": [
        ("storage_quota_bytes", "ALTER TABLE users ADD COLUMN storage_quota_bytes BIGINT NOT NULL DEFAULT 10737418240"),
    ],
    "files": [
        ("folder_id", "ALTER TABLE files ADD COLUMN folder_id INTEGER"),
        ("version", "ALTER TABLE files ADD COLUMN version INTEGER NOT NULL DEFAULT 1"),
        ("starred", "ALTER TABLE files ADD COLUMN starred BOOLEAN NOT NULL DEFAULT 0"),
        ("download_count", "ALTER TABLE files ADD COLUMN download_count INTEGER NOT NULL DEFAULT 0"),
        ("last_downloaded_at", "ALTER TABLE files ADD COLUMN last_downloaded_at DATETIME"),
        ("deleted_at", "ALTER TABLE files ADD COLUMN deleted_at DATETIME"),
    ],
}

def ensure_schema() -> None:
    db.create_all()
    inspector = inspect(db.engine)
    for table, migrations in COLUMN_MIGRATIONS.items():
        if not inspector.has_table(table):
            continue
        existing = {column["name"] for column in inspector.get_columns(table)}
        for column, ddl in migrations:
            if column not in existing:
                db.session.execute(text(ddl))
    db.session.commit()
