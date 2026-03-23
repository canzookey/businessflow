"""Initialize database tables and create default admin user."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base, engine, SessionLocal
from app.models import *  # noqa: F401,F403
from app.core.security import get_password_hash
from app.models.user import User


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully.")

    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                email="admin@example.com",
                password_hash=get_password_hash("admin123"),
                role="admin",
                full_name="システム管理者",
                department="情報システム部",
            )
            db.add(admin)

            user = User(
                username="tanaka",
                email="tanaka@example.com",
                password_hash=get_password_hash("password"),
                role="user",
                full_name="田中太郎",
                department="営業部",
            )
            db.add(user)

            manager = User(
                username="suzuki",
                email="suzuki@example.com",
                password_hash=get_password_hash("password"),
                role="user",
                full_name="鈴木花子",
                department="営業部",
            )
            db.add(manager)

            db.commit()
            print("Default users created: admin/admin123, tanaka/password, suzuki/password")
        else:
            print("Admin user already exists.")
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
