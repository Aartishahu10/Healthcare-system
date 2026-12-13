from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity
from ..extensions import db
from ..models import Notification
from ..utils.auth import roles_required

notifications_bp = Blueprint("notifications", __name__)


@notifications_bp.get("/notifications")
@roles_required("owner", "doctor", "admin")
def notifications():
    items = Notification.query.filter_by(user_id=int(get_jwt_identity())).order_by(
        Notification.created_at.desc()).all()
    return jsonify([{"id": n.id, "title": n.title, "message": n.message,
                     "read_at": n.read_at.isoformat() if n.read_at else None,
                     "created_at": n.created_at.isoformat()} for n in items])
