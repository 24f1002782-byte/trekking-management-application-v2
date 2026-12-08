from flask import Blueprint, request, jsonify
from sqlalchemy import func

from models import db, User, StaffProfile, Trek, Booking
from routes.decorators import role_required
from routes.helpers import parse_date, matches
from cache import clear_trek_cache

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")

DIFFICULTIES = ["Easy", "Moderate", "Hard"]
ADMIN_STATUSES = ["Pending", "Approved", "Open", "Closed"]


# ------------------------------------------------------------------ Dashboard
@admin_bp.get("/dashboard")
@role_required("admin")
def dashboard():
    recent = Booking.query.order_by(Booking.booking_date.desc()).limit(5).all()
    return jsonify(
        total_treks=Trek.query.count(),
        total_users=User.query.filter_by(role="trekker").count(),
        total_staff=User.query.filter_by(role="staff").count(),
        total_bookings=Booking.query.count(),
        recent_bookings=[b.to_dict() for b in recent],
    )


# ---------------------------------------------------------------------- Treks
def read_trek_form(data, trek=None):
    """Checks the trek form. Returns (values, error_message)."""
    name = (data.get("name") or "").strip()
    location = (data.get("location") or "").strip()
    difficulty = data.get("difficulty")
    status = data.get("status") or "Approved"
    start = parse_date(data.get("start_date"))
    end = parse_date(data.get("end_date"))

    if not name or not location:
        return None, "Trek name and location are required"
    if difficulty not in DIFFICULTIES:
        return None, "Difficulty must be Easy, Moderate or Hard"
    try:
        total_slots = int(data.get("total_slots"))
    except (TypeError, ValueError):
        return None, "Total slots must be a number"
    if total_slots < 1:
        return None, "Total slots must be at least 1"
    if start is None or end is None:
        return None, "Please enter valid start and end dates"
    if end < start:
        return None, "End date cannot be before start date"

    completed = trek is not None and trek.status == "Completed"
    allowed = ADMIN_STATUSES + (["Completed"] if completed else [])
    if status not in allowed:
        return None, "Status must be one of: " + ", ".join(allowed)
    if completed and status != "Completed":
        return None, "A completed trek cannot be changed to another status"
    if trek is not None and trek.progress in ("Started", "Ongoing") and status == "Open":
        return None, "This trek has already started, it cannot be opened again"

    staff_id = data.get("staff_id") or None
    if staff_id:
        try:
            staff_id = int(staff_id)
        except ValueError:
            return None, "Invalid staff"
        staff = db.session.get(StaffProfile, staff_id)
        if staff is None:
            return None, "Selected staff does not exist"
        changed = trek is None or trek.staff_id != staff_id
        if changed and staff.status != "Active":
            return None, "Blacklisted staff cannot be assigned to a trek"

    values = {
        "name": name,
        "location": location,
        "difficulty": difficulty,
        "total_slots": total_slots,
        "status": status,
        "start_date": start,
        "end_date": end,
        "duration": (end - start).days + 1,
        "description": (data.get("description") or "").strip(),
        "staff_id": staff_id,
    }
    return values, None


@admin_bp.get("/treks")
@role_required("admin")
def list_treks():
    q = request.args.get("q", "")
    treks = Trek.query.order_by(Trek.id).all()
    return jsonify(treks=[t.to_dict() for t in treks if matches(q, t.name, t.id, t.id)])


@admin_bp.post("/treks")
@role_required("admin")
def create_trek():
    values, error = read_trek_form(request.get_json() or {})
    if error:
        return jsonify(error=error), 400
    trek = Trek(**values, available_slots=values["total_slots"], progress="Not Started")
    db.session.add(trek)
    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Trek created", trek=trek.to_dict()), 201


