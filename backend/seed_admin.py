from config import Config
from models import db, User


def create_admin():
    """Creates the one and only Admin account (only if it does not exist yet)."""
    admin = User.query.filter_by(role="admin").first()
    if admin is None:
        admin = User(
            name=Config.ADMIN_NAME,
            email=Config.ADMIN_EMAIL,
            role="admin",
            active=True,
        )
        admin.set_password(Config.ADMIN_PASSWORD)
        db.session.add(admin)
        db.session.commit()
        print("Admin account created ->", Config.ADMIN_EMAIL)
    elif admin.email != Config.ADMIN_EMAIL:
        # The Admin email was changed with the ADMIN_EMAIL setting (the monthly report is sent here)
        if User.query.filter_by(email=Config.ADMIN_EMAIL).first():
            print("ADMIN_EMAIL is already used by another user, Admin email not changed")
        else:
            admin.email = Config.ADMIN_EMAIL
            db.session.commit()
            print("Admin email updated ->", Config.ADMIN_EMAIL)


if __name__ == "__main__":
    # You can also run this file directly:  python seed_admin.py
    from app import app

    with app.app_context():
        create_admin()
