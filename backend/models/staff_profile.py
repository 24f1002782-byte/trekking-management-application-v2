from models import db


class StaffProfile(db.Model):
    """Extra details for users whose role is 'staff'."""
    __tablename__ = "staff_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    experience = db.Column(db.String(100))
    specialization = db.Column(db.String(100))
    status = db.Column(db.String(20), default="Active")  # Active / Blacklisted

    # One staff member can look after many treks   (Trek Staff <-> Trek)
    treks = db.relationship("Trek", backref="staff", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "code": "TS%03d" % self.id,
            "user_id": self.user_id,
            "name": self.user.name,
            "email": self.user.email,
            "contact": self.user.contact,
            "experience": self.experience,
            "specialization": self.specialization,
            "status": self.status,
            "treks": [t.name for t in self.treks],
        }
