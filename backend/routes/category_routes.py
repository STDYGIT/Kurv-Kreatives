"""
Category routes
GET  /api/categories           — list all categories (active only for public, all for admin)
POST /api/categories           — create category (admin only)
PUT  /api/categories/<id>      — update category (admin only)
"""

from flask import Blueprint, jsonify, request, g
from extensions import db
from models import Category
from auth import require_admin, optional_auth
from services import cloudinary_service
import logging

log = logging.getLogger('app.categories')

category_bp = Blueprint('categories', __name__, url_prefix='/api/categories')


@category_bp.route('', methods=['GET'])
@optional_auth
def list_categories():
    show_all = request.args.get('all', 'false').lower() == 'true'
    is_admin = False
    if getattr(g, 'clerk_user_id', None):
        from models import User
        user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
        is_admin = user and user.is_admin

    if is_admin and show_all:
        cats = Category.query.order_by(Category.sort_order.asc(), Category.name.asc()).all()
    else:
        from models import Product
        cats = Category.query.join(Product).filter(
            Category.is_active == True,
            Product.is_active == True
        ).distinct().order_by(Category.sort_order.asc(), Category.name.asc()).all()

    return jsonify([c.to_dict() for c in cats]), 200


@category_bp.route('', methods=['POST'])
@require_admin
def create_category():
    data = request.get_json(force=True)
    name = (data.get('name') or '').strip()
    slug = (data.get('slug') or name.lower().replace(' ', '-')).strip()
    log.info("CREATE  category  [name=%s  slug=%s]", name, slug)

    if not name:
        log.warning("CREATE  rejected — name is required")
        return jsonify({'error': 'name is required'}), 400

    if Category.query.filter_by(slug=slug).first():
        log.warning("CREATE  rejected — slug already exists  [slug=%s]", slug)
        return jsonify({'error': f'Category with slug "{slug}" already exists'}), 409

    # Determine next sort_order
    max_order = db.session.query(db.func.max(Category.sort_order)).scalar()
    next_order = (max_order + 1) if max_order is not None else 0

    cat = Category(name=name, slug=slug, description=data.get('description'), sort_order=next_order)
    db.session.add(cat)
    db.session.commit()
    log.info("CREATE  category saved  [id=%s  name=%s  sort_order=%s]", cat.id, cat.name, cat.sort_order)
    return jsonify(cat.to_dict()), 201


@category_bp.route('/<int:cat_id>', methods=['PUT'])
@require_admin
def update_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    data = request.get_json(force=True)
    log.info("UPDATE  category  [id=%s  fields=%s]", cat_id, list(data.keys()))

    if 'name' in data:
        cat.name = data['name']
    if 'slug' in data:
        cat.slug = data['slug']
    if 'description' in data:
        cat.description = data['description']
    if 'is_active' in data:
        cat.is_active = bool(data['is_active'])
    if 'image_url' in data:
        cat.image_url = data['image_url']
    if 'sort_order' in data:
        cat.sort_order = int(data['sort_order'])

    db.session.commit()
    log.info("UPDATE  category saved  [id=%s  name=%s  is_active=%s]", cat.id, cat.name, cat.is_active)
    return jsonify(cat.to_dict()), 200


@category_bp.route('/<int:cat_id>/image', methods=['POST'])
@require_admin
def upload_category_image(cat_id):
    log.info("UPLOAD  category image  [cat_id=%s]", cat_id)
    cat = Category.query.get_or_404(cat_id)
    if 'image' not in request.files:
        log.warning("UPLOAD  rejected — no image key in form  [cat_id=%s]", cat_id)
        return jsonify({'error': 'No image file provided'}), 400
        
    file = request.files['image']
    log.info("UPLOAD  sending to Cloudinary  [cat_id=%s  filename=%s]", cat_id, file.filename)
    result = cloudinary_service.upload_setting_image(file, f"category_{cat_id}")
    log.info("UPLOAD  Cloudinary OK  [cat_id=%s  url=%s]", cat_id, result.get('url'))
    cat.image_url = result['url']
    db.session.commit()
    log.info("UPLOAD  category image saved  [cat_id=%s]", cat_id)
    return jsonify(cat.to_dict()), 200


@category_bp.route('/reorder', methods=['PUT'])
@require_admin
def reorder_categories():
    data = request.get_json(force=True)
    cat_ids = data.get('order', [])
    log.info("REORDER  categories  [new_order=%s]", cat_ids)
    
    if not isinstance(cat_ids, list):
        log.warning("REORDER  rejected — order must be a list")
        return jsonify({'error': 'order must be a list of category IDs'}), 400
        
    for index, cat_id in enumerate(cat_ids):
        cat = Category.query.get(cat_id)
        if cat:
            cat.sort_order = index
            
    db.session.commit()
    log.info("REORDER  categories saved  [count=%s]", len(cat_ids))
    return jsonify({'message': 'Categories reordered successfully'}), 200

