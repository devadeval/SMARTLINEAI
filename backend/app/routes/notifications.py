"""
Notifications Blueprint — backend/app/routes/notifications.py
"""

from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.notification import Notification
from app.utils.decorators import require_auth, get_current_user

notifications_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@notifications_bp.route("/", methods=["GET"])
@notifications_bp.route("/me", methods=["GET"])
@require_auth
def get_user_notifications():
    user = get_current_user()
    notifs = Notification.query.filter_by(user_id=user.id).order_by(Notification.created_at.desc()).all()
    return jsonify({"success": True, "data": [n.to_dict() for n in notifs], "message": "Notifications retrieved."}), 200


@notifications_bp.route("/<int:notification_id>/read", methods=["PUT"])
@require_auth
def mark_notification_read(notification_id):
    user = get_current_user()
    notif = Notification.query.filter_by(id=notification_id, user_id=user.id).first_or_404()
    notif.is_read = True
    db.session.commit()
    return jsonify({"success": True, "data": notif.to_dict(), "message": "Notification marked as read."}), 200
