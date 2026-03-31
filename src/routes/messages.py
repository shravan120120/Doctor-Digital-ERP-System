# messages routes
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.extensions import db, socketio
from src.models.message import Message
from src.models.user import User
from src.middleware.auth import protect

msg_bp = Blueprint("messages", __name__)

# get all messages for user
@msg_bp.route("/", methods=["GET"])
@protect
def get_messages():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    msgs = Message.query.filter(
        db.or_(
            Message.to_user == user_id,
            Message.to_room == user.role
        )
    ).order_by(Message.created_at.desc()).limit(100).all()
    
    result = []
    for m in msgs:
        result.append(m.to_dict())
    return jsonify(result), 200

# get unread message count
@msg_bp.route("/unread-count", methods=["GET"])
@protect
def unread_count():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    count = Message.query.filter(
        db.or_(Message.to_user == user_id, Message.to_room == user.role),
        Message.is_read == False
    ).count()
    return jsonify({"unread": count}), 200

# send new message
@msg_bp.route("/", methods=["POST"])
@protect
def send_message():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    import bleach
    data = request.get_json()

    if not data.get("text"):
        return jsonify({"error": "Message text is required"}), 400

    clean_text = bleach.clean(data["text"])

    msg = Message(
        from_user=user_id,
        from_name=user.name,
        from_role=user.role,
        to_user=data.get("to_user"),
        to_room=data.get("to_room"),
        text=clean_text,
    )
    db.session.add(msg)
    db.session.commit()

    # sending realtime notification
    if data.get("to_user"):
        room = "user_" + str(data["to_user"])
    else:
        room = data.get("to_room")
    
    if room:
        socketio.emit("receiveMessage", msg.to_dict(), room=room)

    return jsonify({"message": "Sent", "data": msg.to_dict()}), 201

# mark all messages as read
@msg_bp.route("/mark-read", methods=["PUT"])
@protect
def mark_read():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    Message.query.filter(
        db.or_(Message.to_user == user_id, Message.to_room == user.role),
        Message.is_read == False
    ).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "Marked as read"}), 200
