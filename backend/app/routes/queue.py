"""
Queue Blueprint — backend/app/routes/queue.py
"""

from datetime import datetime
from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.queue import QueueEntry, QueueStatus, QueueSpeed
from app.models.appointment import Appointment, AppointmentStatus
from app.models.doctor import Doctor
from app.utils.decorators import require_auth, require_doctor, require_admin, get_current_user
from app.services.queue_service import (
    update_doctor_queue_positions,
    log_queue_event,
    call_patient,
    start_consultation,
    complete_consultation,
    skip_patient
)
from app.services.prediction_service import generate_wait_prediction, refresh_queue_predictions

queue_bp = Blueprint("queue", __name__, url_prefix="/api/queue")


@queue_bp.route("/<int:doctor_id>", methods=["GET"])
def get_doctor_queue(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor not found."}}), 404

    entries = QueueEntry.query.filter_by(doctor_id=doctor_id).order_by(QueueEntry.queue_position.asc()).all()
    return jsonify({
        "success": True,
        "data": {
            "doctor": doctor.to_dict(),
            "total_waiting": len([e for e in entries if e.queue_status == QueueStatus.WAITING]),
            "queue_entries": [e.to_dict() for e in entries]
        },
        "message": "Doctor queue retrieved."
    }), 200


@queue_bp.route("/<int:doctor_id>/live", methods=["GET"])
def get_doctor_live_queue(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor not found."}}), 404

    waiting_entries = QueueEntry.query.filter_by(
        doctor_id=doctor_id,
        queue_status=QueueStatus.WAITING
    ).order_by(QueueEntry.queue_position.asc()).all()

    current_called = QueueEntry.query.filter(
        QueueEntry.doctor_id == doctor_id,
        QueueEntry.queue_status.in_([QueueStatus.CALLED, QueueStatus.IN_CONSULTATION])
    ).first()

    return jsonify({
        "success": True,
        "data": {
            "doctor_id": doctor.id,
            "doctor_name": doctor.user.name if doctor.user else None,
            "doctor_status": doctor.status,
            "current_patient": current_called.to_dict() if current_called else None,
            "waiting_count": len(waiting_entries),
            "waiting_queue": [e.to_dict() for e in waiting_entries]
        },
        "message": "Live doctor queue retrieved."
    }), 200


@queue_bp.route("/check-in/<int:appointment_id>", methods=["POST"])
@queue_bp.route("/<int:appointment_id>/check-in", methods=["POST"])
@require_auth
def check_in_patient(appointment_id):
    appt = db.session.get(Appointment, appointment_id)
    if not appt:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Appointment not found."}}), 404

    if appt.status in [AppointmentStatus.COMPLETED, AppointmentStatus.CANCELLED]:
        return jsonify({"success": False, "error": {"code": "INVALID_STATE", "message": "Cannot check in completed or cancelled appointment."}}), 400

    appt.status = AppointmentStatus.CHECKED_IN
    appt.check_in_time = datetime.utcnow()

    existing_entry = QueueEntry.query.filter_by(appointment_id=appt.id).first()
    if not existing_entry:
        waiting_count = QueueEntry.query.filter_by(doctor_id=appt.doctor_id, queue_status=QueueStatus.WAITING).count()
        entry = QueueEntry(
            appointment_id=appt.id,
            doctor_id=appt.doctor_id,
            queue_position=waiting_count + 1,
            patients_ahead=waiting_count,
            queue_status=QueueStatus.WAITING,
            estimated_wait_minutes=float(waiting_count * appt.doctor.average_consultation_time),
            prediction_confidence=0.85
        )
        db.session.add(entry)
    else:
        existing_entry.queue_status = QueueStatus.WAITING

    db.session.commit()
    update_doctor_queue_positions(appt.doctor_id)

    # Generate prediction log and refresh queue predictions
    try:
        generate_wait_prediction(appt.id)
        refresh_queue_predictions(appt.doctor_id)
    except Exception:
        pass

    log_queue_event(appt.doctor_id, "PATIENT_CHECKED_IN", f"Patient check-in token {appt.token_number}")

    return jsonify({"success": True, "data": appt.to_dict(), "message": "Patient checked in successfully."}), 200


@queue_bp.route("/<int:appointment_id>/call", methods=["POST"])
@require_auth
def call_patient_route(appointment_id):
    try:
        data = call_patient(appointment_id)
        appt = db.session.get(Appointment, appointment_id)
        refresh_queue_predictions(appt.doctor_id)
        return jsonify({"success": True, "data": data, "message": "Patient called successfully."}), 200
    except Exception as e:
        return jsonify({"success": False, "error": {"code": "OPERATION_ERROR", "message": str(e)}}), 400


@queue_bp.route("/<int:appointment_id>/start", methods=["POST"])
@require_auth
def start_consultation_route(appointment_id):
    try:
        data = start_consultation(appointment_id)
        return jsonify({"success": True, "data": data, "message": "Consultation started."}), 200
    except Exception as e:
        return jsonify({"success": False, "error": {"code": "OPERATION_ERROR", "message": str(e)}}), 400


@queue_bp.route("/<int:appointment_id>/complete", methods=["POST"])
@require_auth
def complete_consultation_route(appointment_id):
    try:
        data = complete_consultation(appointment_id)
        appt = db.session.get(Appointment, appointment_id)
        refresh_queue_predictions(appt.doctor_id)
        return jsonify({"success": True, "data": data, "message": "Consultation completed successfully."}), 200
    except Exception as e:
        return jsonify({"success": False, "error": {"code": "OPERATION_ERROR", "message": str(e)}}), 400


@queue_bp.route("/<int:appointment_id>/skip", methods=["POST"])
@require_auth
def skip_patient_route(appointment_id):
    try:
        data = skip_patient(appointment_id)
        appt = db.session.get(Appointment, appointment_id)
        refresh_queue_predictions(appt.doctor_id)
        return jsonify({"success": True, "data": data, "message": "Patient skipped."}), 200
    except Exception as e:
        return jsonify({"success": False, "error": {"code": "OPERATION_ERROR", "message": str(e)}}), 400
