# RT Cloud (Rudra Cloud)

RT Cloud is a self-hosted Flask cloud storage platform for an owner's Windows PC. Clients use only the website to upload, download, preview, search, organize, and request deletion of files. Administrators control users, quotas, backups, storage statistics, logs, delete requests, and recycle-bin purges.

## Features

- Local Flask + SQLite deployment with a Waitress production server path.
- bcrypt password hashing, Flask-Login sessions, account disablement, login lockout, and admin-approved sign-in requests.
- Reverse-proxy HTTPS support using Caddy or Nginx while Waitress serves local HTTP only.
- Secure cookie settings, ProxyFix support for trusted forwarded headers, HSTS, and common browser security headers.
- UUID-backed uploads stored only in `uploads/`, with original names retained in SQLite.
- Duplicate filename prevention per user/folder, extension validation, and path traversal protections.
- Enhanced dashboard with storage cards, quota meter, breadcrumbs, filters, sorting, starred files, recent uploads, largest files, pending delete status, file search, folders, drag-and-drop upload, browser upload progress, and chunked/resumable-style large uploads.
- Image/PDF/text previews through authenticated routes without exposing filesystem paths.
- File version history when a user uploads a replacement with the same name in the same folder.
- Per-user storage quotas with active-file usage accounting and duplicate-username warnings in admin user creation.
- bcrypt password hashing, Flask-Login sessions, account disablement, login lockout, and admin-approved sign-in requests.
- Reverse-proxy HTTPS support using Caddy or Nginx while Waitress serves local HTTP only.
- Secure cookie settings, ProxyFix support for trusted forwarded headers, HSTS, and common browser security headers.
       
- bcrypt password hashing, Flask-Login sessions, account disablement, and login lockout.
- UUID-backed uploads stored only in `uploads/`, with original names retained in SQLite.
- Duplicate filename prevention per user/folder, extension validation, and path traversal protections.
- Folder support, file search, drag-and-drop upload, browser upload progress, and chunked/resumable-style large uploads.
- Image/PDF/text previews through authenticated routes without exposing filesystem paths.
- File version history when a user uploads a replacement with the same name in the same folder.
- Per-user storage quotas with active-file usage accounting and duplicate-username warnings in admin user creation.
       
- Per-user storage quotas with active-file usage accounting.
- Client deletion requests that require admin approval; approved files move to the recycle bin before permanent purge.
- Application logs for login, logout, upload, download, errors, delete requests, backups, restore, and purge actions.
- Excel log export with OpenPyXL.
- Local console Control Center in `server_control/launcher.py`.
- Backup ZIP creation for the SQLite database and uploaded files.

## Configuration

All deployment-sensitive values are environment-variable driven so RT Cloud can run locally over plain HTTP and in production behind HTTPS.

| Variable | Default | Purpose |
| --- | --- | --- |
| `RT_CLOUD_ENV` | `development` | Set to `production` for deployed systems. Enables secure-cookie and HSTS defaults. |
| `RT_CLOUD_SECRET_KEY` | development placeholder | Required strong random Flask secret for production. |
| `RT_CLOUD_HTTP_HOST` | `127.0.0.1` | Host where Waitress listens. Keep loopback behind a reverse proxy. |
| `RT_CLOUD_HTTP_PORT` | `8000` | Local HTTP port for Waitress. |
| `RT_CLOUD_PUBLIC_BASE_URL` | empty | Public URL, for example `https://cloud.example.com`. |
| `RT_CLOUD_BEHIND_REVERSE_PROXY` | `false` | Set `true` when Caddy/Nginx terminates TLS. |
| `RT_CLOUD_TRUST_PROXY_HEADERS` | follows reverse-proxy flag | Enables Werkzeug `ProxyFix`. Only enable when Waitress is reachable only by the trusted proxy. |
| `RT_CLOUD_PROXY_FIX_FOR` / `PROTO` / `HOST` / `PORT` / `PREFIX` | `1` behind proxy, otherwise `0` | Number of trusted forwarded-header hops. Use `1` for one local reverse proxy. |
| `RT_CLOUD_SESSION_COOKIE_SECURE` | `true` in production | Sends session cookies only over HTTPS. |
| `RT_CLOUD_REMEMBER_COOKIE_SECURE` | `true` in production | Sends remember-me cookies only over HTTPS. |
| `RT_CLOUD_HSTS_ENABLED` | `true` in production | Adds Strict-Transport-Security on HTTPS responses. |
| `RT_CLOUD_HSTS_MAX_AGE` | `31536000` | HSTS max age in seconds. |
| `RT_CLOUD_CONTENT_SECURITY_POLICY` | reasonable self-hosted default | Override if you intentionally add external assets. |

`SESSION_COOKIE_HTTPONLY=True`, `REMEMBER_COOKIE_HTTPONLY=True`, and `SESSION_COOKIE_SAMESITE=Lax` are always configured.

## Local development over HTTP

Use plain Flask or Waitress on loopback. Keep `RT_CLOUD_ENV=development`, leave proxy settings disabled, and do **not** enable secure cookies unless you are testing through HTTPS.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python bootstrap.py
python app.py
```

Open `http://127.0.0.1:8000` if using `server.py`, or the Flask port printed by `python app.py`.

