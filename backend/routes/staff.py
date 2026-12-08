from datetime import datetime
from flask import Blueprint, request, jsonify

from models import db, Trek, Booking
from routes.decorators import role_required, get_current_user
from cache import clear_trek_cache

staff_bp = Blueprint("staff", __name__, url_prefix="/api/staff")


def get_my_trek(trek_id):
    """Returns (trek, error_response). Only the assigned staff may manage a trek."""
    profile = get_current_user().staff_profile
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return None, (jsonify(error="Trek not found"), 404)
    if profile is None or trek.staff_id != profile.id:
        return None, (jsonify(error="This trek is not assigned to you"), 403)
    return trek, None


def my_treks():
    profile = get_current_user().staff_profile
    if profile is None:
        return []
    return Trek.query.filter_by(staff_id=profile.id).order_by(Trek.start_date).all()


@staff_bp.get("/dashboard")
@role_required("staff")
def dashboard():
    treks = my_treks()
    return jsonify(
        assigned_treks=len(treks),
        total_participants=sum(t.registered_count() for t in treks),
        ongoing_treks=len([t for t in treks if t.progress in ("Started", "Ongoing")]),
        treks=[t.to_dict() for t in treks],
    )


@staff_bp.get("/treks")
@role_required("staff")
def list_my_treks():
    return jsonify(treks=[t.to_dict() for t in my_treks()])


@staff_bp.get("/treks/<int:trek_id>")
@role_required("staff")
def trek_detail(trek_id):
    trek, error = get_my_trek(trek_id)
    if error:
        return error
    participants = [b.to_dict() for b in trek.bookings if b.status in ("Booked", "Completed")]
    return jsonify(trek=trek.to_dict(), participants=participants)


@staff_bp.put("/treks/<int:trek_id>")
@role_required("staff")
def update_trek(trek_id):
    """Staff can change the available slots and the Open / Closed status."""
    trek, error = get_my_trek(trek_id)
    if error:
        return error
    if trek.status == "Completed":
        return jsonify(error="This trek is already completed"), 400
    data = request.get_json() or {}

    if "status" in data:
        if data["status"] not in ("Open", "Closed"):
            return jsonify(error="Status can only be Open or Closed"), 400
        if trek.status == "Pending":
            return jsonify(error="This trek is waiting for Admin approval"), 400
        if data["status"] == "Open" and trek.progress != "Not Started":
            return jsonify(error="This trek has already started"), 400
        trek.status = data["status"]

    if "available_slots" in data:
        try:
            slots = int(data["available_slots"])
        except (TypeError, ValueError):
            return jsonify(error="Available slots must be a number"), 400
        if slots < 0:
            return jsonify(error="Available slots cannot be negative"), 400
        trek.available_slots = slots
        trek.total_slots = trek.registered_count() + slots  # keeps the numbers consistent

    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Trek updated", trek=trek.to_dict())


@staff_bp.post("/treks/<int:trek_id>/progress")
@role_required("staff")
def update_progress(trek_id):
    """Mark the trek as Started / Ongoing / Completed."""
    trek, error = get_my_trek(trek_id)
    if error:
        return error
    new = (request.get_json() or {}).get("progress")
    if new not in ("Started", "Ongoing", "Completed"):
        return jsonify(error="Progress must be Started, Ongoing or Completed"), 400
    if trek.progress == "Completed":
        return jsonify(error="This trek is already completed"), 400
    if trek.status == "Pending":
        return jsonify(error="This trek is waiting for Admin approval"), 400

    if new == "Completed":
        trek.progress = "Completed"
        trek.status = "Completed"
        trek.completed_at = datetime.now()
        for b in trek.bookings:
            if b.status == "Booked":
                b.status = "Completed"
    else:
        trek.progress = new
        if trek.status == "Open":
            trek.status = "Closed"  # no new bookings once the trek has started
    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Trek marked as " + new, trek=trek.to_dict())


@staff_bp.post("/treks/<int:trek_id>/participants/<int:booking_id>/remove")
@role_required("staff")
def remove_participant(trek_id, booking_id):
    trek, error = get_my_trek(trek_id)
    if error:
        return error
    booking = db.session.get(Booking, booking_id)
    if booking is None or booking.trek_id != trek.id:
        return jsonify(error="Participant not found"), 404
    if booking.status != "Booked":
        return jsonify(error="Only active bookings can be removed"), 400
    booking.status = "Cancelled"
    trek.available_slots += 1
    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Participant removed")


@staff_bp.get("/participants")
@role_required("staff")
def all_participants():
    """Participant records of every trek assigned to this staff member."""
    treks = my_treks()
    ids = [t.id for t in treks]
    bookings = Booking.query.filter(Booking.trek_id.in_(ids)).order_by(Booking.booking_date.desc()).all() if ids else []
    return jsonify(participants=[b.to_dict() for b in bookings], treks=[t.to_dict() for t in treks])
