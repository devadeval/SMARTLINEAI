"""
Appointments Blueprint — backend/app/routes/appointments.py
"""

from datetime import datetime, date
from flask import Blueprint, jsonify, request, current_app
from app.extensions import db
from app.models.appointment import Appointment, AppointmentStatus, AppointmentType
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.department import Department
from app.models.queue import QueueEntry, QueueStatus, QueueSpeed
from app.models.user import UserRole
from app.models.notification import Notification, NotificationType
from app.utils.decorators import require_auth, get_current_user
from app.utils.validators import validate_required_fields
from app.services.prediction_service import generate_wait_prediction, refresh_queue_predictions
from app.services.queue_service import update_doctor_queue_positions

appointments_bp = Blueprint("appointments", __name__, url_prefix="/api/appointments")


@appointments_bp.route("/", methods=["GET"])
@require_auth
def get_appointments_list():
    user = get_current_user()

    if user.role == UserRole.PATIENT:
        if not user.patient_profile:
            return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Patient profile not found."}}), 404
        appts = Appointment.query.filter_by(patient_id=user.patient_profile.id).order_by(Appointment.appointment_date.desc()).all()

    elif user.role == UserRole.DOCTOR:
        if not user.doctor_profile:
            return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor profile not found."}}), 404
        appts = Appointment.query.filter_by(doctor_id=user.doctor_profile.id).order_by(Appointment.appointment_date.desc()).all()

    else:  # ADMIN
        appts = Appointment.query.order_by(Appointment.appointment_date.desc()).all()

    return jsonify({"success": True, "data": [a.to_dict() for a in appts], "message": "Appointments list retrieved."}), 200


@appointments_bp.route("/", methods=["POST"])
@require_auth
def create_appointment():
    user = get_current_user()
    patient = user.patient_profile
    if not patient and user.role != UserRole.ADMIN:
        return jsonify({"success": False, "error": {"code": "FORBIDDEN", "message": "Only patients or admins can book appointments."}}), 403

    if not patient and user.role == UserRole.ADMIN:
        patient = Patient.query.first()

    data = request.get_json() or {}
    is_valid, err_msg = validate_required_fields(data, ["doctor_id", "department_id", "appointment_date", "appointment_time"])
    if not is_valid:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": err_msg}}), 400

    doctor_id = int(data["doctor_id"])
    department_id = int(data["department_id"])

    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor not found."}}), 404

    department = db.session.get(Department, department_id)
    if not department:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Department not found."}}), 404

    if doctor.department_id != department.id:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": f"Doctor {doctor.user.name} does not belong to {department.name} department."}}), 400

    try:
        appt_date = datetime.strptime(data["appointment_date"], "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": "Invalid date format. Use YYYY-MM-DD."}}), 400

    if appt_date < date.today():
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": "Appointment date cannot be in the past."}}), 400

    # Conflicting appointment check for patient
    existing_conflicting = Appointment.query.filter_by(
        patient_id=patient.id,
        appointment_date=appt_date,
        appointment_time=data["appointment_time"],
        status=AppointmentStatus.BOOKED
    ).first()

    if existing_conflicting:
        return jsonify({"success": False, "error": {"code": "CONFLICT", "message": "Patient already has a booked appointment at this time."}}), 409

    # Generate Unique Contextual Token Number
    existing_count = Appointment.query.filter_by(doctor_id=doctor.id, appointment_date=appt_date).count()
    dept_prefix = department.name[:3].upper()
    token = f"{dept_prefix}-{existing_count + 1:03d}"

    appt = Appointment(
        patient_id=patient.id,
        doctor_id=doctor.id,
        department_id=department.id,
        appointment_date=appt_date,
        appointment_time=data["appointment_time"],
        appointment_type=data.get("appointment_type", AppointmentType.NEW),
        token_number=token,
        status=AppointmentStatus.BOOKED,
        is_walk_in=bool(data.get("is_walk_in", False))
    )
    db.session.add(appt)
    db.session.flush()

    # Create QueueEntry
    waiting_count = QueueEntry.query.filter_by(doctor_id=doctor.id, queue_status=QueueStatus.WAITING).count()
    queue_entry = QueueEntry(
        appointment_id=appt.id,
        doctor_id=doctor.id,
        queue_position=waiting_count + 1,
        patients_ahead=waiting_count,
        queue_status=QueueStatus.WAITING,
        estimated_wait_minutes=float(waiting_count * doctor.average_consultation_time),
        prediction_confidence=0.85,
        queue_speed=QueueSpeed.NORMAL
    )
    db.session.add(queue_entry)
    db.session.flush()

    # Generate initial prediction via ML Ensemble Service
    pred_res = None
    try:
        pred_res = generate_wait_prediction(appt.id, patients_ahead=waiting_count)
    except Exception:
        pass

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Appointment created successfully.",
        "data": {
            "appointment": appt.to_dict(),
            "queue_entry": queue_entry.to_dict(),
            "prediction": pred_res
        }
    }), 201


