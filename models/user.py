from __future__ import annotations
from datetime import datetime, timezone
from flask_login import UserMixin
import bcrypt
from .database import db

class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.LargeBinary(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="client")
    enabled = db.Column(db.Boolean, nullable=False, default=True)
    storage_quota_bytes = db.Column(db.BigInteger, nullable=False, default=10 * 1024 * 1024 * 1024)
    failed_logins = db.Column(db.Integer, nullable=False, default=0)
    locked_until = db.Column(db.DateTime(timezone=True))
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(password.encode(), self.password_hash)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"
