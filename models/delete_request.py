from __future__ import annotations
from datetime import datetime, timezone
from .database import db

class DeleteRequest(db.Model):
    __tablename__ = "delete_requests"
    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.Integer, db.ForeignKey("files.id"), nullable=False, index=True)
    requester_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    reason = db.Column(db.Text)
    admin_note = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    resolved_at = db.Column(db.DateTime(timezone=True))
    file = db.relationship("StoredFile")
    requester = db.relationship("User", foreign_keys=[requester_id])
