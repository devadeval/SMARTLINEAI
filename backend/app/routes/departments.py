"""
Departments Blueprint — backend/app/routes/departments.py
"""

from flask import Blueprint, jsonify
from app.models.department import Department

departments_bp = Blueprint("departments", __name__, url_prefix="/api/departments")


@departments_bp.route("/", methods=["GET"])
def get_all_departments():
    depts = Department.query.filter_by(is_active=True).all()
    res = []
    for d in depts:
        d_dict = d.to_dict()
        d_dict["available_doctors"] = [doc.to_dict() for doc in d.doctors if doc.user]
        res.append(d_dict)

    return jsonify({"success": True, "data": res, "message": "Departments list retrieved."}), 200


@departments_bp.route("/<int:department_id>", methods=["GET"])
def get_department_by_id(department_id):
    dept = Department.query.get_or_404(department_id)
    res_data = dept.to_dict()
    res_data["available_doctors"] = [doc.to_dict() for doc in dept.doctors if doc.user]
    return jsonify({"success": True, "data": res_data, "message": "Department retrieved."}), 200
