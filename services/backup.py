from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import shutil, zipfile
from flask import current_app

def create_backup() -> Path:
    backup_dir = Path(current_app.config["BACKUP_DIR"]); backup_dir.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    target = backup_dir / f"rtcloud-backup-{stamp}.zip"
    base = Path(current_app.root_path)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        db_path = base / "rtcloud.db"
        if db_path.exists(): zf.write(db_path, "rtcloud.db")
        for path in Path(current_app.config["UPLOAD_FOLDER"]).glob("*"):
            if path.is_file(): zf.write(path, f"uploads/{path.name}")
    return target
