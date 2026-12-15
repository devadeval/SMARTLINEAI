"""
QueueEntry Model — backend/app/models/queue.py
"""

from datetime import datetime
from app.extensions import db


class QueueStatus:
    WAITING = "WAITING"
    CALLED = "CALLED"
    IN_CONSULTATION = "IN_CONSULTATION"
    COMPLETED = "COMPLETED"
    SKIPPED = "SKIPPED"


class QueueSpeed:
    FAST = "FAST"
    NORMAL = "NORMAL"
    SLOW = "SLOW"


class QueueEntry(db.Model):
    __tablename__ = "queue_entries"

    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"), nullable=False, unique=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False, index=True)
    queue_position = db.Column(db.Integer, nullable=False, default=1)
    patients_ahead = db.Column(db.Integer, nullable=False, default=0)
    queue_status = db.Column(db.String(30), nullable=False, default=QueueStatus.WAITING, index=True)
    estimated_wait_minutes = db.Column(db.Float, nullable=False, default=15.0)
    prediction_confidence = db.Column(db.Float, nullable=False, default=0.85)
    queue_speed = db.Column(db.String(20), nullable=False, default=QueueSpeed.NORMAL)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "appointment_id": self.appointment_id,
            "doctor_id": self.doctor_id,
            "token_number": self.appointment.token_number if self.appointment else None,
            "patient_name": self.appointment.patient.user.name if self.appointment and self.appointment.patient and self.appointment.patient.user else None,
            "queue_position": self.queue_position,
            "patients_ahead": self.patients_ahead,
            "queue_status": self.queue_status,
            "estimated_wait_minutes": self.estimated_wait_minutes,
            "prediction_confidence": self.prediction_confidence,
            "queue_speed": self.queue_speed,
            "joined_at": self.joined_at.isoformat() if self.joined_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
