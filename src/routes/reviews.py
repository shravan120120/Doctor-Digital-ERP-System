# reviews routes
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.extensions import db, socketio
from src.models.review import Review
from src.models.user import User

reviews_bp = Blueprint("reviews", __name__)

# get all reviews - public, no login needed
@reviews_bp.route("/public", methods=["GET"])
def get_public_reviews():
    reviews = Review.query.order_by(Review.created_at.desc()).all()
    result = []
    for r in reviews:
        result.append(r.to_dict())
    return jsonify(result), 200

# submit a review - login required
@reviews_bp.route("/", methods=["POST"])
@jwt_required()
def submit_review():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    import bleach
    data = request.get_json()
    raw_text = data.get("text", "").strip()
    text = bleach.clean(raw_text)
    rating = data.get("rating", 5)

    if not text:
        return jsonify({"error": "Review text is required"}), 400

    if not isinstance(rating, int) or rating < 1 or rating > 5:
        return jsonify({"error": "Rating must be between 1 and 5"}), 400

    review = Review(
        user_id=user.id,
        user_name=user.name,
        user_role=user.role,
        rating=rating,
        text=text
    )
    db.session.add(review)
    db.session.commit()

    review_data = review.to_dict()

    # emit to all clients for real-time update
    socketio.emit("newReview", review_data)

    return jsonify({"message": "Review submitted", "data": review_data}), 201

# delete own review - login required
@reviews_bp.route("/<int:review_id>", methods=["DELETE"])
@jwt_required()
def delete_review(review_id):
    user_id = get_jwt_identity()
    review = Review.query.get(review_id)

    if not review:
        return jsonify({"error": "Review not found"}), 404

    # only the author or admin can delete
    user = User.query.get(user_id)
    if review.user_id != user_id and (not user or user.role != "admin"):
        return jsonify({"error": "Not authorized"}), 403

    db.session.delete(review)
    db.session.commit()

    # emit delete event for real-time
    socketio.emit("deleteReview", {"id": review_id})

    return jsonify({"message": "Review deleted"}), 200
