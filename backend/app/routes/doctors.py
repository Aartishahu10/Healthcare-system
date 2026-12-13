from flask import Blueprint, jsonify
from ..models import Doctor
from ..utils.auth import roles_required

doctors_bp = Blueprint("doctors", __name__)


@doctors_bp.get("/doctors")
@roles_required("owner", "doctor", "admin")
def list_doctors():
    return jsonify([{
        "id": d.id,
        "full_name": d.user.full_name,
        "specialization": d.specialization,
        "experience_years": d.experience_years,
        "consultation_fee": float(d.consultation_fee or 0),
    } for d in Doctor.query.all()])
