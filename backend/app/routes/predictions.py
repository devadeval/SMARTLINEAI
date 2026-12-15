"""
Predictions Blueprint — backend/app/routes/predictions.py
"""

from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.appointment import Appointment
from app.models.prediction import PredictionLog
from app.utils.decorators import require_auth
from app.services.prediction_service import generate_wait_prediction, generate_no_show_prediction

predictions_bp = Blueprint("predictions", __name__, url_prefix="/api/predictions")


@predictions_bp.route("/<int:appointment_id>", methods=["GET"])
@require_auth
def get_appointment_prediction(appointment_id):
    appt = db.session.get(Appointment, appointment_id)
    if not appt:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Appointment not found."}}), 404

    latest_log = PredictionLog.query.filter_by(appointment_id=appointment_id).order_by(PredictionLog.created_at.desc()).first()
    if not latest_log:
        res = generate_wait_prediction(appointment_id)
        return jsonify({"success": True, "data": res, "message": "Prediction generated."}), 200

    ind_breakdown = {
        "xgboost": latest_log.xgboost_prediction,
        "prophet": latest_log.prophet_prediction,
        "lstm": latest_log.lstm_prediction,
        "context_adjustment": latest_log.context_adjustment
    }

    return jsonify({
        "success": True,
        "data": {
            "appointment_id": appointment_id,
            "predicted_wait_minutes": latest_log.final_prediction,
            "lower_bound_minutes": latest_log.lower_bound,
            "upper_bound_minutes": latest_log.upper_bound,
            "confidence_score": latest_log.confidence_score,
            "scenario": latest_log.scenario,
            "queue_speed": "NORMAL",
            "model_breakdown": ind_breakdown,
            "weights": {
                "xgboost": latest_log.xgboost_weight,
                "prophet": latest_log.prophet_weight,
                "lstm": latest_log.lstm_weight,
                "context": latest_log.context_weight
            }
        },
        "message": "Prediction retrieved."
    }), 200


@predictions_bp.route("/<int:appointment_id>/history", methods=["GET"])
@require_auth
def get_prediction_history(appointment_id):
    appt = db.session.get(Appointment, appointment_id)
    if not appt:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Appointment not found."}}), 404

    logs = PredictionLog.query.filter_by(appointment_id=appointment_id).order_by(PredictionLog.created_at.desc()).all()
    return jsonify({"success": True, "data": [l.to_dict() for l in logs], "message": "Prediction history retrieved."}), 200


@predictions_bp.route("/<int:appointment_id>/refresh", methods=["POST"])
@require_auth
def refresh_appointment_prediction(appointment_id):
    data = request.get_json() or {}
    patients_ahead = data.get("patients_ahead", None)
    doctor_state = data.get("doctor_state", "In Rhythm")

    try:
        res = generate_wait_prediction(appointment_id, patients_ahead=patients_ahead, doctor_state=doctor_state)
        return jsonify({"success": True, "data": res, "message": "Prediction refreshed successfully."}), 200
    except Exception as e:
        return jsonify({"success": False, "error": {"code": "PREDICTION_ERROR", "message": str(e)}}), 400


@predictions_bp.route("/<int:appointment_id>/no-show", methods=["GET"])
@require_auth
def get_no_show_risk(appointment_id):
    res = generate_no_show_prediction(appointment_id)
    return jsonify({"success": True, "data": res, "message": "No-show risk status retrieved."}), 200
