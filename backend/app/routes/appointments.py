from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from ..extensions import db
from ..models import User, Pet, Doctor, Appointment
from ..utils.auth import roles_required

appointments_bp = Blueprint("appointments", __name__)


@appointments_bp.get("")
@roles_required("owner", "doctor", "admin")
def list_appointments():
    user = db.session.get(User, int(get_jwt_identity()))
    if user.role == "owner":
        pet_ids = [p.id for p in user.owner.pets]
        items = Appointment.query.filter(Appointment.pet_id.in_(pet_ids)).order_by(Appointment.scheduled_at.desc()).all()
    elif user.role == "doctor":
        items = Appointment.query.filter_by(doctor_id=user.doctor.id).order_by(Appointment.scheduled_at.desc()).all()
    else:
        items = Appointment.query.order_by(Appointment.scheduled_at.desc()).all()
    return jsonify([{
        "id": x.id, "pet_id": x.pet_id, "pet_name": x.pet.name,
        "doctor_id": x.doctor_id, "doctor_name": x.doctor.user.full_name,
        "scheduled_at": x.scheduled_at.isoformat(), "reason": x.reason,
        "status": x.status, "notes": x.notes
    } for x in items])


@appointments_bp.post("")
@roles_required("owner")
def create_appointment():
    data = request.get_json(silent=True) or {}
    required = ("pet_id", "doctor_id", "scheduled_at", "reason")
    if not all(data.get(k) for k in required):
        return jsonify({"error": "pet_id, doctor_id, scheduled_at and reason are required"}), 400
    user = db.session.get(User, int(get_jwt_identity()))
    pet = db.session.get(Pet, data["pet_id"])
    doctor = db.session.get(Doctor, data["doctor_id"])
    if not pet or pet.owner_id != user.owner.id or not doctor:
        return jsonify({"error": "Invalid pet or doctor"}), 400
    try:
        scheduled = datetime.fromisoformat(data["scheduled_at"].replace("Z", "+00:00"))
    except ValueError:
        return jsonify({"error": "scheduled_at must be ISO-8601"}), 400
    item = Appointment(pet_id=pet.id, doctor_id=doctor.id, scheduled_at=scheduled,
                       reason=data["reason"].strip())
    db.session.add(item)
    db.session.commit()
    return jsonify({"id": item.id, "status": item.status}), 201


@appointments_bp.patch("/<int:appointment_id>/status")
@roles_required("doctor", "admin")
def update_status(appointment_id):
    item = db.session.get(Appointment, appointment_id)
    if not item:
        return jsonify({"error": "Appointment not found"}), 404
    data = request.get_json(silent=True) or {}
    allowed = {"requested", "confirmed", "completed", "cancelled"}
    if data.get("status") not in allowed:
        return jsonify({"error": "Invalid status"}), 400
    item.status = data["status"]
    db.session.commit()
    return jsonify({"id": item.id, "status": item.status})

