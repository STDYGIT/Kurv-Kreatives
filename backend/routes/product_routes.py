"""
Product routes
GET  /api/products                  — paginated public storefront list
GET  /api/products/<id>             — single product detail
POST /api/products                  — create product (admin)
PUT  /api/products/<id>             — update product (admin)
DELETE /api/products/<id>           — soft-delete product (admin)
POST /api/products/<id>/images      — upload product image (admin, multipart)
DELETE /api/products/<id>/images/<img_id> — delete image (admin)
"""

from flask import Blueprint, jsonify, request, current_app, g
from sqlalchemy.orm import joinedload
from extensions import db
from models import Product, ProductImage, ProductAttribute, Category
from auth import require_admin, optional_auth
from services import cloudinary_service
import logging

log = logging.getLogger('app.products')

product_bp = Blueprint('products', __name__, url_prefix='/api/products')


import time
import math

_products_cache = {
    'data': None,
    'timestamp': 0
}
CACHE_TTL = 300  # 5 minutes

def invalidate_product_cache():
    global _products_cache
    _products_cache['data'] = None
    _products_cache['timestamp'] = 0

def get_cached_products():
    global _products_cache
    if _products_cache['data'] is not None and time.time() - _products_cache['timestamp'] < CACHE_TTL:
        return _products_cache['data']
    
    query = Product.query.options(
        joinedload(Product.category),
        joinedload(Product.images),
        joinedload(Product.attributes)
    ).order_by(Product.created_at.desc())
    
    products_data = [p.to_dict(full=True) for p in query.all()]
    _products_cache['data'] = products_data
    _products_cache['timestamp'] = time.time()
    return products_data

# ─── Public: list products ────────────────────────────────────────────────────

@product_bp.route('', methods=['GET'])
@optional_auth
def list_products():
    page     = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 12, type=int), 1000)
    category = request.args.get('category')          # filter by category slug
    search   = request.args.get('q', '').strip()
    show_all = request.args.get('all', 'false').lower() == 'true'
    is_admin = False
    if getattr(g, 'clerk_user_id', None):
        from models import User
        user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
        is_admin = user and user.is_admin
    
    products_data = get_cached_products()

    # Filter out inactive products and categories if not admin or show_all is false
    if not (is_admin and show_all):
        active_cats = {c.name: c.is_active for c in Category.query.all()}
        products_data = [
            p for p in products_data 
            if p.get('is_active') and (p.get('category') is None or active_cats.get(p.get('category')))
        ]

    # Apply filters in Python to save DB round-trips
    if category:
        cat_lower = category.lower()
        products_data = [p for p in products_data if p.get('category') and p['category'].lower() == cat_lower]

    if search:
        search_lower = search.lower()
        products_data = [p for p in products_data if 
            search_lower in p['name'].lower() or 
            (p['tagline'] and search_lower in p['tagline'].lower()) or 
            (p['description'] and search_lower in p['description'].lower())
        ]

    total = len(products_data)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_items = products_data[start:end]
    
    pages = math.ceil(total / per_page) if total > 0 else 1

    return jsonify({
        'products': paginated_items,
        'total': total,
        'page': page,
        'pages': pages,
        'per_page': per_page,
    }), 200


# ─── Public: single product ───────────────────────────────────────────────────

@product_bp.route('/<int:product_id>', methods=['GET'])
@optional_auth
def get_product(product_id):
    product = Product.query.filter_by(id=product_id).options(
        joinedload(Product.category),
        joinedload(Product.images),
        joinedload(Product.attributes)
    ).first()
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404

    is_admin = False
    if getattr(g, 'clerk_user_id', None):
        from models import User
        user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
        is_admin = user and user.is_admin
    
    # If not admin, verify it's active and its category is active
    if not is_admin:
        if not product.is_active:
            return jsonify({'error': 'Product not found'}), 404
        if product.category and not product.category.is_active:
            return jsonify({'error': 'Product not found'}), 404

    return jsonify(product.to_dict(full=True)), 200


# ─── Admin: create product ────────────────────────────────────────────────────

@product_bp.route('', methods=['POST'])
@require_admin
def create_product():
    data = request.get_json(force=True)

    required = ['name', 'price']
    missing  = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({'error': f'Missing fields: {", ".join(missing)}'}), 400

    # Validate tags (max 7)
    tags_raw = data.get('tags', '')
    if isinstance(tags_raw, list):
        tags_raw = ','.join(tags_raw[:7])
    elif isinstance(tags_raw, str):
        tags_list = [t.strip() for t in tags_raw.split(',') if t.strip()][:7]
        tags_raw = ','.join(tags_list)

    product = Product(
        name=data['name'],
        tagline=data.get('tagline'),
        description=data.get('description'),
        description_short=data.get('description_short'),
        tags=tags_raw,
        price=data['price'],
        shipping_charge=data.get('shipping_charge', 0),
        stock=data.get('stock', 0),
        category_id=data.get('category_id') or None,
    )
    db.session.add(product)
    db.session.flush()   # get product.id before commit

    # Add attributes (sizes, colors, details)
    for attr in data.get('attributes', []):
        db.session.add(ProductAttribute(
            product_id=product.id,
            attr_type=attr['attr_type'],
            value=attr['value'],
        ))

    db.session.commit()
    invalidate_product_cache()
    return jsonify(product.to_dict(full=True)), 201


