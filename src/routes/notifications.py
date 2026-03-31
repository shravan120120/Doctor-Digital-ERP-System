# notifications routes
from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity
from src.extensions import db
from src.models.notification import Notification
from src.models.user import User
from src.middleware.auth import protect

notif_bp = Blueprint("notifications", __name__)

# get notifications for user
@notif_bp.route("/", methods=["GET"])
@protect
def get_notifications():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    notifs = Notification.query.filter(
        db.or_(
            Notification.to_user == user_id,
            Notification.to_role == user.role
        )
    ).order_by(Notification.created_at.desc()).limit(50).all()
    
    result = []
    for n in notifs:
        result.append(n.to_dict())
    return jsonify(result), 200

# mark all notifications as read
@notif_bp.route("/mark-read", methods=["PUT"])
@protect
def mark_read():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    Notification.query.filter(
        db.or_(Notification.to_user == user_id, Notification.to_role == user.role),
        Notification.is_read == False
    ).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "All notifications marked read"}), 200
