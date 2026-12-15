"""
Prediction Service — backend/app/services/prediction_service.py

Service boundary interfacing Flask with the SmartLine AI ML Dynamic Ensemble Engine
(xgboost, prophet, lstm, context engine, no-show classifier).
Does NOT retrain or alter ML models. Provides graceful model fallback handling.
"""

import sys
import os

# Ensure backend/ml is importable
ml_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ml"))
if ml_dir not in sys.path:
    sys.path.insert(0, ml_dir)

from ensemble import predict_patient_wait_time as ensemble_predict
from no_show_model import predict_no_show_probability as noshow_predict
from app.extensions import db
from app.models.prediction import PredictionLog
from app.models.appointment import Appointment
from app.models.queue import QueueEntry, QueueStatus
from app.models.doctor import Doctor


def generate_wait_prediction(appointment_id: int, patients_ahead: int = None, doctor_state: str = "In Rhythm") -> dict:
    """
    Loads context for appointment, executes ML Ensemble prediction with graceful fallback,
    saves prediction log to database, and returns formatted prediction object.
    """
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment:
        raise ValueError(f"Appointment with id {appointment_id} not found.")

    patient = appointment.patient
    doctor = appointment.doctor
    department = appointment.department

    if patients_ahead is None:
        # Calculate patients ahead dynamically from queue_entries
        queue_entry = QueueEntry.query.filter_by(appointment_id=appointment.id).first()
        if queue_entry:
            patients_ahead = queue_entry.patients_ahead
        else:
            patients_ahead = QueueEntry.query.filter_by(
                doctor_id=doctor.id,
                queue_status=QueueStatus.WAITING
            ).count()

    ctx_payload = {
        "age": patient.age if patient else 35,
        "gender": patient.gender if patient else "M",
        "city": patient.city if patient else "Coimbatore",
        "department": department.name if department else "General Medicine",
        "doctor_name": doctor.user.name if doctor and doctor.user else "Dr. Dinesh Kumar",
        "appointment_date": appointment.appointment_date.strftime("%Y-%m-%d") if appointment.appointment_date else "2026-01-15",
        "appointment_day": appointment.appointment_date.strftime("%A") if appointment.appointment_date else "Monday",
        "appointment_time_slot": appointment.appointment_time,
        "appointment_type": appointment.appointment_type,
        "check_in_time": appointment.check_in_time.strftime("%H:%M") if appointment.check_in_time else "09:30",
        "patients_ahead": patients_ahead,
        "completed_patients_30m": 4,
        "duration_minutes_30m": 30.0,
        "doctor_state": doctor_state,
        "emergency": (appointment.appointment_type == "EMERGENCY"),
        "current_walk_ins": 2,
        "is_walk_in": appointment.is_walk_in,
        "holiday_season": False,
        "weather_condition": "Sunny",
        "doctor_experience_years": doctor.experience_years if doctor else 10,
        "doctor_avg_consultation_time": doctor.average_consultation_time if doctor else 7.5,
        "peak_hour": True
    }

    models_available = ["xgboost", "prophet", "lstm", "context_engine"]
    models_failed = []

    # Call Ensemble Engine with Exception Safety
    try:
        ens_res = ensemble_predict(ctx_payload)
    except Exception as e:
        models_failed.append("ensemble_engine")
        # Graceful fallback prediction if ensemble throws exception
        ens_res = {
            "final_prediction_minutes": float(max(5.0, patients_ahead * 7.5)),
            "lower_bound_minutes": float(max(2.0, patients_ahead * 7.5 - 3.0)),
            "upper_bound_minutes": float(patients_ahead * 7.5 + 4.0),
            "ensemble_confidence_score": 0.75,
            "confidence_percentage": "75%",
            "scenario": "FALLBACK_STABLE",
            "queue_speed": "NORMAL",
            "recommendation": "Fallback prediction active. Queue operating normally.",
            "weights": {"xgboost": 0.70, "prophet": 0.0, "lstm": 0.0, "context": 0.30},
            "individual_predictions": {
                "xgboost_minutes": float(patients_ahead * 7.5),
                "prophet_minutes": float(patients_ahead * 7.5),
                "lstm_consultation_minutes": 7.5,
                "lstm_converted_wait_minutes": float(patients_ahead * 7.5),
                "context_adjustment_minutes": 0.0
            }
        }

    weights = ens_res["weights"]
    ind = ens_res["individual_predictions"]

    log_entry = PredictionLog(
        appointment_id=appointment.id,
        xgboost_prediction=ind["xgboost_minutes"],
        prophet_prediction=ind["prophet_minutes"],
        lstm_prediction=ind["lstm_converted_wait_minutes"],
        context_adjustment=ind["context_adjustment_minutes"],
        final_prediction=ens_res["final_prediction_minutes"],
        lower_bound=ens_res["lower_bound_minutes"],
        upper_bound=ens_res["upper_bound_minutes"],
        confidence_score=ens_res["ensemble_confidence_score"],
        scenario=ens_res["scenario"],
        xgboost_weight=weights["xgboost"],
        prophet_weight=weights["prophet"],
        lstm_weight=weights["lstm"],
        context_weight=weights["context"]
    )

    db.session.add(log_entry)
    
    # Also update estimated_wait_minutes in queue_entry if present
    queue_entry = QueueEntry.query.filter_by(appointment_id=appointment.id).first()
    if queue_entry:
        queue_entry.estimated_wait_minutes = ens_res["final_prediction_minutes"]
        queue_entry.prediction_confidence = ens_res["ensemble_confidence_score"]
        queue_entry.queue_speed = ens_res["queue_speed"]

    db.session.commit()

    return {
        "appointment_id": appointment.id,
        "predicted_wait_minutes": ens_res["final_prediction_minutes"],
        "lower_bound_minutes": ens_res["lower_bound_minutes"],
        "upper_bound_minutes": ens_res["upper_bound_minutes"],
        "confidence_score": ens_res["ensemble_confidence_score"],
        "confidence_percentage": ens_res["confidence_percentage"],
        "scenario": ens_res["scenario"],
        "queue_speed": ens_res["queue_speed"],
        "patients_ahead": patients_ahead,
        "recommendation": ens_res["recommendation"],
        "models_available": models_available,
        "models_failed": models_failed,
        "model_breakdown": {
            "xgboost": ind["xgboost_minutes"],
            "prophet": ind["prophet_minutes"],
            "lstm": ind["lstm_converted_wait_minutes"],
            "context_adjustment": ind["context_adjustment_minutes"]
        },
        "weights": weights
    }


