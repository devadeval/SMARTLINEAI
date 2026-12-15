"""
SmartLine AI — Seed Data Script
backend/seed/seed_data.py

Populates database with realistic Tamil Nadu Indian hospital data:
5 Departments, 5 Doctors, 15 Patients, 20 Appointments, Demo Accounts.
"""

import sys
import os
from datetime import datetime, date

# Ensure backend root is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from app.extensions import db
from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.department import Department
from app.models.doctor import Doctor, DoctorStatus
from app.models.appointment import Appointment, AppointmentStatus, AppointmentType
from app.models.queue import QueueEntry, QueueStatus, QueueSpeed
from app.models.queue_event import QueueEvent, QueueEventType
from app.models.notification import Notification, NotificationType
from app.models.feedback import Feedback

app = create_app()


def seed_database():
    with app.app_context():
        print("=" * 60)
        print("        SMARTLINE AI — DATABASE SEEDING PROCESS")
        print("=" * 60)

        # Create all tables if they don't exist
        db.create_all()

        # Clear existing records
        print("\nCleaning existing database records...")
        Feedback.query.delete()
        Notification.query.delete()
        QueueEvent.query.delete()
        QueueEntry.query.delete()
        Appointment.query.delete()
        Doctor.query.delete()
        Patient.query.delete()
        Department.query.delete()
        User.query.delete()
        db.session.commit()

        # 1. Create Admin Account
        print("[1/5] Creating Admin Account...")
        admin_user = User(
            name="System Admin",
            email="admin@smartline.ai",
            phone="9876543210",
            role=UserRole.ADMIN
        )
        admin_user.set_password("Admin@123")
        db.session.add(admin_user)

        # 2. Create Departments
        print("[2/5] Creating 5 OPD Departments...")
        depts_data = [
            {"name": "General Medicine", "description": "Primary healthcare and comprehensive medical consultations."},
            {"name": "Cardiology", "description": "Specialized cardiac evaluation and cardiovascular care."},
            {"name": "Orthopedics", "description": "Bone, joint, and musculoskeletal trauma care."},
            {"name": "Dermatology", "description": "Skin, hair, and dermatological conditions treatment."},
            {"name": "ENT", "description": "Ear, Nose, and Throat specialized care."}
        ]

        dept_map = {}
        for d in depts_data:
            dept = Department(name=d["name"], description=d["description"], is_active=True)
            db.session.add(dept)
            db.session.flush()
            dept_map[d["name"]] = dept.id

        # 3. Create Doctors & User Accounts
        print("[3/5] Creating 5 Doctor Accounts...")
        doctors_data = [
            {"name": "Dr. Dinesh Kumar", "email": "dinesh.kumar@smartline.ai", "phone": "9876500001", "dept": "Cardiology", "spec": "Interventional Cardiology", "exp": 12, "pace": 7.5},
            {"name": "Dr. Karthikeyan R", "email": "karthikeyan.r@smartline.ai", "phone": "9876500002", "dept": "Orthopedics", "spec": "Joint Replacement", "exp": 15, "pace": 7.8},
            {"name": "Dr. Harini Krishnan", "email": "harini.krishnan@smartline.ai", "phone": "9876500003", "dept": "ENT", "spec": "Rhinology & Head Care", "exp": 10, "pace": 8.0},
            {"name": "Dr. Priyadharshini", "email": "priyadharshini@smartline.ai", "phone": "9876500004", "dept": "General Medicine", "spec": "Internal Medicine", "exp": 8, "pace": 8.2},
            {"name": "Dr. Sathish Kumar", "email": "sathish.kumar@smartline.ai", "phone": "9876500005", "dept": "Dermatology", "spec": "Clinical Dermatology", "exp": 11, "pace": 7.9}
        ]

        doc_map = []
        for doc_info in doctors_data:
            doc_user = User(
                name=doc_info["name"],
                email=doc_info["email"],
                phone=doc_info["phone"],
                role=UserRole.DOCTOR
            )
            doc_user.set_password("Doctor@123")
            db.session.add(doc_user)
            db.session.flush()

            doctor = Doctor(
                user_id=doc_user.id,
                department_id=dept_map[doc_info["dept"]],
                specialization=doc_info["spec"],
                experience_years=doc_info["exp"],
                average_consultation_time=doc_info["pace"],
                status=DoctorStatus.AVAILABLE
            )
            db.session.add(doctor)
            db.session.flush()
            doc_map.append(doctor)

        # 4. Create 15 Patients & User Accounts
        print("[4/5] Creating 15 Patient Accounts...")
        patients_data = [
            {"name": "Aravind Kumar", "email": "aravind.kumar@gmail.com", "phone": "9876511001", "age": 34, "gender": "M", "city": "Coimbatore"},
            {"name": "Vigneshwaran M", "email": "vignesh.m@gmail.com", "phone": "9876511002", "age": 42, "gender": "M", "city": "Chennai"},
            {"name": "Keerthana S", "email": "keerthana.s@gmail.com", "phone": "9876511003", "age": 28, "gender": "F", "city": "Madurai"},
            {"name": "Nandhini R", "email": "nandhini.r@gmail.com", "phone": "9876511004", "age": 31, "gender": "F", "city": "Coimbatore"},
            {"name": "Dharani K", "email": "dharani.k@gmail.com", "phone": "9876511005", "age": 26, "gender": "F", "city": "Salem"},
            {"name": "Suresh Babu", "email": "suresh.babu@gmail.com", "phone": "9876511006", "age": 52, "gender": "M", "city": "Trichy"},
            {"name": "Meenakshi Sundaram", "email": "meenakshi.s@gmail.com", "phone": "9876511007", "age": 60, "gender": "F", "city": "Madurai"},
            {"name": "Kannan V", "email": "kannan.v@gmail.com", "phone": "9876511008", "age": 47, "gender": "M", "city": "Coimbatore"},
            {"name": "Revathi P", "email": "revathi.p@gmail.com", "phone": "9876511009", "age": 38, "gender": "F", "city": "Chennai"},
            {"name": "Gokulraj N", "email": "gokul.n@gmail.com", "phone": "9876511010", "age": 29, "gender": "M", "city": "Salem"},
            {"name": "Ananya S", "email": "ananya.s@gmail.com", "phone": "9876511011", "age": 24, "gender": "F", "city": "Coimbatore"},
            {"name": "Balamurugan T", "email": "bala.t@gmail.com", "phone": "9876511012", "age": 55, "gender": "M", "city": "Trichy"},
            {"name": "Deepa Lakshmi", "email": "deepa.l@gmail.com", "phone": "9876511013", "age": 33, "gender": "F", "city": "Chennai"},
            {"name": "Elango K", "email": "elango.k@gmail.com", "phone": "9876511014", "age": 45, "gender": "M", "city": "Madurai"},
            {"name": "Farhana Begum", "email": "farhana.b@gmail.com", "phone": "9876511015", "age": 36, "gender": "F", "city": "Coimbatore"}
        ]

        pat_map = []
        for pat_info in patients_data:
            pat_user = User(
                name=pat_info["name"],
                email=pat_info["email"],
                phone=pat_info["phone"],
                role=UserRole.PATIENT
            )
            pat_user.set_password("Patient@123")
            db.session.add(pat_user)
            db.session.flush()

            patient = Patient(
                user_id=pat_user.id,
                age=pat_info["age"],
                gender=pat_info["gender"],
                city=pat_info["city"]
            )
            db.session.add(patient)
            db.session.flush()
            pat_map.append(patient)

        # 5. Create 20 Appointments & Queue Entries
        print("[5/5] Creating 20 Appointments & Queue Entries...")
        today_date = date.today()

        for idx in range(20):
            pat = pat_map[idx % len(pat_map)]
            doc = doc_map[idx % len(doc_map)]

            slot_hour = 9 + (idx % 4)
            time_str = f"{slot_hour:02d}:00-{slot_hour:02d}:30"
            token_str = f"{doc.department.name[:3].upper()}-{idx+1:03d}"

            status = AppointmentStatus.WAITING if idx < 10 else AppointmentStatus.BOOKED
            if idx == 0:
                status = AppointmentStatus.COMPLETED

            appt = Appointment(
                patient_id=pat.id,
                doctor_id=doc.id,
                department_id=doc.department_id,
                appointment_date=today_date,
                appointment_time=time_str,
                appointment_type=AppointmentType.NEW if idx % 2 == 0 else AppointmentType.FOLLOW_UP,
                token_number=token_str,
                status=status,
                is_walk_in=(idx % 5 == 0)
            )
            db.session.add(appt)
            db.session.flush()

            if status in [AppointmentStatus.WAITING, AppointmentStatus.CHECKED_IN, AppointmentStatus.COMPLETED]:
                q_entry = QueueEntry(
                    appointment_id=appt.id,
                    doctor_id=doc.id,
                    queue_position=(idx % 5) + 1,
                    patients_ahead=(idx % 5),
                    queue_status=QueueStatus.WAITING if status != AppointmentStatus.COMPLETED else QueueStatus.COMPLETED,
                    estimated_wait_minutes=float((idx % 5) * doc.average_consultation_time),
                    prediction_confidence=0.88,
                    queue_speed=QueueSpeed.NORMAL
                )
                db.session.add(q_entry)

        db.session.commit()

        print("\n" + "=" * 60)
        print("          DATABASE SEEDING COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("Demo Credentials:")
        print("  - Admin:   admin@smartline.ai / Admin@123")
        print("  - Doctor:  dinesh.kumar@smartline.ai / Doctor@123")
        print("  - Patient: aravind.kumar@gmail.com / Patient@123")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    seed_database()
