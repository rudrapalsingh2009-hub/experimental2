from __future__ import annotations
from datetime import datetime, timezone
from .database import db

class Folder(db.Model):
    __tablename__ = "folders"
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    parent_id = db.Column(db.Integer, db.ForeignKey("folders.id"), nullable=True, index=True)
    name = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    parent = db.relationship("Folder", remote_side=[id], backref="children")
    __table_args__ = (db.UniqueConstraint("owner_id", "parent_id", "name", name="uq_folder_sibling_name"),)

class StoredFile(db.Model):
    __tablename__ = "files"
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    folder_id = db.Column(db.Integer, db.ForeignKey("folders.id"), nullable=True, index=True)
    original_name = db.Column(db.String(255), nullable=False)
    stored_name = db.Column(db.String(80), unique=True, nullable=False)
    content_type = db.Column(db.String(120), nullable=False, default="application/octet-stream")
    size_bytes = db.Column(db.BigInteger, nullable=False)
    version = db.Column(db.Integer, nullable=False, default=1)
    starred = db.Column(db.Boolean, nullable=False, default=False, index=True)
    download_count = db.Column(db.Integer, nullable=False, default=0)
    last_downloaded_at = db.Column(db.DateTime(timezone=True), nullable=True)
    deleted_at = db.Column(db.DateTime(timezone=True), nullable=True, index=True)
    uploaded_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    owner = db.relationship("User", backref="files")
    folder = db.relationship("Folder", backref="files")
    __table_args__ = (db.UniqueConstraint("owner_id", "folder_id", "original_name", "deleted_at", name="uq_live_owner_folder_original"),)

class FileVersion(db.Model):
    __tablename__ = "file_versions"
    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.Integer, db.ForeignKey("files.id"), nullable=False, index=True)
    stored_name = db.Column(db.String(80), unique=True, nullable=False)
    size_bytes = db.Column(db.BigInteger, nullable=False)
    version = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    file = db.relationship("StoredFile", backref="versions")
