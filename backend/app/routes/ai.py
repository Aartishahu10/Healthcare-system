from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import get_jwt_identity
from ..extensions import db
from ..models import AIPrediction, ChatHistory
from ..utils.auth import roles_required
from ..services.ai_service import assess_symptoms, validate_image, skin_image_assessment, DISCLAIMER

ai_bp = Blueprint("ai", __name__)


@ai_bp.post("/symptoms")
@roles_required("owner", "doctor")
def symptoms():
    data = request.get_json(silent=True) or {}
    symptoms = data.get("symptoms", [])
    if not isinstance(symptoms, list) or not symptoms:
        return jsonify({"error": "A non-empty symptoms list is required"}), 400
    result = assess_symptoms(symptoms)
    prediction = AIPrediction(user_id=int(get_jwt_identity()), pet_id=data.get("pet_id"),
                             prediction_type="symptom", input_summary=", ".join(symptoms),
                             result_json=result, disclaimer=DISCLAIMER)
    db.session.add(prediction)
    db.session.commit()
    return jsonify({"prediction_id": prediction.id, **result, "disclaimer": DISCLAIMER})


@ai_bp.post("/skin")
@roles_required("owner")
def skin():
    file = request.files.get("image")
    if not file:
        return jsonify({"error": "Image file is required"}), 400
    try:
        array = validate_image(file.stream, file.mimetype)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    result = skin_image_assessment(array)
    prediction = AIPrediction(user_id=int(get_jwt_identity()), pet_id=request.form.get("pet_id"),
                             prediction_type="skin", input_summary=file.filename,
                             result_json=result, disclaimer=DISCLAIMER)
    db.session.add(prediction)
    db.session.commit()
    return jsonify({"prediction_id": prediction.id, **result, "disclaimer": DISCLAIMER})


@ai_bp.post("/chat")
@roles_required("owner", "doctor")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Message is required"}), 400
    user_id = int(get_jwt_identity())
    db.session.add(ChatHistory(user_id=user_id, role="user", message=message))
    response = ("I can provide general pet-care information, but I cannot diagnose or prescribe. "
                "If this is an emergency, contact an emergency veterinarian immediately.")
    db.session.add(ChatHistory(user_id=user_id, role="assistant", message=response))
    db.session.commit()
    return jsonify({"response": response, "disclaimer": DISCLAIMER})

