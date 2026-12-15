"""
Doctors Blueprint — backend/app/routes/doctors.py
"""

from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.doctor import Doctor, DoctorStatus
from app.models.queue import QueueEntry, QueueStatus
from app.models.appointment import Appointment, AppointmentStatus
from app.utils.decorators import require_auth, require_doctor, get_current_user
from app.services.queue_service import update_doctor_queue_positions, log_queue_event, get_doctor_dashboard_data

doctors_bp = Blueprint("doctors", __name__, url_prefix="/api/doctors")


@doctors_bp.route("/", methods=["GET"])
def get_all_doctors():
    doctors = Doctor.query.all()
    return jsonify({"success": True, "data": [d.to_dict() for d in doctors], "message": "Doctors list retrieved."}), 200


@doctors_bp.route("/<int:doctor_id>", methods=["GET"])
def get_doctor_by_id(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor not found."}}), 404
    return jsonify({"success": True, "data": doctor.to_dict(), "message": "Doctor retrieved."}), 200


@doctors_bp.route("/me", methods=["GET"])
@require_doctor
def get_doctor_profile():
    user = get_current_user()
    doctor = user.doctor_profile
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor profile not found."}}), 404
    return jsonify({"success": True, "data": doctor.to_dict(), "message": "Doctor profile retrieved."}), 200


@doctors_bp.route("/me/queue", methods=["GET"])
@require_doctor
def get_doctor_active_queue():
    user = get_current_user()
    doctor = user.doctor_profile
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor profile not found."}}), 404

    entries = QueueEntry.query.filter_by(doctor_id=doctor.id).order_by(QueueEntry.queue_position.asc()).all()
    return jsonify({"success": True, "data": [e.to_dict() for e in entries], "message": "Active doctor queue retrieved."}), 200


@doctors_bp.route("/me/dashboard", methods=["GET"])
@require_doctor
def get_doctor_dashboard():
    user = get_current_user()
    doctor = user.doctor_profile
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor profile not found."}}), 404

    dash_data = get_doctor_dashboard_data(doctor.id)
    return jsonify({"success": True, "data": dash_data, "message": "Doctor dashboard data retrieved."}), 200


@doctors_bp.route("/me/statistics", methods=["GET"])
@require_doctor
def get_doctor_statistics():
    user = get_current_user()
    doctor = user.doctor_profile
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor profile not found."}}), 404

    completed = Appointment.query.filter_by(doctor_id=doctor.id, status=AppointmentStatus.COMPLETED).count()
    no_shows = Appointment.query.filter_by(doctor_id=doctor.id, status=AppointmentStatus.NO_SHOW).count()

    return jsonify({
        "success": True,
        "data": {
            "doctor_id": doctor.id,
            "total_completed_consultations": completed,
            "total_no_shows": no_shows,
            "average_consultation_duration_minutes": doctor.average_consultation_time,
            "experience_years": doctor.experience_years
        },
        "message": "Doctor statistics retrieved."
    }), 200


@doctors_bp.route("/me/status", methods=["PUT"])
@require_doctor
def update_doctor_status():
    user = get_current_user()
    doctor = user.doctor_profile
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor profile not found."}}), 404

    data = request.get_json() or {}
    new_status = data.get("status", "").upper()

    if new_status not in [DoctorStatus.AVAILABLE, DoctorStatus.BUSY, DoctorStatus.BREAK, DoctorStatus.OFFLINE, DoctorStatus.EMERGENCY]:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": "Invalid status."}}), 400

    doctor.status = new_status
    db.session.commit()

    event_type = f"DOCTOR_{new_status}"
    log_queue_event(doctor.id, event_type, f"Doctor {user.name} changed status to {new_status}")

    return jsonify({"success": True, "data": doctor.to_dict(), "message": f"Doctor status updated to {new_status}."}), 200
