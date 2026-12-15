import sys
import os
import unittest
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
    QueueEvent, UserRole, AppointmentStatus, QueueStatus
)

class AppointmentCancellationTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # Create basic test data
        dept = Department(name="Cardiology")
        db.session.add(dept)
        
        doc_user = User(name="Doc", email="doc@test.com", phone="111", role=UserRole.DOCTOR)
        pat_user = User(name="Pat", email="pat@test.com", phone="222", role=UserRole.PATIENT)
        pat_user2 = User(name="Pat2", email="pat2@test.com", phone="333", role=UserRole.PATIENT)
        pat_user.set_password("password")
        pat_user2.set_password("password")
        doc_user.set_password("password")
        
        db.session.add_all([doc_user, pat_user, pat_user2])
        db.session.commit()

        doc = Doctor(user_id=doc_user.id, department_id=dept.id, specialization="Cardiology", experience_years=5)
        pat = Patient(user_id=pat_user.id)
        pat2 = Patient(user_id=pat_user2.id)
        db.session.add_all([doc, pat, pat2])
        db.session.commit()

        self.doc_id = doc.id
        self.pat_id = pat.id
        self.pat_user_id = pat_user.id
        
        self.pat2_id = pat2.id
        self.pat2_user_id = pat_user2.id

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def _login(self, email="pat@test.com", password="password"):
        res = self.client.post('/api/auth/login', json={
            'email': email,
            'password': password
        })
        return res.get_json()['data']['token']

    def test_cancel_appointment_success(self):
        token = self._login()
        headers = {'Authorization': f'Bearer {token}'}

        today = date.today().isoformat()
        res = self.client.post('/api/appointments/', json={
            'doctor_id': self.doc_id,
            'department_id': 1,
            'appointment_date': today,
            'appointment_time': '10:00 AM'
        }, headers=headers)
        
        self.assertEqual(res.status_code, 201)
        appt_id = res.get_json()['data']['appointment']['id']

        with patch('app.routes.appointments.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.strptime(f"{today} 08:00:00", "%Y-%m-%d %H:%M:%S")
            mock_dt.utcnow.return_value = datetime.strptime(f"{today} 08:00:00", "%Y-%m-%d %H:%M:%S")
            mock_dt.strptime = datetime.strptime
            mock_dt.combine = datetime.combine
            res = self.client.put(f'/api/appointments/{appt_id}/cancel', headers=headers)
            self.assertEqual(res.status_code, 200)

        appt = Appointment.query.get(appt_id)
        self.assertEqual(appt.status, AppointmentStatus.CANCELLED)

        qe = QueueEntry.query.filter_by(appointment_id=appt_id).first()
        self.assertIsNone(qe)

    def test_cancel_appointment_within_30_minutes_fails(self):
        token = self._login()
        headers = {'Authorization': f'Bearer {token}'}

        today = date.today().isoformat()
        res = self.client.post('/api/appointments/', json={
            'doctor_id': self.doc_id,
            'department_id': 1,
            'appointment_date': today,
            'appointment_time': '10:00 AM'
        }, headers=headers)
        appt_id = res.get_json()['data']['appointment']['id']

        with patch('app.routes.appointments.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.strptime(f"{today} 09:45:00", "%Y-%m-%d %H:%M:%S")
            mock_dt.utcnow.return_value = datetime.strptime(f"{today} 09:45:00", "%Y-%m-%d %H:%M:%S")
            mock_dt.strptime = datetime.strptime
            mock_dt.combine = datetime.combine
            res = self.client.put(f'/api/appointments/{appt_id}/cancel', headers=headers)
            self.assertEqual(res.status_code, 400)
            self.assertIn('Cancellation is no longer available', res.get_json()['error']['message'])

        appt = Appointment.query.get(appt_id)
        self.assertEqual(appt.status, AppointmentStatus.BOOKED)

    def test_cancel_updates_queue_positions(self):
        token1 = self._login('pat@test.com')
        headers1 = {'Authorization': f'Bearer {token1}'}
        
        token2 = self._login('pat2@test.com')
        headers2 = {'Authorization': f'Bearer {token2}'}

        today = date.today().isoformat()
        
        res1 = self.client.post('/api/appointments/', json={
            'doctor_id': self.doc_id,
            'department_id': 1,
            'appointment_date': today,
            'appointment_time': '10:00 AM'
        }, headers=headers1)
        appt1_id = res1.get_json()['data']['appointment']['id']
        
        res2 = self.client.post('/api/appointments/', json={
            'doctor_id': self.doc_id,
            'department_id': 1,
            'appointment_date': today,
            'appointment_time': '10:30 AM'
        }, headers=headers2)
        appt2_id = res2.get_json()['data']['appointment']['id']

        qe1 = QueueEntry.query.filter_by(appointment_id=appt1_id).first()
        qe2 = QueueEntry.query.filter_by(appointment_id=appt2_id).first()
        
        self.assertEqual(qe1.queue_position, 1)
        self.assertEqual(qe2.queue_position, 2)

        with patch('app.routes.appointments.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.strptime(f"{today} 08:00:00", "%Y-%m-%d %H:%M:%S")
            mock_dt.utcnow.return_value = datetime.strptime(f"{today} 08:00:00", "%Y-%m-%d %H:%M:%S")
            mock_dt.strptime = datetime.strptime
            mock_dt.combine = datetime.combine
            self.client.put(f'/api/appointments/{appt1_id}/cancel', headers=headers1)

        qe2 = QueueEntry.query.filter_by(appointment_id=appt2_id).first()
        self.assertEqual(qe2.queue_position, 1)

if __name__ == '__main__':
    unittest.main()
