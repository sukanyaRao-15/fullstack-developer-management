
from getpass import getpass

from database import SessionLocal
from models import User
from security import hash_password

password = getpass("Enter new admin password: ")
confirm_password = getpass("Confirm new admin password: ")

if password != confirm_password:
    print("Passwords do not match.")
    raise SystemExit

if len(password) < 8:
    print("Password must be at least 8 characters.")
    raise SystemExit

db = SessionLocal()

try:
    admin = db.query(User).filter(
        User.email == "admin@example.com"
    ).first()

    if admin:
        admin.hashed_password = hash_password(password)
        admin.role = "admin"
        db.commit()
        print("Admin password updated successfully!")
    else:
        print("Admin account not found.")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
