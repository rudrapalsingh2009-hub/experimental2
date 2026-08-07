from datetime import datetime, timedelta, timezone
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_user, logout_user, current_user
        codex/build-self-hosted-cloud-storage-platform-48o8ym
from models import db, User, SignupRequest
       
from models import db, User
        main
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
        codex/build-self-hosted-cloud-storage-platform-48o8ym
            flash("Invalid credentials or account not approved yet.", "error")
    return render_template("login.html")

@auth_bp.route("/request-sign-in", methods=["POST"])
def request_sign_in():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    note = request.form.get("note", "").strip()
    if len(username) < 3 or len(password) < 8:
        flash("Username must be at least 3 characters and password at least 8 characters.", "error")
        return redirect(url_for("auth.login"))
    if User.query.filter_by(username=username).first():
        flash("Username already exists. Please choose another username.", "error")
        return redirect(url_for("auth.login"))
    existing = SignupRequest.query.filter_by(username=username, status="pending").first()
    if existing:
        flash("A sign-in request for this username is already pending admin approval.", "error")
        return redirect(url_for("auth.login"))
    signup = SignupRequest(username=username, note=note); signup.set_password(password)
    db.session.add(signup); db.session.commit(); log_event("signup_request", f"Signup requested for {username}", None)
    flash("Sign-in request submitted. An admin must approve it before you can log in.", "success")
    return redirect(url_for("auth.login"))

       
            flash("Invalid credentials.", "error")
    return render_template("login.html")

        main
@auth_bp.route("/logout")
def logout():
    if current_user.is_authenticated: log_event("logout", f"{current_user.username} logged out")
    logout_user(); return redirect(url_for("auth.login"))
