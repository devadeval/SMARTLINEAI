# SmartLine AI — REST API Documentation

This document contains complete technical specifications for the 32 REST API endpoints in the **SmartLine AI OPD Queue Management System**, including request payloads, JSON response schemas, role-based access controls (RBAC), and example `curl` commands.

---

## Base URL
`http://localhost:5000`

---

## Common API Headers
- **Content-Type**: `application/json`
- **Authorization**: `Bearer <JWT_TOKEN>` (Required for protected endpoints)

---

## 1. Authentication Endpoints (`/api/auth`)

### 1.1 Register User (`POST /api/auth/register`)
- **Public Endpoint** (Supports PATIENT and DOCTOR self-registration)
- **Request Body**:
```json
{
  "name": "Karthik Raja",
  "email": "karthik.raja@gmail.com",
  "phone": "9876543211",
  "password": "Password@123",
  "role": "PATIENT",
  "age": 32,
  "gender": "M",
  "city": "Coimbatore"
}
```
- **Success Response (201 Created)**:
```json
{
  "success": true,
  "message": "User registered successfully.",
  "data": {
    "user": {
      "id": 16,
      "name": "Karthik Raja",
      "email": "karthik.raja@gmail.com",
      "phone": "9876543211",
      "role": "PATIENT"
    },
    "token": "eyJhbGciOiJIUzI1Ni..."
  }
}
```

- **Example curl**:
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Karthik Raja","email":"karthik.raja@gmail.com","phone":"9876543211","password":"Password@123","role":"PATIENT"}'
```

### 1.2 User Login (`POST /api/auth/login`)
- **Request Body**:
```json
{
  "email": "aravind.kumar@gmail.com",
  "password": "Patient@123"
}
```
- **Success Response (200 OK)**: Returns JWT token and user info.

### 1.3 Get Profile (`GET /api/auth/me`)
- **Authentication**: `Bearer Token` Required

### 1.4 Logout (`POST /api/auth/logout`)
- **Authentication**: `Bearer Token` Required

---

## 2. Department Endpoints (`/api/departments`)

### 2.1 Get All OPD Departments (`GET /api/departments/`)
- **Public Endpoint**
- **Response**: List of departments with available doctors.

### 2.2 Get Department Details (`GET /api/departments/<id>`)
- **Public Endpoint**

---

## 3. Doctor Endpoints (`/api/doctors`)

### 3.1 Get All Doctors (`GET /api/doctors/`)
### 3.2 Get Doctor Profile (`GET /api/doctors/<id>`)
### 3.3 Doctor Dashboard (`GET /api/doctors/me/dashboard`)
- **Role Required**: `DOCTOR`
- **Response Schema**:
```json
{
  "success": true,
  "data": {
    "doctor": { "id": 1, "specialization": "Interventional Cardiology" },
    "current_status": "AVAILABLE",
    "current_patient": null,
    "patients_waiting_count": 3,
    "patients_completed_count": 5,
    "average_consultation_duration": 7.5,
    "average_waiting_time": 18.0,
    "queue_speed": "NORMAL",
    "waiting_queue": []
  }
}
```

### 3.4 Update Doctor Status (`PUT /api/doctors/me/status`)
- **Role Required**: `DOCTOR`
- **Request Body**: `{"status": "BREAK"}` (AVAILABLE, BUSY, BREAK, OFFLINE, EMERGENCY)

---

## 4. Appointment Endpoints (`/api/appointments`)

### 4.1 Book Appointment (`POST /api/appointments/`)
- **Role Required**: `PATIENT` or `ADMIN`
- **Request Body**:
```json
{
  "doctor_id": 1,
  "department_id": 2,
  "appointment_date": "2026-01-20",
  "appointment_time": "10:30-11:00",
  "appointment_type": "NEW",
  "is_walk_in": false
}
```
- **Response Schema**: Returns created appointment, token number (e.g. `CAR-001`), queue entry, and initial ML Ensemble prediction.

### 4.2 Cancel Appointment (`PUT /api/appointments/<id>/cancel`)
- **Role Required**: `PATIENT` (Own) or `ADMIN`

---

## 5. Queue Management Endpoints (`/api/queue`)

### 5.1 Patient Check-In (`POST /api/queue/<appointment_id>/check-in`)
- **Authentication**: Required
- Updates appointment to `CHECKED_IN`, creates/updates `QueueEntry`, recalculates queue positions, and triggers ML prediction update.

### 5.2 Call Next Patient (`POST /api/queue/<appointment_id>/call`)
- **Role Required**: `DOCTOR` or `ADMIN`
- Sets appointment status to `IN_CONSULTATION` and queue status to `CALLED`.

### 5.3 Complete Consultation (`POST /api/queue/<appointment_id>/complete`)
- **Role Required**: `DOCTOR` or `ADMIN`
- Records `consultation_end_time`, calculates duration, sets appointment to `COMPLETED`, updates doctor metrics, and refreshes predictions for remaining queue.

---

## 6. Prediction Endpoints (`/api/predictions`)

### 6.1 Get Prediction (`GET /api/predictions/<appointment_id>`)
- **Response Schema**:
```json
{
  "success": true,
  "data": {
    "appointment_id": 123,
    "predicted_wait_minutes": 18.4,
    "lower_bound_minutes": 15.7,
    "upper_bound_minutes": 21.2,
    "confidence_score": 0.87,
    "scenario": "NORMAL_STABLE",
    "queue_speed": "NORMAL",
    "patients_ahead": 4,
    "model_breakdown": {
      "xgboost": 17.9,
      "prophet": 19.2,
      "lstm": 18.5,
      "context_adjustment": 1.1
    }
  }
}
```

### 6.2 Refresh Live Prediction (`POST /api/predictions/<appointment_id>/refresh`)
- Recalculates prediction using real-time queue position and doctor status.

### 6.3 No-Show Risk Status (`GET /api/predictions/<appointment_id>/no-show`)
- **Response**:
```json
{
  "success": true,
  "data": {
    "risk_available": true,
    "risk_level": "LOW",
    "probability": 0.24,
    "disclaimer": "Experimental prediction based on limited historical data."
  }
}
```

---

## 7. Feedback Endpoints (`/api/feedback`)

### 7.1 Submit Feedback (`POST /api/feedback/`)
- **Role Required**: `PATIENT` (allowed ONLY for `COMPLETED` appointments)
- **Request Body**: `{"appointment_id": 1, "rating": 5, "comment": "Excellent care!"}`

---

## 8. Admin Management Endpoints (`/api/admin`)

### 8.1 System Dashboard (`GET /api/admin/dashboard`)
- **Role Required**: `ADMIN`
- Returns system-wide queue summary, active doctors count, department queues, and operational bottlenecks.
