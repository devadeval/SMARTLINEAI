"""
Appointment Model — backend/app/models/appointment.py
"""

from datetime import datetime
from app.extensions import db


class AppointmentType:
    NEW = "NEW"
    FOLLOW_UP = "FOLLOW_UP"
    EMERGENCY = "EMERGENCY"


class AppointmentStatus:
    BOOKED = "BOOKED"
    CHECKED_IN = "CHECKED_IN"
    WAITING = "WAITING"
    IN_CONSULTATION = "IN_CONSULTATION"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"


class Appointment(db.Model):
    __tablename__ = "appointments"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False, index=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False, index=True)
    appointment_time = db.Column(db.String(20), nullable=False)
    appointment_type = db.Column(db.String(20), nullable=False, default=AppointmentType.NEW)
    token_number = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(30), nullable=False, default=AppointmentStatus.BOOKED, index=True)
    is_walk_in = db.Column(db.Boolean, default=False)
    check_in_time = db.Column(db.DateTime, nullable=True)
    consultation_start_time = db.Column(db.DateTime, nullable=True)
    consultation_end_time = db.Column(db.DateTime, nullable=True)
    cancelled_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    queue_entry = db.relationship("QueueEntry", backref="appointment", uselist=False, cascade="all, delete-orphan")
    prediction_logs = db.relationship("PredictionLog", backref="appointment", lazy="dynamic", cascade="all, delete-orphan")
    feedback = db.relationship("Feedback", backref="appointment", uselist=False, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "patient_name": self.patient.user.name if self.patient and self.patient.user else None,
            "doctor_id": self.doctor_id,
            "doctor_name": self.doctor.user.name if self.doctor and self.doctor.user else None,
            "department_id": self.department_id,
            "department_name": self.department.name if self.department else None,
            "appointment_date": self.appointment_date.isoformat() if self.appointment_date else None,
            "appointment_time": self.appointment_time,
            "appointment_type": self.appointment_type,
            "token_number": self.token_number,
            "status": self.status,
            "is_walk_in": self.is_walk_in,
            "check_in_time": self.check_in_time.isoformat() if self.check_in_time else None,
            "consultation_start_time": self.consultation_start_time.isoformat() if self.consultation_start_time else None,
            "consultation_end_time": self.consultation_end_time.isoformat() if self.consultation_end_time else None,
            "cancelled_at": self.cancelled_at.isoformat() if self.cancelled_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