@admin_bp.put("/treks/<int:trek_id>")
@role_required("admin")
def update_trek(trek_id):
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return jsonify(error="Trek not found"), 404
    values, error = read_trek_form(request.get_json() or {}, trek)
    if error:
        return jsonify(error=error), 400

    registered = trek.registered_count()
    if values["total_slots"] < registered:
        return jsonify(error="Total slots cannot be less than the %d users already registered" % registered), 400

    for key, value in values.items():
        setattr(trek, key, value)
    trek.available_slots = trek.total_slots - registered
    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Trek updated", trek=trek.to_dict())


@admin_bp.delete("/treks/<int:trek_id>")
@role_required("admin")
def delete_trek(trek_id):
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return jsonify(error="Trek not found"), 404
    db.session.delete(trek)  # its bookings are deleted with it
    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Trek removed")


@admin_bp.put("/treks/<int:trek_id>/assign")
@role_required("admin")
def assign_staff(trek_id):
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return jsonify(error="Trek not found"), 404
    staff_id = (request.get_json() or {}).get("staff_id")
    if staff_id:
        staff = db.session.get(StaffProfile, int(staff_id))
        if staff is None:
            return jsonify(error="Staff not found"), 404
        if staff.status != "Active":
            return jsonify(error="Blacklisted staff cannot be assigned"), 400
        trek.staff_id = staff.id
    else:
        trek.staff_id = None
    db.session.commit()
    clear_trek_cache()
    return jsonify(message="Staff assigned", trek=trek.to_dict())


# ---------------------------------------------------------------------- Staff
@admin_bp.get("/staff")
@role_required("admin")
def list_staff():
    q = request.args.get("q", "")
    profiles = StaffProfile.query.order_by(StaffProfile.id).all()
    result = [p.to_dict() for p in profiles if matches(q, p.user.name, p.id, "TS%03d" % p.id)]
    return jsonify(staff=result)


@admin_bp.post("/staff")
@role_required("admin")
def create_staff():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name or not email or not password:
        return jsonify(error="Name, email and password are required"), 400
    if "@" not in email or "." not in email:
        return jsonify(error="Please enter a valid email address"), 400
    if len(password) < 6:
        return jsonify(error="Password must be at least 6 characters"), 400
    if User.query.filter_by(email=email).first():
        return jsonify(error="This email is already registered"), 409

    status = "Blacklisted" if data.get("status") == "Blacklisted" else "Active"
    user = User(name=name, email=email, contact=(data.get("contact") or "").strip(),
                role="staff", active=(status == "Active"))
    user.set_password(password)
    db.session.add(user)
    db.session.flush()  # gives the user an id
    profile = StaffProfile(user_id=user.id, status=status,
                           experience=(data.get("experience") or "").strip(),
                           specialization=(data.get("specialization") or "").strip())
    db.session.add(profile)
    db.session.commit()
    return jsonify(message="Trek staff created", staff=profile.to_dict()), 201


@admin_bp.put("/staff/<int:staff_id>")
@role_required("admin")
def update_staff(staff_id):
    profile = db.session.get(StaffProfile, staff_id)
    if profile is None:
        return jsonify(error="Staff not found"), 404
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify(error="Name is required"), 400
    profile.user.name = name
    profile.user.contact = (data.get("contact") or "").strip()
    profile.experience = (data.get("experience") or "").strip()
    profile.specialization = (data.get("specialization") or "").strip()
    if data.get("password"):
        if len(data["password"]) < 6:
            return jsonify(error="Password must be at least 6 characters"), 400
        profile.user.set_password(data["password"])
    db.session.commit()
    return jsonify(message="Staff updated", staff=profile.to_dict())


def set_staff_active(staff_id, active):
    profile = db.session.get(StaffProfile, staff_id)
    if profile is None:
        return jsonify(error="Staff not found"), 404
    profile.user.active = active
    profile.status = "Active" if active else "Blacklisted"
    db.session.commit()
    return jsonify(message="Staff is now " + profile.status, staff=profile.to_dict())


@admin_bp.post("/staff/<int:staff_id>/blacklist")
@role_required("admin")
def blacklist_staff(staff_id):
    return set_staff_active(staff_id, False)


