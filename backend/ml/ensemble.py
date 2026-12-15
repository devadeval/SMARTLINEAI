"""
SmartLine AI — Dynamic Ensemble Prediction Engine
backend/ml/ensemble.py

Multi-model fusion engine combining XGBoost, Meta Prophet, LSTM Doctor Sequence Model,
Custom Context Engine, and No-Show Classifier into a unified OPD queue waiting time prediction.
"""

import os
import numpy as np
import pandas as pd

from xgboost_model import predict_wait_time as predict_xgboost, load_model as load_xgboost
from prophet_model import predict_time_context as predict_prophet, load_model as load_prophet
from lstm_model import predict_next_consultation as predict_lstm, load_model as load_lstm
from context_engine import ContextEngine
from no_show_model import predict_no_show_probability, load_model as load_no_show


# --- DYNAMIC SCENARIO WEIGHTS CONFIGURATION ---
SCENARIO_WEIGHTS = {
    "NORMAL_STABLE": {
        "xgboost": 0.45,
        "prophet": 0.20,
        "lstm": 0.25,
        "context": 0.10
    },
    "MONDAY_PEAK": {
        "xgboost": 0.30,
        "prophet": 0.40,
        "lstm": 0.15,
        "context": 0.15
    },
    "DOCTOR_VARIANCE": {
        "xgboost": 0.20,
        "prophet": 0.10,
        "lstm": 0.45,
        "context": 0.25
    },
    "EMERGENCY": {
        "xgboost": 0.10,
        "prophet": 0.10,
        "lstm": 0.20,
        "context": 0.60
    },
    "FIRST_HOUR": {
        "xgboost": 0.25,
        "prophet": 0.45,
        "lstm": 0.10,
        "context": 0.20
    },
    "WALK_IN_SURGE": {
        "xgboost": 0.15,
        "prophet": 0.15,
        "lstm": 0.10,
        "context": 0.60
    },
    "RAINY_DAY": {
        "xgboost": 0.25,
        "prophet": 0.30,
        "lstm": 0.15,
        "context": 0.30
    },
    "POST_FESTIVAL": {
        "xgboost": 0.30,
        "prophet": 0.40,
        "lstm": 0.10,
        "context": 0.20
    }
}


