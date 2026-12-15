"""
SmartLine AI — Custom Context Engine
backend/ml/context_engine.py

Operational intelligence and rule-based context adjustment layer for SmartLine AI.
Adjusts queue prediction estimates based on real-time hospital conditions, queue velocity,
doctor states, emergency events, walk-in surges, no-show risks, and bottleneck alerts.
"""

import json
import numpy as np
from datetime import datetime


# --- DEFAULT CONFIGURATION DICTIONARY ---
DEFAULT_CONFIG = {
    # Velocity thresholds (minutes per patient)
    "velocity_thresholds": {
        "fast_upper_limit": 5.0,     # < 5.0 min/patient -> FAST
        "normal_upper_limit": 8.0,   # 5.0 - 8.0 min/patient -> NORMAL
                                     # > 8.0 min/patient -> SLOW
    },
    
    # Velocity adjustment minutes added/subtracted
    "velocity_adjustments": {
        "FAST": -2.0,
        "NORMAL": 0.0,
        "SLOW": 3.5
    },

    # Doctor state percentage multipliers (operational heuristics)
    "doctor_state_multipliers": {
        "Fresh": -0.10,                  # -10% faster
        "In Rhythm": 0.00,               # Baseline pace
        "Slight Fatigue": 0.08,          # +8% slower
        "Post Break": -0.05,             # -5% refreshed pace
        "Extended Consultation": 0.50,   # +50% slower due to complex case
        "Rushing": -0.15,                # -15% faster
        "Distracted": 0.20,              # +20% slower
        "End of Day": 0.12,              # +12% slower
        "Emergency": 0.30                # +30% slower
    },

    # Emergency delay adjustment
    "emergency_delay_minutes": 10.0,

    # No-show risk scoring weights & thresholds
    "no_show_risk_weights": {
        "is_walk_in": 15,
        "holiday_season": 10,
        "rain_weather": 20,
        "appointment_type_new": 10,
        "monday_bonus": 10,
        "high_patients_ahead": 15,    # > 8 patients ahead
        "minutes_late_per_min": 1.5   # +1.5 points per min late
    },
    
    "no_show_risk_categories": {
        "low_max": 30,          # 0 - 30 -> Low
        "medium_max": 50,       # 30 - 50 -> Medium
        "high_max": 70          # 50 - 70 -> High, > 70 -> Very High
    },

    # Walk-in surge threshold
    "walk_in_surge_count": 5
}


