# RT Cloud (Rudra Cloud)

RT Cloud is a self-hosted Flask cloud storage platform for an owner's Windows PC. Clients use only the website to upload, download, preview, search, organize, and request deletion of files. Administrators control users, quotas, backups, storage statistics, logs, delete requests, and recycle-bin purges.

## Features

- Local Flask + SQLite deployment with a Waitress production server path.
- bcrypt password hashing, Flask-Login sessions, account disablement, login lockout, and admin-approved sign-in requests.
- UUID-backed uploads stored only in `uploads/`, with original names retained in SQLite.
- Duplicate filename prevention per user/folder, extension validation, and path traversal protections.
- Folder support, file search, drag-and-drop upload, browser upload progress, and chunked/resumable-style large uploads.
- Image/PDF/text previews through authenticated routes without exposing filesystem paths.
- File version history when a user uploads a replacement with the same name in the same folder.
- Per-user storage quotas with active-file usage accounting and duplicate-username warnings in admin user creation.
- Client deletion requests that require admin approval; approved files move to the recycle bin before permanent purge.
- Application logs for login, logout, upload, download, errors, delete requests, backups, restore, and purge actions.
- Excel log export with OpenPyXL.
- Local console Control Center in `server_control/launcher.py`.
- Backup ZIP creation for the SQLite database and uploaded files.

## Setup

```bash
python -m venv .venv
.venv\\Scripts\\activate  # Windows
pip install -r requirements.txt
python bootstrap.py
waitress-serve --listen=0.0.0.0:8000 app:app
```

Set `RT_CLOUD_SECRET_KEY` before production use. For internet access, run Waitress behind a local reverse proxy with HTTPS/TLS certificates, dynamic DNS, and router port forwarding.

## Database migrations

This initial version creates tables automatically and runs a small SQLite-safe compatibility migration for added core columns (`users.storage_quota_bytes`, `files.folder_id`, `files.version`, and `files.deleted_at`). Before future production schema changes, add Alembic/Flask-Migrate and document migration commands here.
