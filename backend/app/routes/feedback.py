"""
Feedback Blueprint — backend/app/routes/feedback.py
"""

from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.feedback import Feedback
from app.models.appointment import Appointment, AppointmentStatus
from app.utils.decorators import require_auth, require_patient, get_current_user
from app.utils.validators import validate_required_fields

feedback_bp = Blueprint("feedback", __name__, url_prefix="/api/feedback")


@feedback_bp.route("/", methods=["POST"])
@require_patient
def submit_feedback():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"success": False, "error": {"code": "FORBIDDEN", "message": "Only patients can submit feedback."}}), 403

    data = request.get_json() or {}
    is_valid, err_msg = validate_required_fields(data, ["appointment_id", "rating"])
    if not is_valid:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": err_msg}}), 400

    appt = db.session.get(Appointment, int(data["appointment_id"]))
    if not appt:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Appointment not found."}}), 404

    if appt.patient_id != patient.id:
        return jsonify({"success": False, "error": {"code": "FORBIDDEN", "message": "Feedback allowed only for own appointments."}}), 403

    if appt.status != AppointmentStatus.COMPLETED:
        return jsonify({"success": False, "error": {"code": "INVALID_STATE", "message": "Feedback allowed ONLY for completed appointments."}}), 400

    rating = int(data["rating"])
    if rating < 1 or rating > 5:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": "Rating must be between 1 and 5."}}), 400

    existing = Feedback.query.filter_by(appointment_id=appt.id).first()
    if existing:
        return jsonify({"success": False, "error": {"code": "DUPLICATE_ERROR", "message": "Feedback already submitted for this appointment."}}), 409

    fb = Feedback(
        appointment_id=appt.id,
        patient_id=patient.id,
        rating=rating,
        comment=data.get("comment", "")
    )
    db.session.add(fb)
    db.session.commit()

    return jsonify({"success": True, "data": fb.to_dict(), "message": "Feedback submitted successfully."}), 201


@feedback_bp.route("/my", methods=["GET"])
@require_patient
def get_my_feedback():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Patient profile not found."}}), 404

    feedbacks = Feedback.query.filter_by(patient_id=patient.id).order_by(Feedback.created_at.desc()).all()
    return jsonify({"success": True, "data": [f.to_dict() for f in feedbacks], "message": "Patient feedback history retrieved."}), 200
