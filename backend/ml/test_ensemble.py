"""
SmartLine AI — Dynamic Ensemble Test Suite
backend/ml/test_ensemble.py

Executes multi-model ensemble predictions across all 8 operational scenarios.
Prints a detailed comparison report comparing individual predictions, scenario weights,
context adjustments, final predictions, confidence scores, and uncertainty ranges.
"""

import os
import json
from ensemble import predict_patient_wait_time, SCENARIO_WEIGHTS


def run_ensemble_tests():
    print("=" * 75)
    print("        SMARTLINE AI — DYNAMIC ENSEMBLE TEST SUITE")
    print("=" * 75)

    test_contexts = [
        {
            "scenario_name": "NORMAL_STABLE",
            "context": {
                "age": 42,
                "gender": "M",
                "city": "Coimbatore",
                "department": "Cardiology",
                "doctor_name": "Dr. Dinesh Kumar",
                "appointment_date": "2026-01-14",
                "appointment_day": "Wednesday",
                "appointment_time_slot": "10:30-11:00",
                "appointment_type": "Follow-up",
                "check_in_time": "10:25",
                "patients_ahead": 3,
                "completed_patients_30m": 5,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "current_walk_ins": 2,
                "is_walk_in": False,
                "holiday_season": False,
                "weather_condition": "Sunny",
                "doctor_experience_years": 12,
                "doctor_avg_consultation_time": 7.5,
                "peak_hour": True
            }
        },
        {
            "scenario_name": "MONDAY_PEAK",
            "context": {
                "age": 35,
                "gender": "F",
                "city": "Chennai",
                "department": "Orthopedics",
                "doctor_name": "Dr. Karthikeyan R",
                "appointment_date": "2026-01-12",
                "appointment_day": "Monday",
                "appointment_time_slot": "09:30-10:00",
                "appointment_type": "New",
                "check_in_time": "09:20",
                "patients_ahead": 6,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "current_walk_ins": 3,
                "is_walk_in": False,
                "holiday_season": False,
                "weather_condition": "Sunny",
                "doctor_experience_years": 15,
                "doctor_avg_consultation_time": 7.8,
                "peak_hour": True
            }
        },
        {
            "scenario_name": "DOCTOR_VARIANCE",
            "context": {
                "age": 50,
                "gender": "M",
                "city": "Madurai",
                "department": "ENT",
                "doctor_name": "Dr. Harini Krishnan",
                "appointment_date": "2026-01-15",
                "appointment_day": "Thursday",
                "appointment_time_slot": "11:00-11:30",
                "appointment_type": "Follow-up",
                "check_in_time": "10:55",
                "patients_ahead": 4,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "Extended Consultation",
                "emergency": False,
                "current_walk_ins": 1,
                "is_walk_in": False,
                "holiday_season": False,
                "weather_condition": "Sunny",
                "doctor_experience_years": 10,
                "doctor_avg_consultation_time": 8.0,
                "peak_hour": True
            }
        },
        {
            "scenario_name": "EMERGENCY",
            "context": {
                "age": 60,
                "gender": "F",
                "city": "Coimbatore",
                "department": "Cardiology",
                "doctor_name": "Dr. Dinesh Kumar",
                "appointment_date": "2026-01-16",
                "appointment_day": "Friday",
                "appointment_time_slot": "11:30-12:00",
                "appointment_type": "New",
                "check_in_time": "11:20",
                "patients_ahead": 5,
                "completed_patients_30m": 2,
                "duration_minutes_30m": 30.0,
                "doctor_state": "Emergency",
                "emergency": True,
                "current_walk_ins": 2,
                "is_walk_in": False,
                "holiday_season": False,
                "weather_condition": "Sunny",
                "doctor_experience_years": 12,
                "doctor_avg_consultation_time": 7.5,
                "peak_hour": False
            }
        },
        {
            "scenario_name": "FIRST_HOUR",
            "context": {
                "age": 29,
                "gender": "M",
                "city": "Trichy",
                "department": "General Medicine",
                "doctor_name": "Dr. Priyadharshini",
                "appointment_date": "2026-01-13",
                "appointment_day": "Tuesday",
                "appointment_time_slot": "09:00-09:30",
                "appointment_type": "New",
                "check_in_time": "08:50",
                "patients_ahead": 2,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "Fresh",
                "emergency": False,
                "current_walk_ins": 1,
                "is_walk_in": False,
                "holiday_season": False,
                "weather_condition": "Sunny",
                "doctor_experience_years": 8,
                "doctor_avg_consultation_time": 8.2,
                "peak_hour": True
            }
        },
        {
            "scenario_name": "WALK_IN_SURGE",
            "context": {
                "age": 38,
                "gender": "F",
                "city": "Salem",
                "department": "Dermatology",
                "doctor_name": "Dr. Sathish Kumar",
                "appointment_date": "2026-01-14",
                "appointment_day": "Wednesday",
                "appointment_time_slot": "10:00-10:30",
                "appointment_type": "Follow-up",
                "check_in_time": "09:55",
                "patients_ahead": 7,
                "completed_patients_30m": 3,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "current_walk_ins": 8,
                "is_walk_in": True,
                "holiday_season": False,
                "weather_condition": "Sunny",
                "doctor_experience_years": 11,
                "doctor_avg_consultation_time": 7.9,
                "peak_hour": True
            }
        },
        {
            "scenario_name": "RAINY_DAY",
            "context": {
                "age": 47,
                "gender": "M",
                "city": "Chennai",
                "department": "Cardiology",
                "doctor_name": "Dr. Dinesh Kumar",
                "appointment_date": "2026-01-19",
                "appointment_day": "Monday",
                "appointment_time_slot": "10:30-11:00",
                "appointment_type": "New",
                "check_in_time": "10:20",
                "patients_ahead": 4,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "current_walk_ins": 2,
                "is_walk_in": False,
                "holiday_season": False,
                "weather_condition": "Rain",
                "doctor_experience_years": 12,
                "doctor_avg_consultation_time": 7.5,
                "peak_hour": True
            }
        },
        {
            "scenario_name": "POST_FESTIVAL",
            "context": {
                "age": 52,
                "gender": "F",
                "city": "Coimbatore",
                "department": "Orthopedics",
                "doctor_name": "Dr. Karthikeyan R",
                "appointment_date": "2026-01-16",
                "appointment_day": "Friday",
                "appointment_time_slot": "11:00-11:30",
                "appointment_type": "Follow-up",
                "check_in_time": "10:50",
                "patients_ahead": 5,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "current_walk_ins": 3,
                "is_walk_in": False,
                "holiday_season": True,
                "weather_condition": "Sunny",
                "doctor_experience_years": 15,
                "doctor_avg_consultation_time": 7.8,
                "peak_hour": True
            }
        }
    ]

    results = []

    print("\nExecuting Ensemble Pipeline across all 8 Operational Scenarios...\n")

    for tc in test_contexts:
        name = tc["scenario_name"]
        ctx = tc["context"]

        res = predict_patient_wait_time(ctx)

        ind = res["individual_predictions"]
        w = res["weights"]

        results.append({
            "scenario": res["scenario"],
            "xgb": ind["xgboost_minutes"],
            "prophet": ind["prophet_minutes"],
            "lstm_raw": ind["lstm_consultation_minutes"],
            "lstm_wait": ind["lstm_converted_wait_minutes"],
            "context_adj": ind["context_adjustment_minutes"],
            "final": res["final_prediction_minutes"],
            "range": f"{res['lower_bound_minutes']}–{res['upper_bound_minutes']}",
            "conf": res["confidence_percentage"],
            "conf_val": res["ensemble_confidence_score"],
            "std": res["model_disagreement_std"],
            "weights": w,
            "recommendation": res["recommendation"]
        })

        print(f"Scenario: {res['scenario']:<16} | Final Pred: {res['final_prediction_minutes']:>5.1f} min | Range: {res['lower_bound_minutes']:>4.1f}–{res['upper_bound_minutes']:<4.1f} min | Conf: {res['confidence_percentage']:>4} (Std: {res['model_disagreement_std']:.2f})")

    # Comparison Report Table
    print("\n" + "=" * 75)
    print("                 SMARTLINE AI ENSEMBLE COMPARISON REPORT")
    print("=" * 75)
    header = f"{'Scenario':<16} | {'XGB':<5} | {'Prophet':<7} | {'LSTM Wait':<9} | {'Ctx Adj':<7} | {'Final':<5} | {'Range':<9} | {'Conf':<4}"
    print(header)
    print("-" * 75)

    for r in results:
        line = f"{r['scenario']:<16} | {r['xgb']:>5.1f} | {r['prophet']:>7.1f} | {r['lstm_wait']:>9.1f} | {r['context_adj']:>7.1f} | {r['final']:>5.1f} | {r['range']:<9} | {r['conf']:>4}"
        print(line)

    print("-" * 75)
    print("Dynamic Scenario Weights Breakdown:")
    for r in results:
        w = r["weights"]
        print(f"  - {r['scenario']:<16}: XGB={w['xgboost']*100:.0f}%, Prophet={w['prophet']*100:.0f}%, LSTM={w['lstm']*100:.0f}%, Context={w['context']*100:.0f}%")
    
    print("=" * 75 + "\n")


if __name__ == "__main__":
    run_ensemble_tests()
