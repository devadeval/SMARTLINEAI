"""
Notification Service — backend/app/services/notification_service.py
"""

from datetime import datetime
from app.extensions import db
from app.models.notification import Notification, NotificationType


def create_user_notification(user_id: int, title: str, message: str, notification_type: str = NotificationType.QUEUE_UPDATE) -> Notification:
    """
    Creates and stores a user notification.
    """
    notif = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        is_read=False,
        created_at=datetime.utcnow()
    )
    db.session.add(notif)
    db.session.commit()
    return notif
