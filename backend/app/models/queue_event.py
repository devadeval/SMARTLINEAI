"""
QueueEvent Model — backend/app/models/queue_event.py
"""

from datetime import datetime
from app.extensions import db


class QueueEventType:
    PATIENT_CHECKED_IN = "PATIENT_CHECKED_IN"
    PATIENT_CALLED = "PATIENT_CALLED"
    CONSULTATION_STARTED = "CONSULTATION_STARTED"
    CONSULTATION_COMPLETED = "CONSULTATION_COMPLETED"
    DOCTOR_BREAK = "DOCTOR_BREAK"
    DOCTOR_RETURNED = "DOCTOR_RETURNED"
    EMERGENCY = "EMERGENCY"
    WALK_IN = "WALK_IN"
    QUEUE_UPDATED = "QUEUE_UPDATED"
    PATIENT_NO_SHOW = "PATIENT_NO_SHOW"


class QueueEvent(db.Model):
    __tablename__ = "queue_events"

    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=True, index=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=True)
    event_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    event_value = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "doctor_id": self.doctor_id,
            "department_id": self.department_id,
            "event_type": self.event_type,
            "description": self.description,
            "event_value": self.event_value,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
