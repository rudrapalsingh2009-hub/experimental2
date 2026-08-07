from __future__ import annotations
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

        codex/build-self-hosted-cloud-storage-platform-48o8ym
def _bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}

       
        main
class Config:
    SECRET_KEY = os.environ.get("RT_CLOUD_SECRET_KEY", "change-me-before-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get("RT_CLOUD_DATABASE_URI", f"sqlite:///{BASE_DIR / 'rtcloud.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    LOG_DIR = BASE_DIR / "logs"
    BACKUP_DIR = BASE_DIR / "backups"
    MAX_CONTENT_LENGTH = int(os.environ.get("RT_CLOUD_MAX_UPLOAD_MB", "2048")) * 1024 * 1024
        codex/build-self-hosted-cloud-storage-platform-48o8ym
    ALLOWED_EXTENSIONS = {"txt","pdf","png","jpg","jpeg","gif","webp","mp4","mov","zip","7z","doc","docx","xls","xlsx","ppt","pptx","csv","json","md","log"}

    ENVIRONMENT = os.environ.get("RT_CLOUD_ENV", "development").lower()
    HTTP_HOST = os.environ.get("RT_CLOUD_HTTP_HOST", "127.0.0.1")
    HTTP_PORT = int(os.environ.get("RT_CLOUD_HTTP_PORT", "8000"))
    PUBLIC_BASE_URL = os.environ.get("RT_CLOUD_PUBLIC_BASE_URL", "")
    PREFERRED_URL_SCHEME = os.environ.get("RT_CLOUD_PREFERRED_URL_SCHEME", "https" if PUBLIC_BASE_URL.startswith("https://") else "http")

    BEHIND_REVERSE_PROXY = _bool("RT_CLOUD_BEHIND_REVERSE_PROXY", False)
    TRUST_PROXY_HEADERS = _bool("RT_CLOUD_TRUST_PROXY_HEADERS", BEHIND_REVERSE_PROXY)
    PROXY_FIX_FOR = int(os.environ.get("RT_CLOUD_PROXY_FIX_FOR", "1" if TRUST_PROXY_HEADERS else "0"))
    PROXY_FIX_PROTO = int(os.environ.get("RT_CLOUD_PROXY_FIX_PROTO", "1" if TRUST_PROXY_HEADERS else "0"))
    PROXY_FIX_HOST = int(os.environ.get("RT_CLOUD_PROXY_FIX_HOST", "1" if TRUST_PROXY_HEADERS else "0"))
    PROXY_FIX_PORT = int(os.environ.get("RT_CLOUD_PROXY_FIX_PORT", "1" if TRUST_PROXY_HEADERS else "0"))
    PROXY_FIX_PREFIX = int(os.environ.get("RT_CLOUD_PROXY_FIX_PREFIX", "1" if TRUST_PROXY_HEADERS else "0"))

    SESSION_COOKIE_SECURE = _bool("RT_CLOUD_SESSION_COOKIE_SECURE", ENVIRONMENT == "production")
    REMEMBER_COOKIE_SECURE = _bool("RT_CLOUD_REMEMBER_COOKIE_SECURE", ENVIRONMENT == "production")
    SESSION_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = os.environ.get("RT_CLOUD_SESSION_COOKIE_SAMESITE", "Lax")

    HSTS_ENABLED = _bool("RT_CLOUD_HSTS_ENABLED", ENVIRONMENT == "production")
    HSTS_MAX_AGE = int(os.environ.get("RT_CLOUD_HSTS_MAX_AGE", "31536000"))
    HSTS_INCLUDE_SUBDOMAINS = _bool("RT_CLOUD_HSTS_INCLUDE_SUBDOMAINS", False)
    HSTS_PRELOAD = _bool("RT_CLOUD_HSTS_PRELOAD", False)
    SECURITY_HEADERS_ENABLED = _bool("RT_CLOUD_SECURITY_HEADERS_ENABLED", True)
    CONTENT_SECURITY_POLICY = os.environ.get("RT_CLOUD_CONTENT_SECURITY_POLICY", "default-src 'self'; img-src 'self' data: blob:; media-src 'self'; object-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
       
    ALLOWED_EXTENSIONS = {"txt","pdf","png","jpg","jpeg","gif","webp","mp4","mov","zip","7z","doc","docx","xls","xlsx","ppt","pptx","csv","json"}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
        main
