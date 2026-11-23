from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from models import db, User


def get_current_user():
    """Returns the User who sent the request (from the login token)."""
    return db.session.get(User, int(get_jwt_identity()))


def role_required(*roles):
    """Role based access control. Usage: @role_required("admin")"""

    def wrapper(fn):
        @wraps(fn)
        def decorated(*args, **kwargs):
            verify_jwt_in_request()
            user = get_current_user()
            if user is None or not user.active:
                return jsonify(error="Your account is not active. Please contact the Admin."), 403
            if user.role not in roles:
                return jsonify(error="You do not have permission to do this."), 403
            return fn(*args, **kwargs)

        return decorated

    return wrapper
