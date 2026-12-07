import os
from flask import Blueprint, request, jsonify, send_file

from config import Config
from models import db, Notification
from routes.decorators import role_required, get_current_user

export_bp = Blueprint("export", __name__, url_prefix="/api")


@export_bp.post("/export")
@role_required("trekker")
def start_export():
    """Starts the CSV export as a background (Celery) job."""
    from tasks import export_history_csv  # imported here so the web app starts without Celery

    user = get_current_user()
    try:
        result = export_history_csv.apply_async(args=[user.id], retry=False)
    except Exception:
        return jsonify(error="Could not start the export. Please make sure Redis and the Celery worker are running."), 503
    return jsonify(message="Export started! You will get an alert here when your file is ready.",
                   task_id=result.id), 202


@export_bp.get("/notifications")
@role_required("trekker")
def my_notifications():
    user = get_current_user()
    items = Notification.query.filter_by(user_id=user.id, is_read=False) \
        .order_by(Notification.created_at.desc()).all()
    return jsonify(notifications=[n.to_dict() for n in items])


@export_bp.post("/notifications/<int:notification_id>/read")
@role_required("trekker")
def mark_read(notification_id):
    note = db.session.get(Notification, notification_id)
    if note is None or note.user_id != get_current_user().id:
        return jsonify(error="Not found"), 404
    note.is_read = True
    db.session.commit()
    return jsonify(message="ok")


@export_bp.get("/export/download/<int:notification_id>")
@role_required("trekker")
def download_export(notification_id):
    note = db.session.get(Notification, notification_id)
    if note is None or note.user_id != get_current_user().id or not note.link:
        return jsonify(error="File not found"), 404
    path = os.path.join(Config.EXPORT_FOLDER, os.path.basename(note.link))
    if not os.path.exists(path):
        return jsonify(error="File not found"), 404
    return send_file(path, as_attachment=True, download_name=note.link, mimetype="text/csv")
