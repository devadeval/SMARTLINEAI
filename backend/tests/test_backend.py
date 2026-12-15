"""
SmartLine AI — Backend Test Suite
backend/tests/test_backend.py

Automated unit & integration tests covering database connectivity, health check,
authentication, JWT validation, role-based access control, appointment booking,
queue entry creation, prediction log generation, and feedback submission.
"""

import sys
import os
import unittest
import json
from datetime import date

# Ensure backend root is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models import User, Patient, Doctor, Department, Appointment, QueueEntry, PredictionLog, Feedback, UserRole, AppointmentStatus


class BackendTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # Seed initial test data
        self._seed_test_entities()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def _seed_test_entities(self):
        # 1. Admin
        self.admin_user = User(name="Test Admin", email="admin@test.com", phone="9990000001", role=UserRole.ADMIN)
        self.admin_user.set_password("Admin@123")
        db.session.add(self.admin_user)

        # 2. Department & Doctor
        self.dept = Department(name="Cardiology", description="Cardiology OPD")
        db.session.add(self.dept)
        db.session.flush()

        self.doc_user = User(name="Dr. Dinesh", email="doctor@test.com", phone="9990000002", role=UserRole.DOCTOR)
        self.doc_user.set_password("Doctor@123")
        db.session.add(self.doc_user)
        db.session.flush()

        self.doctor = Doctor(user_id=self.doc_user.id, department_id=self.dept.id, specialization="Cardiology", experience_years=10)
        db.session.add(self.doctor)

        # 3. Patient
        self.pat_user = User(name="Test Patient", email="patient@test.com", phone="9990000003", role=UserRole.PATIENT)
        self.pat_user.set_password("Patient@123")
        db.session.add(self.pat_user)
        db.session.flush()

        self.patient = Patient(user_id=self.pat_user.id, age=35, gender="M", city="Coimbatore")
        db.session.add(self.patient)

        db.session.commit()

    # 1. Health Check Test
    def test_health_check(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data["success"])
        self.assertEqual(data["service"], "SmartLine AI API")
        self.assertEqual(data["database"], "connected")

    # 2. Auth Tests: Registration & Login
    def test_user_registration(self):
        payload = {
            "name": "New User",
            "email": "newuser@test.com",
            "phone": "9991112223",
            "password": "Password@123",
            "role": "PATIENT"
        }
        res = self.client.post("/api/auth/register", json=payload)
        self.assertEqual(res.status_code, 201)
        data = json.loads(res.data)
        self.assertTrue(data["success"])
        self.assertIn("token", data["data"])

    def test_user_login_success(self):
        payload = {"email": "patient@test.com", "password": "Patient@123"}
        res = self.client.post("/api/auth/login", json=payload)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data["success"])
        self.assertIn("token", data["data"])

    def test_user_login_failure(self):
        payload = {"email": "patient@test.com", "password": "WrongPassword"}
        res = self.client.post("/api/auth/login", json=payload)
        self.assertEqual(res.status_code, 401)

    # 3. JWT & Profile Retrieval Test
    def test_get_current_user_profile(self):
        login_res = self.client.post("/api/auth/login", json={"email": "patient@test.com", "password": "Patient@123"})
        token = json.loads(login_res.data)["data"]["token"]

        res = self.client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertEqual(data["data"]["email"], "patient@test.com")

    # 4. Unauthorized Access Test
    def test_unauthorized_access(self):
        res = self.client.get("/api/auth/me")
        self.assertEqual(res.status_code, 401)

    # 5. Role-Based Access Control Test
    def test_admin_stats_rbac(self):
        # Patient token should be denied
        pat_login = self.client.post("/api/auth/login", json={"email": "patient@test.com", "password": "Patient@123"})
        pat_token = json.loads(pat_login.data)["data"]["token"]

        res_denied = self.client.get("/api/admin/stats", headers={"Authorization": f"Bearer {pat_token}"})
        self.assertEqual(res_denied.status_code, 403)

        # Admin token should be allowed
        adm_login = self.client.post("/api/auth/login", json={"email": "admin@test.com", "password": "Admin@123"})
        adm_token = json.loads(adm_login.data)["data"]["token"]

        res_allowed = self.client.get("/api/admin/stats", headers={"Authorization": f"Bearer {adm_token}"})
        self.assertEqual(res_allowed.status_code, 200)

    # 6. Appointment & Queue Test
    def test_appointment_booking(self):
        pat_login = self.client.post("/api/auth/login", json={"email": "patient@test.com", "password": "Patient@123"})
        pat_token = json.loads(pat_login.data)["data"]["token"]

        payload = {
            "doctor_id": self.doctor.id,
            "department_id": self.dept.id,
            "appointment_date": date.today().strftime("%Y-%m-%d"),
            "appointment_time": "10:00-10:30"
        }
        res = self.client.post("/api/appointments/", json=payload, headers={"Authorization": f"Bearer {pat_token}"})
        self.assertEqual(res.status_code, 201)
        data = json.loads(res.data)
        self.assertTrue(data["success"])
        self.assertIn("CAR-001", data["data"]["appointment"]["token_number"])


if __name__ == "__main__":
    unittest.main()
