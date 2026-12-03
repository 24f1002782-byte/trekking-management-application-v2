from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token

from models import db, User
from routes.decorators import role_required, get_current_user

auth_bp = Blueprint("auth", __name__, url_prefix="/api")


@auth_bp.post("/register")
def register():
    """Only trekkers can register themselves."""
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    contact = (data.get("contact") or "").strip()

    if not name or not email or not password:
        return jsonify(error="Name, email and password are required"), 400
    if "@" not in email or "." not in email:
        return jsonify(error="Please enter a valid email address"), 400
    if len(password) < 6:
        return jsonify(error="Password must be at least 6 characters"), 400
    if User.query.filter_by(email=email).first():
        return jsonify(error="This email is already registered"), 409

    user = User(name=name, email=email, contact=contact, role="trekker")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify(message="Account created successfully. Please login."), 201


@auth_bp.post("/login")
def login():
    """Login for Admin, Trek Staff and Trekkers."""
    data = request.get_json() or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if user is None or not user.check_password(password):
        return jsonify(error="Wrong email or password"), 401
    if not user.active:
        return jsonify(error="Your account is blacklisted. Please contact the Admin."), 403

    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify(token=token, user=user.to_dict())


@auth_bp.get("/me")
@role_required("admin", "staff", "trekker")
def me():
    return jsonify(user=get_current_user().to_dict())


@auth_bp.put("/profile")
@role_required("admin", "staff", "trekker")
def update_profile():
    """Every logged in user can update his/her own profile."""
    user = get_current_user()
    data = request.get_json() or {}

    name = (data.get("name") or "").strip()
    if name:
        user.name = name
    user.contact = (data.get("contact") or "").strip()

    new_password = data.get("new_password") or ""
    if new_password:
        if not user.check_password(data.get("current_password") or ""):
            return jsonify(error="Current password is wrong"), 400
        if len(new_password) < 6:
            return jsonify(error="New password must be at least 6 characters"), 400
        user.set_password(new_password)

    db.session.commit()
    return jsonify(message="Profile updated", user=user.to_dict())
