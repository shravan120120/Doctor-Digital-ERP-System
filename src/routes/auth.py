# auth routes - login, register, profile etc
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from src.extensions import db, limiter, mail
from src.models.user import User
from src.models.registration_code import RegistrationCode
from src.middleware.auth import protect
from flask_mail import Message
import datetime

auth_bp = Blueprint("auth", __name__)

# register new user
@auth_bp.route("/register", methods=["POST"])
@limiter.limit("5 per minute")
def register():
    data = request.get_json()
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    role = data.get("role") or "user"
    specialty = data.get("specialty") or ""

    import re
    if not name or not email or not password or not role:
        return jsonify({"error": "Name, email, password, and role are required"}), 400
    if len(name) < 3:
        return jsonify({"error": "Name must be at least 3 characters"}), 400
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return jsonify({"error": "Invalid email format"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if role == "admin":
        return jsonify({"error": "Admin accounts cannot be created via registration"}), 403
    if role == "doctor" and not specialty:
        return jsonify({"error": "Specialty is required for doctors"}), 400

    # doctor and receptionist require a valid admin-issued access code
    if role in ("doctor", "receptionist"):
        access_code = (data.get("access_code") or "").strip().upper()
        if not access_code:
            return jsonify({"error": "An admin-issued access code is required to register as " + role}), 403
        code_obj = RegistrationCode.query.filter_by(code=access_code, role=role, is_used=False).first()
        if not code_obj:
            return jsonify({"error": "Invalid or expired access code. Contact your hospital admin."}), 403

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email is already registered"}), 409

    user = User(
        name=name, email=email, role=role, specialty=specialty,
        experience=data.get("experience", ""),
        qualification=data.get("qualification", "")
    )
    user.set_password(password)
    db.session.add(user)

    # mark the access code as used
    if role in ("doctor", "receptionist"):
        code_obj = RegistrationCode.query.filter_by(code=(data.get("access_code") or "").strip().upper(), role=role, is_used=False).first()
        if code_obj:
            code_obj.is_used = True
            code_obj.used_by_email = email
            code_obj.used_at = datetime.datetime.utcnow()

    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return jsonify({"message": "Registered successfully", "token": token, "user": user.to_dict()}), 201

# login user
@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    data = request.get_json()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    token = create_access_token(identity=str(user.id))
    return jsonify({"message": "Login successful", "token": token, "user": user.to_dict()}), 200

# get current user profile
@auth_bp.route("/me", methods=["GET"])
@protect
def get_profile():
    user = User.query.get(int(get_jwt_identity()))
    return jsonify(user.to_dict()), 200

# update profile
@auth_bp.route("/update", methods=["PUT"])
@protect
def update_profile():
    user = User.query.get(int(get_jwt_identity()))
    data = request.get_json()
    if data.get("name"):
        user.name = data["name"].strip()
    if data.get("specialty"):
        user.specialty = data["specialty"].strip()
    if data.get("phone"):
        user.phone = data["phone"].strip()
    if data.get("experience"):
        user.experience = data["experience"].strip()
    if data.get("qualification"):
        user.qualification = data["qualification"].strip()
    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict()}), 200

# change password
@auth_bp.route("/change-password", methods=["PUT"])
@protect
def change_password():
    user = User.query.get(int(get_jwt_identity()))
    data = request.get_json()
    old_pass = data.get("old_password") or ""
    new_pass = data.get("new_password") or ""

    if not old_pass or not new_pass:
        return jsonify({"error": "Both old and new password required"}), 400
    if not user.check_password(old_pass):
        return jsonify({"error": "Current password is incorrect"}), 400
    if len(new_pass) < 6:
        return jsonify({"error": "New password must be at least 6 characters"}), 400

    user.set_password(new_pass)
    db.session.commit()
    return jsonify({"message": "Password changed successfully"}), 200

# forgot password
@auth_bp.route("/forgot-password", methods=["POST"])
@limiter.limit("3 per minute")
def forgot_password():
    data = request.get_json()
    email = (data.get("email") or "").strip().lower()
    user = User.query.filter_by(email=email).first()
    
    if user:
        reset_token = create_access_token(identity=str(user.id), expires_delta=datetime.timedelta(minutes=15))
        reset_link = f"http://localhost:5000/reset-password.html?token={reset_token}"
        msg = Message("Password Reset Request", recipients=[email])
        msg.body = f"Hello {user.name},\n\nYou requested to reset your password. Click the link below to set a new password:\n\n{reset_link}\n\nThis link will expire in 15 minutes.\n\nIf you did not request this, please ignore this email.\n\nRegards,\nVanshi Care Team"
        try:
            mail.send(msg)
            return jsonify({"message": "If the email is registered, a password reset link has been sent."}), 200
        except Exception as e:
            print("Mail Error:", e)
            return jsonify({
                "message": "Mail server not configured. For development, use this link:", 
                "dev_link": reset_link
            }), 200

    return jsonify({"message": "If the email is registered, a password reset link has been sent."}), 200

# reset password
@auth_bp.route("/reset-password", methods=["POST"])
@limiter.limit("3 per minute")
@jwt_required()
def reset_password():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({"error": "User not found"}), 404
        
    data = request.get_json()
    new_pass = data.get("password") or ""
    
    if len(new_pass) < 6:
        return jsonify({"error": "New password must be at least 6 characters"}), 400
        
    user.set_password(new_pass)
    db.session.commit()
    return jsonify({"message": "Password has been successfully reset."}), 200
