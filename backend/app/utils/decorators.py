"""
Role-Based Access Control Decorators — backend/app/utils/decorators.py
"""

from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models.user import User, UserRole
from app.extensions import db


def get_current_user():
    """
    Retrieves current User object from JWT identity.
    """
    identity = get_jwt_identity()
    if not identity:
        return None
    if isinstance(identity, dict):
        user_id = identity.get("id")
    elif isinstance(identity, str) and identity.isdigit():
        user_id = int(identity)
    else:
        user_id = identity
    return db.session.get(User, user_id) if user_id else None


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception as e:
            return jsonify({
                "success": False,
                "error": {
                    "code": "UNAUTHORIZED",
                    "message": "Authentication required. Invalid or expired token."
                }
            }), 401

        current_user = get_current_user()
        if not current_user or not current_user.is_active:
            return jsonify({
                "success": False,
                "error": {
                    "code": "FORBIDDEN",
                    "message": "User account is inactive or not found."
                }
            }), 403

        return fn(*args, **kwargs)
    return wrapper


def require_role(roles):
    if isinstance(roles, str):
        roles = [roles]

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
            except Exception:
                return jsonify({
                    "success": False,
                    "error": {
                        "code": "UNAUTHORIZED",
                        "message": "Authentication required."
                    }
                }), 401

            current_user = get_current_user()
            if not current_user or not current_user.is_active:
                return jsonify({
                    "success": False,
                    "error": {
                        "code": "FORBIDDEN",
                        "message": "User account is inactive or not found."
                    }
                }), 403

            if current_user.role not in roles and current_user.role != UserRole.ADMIN:
                return jsonify({
                    "success": False,
                    "error": {
                        "code": "FORBIDDEN",
                        "message": f"Access denied. Required role: {', '.join(roles)}"
                    }
                }), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator


def require_patient(fn):
    return require_role(UserRole.PATIENT)(fn)


def require_doctor(fn):
    return require_role(UserRole.DOCTOR)(fn)


def require_admin(fn):
    return require_role(UserRole.ADMIN)(fn)
