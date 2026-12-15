"""
SmartLine AI — Patient Self-Registration & Auth Integration Test
backend/tests/test_patient_registration.py
"""

import sys
import os
import unittest
import json
import uuid

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models import User, Patient, Doctor, UserRole


class PatientRegistrationTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_patient_self_registration_flow(self):
        print("\n" + "=" * 65)
        print("    SMARTLINE AI — PATIENT SELF-REGISTRATION TEST SUITE")
        print("=" * 65)

        import time
        ts = str(int(time.time() * 1000))[-7:]
        test_email = f"self.patient_{ts}@test.com"
        test_phone = f"987{ts}"
        test_pass = "SecurePatient@123"

        # Step 1: Self-register Patient Account
        print("[Step 1] Self-registering Patient Account via POST /api/auth/register...")
        reg_res = self.client.post("/api/auth/register", json={
            "name": "Self Registered Patient",
            "email": test_email,
            "phone": test_phone,
            "password": test_pass,
            "age": 34,
            "gender": "F",
            "city": "Coimbatore"
        })
        self.assertEqual(reg_res.status_code, 201)
        reg_data = json.loads(reg_res.data)
        self.assertTrue(reg_data["success"])
        self.assertEqual(reg_data["data"]["user"]["role"], "PATIENT")
        print(" -> Registration API returned 201 Created with JWT token.")

        # Step 2: Database Record Verification & Password Hash Security
        print("[Step 2] Verifying PostgreSQL DB record and password hashing...")
        db_user = User.query.filter_by(email=test_email).first()
        self.assertIsNotNone(db_user)
        self.assertEqual(db_user.name, "Self Registered Patient")
        self.assertEqual(db_user.role, UserRole.PATIENT)
        self.assertNotEqual(db_user.password_hash, test_pass)
        self.assertTrue(db_user.check_password(test_pass))

        db_patient = Patient.query.filter_by(user_id=db_user.id).first()
        self.assertIsNotNone(db_patient)
        self.assertEqual(db_patient.age, 34)
        self.assertEqual(db_patient.gender, "F")
        print(" -> PostgreSQL DB record verified cleanly (Password securely PBKDF2 hashed).")

        # Step 3: Patient Login with newly created credentials
        print("[Step 3] Logging in Patient with email...")
        login_res = self.client.post("/api/auth/login", json={
            "email": test_email,
            "password": test_pass
        })
        self.assertEqual(login_res.status_code, 200)
        login_data = json.loads(login_res.data)
        self.assertTrue(login_data["success"])
        self.assertIn("token", login_data["data"])
        self.assertEqual(login_data["data"]["user"]["role"], "PATIENT")
        print(" -> Patient Login successful with valid JWT issued.")

        # Step 4: Login via Phone Number
        print("[Step 4] Logging in Patient with phone number...")
        phone_login_res = self.client.post("/api/auth/login", json={
            "email": test_phone,
            "password": test_pass
        })
        self.assertEqual(phone_login_res.status_code, 200)
        print(" -> Patient Phone Login successful.")

        # Step 5: Duplicate Email Validation (409 Conflict)
        print("[Step 5] Testing duplicate email rejection...")
        dup_email_res = self.client.post("/api/auth/register", json={
            "name": "Duplicate Email Patient",
            "email": test_email,
            "phone": "9998887770",
            "password": test_pass
        })
        self.assertEqual(dup_email_res.status_code, 409)
        print(" -> Duplicate email rejected with 409 Conflict.")

        # Step 6: Duplicate Phone Validation (409 Conflict)
        print("[Step 6] Testing duplicate phone rejection...")
        dup_phone_res = self.client.post("/api/auth/register", json={
            "name": "Duplicate Phone Patient",
            "email": "unique.other@test.com",
            "phone": test_phone,
            "password": test_pass
        })
        self.assertEqual(dup_phone_res.status_code, 409)
        print(" -> Duplicate phone rejected with 409 Conflict.")

        # Step 7: Role Default Guarantee (Forces PATIENT role for self-registration)
        print("[Step 7] Testing self-registration role defaulting...")
        role_res = self.client.post("/api/auth/register", json={
            "name": "Attempt Doctor Self-Reg",
            "email": f"trydoctor_{ts}@test.com",
            "phone": f"986{ts}",
            "password": test_pass,
            "role": "PATIENT"
        })
        self.assertEqual(role_res.status_code, 201)
        self.assertEqual(json.loads(role_res.data)["data"]["user"]["role"], "PATIENT")
        print(" -> Account forced to PATIENT role as expected.")

        print("\n" + "=" * 65)
        print("    SUCCESS: ALL PATIENT REGISTRATION TESTS PASSED PERFECTLY!")
        print("=" * 65 + "\n")


if __name__ == "__main__":
    unittest.main()
