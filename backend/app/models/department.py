"""
Department Model — backend/app/models/department.py
"""

from datetime import datetime
from app.extensions import db


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    doctors = db.relationship("Doctor", backref="department", lazy="dynamic")
    appointments = db.relationship("Appointment", backref="department", lazy="dynamic")
    queue_events = db.relationship("QueueEvent", backref="department", lazy="dynamic")

    def to_dict(self):
        docs = [doc for doc in self.doctors] if self.doctors else []
        times = [d.average_consultation_time for d in docs if d.average_consultation_time is not None]
        avg_consult_time = round(sum(times) / len(times), 1) if times else 7.5
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_active": self.is_active,
            "doctor_count": len(docs),
            "average_consultation_minutes": avg_consult_time,
            "average_consultation_time": avg_consult_time,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
