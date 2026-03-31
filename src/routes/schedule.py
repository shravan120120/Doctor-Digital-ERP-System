# schedule routes
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.extensions import db
from src.models.schedule import Schedule
from src.models.user import User
from src.middleware.auth import protect

schedule_bp = Blueprint("schedule", __name__)

# public schedule - no login needed
@schedule_bp.route("/public", methods=["GET"])
def get_public_schedule():
    schedules = Schedule.query.filter_by(is_available=True).order_by(Schedule.day).all()
    result = []
    for s in schedules:
        result.append(s.to_dict())
    return jsonify(result), 200

# get all schedules
@schedule_bp.route("/", methods=["GET"])
@protect
def get_schedule():
    schedules = Schedule.query.order_by(Schedule.day).all()
    result = []
    for s in schedules:
        result.append(s.to_dict())
    return jsonify(result), 200

# add new schedule
@schedule_bp.route("/", methods=["POST"])
@protect
def add_schedule():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if user.role != "doctor":
        return jsonify({"error": "Only doctors can manage schedules"}), 403

    data = request.get_json()
    if not data.get("day") or not data.get("start_time") or not data.get("end_time"):
        return jsonify({"error": "Day, start time and end time are required"}), 400

    s = Schedule(
        doctor_id=user_id,
        doctor_name=user.name,
        day=data["day"],
        start_time=data["start_time"],
        end_time=data["end_time"],
        mode=data.get("mode", "OPD"),
    )
    db.session.add(s)
    db.session.commit()
    return jsonify({"message": "Schedule added", "schedule": s.to_dict()}), 201

# delete schedule
@schedule_bp.route("/<int:id>", methods=["DELETE"])
@protect
def delete_schedule(id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    schedule = Schedule.query.get_or_404(id)

    if user.role != "admin" and schedule.doctor_id != user_id:
        return jsonify({"error": "Not authorized"}), 403

    db.session.delete(schedule)
    db.session.commit()
    return jsonify({"message": "Schedule deleted"}), 200
