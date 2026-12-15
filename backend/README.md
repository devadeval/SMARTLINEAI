# SmartLine AI — Flask + PostgreSQL Backend Architecture

This directory contains the primary Flask backend application for the **SmartLine AI OPD Queue Management System**, powered by PostgreSQL, SQLAlchemy ORM, Flask-JWT-Extended authentication, and clean ML service boundaries.

---

## 1. Technology Stack
- **Framework**: Flask 3.1
- **Database**: PostgreSQL 16 (`smartline_ai_db`)
- **ORM & Migrations**: SQLAlchemy 2.0 & Flask-Migrate
- **Authentication**: Flask-JWT-Extended (JWT with PBKDF2 password hashing)
- **CORS**: Flask-CORS
- **Environment**: python-dotenv (`.env` configuration)

---

## 2. Directory Structure

```
backend/
├── app/
│   ├── __init__.py           # Application Factory & Dynamic Health Check
│   ├── config.py             # App Configuration (.env loader)
│   ├── extensions.py         # SQLAlchemy, Migrate, JWTManager, CORS
│   │
│   ├── models/               # SQLAlchemy Relational ORM Models
│   │   ├── __init__.py
│   │   ├── user.py           # User (PATIENT, DOCTOR, ADMIN)
│   │   ├── patient.py        # Patient Profile & Demographics
│   │   ├── doctor.py         # Doctor Profile & Operational Pace
│   │   ├── department.py     # OPD Hospital Departments
│   │   ├── appointment.py    # Appointment Booking & Status
│   │   ├── queue.py          # Real-time Queue Entries & Positions
│   │   ├── prediction.py     # ML Prediction Logs History
│   │   ├── notification.py   # User Notifications
│   │   ├── feedback.py       # Patient Appointment Ratings
│   │   └── queue_event.py    # Operational Queue Velocity Events
│   │
│   ├── routes/               # API Route Blueprints
│   │   ├── __init__.py
│   │   ├── auth.py           # /api/auth (Register, Login, Profile)
│   │   ├── patients.py       # /api/patients
│   │   ├── doctors.py        # /api/doctors
│   │   ├── appointments.py   # /api/appointments
│   │   ├── queue.py          # /api/queue
│   │   ├── predictions.py    # /api/predictions
│   │   ├── notifications.py  # /api/notifications
│   │   ├── feedback.py       # /api/feedback
│   │   └── admin.py          # /api/admin
│   │
│   ├── services/             # Core Service Layer
│   │   ├── queue_service.py        # Queue Position Shifts & Velocity Events
│   │   ├── prediction_service.py   # ML Ensemble Integration Boundary
│   │   └── notification_service.py # User Notification Dispatcher
│   │
│   └── utils/
│       ├── decorators.py     # RBAC Decorators (@require_auth, @require_role)
│       └── validators.py     # Payload Validation Helpers
│
├── ml/                       # Preserved ML Models & Ensembles
├── seed/
│   ├── seed_data.py          # Seeds 5 Depts, 5 Docs, 15 Patients, 20 Appts
│   └── import_excel.py       # Imports historical OPD_Queue_Data_500.xlsx records
├── tests/
│   └── test_backend.py       # Unit & Integration Test Suite
├── .env                      # Local Configuration File
├── .env.example              # Environment Configuration Template
├── requirements.txt          # Python Package Dependencies
├── run.py                    # Server Entry Point
└── README.md
```

---

## 3. Database Credentials & Configuration

Stored in `backend/.env`:

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=smartline-ai-super-secret-key-2026
JWT_SECRET_KEY=smartline-ai-jwt-secret-key-2026-min-32-chars

DB_HOST=localhost
DB_PORT=5432
DB_NAME=smartline_ai_db
DB_USER=postgres
DB_PASSWORD=postgres
SQLALCHEMY_DATABASE_URI=postgresql://postgres:postgres@localhost:5432/smartline_ai_db
```

---

## 4. Development Commands & Usage

### 4.1 Database Seeding
```bash
python seed/seed_data.py
```

### 4.2 Excel Data Import
```bash
python seed/import_excel.py
```

### 4.3 Running Unit Tests
```bash
python -m unittest discover tests
```

### 4.4 Launching Flask Backend Server
```bash
python run.py
```
Server runs at: `http://localhost:5000`

---

## 5. Development Demo Accounts

| Role | Email | Password | Access Rights |
| :--- | :--- | :--- | :--- |
| **ADMIN** | `admin@smartline.ai` | `Admin@123` | Full system metrics, department & doctor management |
| **DOCTOR** | `dinesh.kumar@smartline.ai` | `Doctor@123` | Queue control, patient call, status updates |
| **PATIENT** | `aravind.kumar@gmail.com` | `Patient@123` | Appointment booking, queue tracking, predictions |

---

## 6. Core API Endpoints

- `GET /api/health` — Dynamic service and database status check
- `POST /api/auth/register` — Patient/User registration
- `POST /api/auth/login` — User authentication & JWT issuance
- `GET /api/auth/me` — Current authenticated user profile
- `POST /api/appointments/` — Book appointment & trigger ML predictions
- `GET /api/queue/doctor/<id>` — Live queue status for doctor
- `POST /api/predictions/appointment/<id>` — Generate multi-model ensemble prediction
- `POST /api/feedback/` — Submit completed appointment rating
- `GET /api/admin/stats` — System analytics dashboard
