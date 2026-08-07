from __future__ import annotations
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.environ.get("RT_CLOUD_SECRET_KEY", "change-me-before-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get("RT_CLOUD_DATABASE_URI", f"sqlite:///{BASE_DIR / 'rtcloud.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    LOG_DIR = BASE_DIR / "logs"
    BACKUP_DIR = BASE_DIR / "backups"
    MAX_CONTENT_LENGTH = int(os.environ.get("RT_CLOUD_MAX_UPLOAD_MB", "2048")) * 1024 * 1024
    ALLOWED_EXTENSIONS = {"txt","pdf","png","jpg","jpeg","gif","webp","mp4","mov","zip","7z","doc","docx","xls","xlsx","ppt","pptx","csv","json"}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
