from __future__ import annotations
from datetime import datetime, timezone
import bcrypt
from .database import db

class SignupRequest(db.Model):
    __tablename__ = "signup_requests"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, index=True)
    password_hash = db.Column(db.LargeBinary(128), nullable=False)
    quota_gb = db.Column(db.Integer, nullable=False, default=10)
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    note = db.Column(db.Text)
    admin_note = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    resolved_at = db.Column(db.DateTime(timezone=True))

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))
