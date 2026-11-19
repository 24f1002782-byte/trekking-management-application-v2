from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from models import db


class User(db.Model):
    """One table for all roles: admin, staff and trekker."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin / staff / trekker
    contact = db.Column(db.String(20))
    active = db.Column(db.Boolean, default=True)  # False = blacklisted / deactivated
    created_at = db.Column(db.DateTime, default=datetime.now)

    # One user can have many bookings   (User <-> Booking)
    bookings = db.relationship("Booking", backref="user", lazy=True)
    # A staff user has one staff profile
    staff_profile = db.relationship("StaffProfile", backref="user", uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "code": "U%03d" % self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "contact": self.contact,
            "status": "Active" if self.active else "Blacklisted",
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
