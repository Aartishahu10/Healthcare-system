import os
from app import create_app
from app.extensions import db
from app.models import User


def seed():
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")
    if not email or not password:
        raise RuntimeError("ADMIN_EMAIL and ADMIN_PASSWORD are required")
    app = create_app()
    with app.app_context():
        existing = User.query.filter_by(email=email.lower()).first()
        if existing:
            print("Admin already exists")
            return
        user = User(email=email.lower(), full_name="System Administrator", role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        print("Admin created")


if __name__ == "__main__":
    seed()
