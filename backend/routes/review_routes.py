"""
Review routes
GET  /api/products/<id>/reviews   — list reviews for a product (public)
POST /api/products/<id>/reviews   — submit a review (auth required)
DELETE /api/reviews/<id>          — delete a review (admin or author)
"""

from flask import Blueprint, jsonify, request, g
from extensions import db
from models import Review, Product, User
from auth import require_auth, require_admin, optional_auth
from services import cloudinary_service

review_bp = Blueprint('reviews', __name__)


@review_bp.route('/api/products/<int:product_id>/reviews', methods=['GET'])
@optional_auth
def list_reviews(product_id):
    Product.query.get_or_404(product_id)
    reviews = (
        Review.query
        .filter_by(product_id=product_id)
        .order_by(Review.created_at.desc())
        .all()
    )
    return jsonify([r.to_dict() for r in reviews]), 200


@review_bp.route('/api/products/<int:product_id>/reviews', methods=['POST'])
@require_auth
def create_review(product_id):
    product = Product.query.filter_by(id=product_id, is_active=True).first_or_404()

    # Support both JSON and multipart (when uploading an image)
    if request.content_type and 'multipart' in request.content_type:
        rating = int(request.form.get('rating', 0))
        title  = request.form.get('title', '')
        body   = request.form.get('body', '')
    else:
        data   = request.get_json(force=True)
        rating = int(data.get('rating', 0))
        title  = data.get('title', '')
        body   = data.get('body', '')

    if not (1 <= rating <= 5):
        return jsonify({'error': 'Rating must be between 1 and 5'}), 400

    user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()

    review = Review(
        product_id=product_id,
        user_id=user.id if user else None,
        rating=rating,
        title=title,
        body=body,
    )
    db.session.add(review)
    db.session.flush()

    # Optional image upload
    if 'image' in request.files:
        result = cloudinary_service.upload_review_image(request.files['image'], review.id)
        review.image_url            = result['url']
        review.cloudinary_public_id = result['public_id']

    db.session.commit()

    # Recalculate product rating
    all_ratings = [r.rating for r in product.reviews]
    product.rating       = round(sum(all_ratings) / len(all_ratings), 2)
    product.review_count = len(all_ratings)
    db.session.commit()

    return jsonify(review.to_dict()), 201


@review_bp.route('/api/reviews/<int:review_id>', methods=['DELETE'])
@require_auth
def delete_review(review_id):
    review = Review.query.get_or_404(review_id)
    user   = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()

    is_admin  = user and user.is_admin
    is_author = user and review.user_id == user.id

    if not (is_admin or is_author):
        return jsonify({'error': 'Forbidden'}), 403

    if review.cloudinary_public_id:
        cloudinary_service.delete_image(review.cloudinary_public_id)

    product = review.product
    db.session.delete(review)
    db.session.commit()

    # Recalculate product rating
    remaining = [r.rating for r in product.reviews]
    product.rating       = round(sum(remaining) / len(remaining), 2) if remaining else 0
    product.review_count = len(remaining)
    db.session.commit()

    return jsonify({'message': 'Review deleted'}), 200