def generate_no_show_prediction(appointment_id: int) -> dict:
    """
    Runs experimental No-Show risk classifier for an appointment.
    Includes disclaimer per project rules.
    """
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment:
        return {"risk_available": False, "reason": "Appointment not found."}

    patient = appointment.patient
    doctor = appointment.doctor

    ctx_payload = {
        "age": patient.age if patient else 35,
        "gender": patient.gender if patient else "M",
        "city": patient.city if patient else "Coimbatore",
        "department": doctor.department.name if doctor and doctor.department else "General Medicine",
        "doctor_name": doctor.user.name if doctor and doctor.user else "Dr. Dinesh Kumar",
        "appointment_date": appointment.appointment_date.strftime("%Y-%m-%d") if appointment.appointment_date else "2026-01-15",
        "appointment_day": appointment.appointment_date.strftime("%A") if appointment.appointment_date else "Monday",
        "appointment_time_slot": appointment.appointment_time,
        "appointment_type": appointment.appointment_type,
        "check_in_time": appointment.check_in_time.strftime("%H:%M") if appointment.check_in_time else "09:30",
        "is_walk_in": appointment.is_walk_in,
        "holiday_season": False,
        "weather_condition": "Sunny",
        "doctor_experience_years": doctor.experience_years if doctor else 10,
        "peak_hour": True
    }

    try:
        res = noshow_predict(ctx_payload)
        return {
            "risk_available": True,
            "risk_level": res["risk_level"].upper(),
            "probability": res["no_show_probability"],
            "disclaimer": "Experimental prediction based on limited historical data."
        }
    except Exception:
        return {
            "risk_available": False,
            "disclaimer": "Experimental prediction based on limited historical data."
        }


def refresh_queue_predictions(doctor_id: int) -> int:
    """
    Recalculates predictions for all active waiting patients of a doctor.
    Triggered on key queue events (check-in, patient call, completion).
    """
    waiting_entries = QueueEntry.query.filter_by(
        doctor_id=doctor_id,
        queue_status=QueueStatus.WAITING
    ).order_by(QueueEntry.queue_position.asc()).all()

    refreshed_count = 0
    for entry in waiting_entries:
        try:
            generate_wait_prediction(entry.appointment_id, patients_ahead=entry.patients_ahead)
            refreshed_count += 1
        except Exception:
            pass

    return refreshed_count


# Compatibility Alias
generate_appointment_prediction = generate_wait_prediction