@appointments_bp.route("/<int:appointment_id>", methods=["GET"])
@require_auth
def get_appointment(appointment_id):
    appt = db.session.get(Appointment, appointment_id)
    if not appt:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Appointment not found."}}), 404

    user = get_current_user()
    if user.role == UserRole.PATIENT and appt.patient.user_id != user.id:
        return jsonify({"success": False, "error": {"code": "FORBIDDEN", "message": "Access denied."}}), 403

    return jsonify({"success": True, "data": appt.to_dict(), "message": "Appointment retrieved."}), 200


@appointments_bp.route("/<int:appointment_id>/cancel", methods=["PUT"])
@require_auth
def cancel_appointment(appointment_id):
    appt = db.session.get(Appointment, appointment_id)
    if not appt:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Appointment not found."}}), 404

    user = get_current_user()
    if user.role == UserRole.PATIENT and appt.patient.user_id != user.id:
        return jsonify({"success": False, "error": {"code": "FORBIDDEN", "message": "Access denied."}}), 403

    if appt.status in [AppointmentStatus.IN_CONSULTATION, AppointmentStatus.COMPLETED, AppointmentStatus.CANCELLED, AppointmentStatus.NO_SHOW]:
        return jsonify({"success": False, "error": {"code": "CANCELLATION_NOT_ALLOWED", "message": "Cancellation is no longer available for this appointment."}}), 400

    cutoff_minutes = current_app.config.get("CANCELLATION_CUTOFF_MINUTES", 30)

    try:
        time_str = appt.appointment_time.strip()
        time_obj = datetime.strptime(time_str, "%I:%M %p").time()
        scheduled_dt = datetime.combine(appt.appointment_date, time_obj)
        now_dt = datetime.now()

        if appt.appointment_date < date.today() or (appt.appointment_date == date.today() and (scheduled_dt - now_dt).total_seconds() / 60.0 < cutoff_minutes):
            return jsonify({"success": False, "error": {"code": "CANCELLATION_CUTOFF_EXCEEDED", "message": "Cancellation is no longer available for this appointment."}}), 400
    except Exception:
        if appt.appointment_date < date.today():
            return jsonify({"success": False, "error": {"code": "CANCELLATION_CUTOFF_EXCEEDED", "message": "Cancellation is no longer available for this appointment."}}), 400

    doctor_id = appt.doctor_id
    appt.status = AppointmentStatus.CANCELLED
    appt.cancelled_at = datetime.utcnow()

    queue_entry = QueueEntry.query.filter_by(appointment_id=appt.id).first()
    if queue_entry:
        db.session.delete(queue_entry)

    patient_user = appt.patient.user if appt.patient else None
    if patient_user:
        doc_name = appt.doctor.user.name if appt.doctor and appt.doctor.user else "your doctor"
        notif = Notification(
            user_id=patient_user.id,
            title="Appointment Cancelled",
            message=f"Your appointment with {doc_name} has been cancelled successfully.",
            notification_type=NotificationType.SYSTEM_ALERT
        )
        db.session.add(notif)

    db.session.commit()

    if doctor_id:
        try:
            update_doctor_queue_positions(doctor_id)
            refresh_queue_predictions(doctor_id)
        except Exception:
            pass

    return jsonify({
        "success": True,
        "message": "Appointment cancelled successfully",
        "appointment_id": appt.id,
        "status": AppointmentStatus.CANCELLED,
        "data": appt.to_dict()
    }), 200
