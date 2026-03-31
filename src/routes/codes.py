# registration code routes - admin generates codes for staff registration
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.extensions import db, limiter
from src.models.user import User
from src.models.registration_code import RegistrationCode
from src.middleware.auth import protect
import random
import string
from datetime import datetime

codes_bp = Blueprint("codes", __name__)


def _require_admin():
    """Returns current user if admin, else raises."""
    uid = int(get_jwt_identity())
    user = User.query.get(uid)
    if not user or user.role != "admin":
        return None, jsonify({"error": "Admin access required"}), 403
    return user, None, None


# generate a new registration code (admin only)
@codes_bp.route("/generate", methods=["POST"])
@protect
def generate_code():
    uid = int(get_jwt_identity())
    admin = User.query.get(uid)
    if not admin or admin.role != "admin":
        return jsonify({"error": "Admin access required"}), 403

    data = request.get_json()
    role = data.get("role", "").strip().lower()
    if role not in ("doctor", "receptionist"):
        return jsonify({"error": "Role must be 'doctor' or 'receptionist'"}), 400

    # generate a unique 10-char alphanumeric code
    while True:
        raw = "".join(random.choices(string.ascii_uppercase + string.digits, k=10))
        code_str = raw[:4] + "-" + raw[4:7] + "-" + raw[7:]
        if not RegistrationCode.query.filter_by(code=code_str).first():
            break

    code = RegistrationCode(code=code_str, role=role, created_by=uid)
    db.session.add(code)
    db.session.commit()

    return jsonify({"message": "Code generated", "code": code.to_dict()}), 201


# list all registration codes (admin only)
@codes_bp.route("/", methods=["GET"])
@protect
def list_codes():
    uid = int(get_jwt_identity())
    admin = User.query.get(uid)
    if not admin or admin.role != "admin":
        return jsonify({"error": "Admin access required"}), 403

    codes = RegistrationCode.query.order_by(RegistrationCode.created_at.desc()).all()
    return jsonify([c.to_dict() for c in codes]), 200


# delete a registration code (admin only)
@codes_bp.route("/<int:code_id>", methods=["DELETE"])
@protect
def delete_code(code_id):
    uid = int(get_jwt_identity())
    admin = User.query.get(uid)
    if not admin or admin.role != "admin":
        return jsonify({"error": "Admin access required"}), 403

    code = RegistrationCode.query.get(code_id)
    if not code:
        return jsonify({"error": "Code not found"}), 404
    if code.is_used:
        return jsonify({"error": "Cannot delete a used code"}), 400

    db.session.delete(code)
    db.session.commit()
    return jsonify({"message": "Code deleted"}), 200


# validate a registration code (public - called during registration)
@codes_bp.route("/validate", methods=["POST"])
@limiter.limit("10 per minute")
def validate_code():
    data = request.get_json()
    code_str = (data.get("code") or "").strip().upper()
    role = (data.get("role") or "").strip().lower()

    code = RegistrationCode.query.filter_by(code=code_str, role=role, is_used=False).first()
    if not code:
        return jsonify({"valid": False, "error": "Invalid or already used code"}), 400

    return jsonify({"valid": True, "role": code.role}), 200
