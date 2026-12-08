from flask import Blueprint, request, jsonify

from models import db, Trek, Booking
from routes.decorators import role_required, get_current_user
from cache import get_or_set, clear_trek_cache

trekker_bp = Blueprint("trekker", __name__, url_prefix="/api")

TREK_CACHE_KEY = "treks:visible"


def load_visible_treks():
    """Treks that trekkers are allowed to see (Approved or Open)."""
    treks = Trek.query.filter(Trek.status.in_(["Approved", "Open"])).order_by(Trek.start_date).all()
    return [t.to_dict() for t in treks]


@trekker_bp.get("/treks")
@role_required("trekker")
def list_treks():
    all_treks, cache_state = get_or_set(TREK_CACHE_KEY, load_visible_treks)  # Redis cache
    treks = all_treks

    # ---- search and filters ----
    q = request.args.get("q", "").strip().lower()
    difficulty = request.args.get("difficulty", "")
    location = request.args.get("location", "")
    duration = request.args.get("duration", "")  # example: "1-3"

    if q:
        treks = [t for t in treks if q in t["name"].lower() or q in t["location"].lower()]
    if difficulty:
        treks = [t for t in treks if t["difficulty"] == difficulty]
    if location:
        treks = [t for t in treks if t["location"] == location]
    if duration:
        try:
            low, high = [int(x) for x in duration.split("-")]
            treks = [t for t in treks if low <= t["duration"] <= high]
        except ValueError:
            pass

    locations = sorted({t["location"] for t in all_treks})
    response = jsonify(treks=treks, locations=locations)
    response.headers["X-Cache"] = cache_state
    return response


@trekker_bp.post("/treks/<int:trek_id>/book")
@role_required("trekker")
def book_trek(trek_id):
    user = get_current_user()
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return jsonify(error="Trek not found"), 404
    if trek.status != "Open":
        return jsonify(error="This trek is not open for booking"), 400

    already = Booking.query.filter(Booking.user_id == user.id, Booking.trek_id == trek.id,
                                   Booking.status.in_(["Booked", "Completed"])).first()
    if already:
        return jsonify(error="You have already booked this trek"), 400
    if trek.available_slots <= 0:
        return jsonify(error="Sorry, no slots are left for this trek"), 400

    booking = Booking(user_id=user.id, trek_id=trek.id, status="Booked")
    trek.available_slots -= 1
    db.session.add(booking)
    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Trek booked successfully!", booking=booking.to_dict()), 201


@trekker_bp.get("/my/bookings")
@role_required("trekker")
def my_bookings():
    """Current bookings (status = Booked)."""
    user = get_current_user()
    bookings = Booking.query.filter_by(user_id=user.id, status="Booked") \
        .order_by(Booking.booking_date.desc()).all()
    return jsonify(bookings=[b.to_dict() for b in bookings])


@trekker_bp.get("/my/history")
@role_required("trekker")
def my_history():
    """Trekking history of the logged in user (Completed and Cancelled)."""
    user = get_current_user()
    status = request.args.get("status", "")
    query = Booking.query.filter(Booking.user_id == user.id)
    if status in ("Completed", "Cancelled"):
        query = query.filter(Booking.status == status)
    else:
        query = query.filter(Booking.status.in_(["Completed", "Cancelled"]))
    bookings = query.order_by(Booking.booking_date.desc()).all()
    return jsonify(history=[b.to_dict() for b in bookings])


@trekker_bp.post("/my/bookings/<int:booking_id>/cancel")
@role_required("trekker")
def cancel_booking(booking_id):
    user = get_current_user()
    booking = db.session.get(Booking, booking_id)
    if booking is None or booking.user_id != user.id:  # users can only touch their own bookings
        return jsonify(error="Booking not found"), 404
    if booking.status != "Booked":
        return jsonify(error="Only active bookings can be cancelled"), 400
    if booking.trek.progress != "Not Started":
        return jsonify(error="This trek has already started, it cannot be cancelled"), 400

    booking.status = "Cancelled"
    booking.trek.available_slots += 1
    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Booking cancelled")