## Running with Waitress locally

Waitress should serve HTTP only. The reverse proxy owns TLS.

```powershell
$env:RT_CLOUD_ENV="production"
$env:RT_CLOUD_SECRET_KEY="replace-with-a-long-random-secret"
$env:RT_CLOUD_HTTP_HOST="127.0.0.1"
$env:RT_CLOUD_HTTP_PORT="8000"
python server.py
```

Equivalent CLI:

```powershell
waitress-serve --listen=127.0.0.1:8000 app:app
```

## Production HTTPS architecture

```text
Browser HTTPS -> Caddy/Nginx TLS termination -> http://127.0.0.1:8000 Waitress -> Flask
```

This keeps Flask simple and avoids embedding certificate handling in application code. `ProxyFix` is enabled only when `RT_CLOUD_TRUST_PROXY_HEADERS=true`, so forwarded headers are trusted only in the intended reverse-proxy deployment. Keep Waitress bound to `127.0.0.1` to prevent clients from spoofing `X-Forwarded-Proto` or `X-Forwarded-Host`.

## Caddy deployment (preferred)

Environment:

```powershell
$env:RT_CLOUD_ENV="production"
$env:RT_CLOUD_SECRET_KEY="replace-with-a-long-random-secret"
$env:RT_CLOUD_HTTP_HOST="127.0.0.1"
$env:RT_CLOUD_HTTP_PORT="8000"
$env:RT_CLOUD_PUBLIC_BASE_URL="https://cloud.example.com"
$env:RT_CLOUD_BEHIND_REVERSE_PROXY="true"
$env:RT_CLOUD_TRUST_PROXY_HEADERS="true"
$env:RT_CLOUD_SESSION_COOKIE_SECURE="true"
$env:RT_CLOUD_REMEMBER_COOKIE_SECURE="true"
$env:RT_CLOUD_HSTS_ENABLED="true"
python server.py
```

Example `Caddyfile`:

```caddyfile
cloud.example.com {
    encode zstd gzip
    reverse_proxy 127.0.0.1:8000

    header {
        # RT Cloud also sends security headers; these are safe proxy-side defaults.
        X-Frame-Options "DENY"
        X-Content-Type-Options "nosniff"
        Referrer-Policy "strict-origin-when-cross-origin"
    }
}
```

Caddy automatically obtains and renews Let's Encrypt certificates for public DNS names. For Tailscale-only names, use Caddy with a certificate file from `tailscale cert` or let users access the Tailscale HTTPS endpoint if configured.

## Nginx deployment alternative

Example `nginx.conf` server block:

```nginx
server {
    listen 80;
    server_name cloud.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name cloud.example.com;

    ssl_certificate     C:/nginx/certs/fullchain.pem;
    ssl_certificate_key C:/nginx/certs/privkey.pem;

    client_max_body_size 2048m;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Port 443;
    }
}
```

Use the same RT Cloud environment variables as the Caddy deployment. If Nginx is the only proxy hop, keep all `RT_CLOUD_PROXY_FIX_*` values at `1`.

## Tailscale deployment

For private access today:

1. Install Tailscale on the Windows PC and client devices.
2. Keep Waitress bound to `127.0.0.1:8000` if a local reverse proxy is on the same PC, or bind to the Tailscale IP only if you intentionally skip the proxy for private testing.
3. Preferred: run Caddy locally and expose HTTPS on the machine's Tailscale name, forwarding to `127.0.0.1:8000`.
4. Set `RT_CLOUD_PUBLIC_BASE_URL` to the Tailscale HTTPS URL users will open.
5. Set `RT_CLOUD_BEHIND_REVERSE_PROXY=true` and `RT_CLOUD_TRUST_PROXY_HEADERS=true` only when Caddy/Nginx is the component connecting to Waitress.

For simple private HTTP testing over Tailscale, leave `RT_CLOUD_ENV=development` and secure cookies disabled. Do not use that mode for public internet exposure.

## Public internet deployment with Let's Encrypt

1. Point a domain such as `cloud.example.com` to your home IP using DNS or Dynamic DNS.
2. Port-forward TCP 80 and 443 on the router to the Windows PC running Caddy or Nginx.
3. Run Waitress on loopback with `python server.py` and `RT_CLOUD_HTTP_HOST=127.0.0.1`.
4. Configure Caddy with the example above; Caddy will request and renew Let's Encrypt certificates automatically.
5. If using Nginx, obtain certificates with a Windows-compatible ACME client such as win-acme, then reference the generated certificate paths in the Nginx TLS config.
6. Confirm `https://cloud.example.com/login` works, uploads/downloads/previews work, and browser dev tools show secure cookies and HSTS on HTTPS responses.


## Database migrations

This initial version creates tables automatically and runs a small SQLite-safe compatibility migration for added core columns (`users.storage_quota_bytes`, `files.folder_id`, `files.version`, `files.starred`, `files.download_count`, `files.last_downloaded_at`, and `files.deleted_at`). Before future production schema changes, add Alembic/Flask-Migrate and document migration commands here.

       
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

