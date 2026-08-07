from pathlib import Path
from werkzeug.utils import secure_filename
from flask import current_app

def sanitize_filename(filename: str) -> str:
    cleaned = secure_filename(filename or "")
    if not cleaned or cleaned in {".", ".."}:
        raise ValueError("Invalid filename")
    return cleaned

def allowed_file(filename: str) -> bool:
    ext = Path(filename).suffix.lower().lstrip(".")
    return bool(ext) and ext in current_app.config["ALLOWED_EXTENSIONS"]
