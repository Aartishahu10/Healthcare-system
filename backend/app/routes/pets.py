from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..extensions import db
from ..models import User, Pet
from ..utils.auth import roles_required

pets_bp = Blueprint("pets", __name__)


def owner_for_user(user_id):
    user = db.session.get(User, int(user_id))
    return user.owner if user and user.role == "owner" else None


@pets_bp.get("")
@roles_required("owner", "admin")
def list_pets():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if user.role == "owner":
        pets = Pet.query.filter_by(owner_id=user.owner.id).all()
    else:
        pets = Pet.query.all()
    return jsonify([p.public() for p in pets])


@pets_bp.post("")
@roles_required("owner")
def create_pet():
    data = request.get_json(silent=True) or {}
    if not data.get("name") or not data.get("species"):
        return jsonify({"error": "Pet name and species are required"}), 400
    owner = owner_for_user(get_jwt_identity())
    pet = Pet(owner_id=owner.id, name=data["name"].strip(), species=data["species"].strip(),
              breed=data.get("breed"), sex=data.get("sex"), color=data.get("color"),
              weight_kg=data.get("weight_kg"), medical_notes=data.get("medical_notes"))
    if data.get("date_of_birth"):
        try:
            pet.date_of_birth = datetime.strptime(data["date_of_birth"], "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "date_of_birth must use YYYY-MM-DD"}), 400
    db.session.add(pet)
    db.session.commit()
    return jsonify(pet.public()), 201


@pets_bp.route("/<int:pet_id>", methods=["PUT", "PATCH"])
@roles_required("owner")
def update_pet(pet_id):
    pet = db.session.get(Pet, pet_id)
    owner = owner_for_user(get_jwt_identity())
    if not pet or pet.owner_id != owner.id:
        return jsonify({"error": "Pet not found"}), 404
    data = request.get_json(silent=True) or {}
    for field in ("name", "species", "breed", "sex", "color", "weight_kg", "medical_notes"):
        if field in data:
            setattr(pet, field, data[field])
    db.session.commit()
    return jsonify(pet.public())

