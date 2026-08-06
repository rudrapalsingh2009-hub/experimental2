from datetime import datetime, timedelta, timezone
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_user, logout_user, current_user
from models import db, User
from utils.logger import log_event

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated: return redirect(url_for("files.dashboard"))
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
        now = datetime.now(timezone.utc)
        if user and user.locked_until and user.locked_until > now:
            flash("Account temporarily locked.", "error")
        elif user and user.enabled and user.check_password(request.form.get("password", "")):
            user.failed_logins = 0; user.locked_until = None; db.session.commit(); login_user(user)
            log_event("login", f"{user.username} logged in", user.id); return redirect(url_for("files.dashboard"))
        else:
            if user:
                user.failed_logins += 1
                if user.failed_logins >= 5: user.locked_until = now + timedelta(minutes=15)
                db.session.commit()
            flash("Invalid credentials.", "error")
    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    if current_user.is_authenticated: log_event("logout", f"{current_user.username} logged out")
    logout_user(); return redirect(url_for("auth.login"))
