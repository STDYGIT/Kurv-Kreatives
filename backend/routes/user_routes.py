"""
User & Address routes
GET  /api/users/me              — get current user profile (auth required)
PUT  /api/users/me              — update profile (auth required)
GET  /api/users/me/orders       — list current user's orders (auth required)
POST /api/users/sync            — upsert user from Clerk webhook / first login
GET  /api/users/me/addresses    — list addresses
POST /api/users/me/addresses    — add address
PUT  /api/users/me/addresses/<id>  — update address
DELETE /api/users/me/addresses/<id> — delete address

Admin only:
GET  /api/users                 — list all users (admin)
PUT  /api/users/<id>/admin      — toggle admin flag
"""

from flask import Blueprint, jsonify, request, g
from sqlalchemy.orm import joinedload
from extensions import db
from models import User, Address, Order
from auth import require_auth, require_admin

user_bp = Blueprint('users', __name__, url_prefix='/api/users')


# ─── Sync / upsert user on first login ───────────────────────────────────────

@user_bp.route('/sync', methods=['POST'])
@require_auth
def sync_user():
    """
    Called by the frontend after Clerk sign-in to ensure the user exists in DB.
    Creates the user if they don't exist yet.
    """
    from flask import current_app
    data    = request.get_json(force=True) or {}
    current_app.logger.info(f"[sync_user] clerk_user_id={g.clerk_user_id}, data={data}")
    user    = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()

    if not user:
        email = data.get('email')
        if not email:
            return jsonify({'error': 'email is required on first sync'}), 400

        # Check for existing user by email (e.g. guest checkout)
        user = User.query.filter_by(email=email).first()
        if user:
            user.clerk_user_id = g.clerk_user_id
            current_app.logger.info(f"[sync_user] Linked existing user {user.id} to clerk_user_id={g.clerk_user_id}")
        else:
            user = User(
                clerk_user_id=g.clerk_user_id,
                email=email,
                name=data.get('name'),
                phone=data.get('phone'),
                profile_image_url=data.get('image_url')
            )
            db.session.add(user)
            current_app.logger.info(f"[sync_user] Created new user email={email}")

    # Update name/phone if provided
    if data.get('name'):
        user.name  = data['name']
    if data.get('phone'):
        user.phone = data['phone']
    if data.get('image_url'):
        user.profile_image_url = data['image_url']

    db.session.commit()
    current_app.logger.info(f"[sync_user] ✅ Synced user id={user.id}, email={user.email}, name={user.name}")
    return jsonify(user.to_dict()), 200


# ─── Current user profile ─────────────────────────────────────────────────────

@user_bp.route('/me', methods=['GET'])
@require_auth
def get_me():
    user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
    if not user:
        return jsonify({'error': 'User not found — call /sync first'}), 404
    return jsonify(user.to_dict()), 200


@user_bp.route('/me', methods=['PUT'])
@require_auth
def update_me():
    user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
    if not user:
        return jsonify({'error': 'User not found — call /sync first'}), 404

    data = request.get_json(force=True)
    for field in ['name', 'phone', 'delivery_address']:
        if field in data:
            setattr(user, field, data[field])

    db.session.commit()
    return jsonify(user.to_dict()), 200


# ─── Current user orders ──────────────────────────────────────────────────────

@user_bp.route('/me/orders', methods=['GET'])
@require_auth
def my_orders():
    user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
    if not user:
        return jsonify([]), 200

    orders = (
        Order.query
        .options(joinedload(Order.items))
        .filter_by(user_id=user.id)
        .order_by(Order.placed_at.desc())
        .all()
    )
    return jsonify([o.to_dict() for o in orders]), 200


# ─── Addresses ────────────────────────────────────────────────────────────────

@user_bp.route('/me/addresses', methods=['GET'])
@require_auth
def list_addresses():
    user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
    if not user:
        return jsonify([]), 200
    return jsonify([a.to_dict() for a in user.addresses]), 200


@user_bp.route('/me/addresses', methods=['POST'])
@require_auth
def add_address():
    user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
    if not user:
        return jsonify({'error': 'User not found — call /sync first'}), 404

    data = request.get_json(force=True)
    required = ['street', 'city']
    missing  = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({'error': f'Missing: {", ".join(missing)}'}), 400

    # If new address is default, clear existing defaults
    if data.get('is_default'):
        for a in user.addresses:
            a.is_default = False

    address = Address(
        user_id=user.id,
        label=data.get('label', 'Home'),
        street=data['street'],
        city=data['city'],
        state=data.get('state'),
        postal_code=data.get('postal_code'),
        country=data.get('country', 'India'),
        is_default=data.get('is_default', False),
    )
    db.session.add(address)
    db.session.commit()
    return jsonify(address.to_dict()), 201


@user_bp.route('/me/addresses/<int:addr_id>', methods=['PUT'])
@require_auth
def update_address(addr_id):
    user    = User.query.filter_by(clerk_user_id=g.clerk_user_id).first_or_404()
    address = Address.query.filter_by(id=addr_id, user_id=user.id).first_or_404()

    data = request.get_json(force=True)
    for field in ['label', 'street', 'city', 'state', 'postal_code', 'country']:
        if field in data:
            setattr(address, field, data[field])

    if data.get('is_default'):
        for a in user.addresses:
            a.is_default = False
        address.is_default = True

    db.session.commit()
    return jsonify(address.to_dict()), 200


@user_bp.route('/me/addresses/<int:addr_id>', methods=['DELETE'])
@require_auth
def delete_address(addr_id):
    user    = User.query.filter_by(clerk_user_id=g.clerk_user_id).first_or_404()
    address = Address.query.filter_by(id=addr_id, user_id=user.id).first_or_404()
    db.session.delete(address)
    db.session.commit()
    return jsonify({'message': 'Address deleted'}), 200


# ─── Admin: list all users ────────────────────────────────────────────────────

@user_bp.route('', methods=['GET'])
@require_admin
def list_users():
    page     = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)

    paginated = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify({
        'users': [u.to_dict() for u in paginated.items],
        'total': paginated.total,
        'page': paginated.page,
        'pages': paginated.pages,
    }), 200


# ─── Admin: toggle admin flag ─────────────────────────────────────────────────

@user_bp.route('/<int:user_id>/admin', methods=['PUT'])
@require_admin
def set_admin(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json(force=True)
    user.is_admin = bool(data.get('is_admin', False))
    db.session.commit()
    return jsonify({'message': f'User {user_id} admin={user.is_admin}', 'user': user.to_dict()}), 200
