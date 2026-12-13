from flask import Blueprint, jsonify
from ..extensions import db
from ..models import User, Pet, Appointment, AIPrediction
from ..utils.auth import roles_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/analytics")
@roles_required("admin")
def analytics():
    return jsonify({
        "users": User.query.count(),
        "pets": Pet.query.count(),
        "appointments": Appointment.query.count(),
        "ai_predictions": AIPrediction.query.count(),
        "appointments_by_status": [
            {"status": status, "count": count}
            for status, count in db.session.query(Appointment.status, db.func.count(Appointment.id))
            .group_by(Appointment.status).all()
        ]
    })


@admin_bp.get("/users")
@roles_required("admin")
def users():
    return jsonify([u.public() for u in User.query.order_by(User.created_at.desc()).all()])