@admin_bp.post("/staff/<int:staff_id>/whitelist")
@role_required("admin")
def whitelist_staff(staff_id):
    return set_staff_active(staff_id, True)


# ---------------------------------------------------------------------- Users
@admin_bp.get("/users")
@role_required("admin")
def list_users():
    q = request.args.get("q", "")
    users = User.query.filter_by(role="trekker").order_by(User.id).all()
    return jsonify(users=[u.to_dict() for u in users if matches(q, u.name, u.id, "U%03d" % u.id)])


def set_user_active(user_id, active):
    user = db.session.get(User, user_id)
    if user is None or user.role != "trekker":
        return jsonify(error="User not found"), 404
    user.active = active
    db.session.commit()
    return jsonify(message="User is now " + user.to_dict()["status"], user=user.to_dict())


@admin_bp.post("/users/<int:user_id>/blacklist")
@role_required("admin")
def blacklist_user(user_id):
    return set_user_active(user_id, False)


@admin_bp.post("/users/<int:user_id>/whitelist")
@role_required("admin")
def whitelist_user(user_id):
    return set_user_active(user_id, True)


# ------------------------------------------------------------------- Bookings
@admin_bp.get("/bookings")
@role_required("admin")
def all_bookings():
    q = request.args.get("q", "").strip().lower()
    status = request.args.get("status", "")
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    result = []
    for b in bookings:
        if status and b.status != status:
            continue
        if q and not (q in b.user.name.lower() or q in b.trek.name.lower() or q == str(b.id)):
            continue
        result.append(b.to_dict())
    return jsonify(bookings=result)


# --------------------------------------------------------------------- Search
@admin_bp.get("/search")
@role_required("admin")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify(treks=[], staff=[], users=[])
    treks = [t.to_dict() for t in Trek.query.all() if matches(q, t.name, t.id, t.id)]
    staff = [p.to_dict() for p in StaffProfile.query.all() if matches(q, p.user.name, p.id, "TS%03d" % p.id)]
    users = [u.to_dict() for u in User.query.filter_by(role="trekker").all()
             if matches(q, u.name, u.id, "U%03d" % u.id)]
    return jsonify(treks=treks, staff=staff, users=users)


# -------------------------------------------------------------------- Reports
@admin_bp.get("/reports")
@role_required("admin")
def reports():
    treks_by_status = {s: Trek.query.filter_by(status=s).count()
                       for s in ["Pending", "Approved", "Open", "Closed", "Completed"]}
    bookings_by_status = {s: Booking.query.filter_by(status=s).count()
                          for s in ["Booked", "Cancelled", "Completed"]}
    participants = db.session.query(func.count(func.distinct(Booking.user_id))) \
        .filter(Booking.status != "Cancelled").scalar()
    popular_rows = db.session.query(Trek.id, Trek.name, Trek.location, func.count(Booking.id)) \
        .join(Booking, Booking.trek_id == Trek.id) \
        .filter(Booking.status != "Cancelled") \
        .group_by(Trek.id).order_by(func.count(Booking.id).desc()).limit(5).all()
    popular = [{"id": r[0], "name": r[1], "location": r[2], "bookings": r[3]} for r in popular_rows]
    return jsonify(
        total_treks=Trek.query.count(),
        completed_treks=treks_by_status["Completed"],
        total_bookings=Booking.query.count(),
        total_participants=participants,
        treks_by_status=treks_by_status,
        bookings_by_status=bookings_by_status,
        popular_treks=popular,
    )


# -------------------------------------------------------------------- History
@admin_bp.get("/history")
@role_required("admin")
def history():
    """All completed treks with the list of trekkers who took part."""
    treks = Trek.query.filter_by(status="Completed").order_by(Trek.end_date.desc()).all()
    result = []
    for t in treks:
        item = t.to_dict()
        item["participants"] = [b.user.name for b in t.bookings if b.status == "Completed"]
        result.append(item)
    return jsonify(history=result)
