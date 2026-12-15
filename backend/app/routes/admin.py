"""
Admin Blueprint — backend/app/routes/admin.py
"""

from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.user import User, UserRole
from app.models.doctor import Doctor, DoctorStatus
from app.models.patient import Patient
from app.models.department import Department
from app.models.appointment import Appointment
from app.models.prediction import PredictionLog
from app.models.queue_event import QueueEvent
from app.utils.decorators import require_admin
from app.services.queue_service import get_admin_dashboard_data
from app.utils.validators import validate_required_fields

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/dashboard", methods=["GET"])
@admin_bp.route("/stats", methods=["GET"])
@require_admin
def get_dashboard():
    dash_data = get_admin_dashboard_data()
    return jsonify({"success": True, "data": dash_data, "message": "Admin dashboard data retrieved."}), 200


@admin_bp.route("/doctors", methods=["GET"])
@require_admin
def get_admin_doctors():
    doctors = Doctor.query.all()
    return jsonify({"success": True, "data": [d.to_dict() for d in doctors], "message": "Doctors list retrieved."}), 200


@admin_bp.route("/doctors", methods=["POST"])
@require_admin
def create_doctor():
    data = request.get_json() or {}
    is_valid, err_msg = validate_required_fields(data, ["name", "email", "phone", "password", "department_id", "specialization"])
    if not is_valid:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": err_msg}}), 400

    dept = db.session.get(Department, int(data["department_id"]))
    if not dept:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Department not found."}}), 404

    user = User(
        name=data["name"].strip(),
        email=data["email"].strip().lower(),
        phone=data["phone"].strip(),
        role=UserRole.DOCTOR
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()

    doc = Doctor(
        user_id=user.id,
        department_id=dept.id,
        specialization=data["specialization"].strip(),
        experience_years=data.get("experience_years", 5),
        average_consultation_time=data.get("average_consultation_time", 7.5),
        status=DoctorStatus.AVAILABLE
    )
    db.session.add(doc)
    db.session.commit()

    return jsonify({"success": True, "data": doc.to_dict(), "message": "Doctor created successfully."}), 201


@admin_bp.route("/doctors/<int:doctor_id>", methods=["PUT"])
@require_admin
def update_doctor(doctor_id):
    doc = db.session.get(Doctor, doctor_id)
    if not doc:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor not found."}}), 404

    data = request.get_json() or {}
    if "specialization" in data:
        doc.specialization = data["specialization"]
    if "experience_years" in data:
        doc.experience_years = int(data["experience_years"])
    if "average_consultation_time" in data:
        doc.average_consultation_time = float(data["average_consultation_time"])

    db.session.commit()
    return jsonify({"success": True, "data": doc.to_dict(), "message": "Doctor updated successfully."}), 200


@admin_bp.route("/doctors/<int:doctor_id>/status", methods=["PUT"])
@require_admin
def update_doctor_status_admin(doctor_id):
    doc = db.session.get(Doctor, doctor_id)
    if not doc:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Doctor not found."}}), 404

    data = request.get_json() or {}
    status = data.get("status", "").upper()
    if status not in [DoctorStatus.AVAILABLE, DoctorStatus.BUSY, DoctorStatus.BREAK, DoctorStatus.OFFLINE, DoctorStatus.EMERGENCY]:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": "Invalid status."}}), 400

    doc.status = status
    db.session.commit()
    return jsonify({"success": True, "data": doc.to_dict(), "message": f"Doctor status updated to {status}."}), 200


@admin_bp.route("/departments", methods=["GET"])
@require_admin
def get_admin_departments():
    depts = Department.query.all()
    return jsonify({"success": True, "data": [d.to_dict() for d in depts], "message": "Departments list retrieved."}), 200


@admin_bp.route("/departments", methods=["POST"])
@require_admin
def create_department():
    data = request.get_json() or {}
    is_valid, err_msg = validate_required_fields(data, ["name"])
    if not is_valid:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": err_msg}}), 400

    name = data["name"].strip()
    if Department.query.filter_by(name=name).first():
        return jsonify({"success": False, "error": {"code": "DUPLICATE_ERROR", "message": "Department already exists."}}), 409

    dept = Department(name=name, description=data.get("description", ""))
    db.session.add(dept)
    db.session.commit()

    return jsonify({"success": True, "data": dept.to_dict(), "message": "Department created successfully."}), 201


@admin_bp.route("/departments/<int:department_id>", methods=["PUT"])
@require_admin
def update_department(department_id):
    dept = db.session.get(Department, department_id)
    if not dept:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Department not found."}}), 404

    data = request.get_json() or {}
    if "name" in data:
        dept.name = data["name"]
    if "description" in data:
        dept.description = data["description"]
    if "is_active" in data:
        dept.is_active = bool(data["is_active"])

    db.session.commit()
    return jsonify({"success": True, "data": dept.to_dict(), "message": "Department updated successfully."}), 200


@admin_bp.route("/predictions", methods=["GET"])
@require_admin
def get_admin_prediction_logs():
    logs = PredictionLog.query.order_by(PredictionLog.created_at.desc()).limit(100).all()
    return jsonify({"success": True, "data": [l.to_dict() for l in logs], "message": "Prediction logs retrieved."}), 200


@admin_bp.route("/queue-events", methods=["GET"])
@require_admin
def get_admin_queue_events():
    events = QueueEvent.query.order_by(QueueEvent.created_at.desc()).limit(100).all()
    return jsonify({"success": True, "data": [e.to_dict() for e in events], "message": "Queue events retrieved."}), 200
