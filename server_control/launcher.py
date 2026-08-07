from app import create_app
from models import User, StoredFile, DeleteRequest, LogEntry
from services.backup import create_backup
from services.statistics import storage_stats

app = create_app()

def main():
    with app.app_context():
        while True:
            print("\nRT Cloud Control Center\n1 Users\n2 Delete Requests\n3 Backup\n4 Storage\n5 Logs\n0 Exit")
            choice = input("> ").strip()
            if choice == "1":
                for u in User.query.all(): print(u.id, u.username, u.role, "enabled=" + str(u.enabled))
            elif choice == "2":
                for r in DeleteRequest.query.filter_by(status="pending"): print(r.id, r.file.original_name, r.requester.username)
            elif choice == "3": print("Created", create_backup())
            elif choice == "4": print(storage_stats(app.config["UPLOAD_FOLDER"]))
            elif choice == "5":
                for l in LogEntry.query.order_by(LogEntry.created_at.desc()).limit(25): print(l.created_at, l.event, l.message)
            elif choice == "0": break
if __name__ == "__main__": main()
