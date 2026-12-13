from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from ..extensions import db
from ..models import User, PetOwner, Doctor

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    required = ("email", "password", "full_name", "role")
    if not all(data.get(k) for k in required):
        return jsonify({"error": "email, password, full_name and role are required"}), 400
    role = data["role"].lower()
    if role not in {"owner", "doctor"}:
        return jsonify({"error": "Registration is only available for owner or doctor"}), 400
    if User.query.filter_by(email=data["email"].strip().lower()).first():
        return jsonify({"error": "Email is already registered"}), 409
    if len(data["password"]) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400
    user = User(email=data["email"].strip().lower(), full_name=data["full_name"].strip(),
                phone=data.get("phone"), role=role)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()
    if role == "owner":
        db.session.add(PetOwner(user_id=user.id, address=data.get("address")))
    else:
        if not data.get("specialization") or not data.get("license_number"):
            db.session.rollback()
            return jsonify({"error": "Doctor specialization and license number are required"}), 400
        db.session.add(Doctor(user_id=user.id, specialization=data["specialization"],
                              license_number=data["license_number"], experience_years=data.get("experience_years", 0),
                              consultation_fee=data.get("consultation_fee", 0)))
    db.session.commit()
    return jsonify({"message": "Account created", "user": user.public()}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    user = User.query.filter_by(email=(data.get("email") or "").strip().lower()).first()
    if not user or not user.is_active or not user.check_password(data.get("password") or ""):
        return jsonify({"error": "Invalid email or password"}), 401
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": token, "user": user.public()})


@auth_bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    return jsonify({"user": user.public() if user else None})

