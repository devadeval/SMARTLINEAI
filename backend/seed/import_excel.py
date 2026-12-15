"""
SmartLine AI — Excel Data Import Script
backend/seed/import_excel.py

Controlled import script reading historical records from OPD_Queue_Data_500.xlsx.
Transforms data, validates fields, and populates application tables cleanly.
"""

import sys
import os
import pandas as pd
from datetime import datetime

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from app.extensions import db
from app.models import User, Patient, Doctor, Department, Appointment, QueueEntry, UserRole, AppointmentStatus, QueueStatus

app = create_app()


def import_excel_data(excel_path: str = "OPD_Queue_Data_500.xlsx"):
    if not os.path.exists(excel_path):
        excel_path = os.path.join(os.path.dirname(backend_dir), "OPD_Queue_Data_500.xlsx")

    if not os.path.exists(excel_path):
        print(f"Error: Dataset Excel file not found at {excel_path}")
        return

    print("=" * 60)
    print("      SMARTLINE AI — CONTROLLED EXCEL DATA IMPORT")
    print("=" * 60)
    print(f"Reading dataset: {excel_path}...")

    df = pd.read_excel(excel_path)
    total_records = len(df)
    print(f"Total Rows Found: {total_records}")

    required_cols = ["record_id", "patient_name", "department", "doctor_name", "appointment_date", "status"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        print(f"Error: Missing required columns: {missing}")
        return

    with app.app_context():
        imported_count = 0
        skipped_count = 0
        invalid_count = 0

        dept_cache = {d.name: d for d in Department.query.all()}
        doc_cache = {d.user.name: d for d in Doctor.query.all() if d.user}

        for idx, row in df.iterrows():
            try:
                p_name = str(row["patient_name"]).strip()
                dept_name = str(row["department"]).strip()
                doc_name = str(row["doctor_name"]).strip()
                row_status = str(row["status"]).strip()

                if not p_name or not dept_name or not doc_name:
                    invalid_count += 1
                    continue

                # Ensure Department
                if dept_name not in dept_cache:
                    dept = Department(name=dept_name, description=f"{dept_name} Specialty Department")
                    db.session.add(dept)
                    db.session.flush()
                    dept_cache[dept_name] = dept
                else:
                    dept = dept_cache[dept_name]

                # Ensure Doctor
                if doc_name not in doc_cache:
                    doc_user = User(
                        name=doc_name,
                        email=f"{doc_name.lower().replace(' ', '.').replace('.', '')}@smartline.ai",
                        phone=f"98765{idx+1000:05d}",
                        role=UserRole.DOCTOR
                    )
                    doc_user.set_password("Doctor@123")
                    db.session.add(doc_user)
                    db.session.flush()

                    doc = Doctor(
                        user_id=doc_user.id,
                        department_id=dept.id,
                        specialization=f"{dept_name} Specialist",
                        experience_years=int(row.get("doctor_experience_years", 10)),
                        average_consultation_time=float(row.get("doctor_avg_consultation_time", 7.5))
                    )
                    db.session.add(doc)
                    db.session.flush()
                    doc_cache[doc_name] = doc
                else:
                    doc = doc_cache[doc_name]

                # Ensure Patient
                pat_user = User.query.filter_by(name=p_name).first()
                if not pat_user:
                    pat_user = User(
                        name=p_name,
                        email=f"patient_{row['record_id']}@smartline.ai",
                        phone=f"90000{row['record_id']:05d}",
                        role=UserRole.PATIENT
                    )
                    pat_user.set_password("Patient@123")
                    db.session.add(pat_user)
                    db.session.flush()

                    patient = Patient(
                        user_id=pat_user.id,
                        age=int(row.get("age", 35)),
                        gender=str(row.get("gender", "M")),
                        city=str(row.get("city", "Coimbatore"))
                    )
                    db.session.add(patient)
                    db.session.flush()
                else:
                    patient = pat_user.patient_profile

                # Parse Appointment Date
                app_date = pd.to_datetime(row["appointment_date"]).date()
                token = str(row.get("token_number", f"HIST-{row['record_id']}"))

                # Check Duplicate
                existing_appt = Appointment.query.filter_by(token_number=token, appointment_date=app_date).first()
                if existing_appt:
                    skipped_count += 1
                    continue

                appt_status = AppointmentStatus.COMPLETED if row_status == "Completed" else (
                    AppointmentStatus.NO_SHOW if row_status == "No Show" else AppointmentStatus.BOOKED
                )

                appt = Appointment(
                    patient_id=patient.id,
                    doctor_id=doc.id,
                    department_id=dept.id,
                    appointment_date=app_date,
                    appointment_time=str(row.get("appointment_time_slot", "10:00-10:30")),
                    appointment_type=str(row.get("appointment_type", "New")).upper().replace("-", "_"),
                    token_number=token,
                    status=appt_status,
                    is_walk_in=bool(row.get("is_walk_in", False))
                )
                db.session.add(appt)
                imported_count += 1

            except Exception as e:
                invalid_count += 1

        db.session.commit()

        print("-" * 60)
        print(f"Import Summary:")
        print(f"  - Total Historical Records Processed: {total_records}")
        print(f"  - Successfully Imported:            {imported_count}")
        print(f"  - Skipped (Duplicates):              {skipped_count}")
        print(f"  - Invalid / Unparseable Rows:        {invalid_count}")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    import_excel_data()
