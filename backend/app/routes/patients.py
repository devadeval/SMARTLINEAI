"""
Patients Blueprint — backend/app/routes/patients.py
"""

from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.patient import Patient
from app.models.appointment import Appointment
from app.models.queue import QueueEntry, QueueStatus
from app.models.prediction import PredictionLog
from app.models.notification import Notification
from app.utils.decorators import require_auth, require_patient, get_current_user

patients_bp = Blueprint("patients", __name__, url_prefix="/api/patients")


@patients_bp.route("/me", methods=["GET"])
@require_patient
def get_patient_profile():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Patient profile not found."}}), 404

    return jsonify({"success": True, "data": patient.to_dict(), "message": "Patient profile retrieved."}), 200


@patients_bp.route("/me", methods=["PUT"])
@require_patient
def update_patient_profile():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Patient profile not found."}}), 404

    data = request.get_json() or {}
    if "age" in data:
        patient.age = int(data["age"])
    if "gender" in data:
        patient.gender = str(data["gender"])
    if "city" in data:
        patient.city = str(data["city"])
    if "name" in data:
        user.name = str(data["name"])
    if "phone" in data:
        user.phone = str(data["phone"])

    db.session.commit()
    return jsonify({"success": True, "data": patient.to_dict(), "message": "Patient profile updated."}), 200


@patients_bp.route("/me/appointments", methods=["GET"])
@require_patient
def get_patient_appointments():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Patient profile not found."}}), 404

    appts = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.appointment_date.desc()).all()
    return jsonify({"success": True, "data": [a.to_dict() for a in appts], "message": "Patient appointments retrieved."}), 200


@patients_bp.route("/me/queue", methods=["GET"])
@require_patient
def get_patient_queue_status():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Patient profile not found."}}), 404

    # Active waiting queue entries for patient
    active_q = QueueEntry.query.join(Appointment).filter(
        Appointment.patient_id == patient.id,
        QueueEntry.queue_status.in_([QueueStatus.WAITING, QueueStatus.CALLED, QueueStatus.IN_CONSULTATION])
    ).first()

    if not active_q:
        return jsonify({"success": True, "data": None, "message": "No active queue entry found."}), 200

    return jsonify({"success": True, "data": active_q.to_dict(), "message": "Active queue status retrieved."}), 200


@patients_bp.route("/me/predictions", methods=["GET"])
@require_patient
def get_patient_predictions():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Patient profile not found."}}), 404

    logs = PredictionLog.query.join(Appointment).filter(
        Appointment.patient_id == patient.id
    ).order_by(PredictionLog.created_at.desc()).all()

    return jsonify({"success": True, "data": [l.to_dict() for l in logs], "message": "Patient prediction history retrieved."}), 200


@patients_bp.route("/me/notifications", methods=["GET"])
@require_patient
def get_patient_notifications():
    user = get_current_user()
    notifs = Notification.query.filter_by(user_id=user.id).order_by(Notification.created_at.desc()).all()
    return jsonify({"success": True, "data": [n.to_dict() for n in notifs], "message": "Patient notifications retrieved."}), 200
