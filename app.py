from __future__ import annotations
import logging
from pathlib import Path
from flask import Flask, redirect, url_for
from flask_login import current_user
from config import Config
from models import db, User
from services.migrations import ensure_schema
from extensions import csrf, login_manager
from routes.auth import auth_bp
from routes.files import files_bp
from routes.admin import admin_bp
from utils.helpers import human_size
from utils.security import configure_reverse_proxy, configure_security_headers, startup_https_checks


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(exist_ok=True)
    Path(app.config["LOG_DIR"]).mkdir(exist_ok=True)
    Path(app.config["BACKUP_DIR"]).mkdir(exist_ok=True)
    logging.basicConfig(filename=Path(app.config["LOG_DIR"]) / "rtcloud.log", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    configure_reverse_proxy(app)
    configure_security_headers(app)
    startup_https_checks(app)
    db.init_app(app); login_manager.init_app(app); csrf.init_app(app)
    app.jinja_env.filters["human_size"] = human_size
    app.register_blueprint(auth_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("files.dashboard"))
        return redirect(url_for("auth.login"))
    with app.app_context(): ensure_schema()
    return app

app = create_app()

if __name__ == "__main__":
    app.run(host=app.config["HTTP_HOST"], port=app.config["HTTP_PORT"])
