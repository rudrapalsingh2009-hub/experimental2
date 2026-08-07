from datetime import datetime, timezone
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required
from openpyxl import Workbook
from flask import send_file, current_app
from pathlib import Path
        codex/build-self-hosted-cloud-storage-platform-48o8ym
from models import db, User, StoredFile, DeleteRequest, LogEntry, SignupRequest
       
from models import db, User, StoredFile, DeleteRequest, LogEntry
        main
from services.backup import create_backup
from services.statistics import storage_stats
from services.storage import purge_file, soft_delete_file
from utils.auth import admin_required
from utils.logger import log_event

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/")
@login_required
@admin_required
def index():
    status = request.args.get("status", "pending")
    requests_query = DeleteRequest.query if status == "all" else DeleteRequest.query.filter_by(status=status)
        codex/build-self-hosted-cloud-storage-platform-48o8ym
    return render_template("admin.html", users=User.query.order_by(User.created_at.desc()).all(), signup_requests=SignupRequest.query.order_by(SignupRequest.created_at.desc()).all(), requests=requests_query.order_by(DeleteRequest.created_at.desc()).all(), request_status=status, logs=LogEntry.query.order_by(LogEntry.created_at.desc()).limit(50).all(), stats=storage_stats(current_app.config["UPLOAD_FOLDER"]))
       
    return render_template("admin.html", users=User.query.all(), requests=requests_query.order_by(DeleteRequest.created_at.desc()).all(), request_status=status, logs=LogEntry.query.order_by(LogEntry.created_at.desc()).limit(50).all(), stats=storage_stats(current_app.config["UPLOAD_FOLDER"]))
        main

@admin_bp.route("/users", methods=["POST"])
@login_required
@admin_required
def create_user():
        codex/build-self-hosted-cloud-storage-platform-48o8ym
    username = request.form["username"].strip()
    if User.query.filter_by(username=username).first():
        flash("Username already exists. Choose a different username.", "error"); return redirect(url_for("admin.index"))
    quota_gb = int(request.form.get("quota_gb") or 10)
    user = User(username=username, role=request.form.get("role", "client"), enabled=True, storage_quota_bytes=quota_gb * 1024 * 1024 * 1024); user.set_password(request.form["password"])
       
    quota_gb = int(request.form.get("quota_gb") or 10)
    user = User(username=request.form["username"].strip(), role=request.form.get("role", "client"), enabled=True, storage_quota_bytes=quota_gb * 1024 * 1024 * 1024); user.set_password(request.form["password"])
        main
    db.session.add(user); db.session.commit(); log_event("admin_user_create", f"Created user {user.username}")
    flash("User created.", "success"); return redirect(url_for("admin.index"))

@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_user(user_id):
    user = db.session.get(User, user_id); user.enabled = not user.enabled; db.session.commit(); log_event("admin_user_toggle", f"Toggled {user.username}")
    return redirect(url_for("admin.index"))

@admin_bp.route("/delete-requests/<int:request_id>/<decision>", methods=["POST"])
@login_required
@admin_required
def resolve_delete_request(request_id, decision):
    req = db.session.get(DeleteRequest, request_id)
    if not req or decision not in {"approve", "reject"}:
        flash("Invalid delete request.", "error"); return redirect(url_for("admin.index"))
    req.status = "approved" if decision == "approve" else "rejected"; req.resolved_at = datetime.now(timezone.utc); req.admin_note = request.form.get("admin_note")
    name = req.file.original_name
    if req.status == "approved":
        soft_delete_file(req.file)
    db.session.commit(); log_event("delete_request_resolved", f"{req.status}: {name}")
    return redirect(url_for("admin.index"))

@admin_bp.route("/backup", methods=["POST"])
@login_required
@admin_required
def backup():
    path = create_backup(); log_event("backup", f"Created backup {path.name}"); flash(f"Backup created: {path.name}", "success")
    return redirect(url_for("admin.index"))

@admin_bp.route("/logs.xlsx")
@login_required
@admin_required
def export_logs():
    wb = Workbook(); ws = wb.active; ws.append(["When", "User", "Event", "Message", "IP"])
    for row in LogEntry.query.order_by(LogEntry.created_at.desc()).all(): ws.append([str(row.created_at), row.user.username if row.user else "system", row.event, row.message, row.ip_address])
    path = Path(current_app.config["LOG_DIR"]) / "logs-export.xlsx"; wb.save(path)
    return send_file(path, as_attachment=True)

@admin_bp.route("/recycle-bin/<int:file_id>/purge", methods=["POST"])
@login_required
@admin_required
def purge_deleted_file(file_id):
    file = db.session.get(StoredFile, file_id)
    if not file or not file.deleted_at:
        flash("File is not in the recycle bin.", "error"); return redirect(url_for("admin.index"))
    name = file.original_name; purge_file(file); db.session.commit(); log_event("purge", f"Permanently purged {name}")
    return redirect(url_for("admin.index"))
        codex/build-self-hosted-cloud-storage-platform-48o8ym

@admin_bp.route("/signup-requests/<int:request_id>/<decision>", methods=["POST"])
@login_required
@admin_required
def resolve_signup_request(request_id, decision):
    signup = db.session.get(SignupRequest, request_id)
    if not signup or signup.status != "pending" or decision not in {"approve", "reject"}:
        flash("Invalid sign-in request.", "error"); return redirect(url_for("admin.index"))
    signup.admin_note = request.form.get("admin_note")
    signup.resolved_at = datetime.now(timezone.utc)
    if decision == "reject":
        signup.status = "rejected"; db.session.commit(); log_event("signup_rejected", f"Rejected signup request for {signup.username}")
        flash("Sign-in request rejected.", "success"); return redirect(url_for("admin.index"))
    if User.query.filter_by(username=signup.username).first():
        flash("Username already exists. Reject this request or ask the requester to choose another username.", "error"); return redirect(url_for("admin.index"))
    quota_gb = int(request.form.get("quota_gb") or signup.quota_gb or 10)
    user = User(username=signup.username, role=request.form.get("role", "client"), enabled=True, storage_quota_bytes=quota_gb * 1024 * 1024 * 1024, password_hash=signup.password_hash)
    signup.status = "approved"
    db.session.add(user); db.session.commit(); log_event("signup_approved", f"Approved signup request for {signup.username}", user.id)
    flash("Sign-in request approved and user created.", "success"); return redirect(url_for("admin.index"))
       
        main
