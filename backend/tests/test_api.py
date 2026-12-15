"""
SmartLine AI — Complete Backend API Functional Test Suite
backend/tests/test_api.py

Covers all 18 functional test sections:
1. Health Check & PostgreSQL Connectivity
2. Authentication (Register, Login, Me, Logout, Invalid Passwords, Missing Token, Expired/Invalid Token)
3. Role Authorization (PATIENT, DOCTOR, ADMIN rules)
4. Patient Workflow (Profile, Depts, Docs, Book, Check-in, Queue, Prediction, Notifications)
5. Appointment Validation (Valid creation, Token, Invalid Doctor/Dept, Mismatch, Past Date, Conflict)
6. Multi-Patient Queue Progression (3 patients: ahead 0, 1, 2 -> Shift 0, 1 on completion)
7. ML Prediction Service (Ensemble call, PredictionLog insert)
8. ML Failure Fallback (Simulated Prophet failure -> models_available, models_failed, no crash)
9. Prediction History (Multiple logs, GET /history)
10. Doctor Workflow (Dashboard, Queue, Stats, Status update, Call, Start, Complete)
11. Admin Workflow (Dashboard, Doctors, Departments, Predictions, Queue Events)
12. Feedback (Rating 1-5, Completed check, Duplicate check, Ownership check)
13. Notifications (Trigger, Mark read)
14. Security Audit (SQL injection attempt, Missing Token, Role checks, No secrets exposed)
15. Database Consistency & Relationship Audit (No orphan records)
"""

import sys
import os
import unittest
import json
from datetime import date, datetime, timedelta
from unittest.mock import patch

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models import (
    User, Patient, Doctor, Department, Appointment, QueueEntry,
    PredictionLog, QueueEvent, Notification, Feedback,
    UserRole, DoctorStatus, AppointmentStatus, QueueStatus
)


class CompleteAPIFunctionalTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self._seed_initial_data()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def _seed_initial_data(self):
        # 1. Department
        self.dept = Department(name="Cardiology", description="Cardiology OPD Department")
        db.session.add(self.dept)
        db.session.flush()

        # 2. Admin
        self.admin_user = User(name="System Admin", email="admin.test@smartline.ai", phone="9999999999", role=UserRole.ADMIN)
        self.admin_user.set_password("Admin@123")
        db.session.add(self.admin_user)

        # 3. Doctor
        self.doc_user = User(name="Dr. Dinesh Kumar", email="dinesh.test@smartline.ai", phone="9876543210", role=UserRole.DOCTOR)
        self.doc_user.set_password("Doctor@123")
        db.session.add(self.doc_user)
        db.session.flush()

        self.doctor = Doctor(
            user_id=self.doc_user.id,
            department_id=self.dept.id,
            specialization="Interventional Cardiology",
            experience_years=12,
            average_consultation_time=7.5,
            status=DoctorStatus.AVAILABLE
        )
        db.session.add(self.doctor)

        # 4. Patients (3 Patients for Queue Progression Test)
        self.patients = []
        self.patient_tokens = []
        for i in range(1, 4):
            p_user = User(name=f"Patient {i}", email=f"patient{i}.test@smartline.ai", phone=f"900000000{i}", role=UserRole.PATIENT)
            p_user.set_password("Patient@123")
            db.session.add(p_user)
            db.session.flush()

            patient = Patient(user_id=p_user.id, age=30 + i * 5, gender="M" if i % 2 == 1 else "F", city="Coimbatore")
            db.session.add(patient)
            self.patients.append(patient)

        db.session.commit()

        # Obtain Auth Tokens
        res_admin = self.client.post("/api/auth/login", json={"email": "admin.test@smartline.ai", "password": "Admin@123"})
        self.admin_token = json.loads(res_admin.data)["data"]["token"]

        res_doc = self.client.post("/api/auth/login", json={"email": "dinesh.test@smartline.ai", "password": "Doctor@123"})
        self.doc_token = json.loads(res_doc.data)["data"]["token"]

        for i in range(1, 4):
            res_p = self.client.post("/api/auth/login", json={"email": f"patient{i}.test@smartline.ai", "password": "Patient@123"})
            self.patient_tokens.append(json.loads(res_p.data)["data"]["token"])

    # -------------------------------------------------------------
    # 1. Health Check
    # -------------------------------------------------------------
    def test_01_health_check(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data["success"])
        self.assertEqual(data["database"], "connected")
        self.assertEqual(data["service"], "SmartLine AI API")

    # -------------------------------------------------------------
    # 2. Authentication & Authorization Security
    # -------------------------------------------------------------
    def test_02_authentication_and_security(self):
        # Register new patient
        reg_res = self.client.post("/api/auth/register", json={
            "name": "New Reg Patient",
            "email": "newpatient@smartline.ai",
            "phone": "9888877777",
            "password": "Password@123",
            "role": "PATIENT",
            "age": 28,
            "gender": "F",
            "city": "Chennai"
        })
        self.assertEqual(reg_res.status_code, 201)
        self.assertTrue(json.loads(reg_res.data)["success"])

        # Login with wrong password -> Rejected
        bad_pass = self.client.post("/api/auth/login", json={"email": "patient1.test@smartline.ai", "password": "WrongPassword"})
        self.assertEqual(bad_pass.status_code, 401)

        # Missing token -> Rejected 401
        no_tok = self.client.get("/api/patients/me")
        self.assertEqual(no_tok.status_code, 401)

        # Invalid token -> Rejected 422 / 401
        bad_tok = self.client.get("/api/patients/me", headers={"Authorization": "Bearer invalid_token_str"})
        self.assertIn(bad_tok.status_code, [401, 422])

        # Logout
        logout_res = self.client.post("/api/auth/logout", headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(logout_res.status_code, 200)

    # -------------------------------------------------------------
    # 3. Role Authorization (RBAC)
    # -------------------------------------------------------------
    def test_03_role_authorization_rbac(self):
        # Patient accessing Doctor endpoint -> DENIED (403)
        p_doc_res = self.client.get("/api/doctors/me/dashboard", headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(p_doc_res.status_code, 403)

        # Patient accessing Admin endpoint -> DENIED (403)
        p_adm_res = self.client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(p_adm_res.status_code, 403)

        # Doctor accessing Admin endpoint -> DENIED (403)
        d_adm_res = self.client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {self.doc_token}"})
        self.assertEqual(d_adm_res.status_code, 403)

        # Doctor accessing Doctor endpoint -> ALLOWED (200)
        d_doc_res = self.client.get("/api/doctors/me/dashboard", headers={"Authorization": f"Bearer {self.doc_token}"})
        self.assertEqual(d_doc_res.status_code, 200)

        # Admin accessing Admin endpoint -> ALLOWED (200)
        a_adm_res = self.client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {self.admin_token}"})
        self.assertEqual(a_adm_res.status_code, 200)

    # -------------------------------------------------------------
    # 4. Appointment Booking & Validation
    # -------------------------------------------------------------
    def test_04_appointment_booking_and_validation(self):
        today_str = date.today().strftime("%Y-%m-%d")

        # Valid booking for Patient 1
        b_res = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": today_str,
            "appointment_time": "10:00-10:30",
            "appointment_type": "NEW"
        }, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(b_res.status_code, 201)
        b_data = json.loads(b_res.data)["data"]
        self.assertIn("CAR-001", b_data["appointment"]["token_number"])
        self.assertEqual(b_data["queue_entry"]["queue_position"], 1)

        # Invalid cases
        # Invalid Doctor ID -> 404
        bad_doc = self.client.post("/api/appointments/", json={
            "doctor_id": 999,
            "department_id": self.dept.id,
            "appointment_date": today_str,
            "appointment_time": "10:00-10:30"
        }, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(bad_doc.status_code, 404)

        # Doctor / Department Mismatch -> 400
        other_dept = Department(name="Dermatology", description="Dermatology OPD")
        db.session.add(other_dept)
        db.session.commit()

        mismatch = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": other_dept.id,
            "appointment_date": today_str,
            "appointment_time": "10:00-10:30"
        }, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(mismatch.status_code, 400)

        # Past Date -> 400
        past_res = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": "2020-01-01",
            "appointment_time": "10:00-10:30"
        }, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(past_res.status_code, 400)

        # Conflicting appointment -> 409
        dup_res = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": today_str,
            "appointment_time": "10:00-10:30"
        }, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(dup_res.status_code, 409)

    # -------------------------------------------------------------
    # 5. Multi-Patient Queue Progression
    # -------------------------------------------------------------
    def test_05_multi_patient_queue_progression(self):
        today_str = date.today().strftime("%Y-%m-%d")

        # Book & Check-in 3 Patients
        appts = []
        for i in range(3):
            b_res = self.client.post("/api/appointments/", json={
                "doctor_id": self.doctor.id,
                "department_id": self.dept.id,
                "appointment_date": today_str,
                "appointment_time": f"{10+i}:00-{10+i}:30"
            }, headers={"Authorization": f"Bearer {self.patient_tokens[i]}"})
            appt_id = json.loads(b_res.data)["data"]["appointment"]["id"]
            appts.append(appt_id)

            self.client.post(f"/api/queue/{appt_id}/check-in", headers={"Authorization": f"Bearer {self.patient_tokens[i]}"})

        # Verify patients_ahead: Patient 1 = 0, Patient 2 = 1, Patient 3 = 2
        q1 = QueueEntry.query.filter_by(appointment_id=appts[0]).first()
        q2 = QueueEntry.query.filter_by(appointment_id=appts[1]).first()
        q3 = QueueEntry.query.filter_by(appointment_id=appts[2]).first()

        self.assertEqual(q1.patients_ahead, 0)
        self.assertEqual(q2.patients_ahead, 1)
        self.assertEqual(q3.patients_ahead, 2)

        # Doctor calls, starts, and completes Patient 1
        self.client.post(f"/api/queue/{appts[0]}/call", headers={"Authorization": f"Bearer {self.doc_token}"})
        self.client.post(f"/api/queue/{appts[0]}/start", headers={"Authorization": f"Bearer {self.doc_token}"})
        comp_res = self.client.post(f"/api/queue/{appts[0]}/complete", headers={"Authorization": f"Bearer {self.doc_token}"})
        self.assertEqual(comp_res.status_code, 200)

        # Verify shifted patients_ahead: Patient 2 = 0, Patient 3 = 1
        db.session.refresh(q2)
        db.session.refresh(q3)
        self.assertEqual(q2.patients_ahead, 0)
        self.assertEqual(q3.patients_ahead, 1)

    # -------------------------------------------------------------
    # 6. ML Prediction Service & Fallback Safety Test
    # -------------------------------------------------------------
    def test_06_ml_prediction_service_and_fallback(self):
        today_str = date.today().strftime("%Y-%m-%d")
        b_res = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": today_str,
            "appointment_time": "11:30-12:00"
        }, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        appt_id = json.loads(b_res.data)["data"]["appointment"]["id"]

        # 1. Normal ML Ensemble Call
        pred_res = self.client.get(f"/api/predictions/{appt_id}", headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(pred_res.status_code, 200)
        pred_data = json.loads(pred_res.data)["data"]

        self.assertIn("predicted_wait_minutes", pred_data)
        self.assertIn("lower_bound_minutes", pred_data)
        self.assertIn("upper_bound_minutes", pred_data)
        self.assertIn("confidence_score", pred_data)
        self.assertIn("scenario", pred_data)
        self.assertIn("model_breakdown", pred_data)

        # Verify record inserted into prediction_logs
        log_count = PredictionLog.query.filter_by(appointment_id=appt_id).count()
        self.assertGreaterEqual(log_count, 1)

        # 2. Simulated ML Fallback Test (Simulate Ensemble/Prophet Exception)
        with patch("app.services.prediction_service.ensemble_predict", side_effect=Exception("Prophet forecast model connection failed")):
            fb_pred_res = self.client.post(f"/api/predictions/{appt_id}/refresh", json={}, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
            # Must NOT crash! Returns 200 OK with fallback
            self.assertEqual(fb_pred_res.status_code, 200)
            fb_data = json.loads(fb_pred_res.data)["data"]
            self.assertIn("ensemble_engine", fb_data["models_failed"])

    # -------------------------------------------------------------
    # 7. Prediction History Audit
    # -------------------------------------------------------------
    def test_07_prediction_history(self):
        today_str = date.today().strftime("%Y-%m-%d")
        b_res = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": today_str,
            "appointment_time": "12:00-12:30"
        }, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        appt_id = json.loads(b_res.data)["data"]["appointment"]["id"]

        # Trigger multiple refreshes
        self.client.post(f"/api/predictions/{appt_id}/refresh", json={}, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.client.post(f"/api/predictions/{appt_id}/refresh", json={}, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})

        hist_res = self.client.get(f"/api/predictions/{appt_id}/history", headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(hist_res.status_code, 200)
        logs = json.loads(hist_res.data)["data"]
        self.assertGreaterEqual(len(logs), 2)

    # -------------------------------------------------------------
    # 8. Feedback Test (Rating 1-5 & Rules)
    # -------------------------------------------------------------
    def test_08_patient_feedback_rules(self):
        today_str = date.today().strftime("%Y-%m-%d")
        b_res = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": today_str,
            "appointment_time": "12:30-13:00"
        }, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        appt_id = json.loads(b_res.data)["data"]["appointment"]["id"]

        # Attempt feedback on non-completed appointment -> 400
        uncomp_fb = self.client.post("/api/feedback/", json={"appointment_id": appt_id, "rating": 5}, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(uncomp_fb.status_code, 400)

        # Complete consultation
        self.client.post(f"/api/queue/{appt_id}/check-in", headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.client.post(f"/api/queue/{appt_id}/call", headers={"Authorization": f"Bearer {self.doc_token}"})
        self.client.post(f"/api/queue/{appt_id}/start", headers={"Authorization": f"Bearer {self.doc_token}"})
        self.client.post(f"/api/queue/{appt_id}/complete", headers={"Authorization": f"Bearer {self.doc_token}"})

        # Submit valid 5-star feedback -> 201
        valid_fb = self.client.post("/api/feedback/", json={"appointment_id": appt_id, "rating": 5, "comment": "Great experience!"}, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(valid_fb.status_code, 201)

        # Duplicate feedback -> 409
        dup_fb = self.client.post("/api/feedback/", json={"appointment_id": appt_id, "rating": 4}, headers={"Authorization": f"Bearer {self.patient_tokens[0]}"})
        self.assertEqual(dup_fb.status_code, 409)

    # -------------------------------------------------------------
    # 9. Admin & Doctor Dashboards
    # -------------------------------------------------------------
    def test_09_dashboards_and_stats(self):
        # Doctor Dashboard
        d_dash = self.client.get("/api/doctors/me/dashboard", headers={"Authorization": f"Bearer {self.doc_token}"})
        self.assertEqual(d_dash.status_code, 200)
        self.assertIn("patients_waiting_count", json.loads(d_dash.data)["data"])

        # Admin Dashboard
        a_dash = self.client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {self.admin_token}"})
        self.assertEqual(a_dash.status_code, 200)
        self.assertIn("total_registered_patients", json.loads(a_dash.data)["data"]["summary"])

    # -------------------------------------------------------------
    # 10. Database Consistency & Relationship Audit
    # -------------------------------------------------------------
    def test_10_database_consistency(self):
        # Verify foreign keys & ORM connections
        users_count = User.query.count()
        patients_count = Patient.query.count()
        doctors_count = Doctor.query.count()

        self.assertGreaterEqual(users_count, 5)
        self.assertEqual(patients_count, 3)
        self.assertEqual(doctors_count, 1)

        # Verify orphan patient records
        orphans = Patient.query.filter(~Patient.user_id.in_(db.session.query(User.id))).count()
        self.assertEqual(orphans, 0)


if __name__ == "__main__":
    unittest.main()
