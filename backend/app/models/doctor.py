"""
Doctor Model — backend/app/models/doctor.py
"""

from datetime import datetime
from app.extensions import db


class DoctorStatus:
    AVAILABLE = "AVAILABLE"
    BUSY = "BUSY"
    BREAK = "BREAK"
    OFFLINE = "OFFLINE"
    EMERGENCY = "EMERGENCY"


class Doctor(db.Model):
    __tablename__ = "doctors"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    experience_years = db.Column(db.Integer, nullable=False, default=5)
    average_consultation_time = db.Column(db.Float, nullable=False, default=7.5)
    status = db.Column(db.String(20), nullable=False, default=DoctorStatus.AVAILABLE)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    appointments = db.relationship("Appointment", backref="doctor", lazy="dynamic")
    queue_entries = db.relationship("QueueEntry", backref="doctor", lazy="dynamic")
    queue_events = db.relationship("QueueEvent", backref="doctor", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.user.name if self.user else None,
            "email": self.user.email if self.user else None,
            "phone": self.user.phone if self.user else None,
            "department_id": self.department_id,
            "department_name": self.department.name if self.department else None,
            "specialization": self.specialization,
            "experience_years": self.experience_years,
            "average_consultation_time": self.average_consultation_time,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