class SmartLineEnsemble:
    """
    Dynamic Ensemble Manager for SmartLine AI.
    Loads saved model artifacts and performs multi-model fusion.
    """

    def __init__(self, model_dir: str = None, scenario_weights: dict = None):
        if model_dir is None or not os.path.exists(model_dir):
            default_dir = os.path.join("backend", "ml", "models")
            if not os.path.exists(default_dir):
                alt_dir = os.path.join(os.path.dirname(__file__), "models")
                if os.path.exists(alt_dir):
                    default_dir = alt_dir
            model_dir = default_dir
        self.model_dir = model_dir
        self.scenario_weights = scenario_weights if scenario_weights else SCENARIO_WEIGHTS.copy()
        self.context_engine = ContextEngine()

        self.models_loaded = False
        self.xgb_model = None
        self.xgb_preprocessor = None
        self.prophet_model = None
        self.lstm_model = None
        self.lstm_scaler = None
        self.no_show_model = None
        self.no_show_preprocessor = None

    def load_all_models(self):
        """
        Loads all serialized models from disk.
        """
        if self.models_loaded:
            return

        # 1. Load XGBoost
        xgb_path = os.path.join(self.model_dir, "xgboost_wait_model.pkl")
        xgb_prep_path = os.path.join(self.model_dir, "xgboost_preprocessor.pkl")
        self.xgb_model, self.xgb_preprocessor = load_xgboost(xgb_path, xgb_prep_path)

        # 2. Load Prophet
        prophet_path = os.path.join(self.model_dir, "prophet_wait_model.pkl")
        self.prophet_model = load_prophet(prophet_path)

        # 3. Load LSTM
        lstm_path = os.path.join(self.model_dir, "lstm_doctor_model.pkl")
        lstm_scaler_path = os.path.join(self.model_dir, "lstm_scaler.pkl")
        self.lstm_model, self.lstm_scaler = load_lstm(lstm_path, lstm_scaler_path)

        # 4. Load No-Show Classifier
        no_show_path = os.path.join(self.model_dir, "no_show_model.pkl")
        no_show_prep_path = os.path.join(self.model_dir, "no_show_preprocessor.pkl")
        self.no_show_model, self.no_show_preprocessor = load_no_show(no_show_path, no_show_prep_path)

        self.models_loaded = True

    def generate_individual_predictions(self, patient_context: dict) -> dict:
        """
        Calls sub-model prediction functions to gather individual signals.
        """
        self.load_all_models()

        # 1. XGBoost Prediction
        xgb_res = predict_xgboost(patient_context, model=self.xgb_model, preprocessor=self.xgb_preprocessor)
        p_xgb = float(xgb_res["predicted_wait_minutes"])

        # 2. Prophet Prediction
        target_dt = patient_context.get("appointment_date", "2026-01-10") + " " + patient_context.get("check_in_time", "10:00")
        prophet_res = predict_prophet(
            datetime_value=target_dt,
            peak_hour=patient_context.get("peak_hour"),
            holiday_season=patient_context.get("holiday_season"),
            weather_condition=patient_context.get("weather_condition"),
            model=self.prophet_model
        )
        p_prophet = float(prophet_res["predicted_wait_minutes"])

        # 3. LSTM Prediction & Conversion
        doc_name = patient_context.get("doctor_name", "Dr. Dinesh Kumar")
        lstm_res = predict_lstm(
            doctor_name=doc_name,
            model=self.lstm_model,
            scaler=self.lstm_scaler
        )
        p_lstm_raw = float(lstm_res.get("predicted_consultation_minutes", 7.5))

        # --- LSTM CONVERSION LOGIC ---
        # Convert consultation duration into queue waiting time:
        # P_lstm_wait = patients_ahead * P_lstm_raw * doctor_pace_multiplier
        patients_ahead = int(patient_context.get("patients_ahead", 3))

        doc_state_info = self.context_engine.calculate_doctor_state(patient_context.get("doctor_state", "In Rhythm"))
        doc_multiplier = doc_state_info["multiplier"]

        p_lstm_wait = max(0.0, round(patients_ahead * p_lstm_raw * (1.0 + doc_multiplier), 1))

        # 4. Context Engine Result
        context_res = self.context_engine.process_context(patient_context)
        p_context_adj = float(context_res["context_adjustment_minutes"])
        scenario = context_res["scenario"]

        # 5. No-Show Risk Classifier
        no_show_res = predict_no_show_probability(patient_context, model=self.no_show_model, preprocessor=self.no_show_preprocessor)

        return {
            "p_xgb": p_xgb,
            "p_prophet": p_prophet,
            "p_lstm_raw": p_lstm_raw,
            "p_lstm_wait": p_lstm_wait,
            "p_context_adj": p_context_adj,
            "scenario": scenario,
            "context_result": context_res,
            "no_show_result": no_show_res
        }

    def calculate_confidence(self, p_xgb: float, p_prophet: float, p_lstm_wait: float) -> dict:
        """
        Computes model agreement standard deviation and ensemble_confidence_score.
        """
        preds = [p_xgb, p_prophet, p_lstm_wait]
        std_dev = float(np.std(preds))

        # High agreement (std < 2.0) -> high confidence (~90-95%)
        # Disagreement (std > 5.0) -> lower confidence (~70-80%)
        conf_val = float(np.clip(0.95 - (std_dev * 0.035), 0.60, 0.98))
        conf_pct = f"{int(round(conf_val * 100))}%"

        return {
            "ensemble_confidence_score": round(conf_val, 2),
            "confidence_percentage": conf_pct,
            "model_disagreement_std": round(std_dev, 2)
        }

    def calculate_prediction_interval(self, final_pred: float, conf_val: float, std_dev: float) -> dict:
        """
        Calculates dynamic uncertainty range based on model validation errors and disagreement.
        """
        margin = round(2.5 + (1.0 - conf_val) * 3.5 + (std_dev * 0.25), 1)
        lower = max(0.0, round(final_pred - margin, 1))
        upper = round(final_pred + margin, 1)

        return {
            "lower_bound_minutes": lower,
            "upper_bound_minutes": upper,
            "margin_minutes": margin
        }

    def predict_patient_wait_time(self, patient_context: dict) -> dict:
        """
        Master API Function.
        Executes ensemble prediction pipeline and returns structured prediction payload.
        """
        sub_preds = self.generate_individual_predictions(patient_context)

        scenario = sub_preds["scenario"]
        weights = self.scenario_weights.get(scenario, self.scenario_weights["NORMAL_STABLE"])

        w_xgb = weights["xgboost"]
        w_prophet = weights["prophet"]
        w_lstm = weights["lstm"]
        w_context = weights["context"]

        p_xgb = sub_preds["p_xgb"]
        p_prophet = sub_preds["p_prophet"]
        p_lstm_wait = sub_preds["p_lstm_wait"]
        p_context_adj = sub_preds["p_context_adj"]

        # Weighted combination formula
        weighted_base = (w_xgb * p_xgb) + (w_prophet * p_prophet) + (w_lstm * p_lstm_wait)
        final_prediction = max(0.0, round(weighted_base + (w_context * p_context_adj), 1))

        # Confidence & Interval calculation
        conf_info = self.calculate_confidence(p_xgb, p_prophet, p_lstm_wait)
        interval_info = self.calculate_prediction_interval(
            final_prediction,
            conf_info["ensemble_confidence_score"],
            conf_info["model_disagreement_std"]
        )

        context_res = sub_preds["context_result"]
        no_show_res = sub_preds["no_show_result"]

        return {
            "final_prediction_minutes": final_prediction,
            "lower_bound_minutes": interval_info["lower_bound_minutes"],
            "upper_bound_minutes": interval_info["upper_bound_minutes"],
            "ensemble_confidence_score": conf_info["ensemble_confidence_score"],
            "confidence_percentage": conf_info["confidence_percentage"],
            "scenario": scenario,
            "queue_speed": context_res["queue_velocity"],
            "recommendation": context_res["recommendation"],
            "no_show_probability": no_show_res["no_show_probability"],
            "no_show_risk_level": no_show_res["risk_level"],
            "weights": weights,
            "individual_predictions": {
                "xgboost_minutes": round(p_xgb, 1),
                "prophet_minutes": round(p_prophet, 1),
                "lstm_consultation_minutes": round(sub_preds["p_lstm_raw"], 1),
                "lstm_converted_wait_minutes": round(p_lstm_wait, 1),
                "context_adjustment_minutes": round(p_context_adj, 1)
            },
            "model_disagreement_std": conf_info["model_disagreement_std"]
        }


# Global instance and module-level alias function
_ensemble_instance = SmartLineEnsemble()

def predict_patient_wait_time(patient_context: dict) -> dict:
    """
    Module-level function for predicting patient OPD wait time using SmartLine AI Ensemble.
    """
    return _ensemble_instance.predict_patient_wait_time(patient_context)
