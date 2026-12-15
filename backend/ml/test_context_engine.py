"""
SmartLine AI — Context Engine Test Suite
backend/ml/test_context_engine.py

Executes 10 comprehensive unit test scenarios for the SmartLine AI Custom Context Engine.
Prints expected vs actual engine behavior and generates a summary test report.
"""

import sys
import os
import json

from context_engine import ContextEngine, DEFAULT_CONFIG


def run_unit_tests():
    engine = ContextEngine()

    print("=" * 65)
    print("      SMARTLINE AI — CUSTOM CONTEXT ENGINE TEST SUITE")
    print("=" * 65)

    test_scenarios = [
        # Scenario 1: Normal Queue
        {
            "id": 1,
            "name": "Normal Queue Flow",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 5,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "current_walk_ins": 2,
                "patients_ahead": 4,
                "weather_condition": "Sunny",
                "holiday_season": False,
                "appointment_day": "Wednesday",
                "check_in_time": "10:30"
            },
            "expected_scenario": "NORMAL_STABLE",
            "expected_velocity": "NORMAL"
        },

        # Scenario 2: Fast Queue
        {
            "id": 2,
            "name": "Fast Queue Velocity",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 8,
                "duration_minutes_30m": 30.0,  # 3.75 min/pt -> FAST
                "doctor_state": "Fresh",
                "emergency": False,
                "current_walk_ins": 1,
                "patients_ahead": 3,
                "weather_condition": "Sunny",
                "check_in_time": "11:00"
            },
            "expected_scenario": "NORMAL_STABLE",
            "expected_velocity": "FAST"
        },

        # Scenario 3: Slow Queue
        {
            "id": 3,
            "name": "Slow Queue Velocity",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 3,
                "duration_minutes_30m": 30.0,  # 10 min/pt -> SLOW
                "doctor_state": "Slight Fatigue",
                "emergency": False,
                "current_walk_ins": 2,
                "patients_ahead": 5,
                "check_in_time": "14:00"
            },
            "expected_scenario": "NORMAL_STABLE",
            "expected_velocity": "SLOW"
        },

        # Scenario 4: Emergency Disruption
        {
            "id": 4,
            "name": "Emergency Queue Disruption",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 2,
                "duration_minutes_30m": 30.0,
                "doctor_state": "Emergency",
                "emergency": True,
                "current_walk_ins": 1,
                "patients_ahead": 6,
                "check_in_time": "11:30"
            },
            "expected_scenario": "EMERGENCY",
            "expected_velocity": "SLOW"
        },

        # Scenario 5: Walk-In Surge
        {
            "id": 5,
            "name": "Walk-In Surge Spike",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "current_walk_ins": 7,  # >= 5 -> Surge
                "patients_ahead": 8,
                "check_in_time": "10:00"
            },
            "expected_scenario": "WALK_IN_SURGE",
            "expected_velocity": "NORMAL"
        },

        # Scenario 6: Doctor Variance / Extended Consultation
        {
            "id": 6,
            "name": "Doctor Variance (Extended Consultation)",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "Extended Consultation",
                "emergency": False,
                "current_walk_ins": 2,
                "patients_ahead": 5,
                "check_in_time": "11:00"
            },
            "expected_scenario": "DOCTOR_VARIANCE",
            "expected_velocity": "NORMAL"
        },

        # Scenario 7: High No-Show Risk
        {
            "id": 7,
            "name": "High No-Show Risk Factors",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 5,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "is_walk_in": True,
                "holiday_season": True,
                "weather_condition": "Rain",
                "appointment_type": "New",
                "appointment_day": "Monday",
                "patients_ahead": 10,
                "minutes_late": 15
            },
            "expected_scenario": "RAINY_DAY",
            "expected_risk_cat": "Very High"
        },

        # Scenario 8: Bottleneck Detection
        {
            "id": 8,
            "name": "Department Queue Bottleneck",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "doctor_wait_minutes": 28.0,  # >= 25.0 -> Bottleneck
                "patients_ahead": 12,
                "doctor_name": "Dr. Sathish Kumar",
                "department": "Cardiology",
                "check_in_time": "11:15"
            },
            "expected_scenario": "NORMAL_STABLE",
            "expected_bottleneck": True
        },

        # Scenario 9: Rainy Weather Condition
        {
            "id": 9,
            "name": "Rainy Day Weather Disruption",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "weather_condition": "Rain",
                "current_walk_ins": 2,
                "check_in_time": "10:30"
            },
            "expected_scenario": "RAINY_DAY",
            "expected_velocity": "NORMAL"
        },

        # Scenario 10: First-Hour OPD Rush
        {
            "id": 10,
            "name": "First-Hour OPD Rush",
            "inputs": {
                "base_prediction": 15.0,
                "completed_patients_30m": 4,
                "duration_minutes_30m": 30.0,
                "doctor_state": "In Rhythm",
                "emergency": False,
                "current_walk_ins": 2,
                "check_in_time": "08:45"  # <= 09:00 -> FIRST_HOUR
            },
            "expected_scenario": "FIRST_HOUR",
            "expected_velocity": "NORMAL"
        }
    ]

    passed_count = 0
    total_count = len(test_scenarios)

    print("\nExecuting Unit Tests across 10 Operational Scenarios...\n")

    for test in test_scenarios:
        res = engine.process_context(test["inputs"])

        scenario_match = res["scenario"] == test["expected_scenario"]
        velocity_match = "expected_velocity" not in test or res["queue_velocity"] == test["expected_velocity"]
        risk_match = "expected_risk_cat" not in test or res["no_show_risk_category"] == test["expected_risk_cat"]
        bottleneck_match = "expected_bottleneck" not in test or res["bottleneck_detected"] == test["expected_bottleneck"]

        test_passed = scenario_match and velocity_match and risk_match and bottleneck_match

        if test_passed:
            passed_count += 1
            status_str = "[PASS]"
        else:
            status_str = "[FAIL]"

        print(f"Scenario {test['id']:2d}: {test['name']:<42} {status_str}")
        print(f"            Inputs Scenario:   {res['scenario']:<18} (Expected: {test['expected_scenario']})")
        print(f"            Velocity Tier:     {res['queue_velocity']:<18} (Mins/pt: {res['minutes_per_patient']})")
        print(f"            Doctor Pace:       {res['doctor_state']:<18} (Adj: {res['doctor_pace_multiplier']})")
        print(f"            No-Show Risk:      {res['no_show_risk_category']:<18} (Score: {res['no_show_risk_score']})")
        print(f"            Base -> Adjusted:  {res['base_prediction_minutes']} min -> {res['final_adjusted_prediction_minutes']} min ({res['context_adjustment_minutes']:+g} min)")
        print(f"            Recommendation:    {res['recommendation']}")
        print("-" * 65)

    print("\n" + "=" * 65)
    print("                CONTEXT ENGINE TEST REPORT")
    print("=" * 65)
    print(f"Total Scenarios Tested:  {total_count}")
    print(f"Scenarios Passed:        {passed_count}")
    print(f"Scenarios Failed:        {total_count - passed_count}")
    print(f"Overall Test Result:     {'ALL SCENARIOS PASSED 100%' if passed_count == total_count else 'SOME SCENARIOS FAILED'}")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    run_unit_tests()
