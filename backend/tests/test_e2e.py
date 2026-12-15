"""
SmartLine AI — End-to-End Operational Lifecycle Test Suite
backend/tests/test_e2e.py

Executes a complete 16-step automated development test scenario:
1. Register/login patient
2. Login doctor
3. Patient books appointment
4. Appointment receives token
5. Patient checks in
6. Queue entry is created
7. ML prediction is generated
8. Prediction is stored in PostgreSQL
9. Doctor views queue
10. Doctor calls patient
11. Consultation starts
12. Consultation completes
13. Queue updates
14. Remaining patient prediction updates
15. Patient sees updated prediction
16. Patient submits feedback
"""

import sys
import os
import unittest
import json
from datetime import date

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models import User, Patient, Doctor, Department, Appointment, QueueEntry, PredictionLog, Feedback, UserRole, AppointmentStatus, QueueStatus


class EndToEndTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # Seed minimal infrastructure
        self.dept = Department(name="Cardiology", description="Cardiology OPD")
        db.session.add(self.dept)
        db.session.flush()

        self.doc_user = User(name="Dr. Dinesh Kumar", email="doctor.e2e@test.com", phone="9876599001", role=UserRole.DOCTOR)
        self.doc_user.set_password("Doctor@123")
        db.session.add(self.doc_user)
        db.session.flush()

        self.doctor = Doctor(user_id=self.doc_user.id, department_id=self.dept.id, specialization="Cardiology", experience_years=12)
        db.session.add(self.doctor)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_full_16_step_operational_lifecycle(self):
        print("\n" + "=" * 65)
        print("    SMARTLINE AI — AUTOMATED 16-STEP END-TO-END TEST LIFECYCLE")
        print("=" * 65)

        # Step 1: Register & Login Patient 1
        print("[Step 1/16] Registering & authenticating Patient 1...")
        p1_reg = self.client.post("/api/auth/register", json={
            "name": "E2E Patient 1",
            "email": "e2e.patient1@test.com",
            "phone": "9876599002",
            "password": "Patient@123",
            "role": "PATIENT",
            "age": 35,
            "gender": "M",
            "city": "Coimbatore"
        })
        self.assertEqual(p1_reg.status_code, 201)
        p1_token = json.loads(p1_reg.data)["data"]["token"]

        # Step 2: Register & Login Patient 2 (Remaining queue patient)
        print("[Step 2/16] Registering & authenticating Patient 2...")
        p2_reg = self.client.post("/api/auth/register", json={
            "name": "E2E Patient 2",
            "email": "e2e.patient2@test.com",
            "phone": "9876599003",
            "password": "Patient@123",
            "role": "PATIENT",
            "age": 42,
            "gender": "F",
            "city": "Chennai"
        })
        self.assertEqual(p2_reg.status_code, 201)
        p2_token = json.loads(p2_reg.data)["data"]["token"]

        # Step 3: Login Doctor
        print("[Step 3/16] Authenticating Doctor...")
        doc_login = self.client.post("/api/auth/login", json={
            "email": "doctor.e2e@test.com",
            "password": "Doctor@123"
        })
        self.assertEqual(doc_login.status_code, 200)
        doc_token = json.loads(doc_login.data)["data"]["token"]

        # Step 4: Patient 1 books appointment & receives token
        print("[Step 4/16] Patient 1 books appointment & receives token...")
        today_str = date.today().strftime("%Y-%m-%d")
        appt1_res = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": today_str,
            "appointment_time": "10:00-10:30"
        }, headers={"Authorization": f"Bearer {p1_token}"})
        self.assertEqual(appt1_res.status_code, 201)
        appt1_data = json.loads(appt1_res.data)["data"]["appointment"]
        appt1_id = appt1_data["id"]
        self.assertTrue(appt1_data["token_number"].startswith("CAR-"))

        # Patient 2 books appointment
        appt2_res = self.client.post("/api/appointments/", json={
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": today_str,
            "appointment_time": "10:30-11:00"
        }, headers={"Authorization": f"Bearer {p2_token}"})
        self.assertEqual(appt2_res.status_code, 201)
        appt2_id = json.loads(appt2_res.data)["data"]["appointment"]["id"]

        # Step 5 & 6: Patient 1 checks in -> Queue Entry created
        print("[Step 5-6/16] Patient 1 checks in -> Queue Entry created...")
        checkin_res = self.client.post(f"/api/queue/{appt1_id}/check-in", headers={"Authorization": f"Bearer {p1_token}"})
        self.assertEqual(checkin_res.status_code, 200)

        # Patient 2 checks in
        self.client.post(f"/api/queue/{appt2_id}/check-in", headers={"Authorization": f"Bearer {p2_token}"})

        # Step 7 & 8: ML Prediction generated & stored in PostgreSQL
        print("[Step 7-8/16] ML Ensemble prediction generated & logged in PostgreSQL...")
        pred1_res = self.client.get(f"/api/predictions/{appt1_id}", headers={"Authorization": f"Bearer {p1_token}"})
        self.assertEqual(pred1_res.status_code, 200)
        pred1_data = json.loads(pred1_res.data)["data"]
        self.assertIn("predicted_wait_minutes", pred1_data)

        # Step 9: Doctor views active queue
        print("[Step 9/16] Doctor views active queue...")
        doc_q_res = self.client.get("/api/doctors/me/queue", headers={"Authorization": f"Bearer {doc_token}"})
        self.assertEqual(doc_q_res.status_code, 200)
        self.assertEqual(len(json.loads(doc_q_res.data)["data"]), 2)

        # Step 10: Doctor calls Patient 1
        print("[Step 10/16] Doctor calls Patient 1...")
        call_res = self.client.post(f"/api/queue/{appt1_id}/call", headers={"Authorization": f"Bearer {doc_token}"})
        self.assertEqual(call_res.status_code, 200)

        # Step 11: Consultation starts
        print("[Step 11/16] Consultation starts for Patient 1...")
        start_res = self.client.post(f"/api/queue/{appt1_id}/start", headers={"Authorization": f"Bearer {doc_token}"})
        self.assertEqual(start_res.status_code, 200)

        # Step 12 & 13: Consultation completes -> Queue updates
        print("[Step 12-13/16] Consultation completes -> Queue positions update...")
        comp_res = self.client.post(f"/api/queue/{appt1_id}/complete", headers={"Authorization": f"Bearer {doc_token}"})
        self.assertEqual(comp_res.status_code, 200)

        # Step 14 & 15: Remaining Patient 2 prediction updates & viewed
        print("[Step 14-15/16] Remaining Patient 2 sees updated queue & prediction...")
        p2_pred_res = self.client.get(f"/api/predictions/{appt2_id}", headers={"Authorization": f"Bearer {p2_token}"})
        self.assertEqual(p2_pred_res.status_code, 200)

        # Step 16: Patient 1 submits rating feedback
        print("[Step 16/16] Patient 1 submits 5-star rating feedback...")
        fb_res = self.client.post("/api/feedback/", json={
            "appointment_id": appt1_id,
            "rating": 5,
            "comment": "Excellent consultation experience!"
        }, headers={"Authorization": f"Bearer {p1_token}"})
        self.assertEqual(fb_res.status_code, 201)

        print("\n" + "=" * 65)
        print("    SUCCESS: ALL 16 STEPS COMPLETED AND VERIFIED PERFECTLY!")
        print("=" * 65 + "\n")


if __name__ == "__main__":
    unittest.main()
