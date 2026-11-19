from datetime import datetime
from models import db


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.String(20), default="Booked")  # Booked / Cancelled / Completed
    payment_status = db.Column(db.String(20), default="Pending")  # optional field

    def to_dict(self):
        trek = self.trek
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.name,
            "user_email": self.user.email,
            "trek_id": self.trek_id,
            "trek_name": trek.name,
            "location": trek.location,
            "start_date": trek.start_date.isoformat(),
            "end_date": trek.end_date.isoformat(),
            "trek_status": trek.status,
            "trek_progress": trek.progress,
            "completed_on": trek.completed_at.isoformat() if trek.completed_at else None,
            "booking_date": self.booking_date.isoformat(),
            "status": self.status,
            "payment_status": self.payment_status,
        }
