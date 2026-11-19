from datetime import datetime
from models import db


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # Easy / Moderate / Hard
    duration = db.Column(db.Integer, nullable=False)  # in days
    total_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    # Pending / Approved / Open / Closed / Completed
    status = db.Column(db.String(20), default="Pending")
    # Not Started / Started / Ongoing / Completed  (updated by the trek staff)
    progress = db.Column(db.String(20), default="Not Started")
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)

    # Assigned staff (Trek Staff <-> Trek)
    staff_id = db.Column(db.Integer, db.ForeignKey("staff_profiles.id"))

    # A trek has many bookings   (Trek <-> Booking)
    bookings = db.relationship("Booking", backref="trek", cascade="all, delete-orphan", lazy=True)

    def registered_count(self):
        """Number of users who are registered (not cancelled)."""
        return len([b for b in self.bookings if b.status in ("Booked", "Completed")])

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "location": self.location,
            "difficulty": self.difficulty,
            "duration": self.duration,
            "total_slots": self.total_slots,
            "available_slots": self.available_slots,
            "status": self.status,
            "progress": self.progress,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "description": self.description or "",
            "staff_id": self.staff_id,
            "staff_name": self.staff.user.name if self.staff else None,
            "registered": self.registered_count(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }
