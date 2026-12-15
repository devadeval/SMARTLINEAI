"""
Auth Blueprint — backend/app/routes/auth.py
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from app.extensions import db
from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.utils.decorators import require_auth, get_current_user
from app.utils.validators import validate_email, validate_phone, validate_required_fields

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    is_valid, err_msg = validate_required_fields(data, ["name", "email", "phone", "password"])
    if not is_valid:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": err_msg}}), 400

    email = data["email"].strip().lower()
    phone = data["phone"].strip()

    if not validate_email(email):
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": "Invalid email address format."}}), 400

    if not validate_phone(phone):
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": "Invalid phone number format."}}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "error": {"code": "DUPLICATE_ERROR", "message": "Email is already registered."}}), 409

    if User.query.filter_by(phone=phone).first():
        return jsonify({"success": False, "error": {"code": "DUPLICATE_ERROR", "message": "Phone number is already registered."}}), 409

    role = data.get("role", UserRole.PATIENT).upper()
    if role not in [UserRole.PATIENT, UserRole.DOCTOR, UserRole.ADMIN]:
        role = UserRole.PATIENT

    user = User(
        name=data["name"].strip(),
        email=email,
        phone=phone,
        role=role
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()

    if role == UserRole.PATIENT:
        patient = Patient(
            user_id=user.id,
            age=data.get("age", 30),
            gender=data.get("gender", "M"),
            city=data.get("city", "Coimbatore")
        )
        db.session.add(patient)

    db.session.commit()

    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        "success": True,
        "message": "User registered successfully.",
        "data": {
            "user": user.to_dict(),
            "token": access_token
        }
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    is_valid, err_msg = validate_required_fields(data, ["email", "password"])
    if not is_valid:
        return jsonify({"success": False, "error": {"code": "VALIDATION_ERROR", "message": err_msg}}), 400

    identifier = data["email"].strip().lower()
    user = User.query.filter((User.email == identifier) | (User.phone == identifier)).first()

    if not user or not user.check_password(data["password"]):
        return jsonify({"success": False, "error": {"code": "AUTH_ERROR", "message": "Invalid email or password."}}), 401

    if not user.is_active:
        return jsonify({"success": False, "error": {"code": "FORBIDDEN", "message": "Account is inactive."}}), 403

    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        "success": True,
        "message": "Login successful.",
        "data": {
            "user": user.to_dict(),
            "token": access_token
        }
    }), 200


@auth_bp.route("/me", methods=["GET"])
@require_auth
def get_current_user_profile():
    user = get_current_user()
    if not user:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "User not found."}}), 404

    res_data = user.to_dict()
    if user.role == UserRole.PATIENT and user.patient_profile:
        res_data["patient_info"] = user.patient_profile.to_dict()
    elif user.role == UserRole.DOCTOR and user.doctor_profile:
        res_data["doctor_info"] = user.doctor_profile.to_dict()

    return jsonify({
        "success": True,
        "data": res_data,
        "message": "Profile retrieved successfully."
    }), 200


@auth_bp.route("/logout", methods=["POST"])
@require_auth
def logout():
    return jsonify({
        "success": True,
        "message": "Logged out successfully."
    }), 200
