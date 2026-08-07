from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from sqlalchemy import func
from extensions import csrf
from models import db, StoredFile, DeleteRequest, Folder, FileVersion
from services.storage import assert_quota_available, upload_path, user_storage_used
from utils.logger import log_event
from utils.validators import allowed_file, sanitize_filename

files_bp = Blueprint("files", __name__)
PREVIEW_TYPES = {".txt", ".csv", ".json", ".md", ".log"}
SORT_OPTIONS = {
    "newest": StoredFile.uploaded_at.desc(),
    "oldest": StoredFile.uploaded_at.asc(),
    "name": StoredFile.original_name.asc(),
    "largest": StoredFile.size_bytes.desc(),
    "smallest": StoredFile.size_bytes.asc(),
}

@files_bp.route("/dashboard")
@login_required
def dashboard():
    folder_id = request.args.get("folder", type=int)
    query = request.args.get("q", "").strip()
    extension = request.args.get("type", "").strip().lower().lstrip(".")
    sort = request.args.get("sort", "newest")
    base_query = StoredFile.query.filter_by(owner_id=current_user.id, folder_id=folder_id, deleted_at=None)
    if query:
        base_query = base_query.filter(StoredFile.original_name.ilike(f"%{query}%"))
    if extension:
        base_query = base_query.filter(StoredFile.original_name.ilike(f"%.{extension}"))
    files = base_query.order_by(SORT_OPTIONS.get(sort, SORT_OPTIONS["newest"])).all()
    folders = Folder.query.filter_by(owner_id=current_user.id, parent_id=folder_id).order_by(Folder.name).all()
    used = user_storage_used(current_user.id)
    quota_percent = min(100, round((used / current_user.storage_quota_bytes) * 100, 1)) if current_user.storage_quota_bytes else 0
    active_files = StoredFile.query.filter_by(owner_id=current_user.id, deleted_at=None)
    file_count = active_files.count()
    folder_count = Folder.query.filter_by(owner_id=current_user.id).count()
    starred_files = active_files.filter_by(starred=True).order_by(StoredFile.uploaded_at.desc()).limit(6).all()
    recent_files = active_files.order_by(StoredFile.uploaded_at.desc()).limit(6).all()
    largest_files = active_files.order_by(StoredFile.size_bytes.desc()).limit(5).all()
    recycle_count = StoredFile.query.filter_by(owner_id=current_user.id).filter(StoredFile.deleted_at.is_not(None)).count()
    pending_requests = DeleteRequest.query.filter_by(requester_id=current_user.id, status="pending").count()
    pending_file_ids = {row[0] for row in db.session.query(DeleteRequest.file_id).filter_by(requester_id=current_user.id, status="pending").all()}
    extension_rows = db.session.query(StoredFile.original_name).filter_by(owner_id=current_user.id, deleted_at=None).all()
    file_types = sorted({Path(row[0]).suffix.lower().lstrip(".") for row in extension_rows if Path(row[0]).suffix})
    breadcrumbs = folder_breadcrumbs(folder_id)
    return render_template(
        "dashboard.html",
        files=files,
        folders=folders,
        current_folder=folder_id,
        query=query,
        selected_type=extension,
        sort=sort,
        sort_options=SORT_OPTIONS.keys(),
        used=used,
        quota_percent=quota_percent,
        file_count=file_count,
        folder_count=folder_count,
        recycle_count=recycle_count,
        pending_requests=pending_requests,
        pending_file_ids=pending_file_ids,
        starred_files=starred_files,
        recent_files=recent_files,
        largest_files=largest_files,
        file_types=file_types,
        breadcrumbs=breadcrumbs,
    )

def folder_breadcrumbs(folder_id: int | None) -> list[Folder]:
    folders: list[Folder] = []
    current = db.session.get(Folder, folder_id) if folder_id else None
    while current:
        if current.owner_id != current_user.id: abort(403)
        folders.append(current); current = current.parent
    return list(reversed(folders))

@files_bp.route("/folders", methods=["POST"])
@login_required
def create_folder():
    name = sanitize_filename(request.form.get("name", ""))
    parent_id = request.form.get("parent_id", type=int)
    if parent_id and not Folder.query.filter_by(id=parent_id, owner_id=current_user.id).first(): abort(403)
    if not Folder.query.filter_by(owner_id=current_user.id, parent_id=parent_id, name=name).first():
        db.session.add(Folder(owner_id=current_user.id, parent_id=parent_id, name=name)); db.session.commit(); log_event("folder_create", f"Created folder {name}")
    return redirect(url_for("files.dashboard", folder=parent_id) if parent_id else url_for("files.dashboard"))

@files_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    folder_id = request.args.get("folder", request.form.get("folder_id", type=int), type=int)
    if request.method == "POST":
        upload_file = request.files.get("file")
        if not upload_file or not upload_file.filename: flash("Choose a file.", "error"); return redirect(request.url)
        try:
            record = save_upload(upload_file, folder_id)
        except ValueError as exc:
            flash(str(exc), "error"); return redirect(request.url)
        log_event("upload", f"Uploaded {record.original_name}"); flash("Upload complete.", "success")
        return redirect(url_for("files.dashboard", folder=folder_id) if folder_id else url_for("files.dashboard"))
    return render_template("upload.html", folder_id=folder_id)

