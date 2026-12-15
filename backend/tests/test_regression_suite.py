import requests
import time

BASE_URL = "http://127.0.0.1:5000/api"
PATIENT_EMAIL = "farhana.b@gmail.com"
PATIENT_PW = "Patient@123"
DOCTOR_EMAIL = "dinesh.kumar@smartline.ai"
DOCTOR_PW = "Doctor@123"
ADMIN_EMAIL = "admin@smartline.ai"
ADMIN_PW = "Admin@123"

def print_step(step, msg):
    print(f"\n[{step}] {msg}")

def check_status(res, expected=200):
    if res.status_code != expected:
        print(f"FAILED! Expected {expected}, got {res.status_code}")
        print(res.text)
        return False
    return True

def run_tests():
    # 1. Backend health check
    print_step(1, "Backend health check")
    res = requests.get(f"{BASE_URL}/health")
    if not check_status(res): return

    # 2. Patient login
    print_step(2, "Patient login")
    res = requests.post(f"{BASE_URL}/auth/login", json={"email": PATIENT_EMAIL, "password": PATIENT_PW})
    if not check_status(res): return
    patient_token = res.json()["data"]["token"]
    patient_headers = {"Authorization": f"Bearer {patient_token}"}
    patient_user = res.json()["data"]["user"]
    res_me = requests.get(f"{BASE_URL}/auth/me", headers=patient_headers)
    if not check_status(res_me): return
    patient_id = res_me.json()["data"]["patient_info"]["id"]

    # 3. JWT validation / Patient profile (Step 5)
    print_step(3, "Patient profile & JWT validation")
    res = requests.get(f"{BASE_URL}/patients/me", headers=patient_headers)
    if not check_status(res): return
    print(f"Patient Profile: {res.json()['data']['name']}")

    # 6. Book appointment
    print_step(6, "Book appointment")
    # First get doctors
    res = requests.get(f"{BASE_URL}/doctors/", headers=patient_headers)
    if not check_status(res): return
    doctors = res.json()["data"]
    doctor_id = doctors[0]["id"]
    
    department_id = doctors[0]["department_id"]
    from datetime import date, timedelta
    
    # Book
    res = requests.post(f"{BASE_URL}/appointments/", headers=patient_headers, json={
        "doctor_id": doctor_id,
        "department_id": department_id,
        "appointment_date": str(date.today() + timedelta(days=6)),
        "appointment_time": "09:00:00",
        "type": "WALK_IN",
        "notes": "Test booking for regression"
    })
    if not check_status(res, 201): return
    appointment = res.json()["data"]["appointment"]
    appointment_id = appointment["id"]
    print(f"Booked Appointment ID: {appointment_id}")

    # 8. Queue position / 9. ML prediction
    print_step(8, "Queue creation & ML prediction")
    res = requests.get(f"{BASE_URL}/appointments/", headers=patient_headers)
    if not check_status(res): return
    active_appt = next((a for a in res.json()["data"] if a["status"] in ["BOOKED", "CHECKED_IN", "WAITING", "IN_CONSULTATION"]), None)
    if active_appt:
        print(f"Active Appointment ID: {active_appt['id']}")
    else:
        print("FAILED: No active appointment found!")
        return

    res = requests.get(f"{BASE_URL}/queue/{doctor_id}/live", headers=patient_headers)
    if not check_status(res): return
    print(f"Queue Status retrieved.")

    res = requests.get(f"{BASE_URL}/predictions/{appointment_id}", headers=patient_headers)
    if not check_status(res): return
    print(f"Prediction retrieved: {res.json()['data']['predicted_wait_minutes']} mins")

    # 13. Cancel appointment
    print_step(13, "Cancel appointment")
    res = requests.put(f"{BASE_URL}/appointments/{appointment_id}/cancel", headers=patient_headers)
    if not check_status(res): return
    print("Appointment cancelled successfully.")

    # 14. Verify cancelled appointment disappears from active queue
    print_step(14, "Verify cancelled appointment disappears from active queue")
    res = requests.get(f"{BASE_URL}/appointments/", headers=patient_headers)
    if not check_status(res): return
    still_active = next((a for a in res.json()["data"] if a["id"] == appointment_id and a["status"] in ["BOOKED", "CHECKED_IN", "WAITING", "IN_CONSULTATION"]), None)
    if still_active:
        print("FAILED! Active appointment still exists after cancellation.")
        return
    print("No active appointments. Cancellation successful.")

    # 19. Doctor login & 20. Doctor queue
    print_step(19, "Doctor login")
    res = requests.post(f"{BASE_URL}/auth/login", json={"email": DOCTOR_EMAIL, "password": DOCTOR_PW})
    if not check_status(res): return
    doctor_token = res.json()["data"]["token"]
    doctor_headers = {"Authorization": f"Bearer {doctor_token}"}
    res_doc = requests.get(f"{BASE_URL}/auth/me", headers=doctor_headers)
    if not check_status(res_doc): return
    doctor_info = res_doc.json()["data"]["doctor_info"]
    doc_id = doctor_info["id"]

    print_step(20, "Doctor queue")
    res = requests.get(f"{BASE_URL}/queue/{doc_id}/live", headers=doctor_headers)
    if not check_status(res): return
    print("Doctor queue retrieved.")

    # 21. Admin login & 22. Admin dashboard
    print_step(21, "Admin login")
    res = requests.post(f"{BASE_URL}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PW})
    if not check_status(res): return
    admin_token = res.json()["data"]["token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    print_step(22, "Admin dashboard stats")
    res = requests.get(f"{BASE_URL}/admin/stats", headers=admin_headers)
    if not check_status(res): return
    print("Admin stats retrieved successfully.")
    
    print("\nALL TESTS PASSED SUCCESSFULLY.")

if __name__ == "__main__":
    run_tests()
