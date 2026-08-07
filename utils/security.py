from __future__ import annotations
import logging
from flask import Flask, request
from werkzeug.middleware.proxy_fix import ProxyFix

LOGGER = logging.getLogger("rtcloud.security")

def configure_reverse_proxy(app: Flask) -> None:
    if not app.config["TRUST_PROXY_HEADERS"]:
        return
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_for=app.config["PROXY_FIX_FOR"],
        x_proto=app.config["PROXY_FIX_PROTO"],
        x_host=app.config["PROXY_FIX_HOST"],
        x_port=app.config["PROXY_FIX_PORT"],
        x_prefix=app.config["PROXY_FIX_PREFIX"],
    )


def configure_security_headers(app: Flask) -> None:
    @app.after_request
    def add_security_headers(response):
        if not app.config["SECURITY_HEADERS_ENABLED"]:
            return response
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Content-Security-Policy", app.config["CONTENT_SECURITY_POLICY"])
        if app.config["HSTS_ENABLED"] and request.is_secure:
            hsts = f"max-age={app.config['HSTS_MAX_AGE']}"
            if app.config["HSTS_INCLUDE_SUBDOMAINS"]:
                hsts += "; includeSubDomains"
            if app.config["HSTS_PRELOAD"]:
                hsts += "; preload"
            response.headers.setdefault("Strict-Transport-Security", hsts)
        return response


def startup_https_checks(app: Flask) -> None:
    production = app.config["ENVIRONMENT"] == "production"
    if production and not app.config["BEHIND_REVERSE_PROXY"]:
        LOGGER.warning("RT Cloud production mode is not configured behind an HTTPS reverse proxy.")
    if production and not app.config["SESSION_COOKIE_SECURE"]:
        LOGGER.warning("SESSION_COOKIE_SECURE is disabled in production; authentication cookies may be exposed over HTTP.")
    if app.config["TRUST_PROXY_HEADERS"] and app.config["HTTP_HOST"] not in {"127.0.0.1", "localhost", "::1"}:
        LOGGER.warning("Proxy headers are trusted while Waitress is not bound to localhost. Bind RT_CLOUD_HTTP_HOST to 127.0.0.1 behind Caddy/Nginx to avoid header spoofing.")