@files_bp.route("/chunk-upload", methods=["POST"])
@login_required
@csrf.exempt
def chunk_upload():
    upload_file = request.files.get("chunk")
    upload_id = sanitize_filename(request.form.get("upload_id", ""))
    filename = sanitize_filename(request.form.get("filename", ""))
    index = request.form.get("index", type=int)
    total = request.form.get("total", type=int)
    folder_id = request.form.get("folder_id", type=int)
    if not upload_file or index is None or not total or not allowed_file(filename): abort(400)
    temp_dir = upload_path(f"chunks-{current_user.id}-{upload_id}"); temp_dir.mkdir(exist_ok=True)
    upload_file.save(temp_dir / str(index))
    if len(list(temp_dir.iterdir())) < total:
        return jsonify({"complete": False, "received": index + 1, "total": total})
    assembled = temp_dir / filename
    with assembled.open("wb") as target:
        for part in range(total): target.write((temp_dir / str(part)).read_bytes())
    class UploadWrapper:
        def __init__(self, path): self.filename = filename; self.mimetype = "application/octet-stream"; self.path = path
        def save(self, destination): Path(destination).write_bytes(self.path.read_bytes())
    try:
        record = save_upload(UploadWrapper(assembled), folder_id)
    finally:
        for part in temp_dir.iterdir(): part.unlink()
        temp_dir.rmdir()
    log_event("chunk_upload", f"Uploaded {record.original_name} in {total} chunks")
    return jsonify({"complete": True, "redirect": url_for("files.dashboard", folder=folder_id) if folder_id else url_for("files.dashboard")})

def save_upload(upload_file, folder_id: int | None) -> StoredFile:
    original = sanitize_filename(upload_file.filename)
    if not allowed_file(original): raise ValueError("File type is not allowed")
    existing = StoredFile.query.filter_by(owner_id=current_user.id, folder_id=folder_id, original_name=original, deleted_at=None).first()
    suffix = Path(original).suffix.lower(); stored = f"{uuid4().hex}{suffix}"
    path = upload_path(stored); upload_file.save(path); size = path.stat().st_size
    assert_quota_available(current_user, size, existing.size_bytes if existing else 0)
    if existing:
        db.session.add(FileVersion(file_id=existing.id, stored_name=existing.stored_name, size_bytes=existing.size_bytes, version=existing.version))
        existing.stored_name = stored; existing.size_bytes = size; existing.content_type = getattr(upload_file, "mimetype", None) or "application/octet-stream"; existing.version += 1
        record = existing
    else:
        record = StoredFile(owner_id=current_user.id, folder_id=folder_id, original_name=original, stored_name=stored, content_type=getattr(upload_file, "mimetype", None) or "application/octet-stream", size_bytes=size)
        db.session.add(record)
    db.session.commit(); return record
@files_bp.route("/preview/<int:file_id>")
@login_required
def preview(file_id):
    file = db.session.get(StoredFile, file_id) or abort(404)
    if file.deleted_at or (file.owner_id != current_user.id and not current_user.is_admin): abort(403)
    path = upload_path(file.stored_name); suffix = Path(file.original_name).suffix.lower()
    if file.content_type.startswith("image/") or file.content_type == "application/pdf": return send_file(path, mimetype=file.content_type)
    if suffix in PREVIEW_TYPES: return render_template("preview_text.html", file=file, content=path.read_text(errors="replace")[:200_000])
    return render_template("preview_unavailable.html", file=file)

@files_bp.route("/download/<int:file_id>")
@login_required
def download(file_id):
    file = db.session.get(StoredFile, file_id) or abort(404)
    if file.deleted_at or (file.owner_id != current_user.id and not current_user.is_admin): abort(403)
    file.download_count += 1; file.last_downloaded_at = datetime.now(timezone.utc); db.session.commit()
    log_event("download", f"Downloaded {file.original_name}")
    return send_file(upload_path(file.stored_name), as_attachment=True, download_name=file.original_name)

@files_bp.route("/versions/<int:file_id>")
@login_required
def versions(file_id):
    file = db.session.get(StoredFile, file_id) or abort(404)
    if file.owner_id != current_user.id and not current_user.is_admin: abort(403)
    return render_template("versions.html", file=file)

@files_bp.route("/delete-request/<int:file_id>", methods=["POST"])
@login_required
def request_delete(file_id):
    file = db.session.get(StoredFile, file_id) or abort(404)
    if file.owner_id != current_user.id or file.deleted_at: abort(403)
    if not DeleteRequest.query.filter_by(file_id=file.id, status="pending").first():
        db.session.add(DeleteRequest(file_id=file.id, requester_id=current_user.id, reason=request.form.get("reason")))
        db.session.commit(); log_event("delete_request", f"Delete requested for {file.original_name}")
    flash("Delete request submitted.", "success"); return redirect(url_for("files.dashboard", folder=file.folder_id) if file.folder_id else url_for("files.dashboard"))

@files_bp.route("/recycle-bin")
@login_required
def recycle_bin():
    files = StoredFile.query.filter_by(owner_id=current_user.id).filter(StoredFile.deleted_at.is_not(None)).order_by(StoredFile.deleted_at.desc()).all()
    return render_template("recycle_bin.html", files=files)

@files_bp.route("/recycle-bin/<int:file_id>/restore", methods=["POST"])
@login_required
def restore_file(file_id):
    file = db.session.get(StoredFile, file_id) or abort(404)
    if file.owner_id != current_user.id and not current_user.is_admin: abort(403)
    file.deleted_at = None; db.session.commit(); log_event("restore", f"Restored {file.original_name}")
    return redirect(url_for("files.recycle_bin"))

@files_bp.route("/star/<int:file_id>", methods=["POST"])
@login_required
def toggle_star(file_id):
    file = db.session.get(StoredFile, file_id) or abort(404)
    if file.owner_id != current_user.id or file.deleted_at: abort(403)
    file.starred = not file.starred; db.session.commit(); log_event("star", f"{'Starred' if file.starred else 'Unstarred'} {file.original_name}")
    return redirect(request.referrer or url_for("files.dashboard"))