class ContextEngine:
    """
    SmartLine AI Rule-Based Operational Context Engine.
    Combines real-time hospital indicators to refine base ML predictions.
    """

    def __init__(self, config: dict = None):
        self.config = config if config else DEFAULT_CONFIG.copy()

    def calculate_queue_velocity(self, completed_patients: int, duration_minutes: float) -> dict:
        """
        Calculates queue velocity and minutes per patient.
        Tiers: FAST (<5 min/pt), NORMAL (5-8 min/pt), SLOW (>8 min/pt).
        """
        if completed_patients <= 0 or duration_minutes <= 0:
            return {
                "velocity_category": "NORMAL",
                "minutes_per_patient": 6.0,
                "adjustment_minutes": 0.0
            }

        min_per_pt = round(duration_minutes / completed_patients, 1)

        fast_limit = self.config["velocity_thresholds"]["fast_upper_limit"]
        normal_limit = self.config["velocity_thresholds"]["normal_upper_limit"]

        if min_per_pt < fast_limit:
            cat = "FAST"
        elif min_per_pt <= normal_limit:
            cat = "NORMAL"
        else:
            cat = "SLOW"

        adj = self.config["velocity_adjustments"].get(cat, 0.0)

        return {
            "velocity_category": cat,
            "minutes_per_patient": min_per_pt,
            "adjustment_minutes": adj
        }

    def calculate_doctor_state(self, doctor_state: str) -> dict:
        """
        Calculates operational doctor state pace multiplier.
        """
        multipliers = self.config["doctor_state_multipliers"]
        # Normalize casing lookup
        lookup_map = {k.lower(): (k, v) for k, v in multipliers.items()}
        
        normalized_key = str(doctor_state).strip().lower()
        if normalized_key in lookup_map:
            canonical_name, multiplier = lookup_map[normalized_key]
        else:
            canonical_name = "In Rhythm"
            multiplier = 0.00

        return {
            "doctor_state": canonical_name,
            "multiplier": multiplier,
            "percentage_change": f"{int(multiplier * 100):+d}%"
        }

    def handle_emergency(self, emergency_active: bool, base_delay: float = None) -> dict:
        """
        Handles emergency queue disruption events.
        """
        if not emergency_active:
            return {
                "emergency": False,
                "queue_frozen": False,
                "additional_delay_minutes": 0.0,
                "queue_status": "NORMAL"
            }

        delay = base_delay if base_delay is not None else self.config["emergency_delay_minutes"]

        return {
            "emergency": True,
            "queue_frozen": True,
            "additional_delay_minutes": delay,
            "queue_status": "DISRUPTED",
            "alert_message": "EMERGENCY IN PROGRESS — Normal queue progression frozen."
        }

    def evaluate_walk_in_absorption(
        self,
        current_walk_ins: int,
        existing_queue: int,
        doctor_capacity_per_hour: float = 6.0,
        remaining_opd_hours: float = 3.0
    ) -> dict:
        """
        Evaluates whether new walk-ins can be absorbed into current OPD session.
        """
        total_patients = existing_queue + current_walk_ins
        total_capacity = doctor_capacity_per_hour * remaining_opd_hours
        capacity_delta = total_capacity - total_patients

        surge_threshold = self.config["walk_in_surge_count"]
        is_surge = current_walk_ins >= surge_threshold

        if capacity_delta >= 0:
            decision = "ACCEPTED"
            impact_delay = round(current_walk_ins * (60.0 / doctor_capacity_per_hour), 1)
        else:
            decision = "REDIRECT_REVIEW"
            impact_delay = round(abs(capacity_delta) * (60.0 / doctor_capacity_per_hour), 1)

        return {
            "current_walk_ins": current_walk_ins,
            "walk_in_surge": is_surge,
            "decision": decision,
            "expected_delay_impact_minutes": impact_delay,
            "remaining_capacity_patients": max(0, int(capacity_delta))
        }

    def calculate_no_show_risk(self, inputs: dict) -> dict:
        """
        Computes 0–100 operational no-show risk score and category.
        """
        weights = self.config["no_show_risk_weights"]
        score = 0.0

        if inputs.get("is_walk_in", False):
            score += weights["is_walk_in"]
        if inputs.get("holiday_season", False):
            score += weights["holiday_season"]

        weather = str(inputs.get("weather_condition", "")).lower()
        if weather == "rain":
            score += weights["rain_weather"]

        app_type = str(inputs.get("appointment_type", "")).lower()
        if app_type == "new":
            score += weights["appointment_type_new"]

        day = str(inputs.get("appointment_day", "")).lower()
        if day == "monday":
            score += weights["monday_bonus"]

        patients_ahead = inputs.get("patients_ahead", 0)
        if patients_ahead > 8:
            score += weights["high_patients_ahead"]

        minutes_late = inputs.get("minutes_late", 0)
        if minutes_late > 0:
            score += minutes_late * weights["minutes_late_per_min"]

        # Clamp 0 - 100
        score = float(np.clip(round(score, 1), 0.0, 100.0))

        cats = self.config["no_show_risk_categories"]
        if score <= cats["low_max"]:
            category = "Low"
        elif score <= cats["medium_max"]:
            category = "Medium"
        elif score <= cats["high_max"]:
            category = "High"
        else:
            category = "Very High"

        return {
            "no_show_risk_score": score,
            "risk_category": category
        }

    def detect_bottleneck(
        self,
        doctor_wait_minutes: float = None,
        department_queue_length: int = None,
        doctor_name: str = "OPD Doctor",
        department: str = "General OPD"
    ) -> dict:
        """
        Detects operational bottlenecks (unusually high wait time or queue surge).
        """
        is_bottleneck = False
        reason = "Normal queue flow"
        severity = "Low"
        suggested_action = "Maintain standard patient monitoring."

        if doctor_wait_minutes is not None and doctor_wait_minutes >= 25.0:
            is_bottleneck = True
            reason = f"High doctor wait time ({doctor_wait_minutes} mins)"
            severity = "High"
            suggested_action = "Review patient redistribution to available doctors."
        elif department_queue_length is not None and department_queue_length >= 15:
            is_bottleneck = True
            reason = f"Department queue surge ({department_queue_length} patients waiting)"
            severity = "Medium"
            suggested_action = "Open overflow consultation counter if available."

        return {
            "bottleneck_detected": is_bottleneck,
            "doctor": doctor_name,
            "department": department,
            "reason": reason,
            "severity": severity,
            "suggested_action": suggested_action
        }

    def detect_scenario(self, inputs: dict) -> str:
        """
        Classifies operational context into 1 of 8 dynamic scenarios.
        """
        if inputs.get("emergency", False):
            return "EMERGENCY"

        walk_ins = inputs.get("is_walk_in", False) or inputs.get("current_walk_ins", 0) >= 5
        if inputs.get("current_walk_ins", 0) >= 5:
            return "WALK_IN_SURGE"

        weather = str(inputs.get("weather_condition", "")).lower()
        if weather == "rain":
            return "RAINY_DAY"

        if inputs.get("holiday_season", False):
            return "POST_FESTIVAL"

        day = str(inputs.get("appointment_day", "")).lower()
        peak = inputs.get("peak_hour", False)
        if day == "monday" and peak:
            return "MONDAY_PEAK"

        # First hour check (e.g. 08:00 - 09:30)
        check_in = str(inputs.get("check_in_time", "10:00"))
        try:
            hour = int(check_in.split(":")[0])
            if hour <= 9:
                return "FIRST_HOUR"
        except (ValueError, IndexError):
            pass

        doc_state = str(inputs.get("doctor_state", "")).lower()
        if doc_state in ["extended consultation", "post break", "rushing", "distracted", "end of day"]:
            return "DOCTOR_VARIANCE"

        return "NORMAL_STABLE"

    def calculate_context_adjustment(self, base_prediction: float, inputs: dict) -> dict:
        """
        Calculates context time adjustment in minutes based on real-time inputs.
        """
        total_adj_minutes = 0.0

        # Velocity adjustment
        vel_res = self.calculate_queue_velocity(
            inputs.get("completed_patients_30m", 0),
            inputs.get("duration_minutes_30m", 30.0)
        )
        total_adj_minutes += vel_res["adjustment_minutes"]

        # Doctor state multiplier
        doc_res = self.calculate_doctor_state(inputs.get("doctor_state", "In Rhythm"))
        doc_multiplier = doc_res["multiplier"]
        total_adj_minutes += base_prediction * doc_multiplier

        # Emergency adjustment
        em_res = self.handle_emergency(inputs.get("emergency", False))
        total_adj_minutes += em_res["additional_delay_minutes"]

        # Walk-in impact
        if inputs.get("current_walk_ins", 0) >= 5:
            total_adj_minutes += 3.0

        # Weather adjustment
        if str(inputs.get("weather_condition", "")).lower() == "rain":
            total_adj_minutes += 2.0

        total_adj_minutes = round(total_adj_minutes, 1)
        final_prediction = max(0.0, round(base_prediction + total_adj_minutes, 1))

        return {
            "base_prediction_minutes": round(base_prediction, 1),
            "context_adjustment_minutes": total_adj_minutes,
            "final_adjusted_prediction_minutes": final_prediction
        }

    def generate_recommendation(self, scenario: str, bottleneck_res: dict) -> str:
        """
        Generates human-readable operational recommendations.
        """
        if scenario == "EMERGENCY":
            return "CRITICAL ALERT: Emergency in progress. Freeze non-urgent queue calls."
        elif scenario == "WALK_IN_SURGE":
            return "HIGH SURGE: Walk-in spike detected. Allocate floating triage staff."
        elif scenario == "RAINY_DAY":
            return "WEATHER ALERT: Rain disruption. Expect patient arrival delays and higher no-show risk."
        elif scenario == "MONDAY_PEAK":
            return "PEAK HOURS: Monday morning rush. Expedite token verification."
        elif bottleneck_res.get("bottleneck_detected", False):
            return f"BOTTLENECK: {bottleneck_res['suggested_action']}"
        else:
            return "STABLE: Queue operating within normal parameters."

    def process_context(self, context_inputs: dict) -> dict:
        """
        Master execution function processing all modules and returning structured payload.
        """
        base_pred = float(context_inputs.get("base_prediction", 15.0))

        vel = self.calculate_queue_velocity(
            context_inputs.get("completed_patients_30m", 0),
            context_inputs.get("duration_minutes_30m", 30.0)
        )

        doc = self.calculate_doctor_state(context_inputs.get("doctor_state", "In Rhythm"))

        em = self.handle_emergency(context_inputs.get("emergency", False))

        walk = self.evaluate_walk_in_absorption(
            context_inputs.get("current_walk_ins", 0),
            context_inputs.get("patients_ahead", 5)
        )

        no_show = self.calculate_no_show_risk(context_inputs)

        bottleneck = self.detect_bottleneck(
            doctor_wait_minutes=context_inputs.get("doctor_wait_minutes", base_pred),
            department_queue_length=context_inputs.get("patients_ahead", 5),
            doctor_name=context_inputs.get("doctor_name", "OPD Doctor"),
            department=context_inputs.get("department", "General Medicine")
        )

        scenario = self.detect_scenario(context_inputs)

        adj = self.calculate_context_adjustment(base_pred, context_inputs)

        recommendation = self.generate_recommendation(scenario, bottleneck)

        return {
            "queue_velocity": vel["velocity_category"],
            "minutes_per_patient": vel["minutes_per_patient"],
            "doctor_state": doc["doctor_state"],
            "doctor_pace_multiplier": doc["percentage_change"],
            "emergency": em["emergency"],
            "queue_status": em["queue_status"],
            "walk_in_surge": walk["walk_in_surge"],
            "walk_in_decision": walk["decision"],
            "bottleneck_detected": bottleneck["bottleneck_detected"],
            "bottleneck_severity": bottleneck["severity"],
            "no_show_risk_score": no_show["no_show_risk_score"],
            "no_show_risk_category": no_show["risk_category"],
            "base_prediction_minutes": adj["base_prediction_minutes"],
            "context_adjustment_minutes": adj["context_adjustment_minutes"],
            "final_adjusted_prediction_minutes": adj["final_adjusted_prediction_minutes"],
            "scenario": scenario,
            "recommendation": recommendation
        }
