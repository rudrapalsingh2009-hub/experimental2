from getpass import getpass
from app import create_app
from models import db, User

app = create_app()
with app.app_context():
    db.create_all()
    username = input("Admin username [admin]: ").strip() or "admin"
    if User.query.filter_by(username=username).first():
        raise SystemExit("Admin already exists")
    password = getpass("Admin password: ")
    user = User(username=username, role="admin", enabled=True); user.set_password(password)
    db.session.add(user); db.session.commit()
    print(f"Created admin user {username}")
