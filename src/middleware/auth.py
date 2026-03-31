# middleware for checking if user is logged in
from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from src.models.user import User

# this function checks if user has valid token
def protect(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            uid = int(get_jwt_identity())
            user = User.query.get(uid)
            if not user:
                return jsonify({"error": "User not found"}), 401
        except Exception as e:
            return jsonify({"error": "Invalid or expired token", "details": str(e)}), 401
        return fn(*args, **kwargs)
    return wrapper

# this function checks if user has the right role
def allow(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
                uid = int(get_jwt_identity())
                user = User.query.get(uid)
                if not user:
                    return jsonify({"error": "User not found"}), 401
                if user.role not in roles:
                    return jsonify({"error": "Access denied. Allowed: " + str(list(roles))}), 403
            except Exception as e:
                return jsonify({"error": "Token error", "details": str(e)}), 401
            return fn(*args, **kwargs)
        return wrapper
    return decorator