# ─── Admin: update product ────────────────────────────────────────────────────

@product_bp.route('/<int:product_id>', methods=['PUT'])
@require_admin
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data    = request.get_json(force=True)

    for field in ['name', 'tagline', 'description', 'description_short', 'price', 'shipping_charge', 'stock', 'category_id', 'is_active']:
        if field in data:
            val = data[field]
            if field == 'category_id' and val == '':
                val = None
            setattr(product, field, val)

    if 'tags' in data:
        tags_raw = data['tags']
        if isinstance(tags_raw, list):
            tags_raw = ','.join(tags_raw[:7])
        elif isinstance(tags_raw, str):
            tags_list = [t.strip() for t in tags_raw.split(',') if t.strip()][:7]
            tags_raw = ','.join(tags_list)
        product.tags = tags_raw

    # Replace attributes if provided
    if 'attributes' in data:
        ProductAttribute.query.filter_by(product_id=product.id).delete()
        for attr in data['attributes']:
            db.session.add(ProductAttribute(
                product_id=product.id,
                attr_type=attr['attr_type'],
                value=attr['value'],
            ))

    db.session.commit()
    invalidate_product_cache()
    return jsonify(product.to_dict(full=True)), 200


# ─── Admin: soft-delete product ───────────────────────────────────────────────

@product_bp.route('/<int:product_id>', methods=['DELETE'])
@require_admin
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    product.is_active = False
    db.session.commit()
    invalidate_product_cache()
    return jsonify({'message': f'Product {product_id} deactivated'}), 200


# --- Admin: upload image ---

@product_bp.route('/<int:product_id>/images', methods=['POST'])
@require_admin
def upload_image(product_id):
    log.info("UPLOAD  product image requested  [product_id=%s]", product_id)
    product = Product.query.get_or_404(product_id)

    if len(product.images) >= 4:
        log.warning("UPLOAD  rejected — product %s already has 4 images", product_id)
        return jsonify({'error': 'Maximum 4 images allowed per product'}), 400

    if 'image' not in request.files:
        log.warning("UPLOAD  rejected — no image key in multipart form  [product_id=%s]", product_id)
        return jsonify({'error': 'No image file provided (key: "image")'}), 400

    file = request.files['image']
    log.info("UPLOAD  sending to Cloudinary  [product_id=%s  filename=%s  size=%s bytes]",
             product_id, file.filename, request.content_length)
    result = cloudinary_service.upload_product_image(file, product_id)
    log.info("UPLOAD  Cloudinary OK  [product_id=%s  public_id=%s  url=%s]",
             product_id, result.get('public_id'), result.get('url'))

    sort_order = len(product.images)
    img = ProductImage(
        product_id=product_id,
        url=result['url'],
        cloudinary_public_id=result['public_id'],
        sort_order=sort_order,
    )
    db.session.add(img)
    db.session.commit()
    invalidate_product_cache()
    log.info("UPLOAD  product image saved to DB  [img_id=%s  product_id=%s]", img.id, product_id)
    return jsonify(img.to_dict()), 201


# --- Admin: delete image ---

@product_bp.route('/<int:product_id>/images/<int:img_id>', methods=['DELETE'])
@require_admin
def delete_image(product_id, img_id):
    log.info("DELETE  product image  [product_id=%s  img_id=%s]", product_id, img_id)
    img = ProductImage.query.filter_by(id=img_id, product_id=product_id).first_or_404()
    log.info("DELETE  removing from Cloudinary  [public_id=%s]", img.cloudinary_public_id)
    cloudinary_service.delete_image(img.cloudinary_public_id)
    db.session.delete(img)
    db.session.commit()
    invalidate_product_cache()
    log.info("DELETE  product image removed  [img_id=%s  product_id=%s]", img_id, product_id)
    return jsonify({'message': 'Image deleted'}), 200


# --- Admin: set primary image ---

@product_bp.route('/<int:product_id>/images/<int:img_id>/primary', methods=['PUT'])
@require_admin
def set_primary_image(product_id, img_id):
    log.info("SET_PRIMARY  product image  [product_id=%s  img_id=%s]", product_id, img_id)
    product = Product.query.get_or_404(product_id)
    
    target_img = None
    for img in product.images:
        if img.id == img_id:
            target_img = img
            img.sort_order = 0
        else:
            img.sort_order = (img.sort_order or 0) + 1
            
    if not target_img:
        log.warning("SET_PRIMARY  image not found  [product_id=%s  img_id=%s]", product_id, img_id)
        return jsonify({'error': 'Image not found'}), 404
        
    db.session.commit()
    invalidate_product_cache()
    log.info("SET_PRIMARY  done  [product_id=%s  new_primary_img_id=%s]", product_id, img_id)
    return jsonify({'message': 'Primary image updated', 'product': product.to_dict(full=True)}), 200
