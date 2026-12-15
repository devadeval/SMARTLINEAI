"""
Routes Exporter — backend/app/routes/__init__.py
"""

from app.routes.auth import auth_bp
from app.routes.patients import patients_bp
from app.routes.doctors import doctors_bp
from app.routes.departments import departments_bp
from app.routes.appointments import appointments_bp
from app.routes.queue import queue_bp
from app.routes.predictions import predictions_bp
from app.routes.notifications import notifications_bp
from app.routes.feedback import feedback_bp
from app.routes.admin import admin_bp

all_blueprints = [
    auth_bp,
    patients_bp,
    doctors_bp,
    departments_bp,
    appointments_bp,
    queue_bp,
    predictions_bp,
    notifications_bp,
    feedback_bp,
    admin_bp
]
