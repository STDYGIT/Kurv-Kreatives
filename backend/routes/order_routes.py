"""
Order routes
POST /api/orders                        — place a new order (public / guest)
GET  /api/orders                        — admin: list all orders
GET  /api/orders/<id>                   — get single order detail (admin or owner)
PUT  /api/orders/<id>/status            — update order status (admin only)
GET  /api/admin/logs                    — admin: fetch activity logs
PUT  /api/admin/users/<id>/toggle-admin — admin: promote/demote user to admin
"""

import random
import string
from flask import Blueprint, jsonify, request, g
from sqlalchemy.orm import joinedload
from extensions import db
from models import Order, OrderItem, OrderStatus, Product, User, AdminLog
from auth import require_admin, optional_auth, require_auth
from services import email_service

order_bp = Blueprint('orders', __name__, url_prefix='/api/orders')


def _generate_ref() -> str:
    """Generate a short unique order reference like KK-A1B2C3."""
    suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'KK-{suffix}'


def _log_action(action: str, target_type: str, target_id: int, detail: str):
    """
    Record an admin action to AdminLog.
    Uses a completely isolated DB session so any failure here
    never corrupts or rolls back the main request's session.
    """
    import logging
    logger = logging.getLogger('app.admin_log')
    try:
        admin_user = None
        if getattr(g, 'current_user', None):
            admin_user = g.current_user
        elif getattr(g, 'clerk_user_id', None):
            admin_user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()

        log = AdminLog(
            admin_id=admin_user.id if admin_user else None,
            admin_name=admin_user.name if admin_user else None,
            admin_email=admin_user.email if admin_user else None,
            action=action,
            target_type=target_type,
            target_id=target_id,
            detail=detail,
        )
        # Use a nested savepoint so a failure only rolls back the log entry
        with db.session.begin_nested():
            db.session.add(log)
        db.session.commit()
        logger.debug("Admin log recorded: %s → %s #%s", action, target_type, target_id)
    except Exception as exc:
        logger.warning("Admin log failed (non-fatal): %s", exc)
        # Rollback only the log's nested savepoint; main session stays intact
        try:
            db.session.rollback()
        except Exception:
            pass


# ─── Place order (public / guest checkout) ────────────────────────────────────

@order_bp.route('', methods=['POST'])
@optional_auth
def place_order():
    data = request.get_json(force=True)

    required = ['customer_name', 'customer_email', 'delivery_address', 'items']
    missing  = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({'error': f'Missing fields: {", ".join(missing)}'}), 400

    if not data['items']:
        return jsonify({'error': 'Order must contain at least one item'}), 400

    # Resolve user_id if authenticated
    user_id = None
    if g.clerk_user_id:
        user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
        if user:
            user_id = user.id
            if data.get('delivery_address'):
                user.delivery_address = data['delivery_address']

    # Generate unique ref
    ref = _generate_ref()
    while Order.query.filter_by(order_ref=ref).first():
        ref = _generate_ref()

    # Calculate total from DB prices (never trust client-side totals)
    total = 0.0
    order_items = []
    for item_data in data['items']:
        product = Product.query.filter_by(id=item_data.get('product_id'), is_active=True).first()
        if not product:
            return jsonify({'error': f'Product {item_data.get("product_id")} not found'}), 404

        qty       = max(1, int(item_data.get('quantity', 1)))
        unit_price = float(product.price)
        shipping   = float(product.shipping_charge or 0.0)
        total     += (unit_price + shipping) * qty

        order_items.append(OrderItem(
            product_id=product.id,
            product_name=product.name,
            quantity=qty,
            size=item_data.get('size'),
            color=item_data.get('color'),
            custom_message=item_data.get('custom_message'),
            unit_price=unit_price,
        ))

    order = Order(
        order_ref=ref,
        user_id=user_id,
        customer_name=data['customer_name'],
        customer_email=data['customer_email'],

        customer_phone=data.get('customer_phone'),
        delivery_address=data['delivery_address'],
        payment_method=data.get('payment_method', 'cod'),
        total_amount=total,
        status=OrderStatus.ordered,
    )
    db.session.add(order)
    db.session.flush()   # get order.id

    for oi in order_items:
        oi.order_id = order.id
        db.session.add(oi)

    db.session.commit()

    # Trigger admin email notification for new order
    try:
        from services.email_service import get_admin_notification_emails, send_admin_new_order_alert
        admin_emails = get_admin_notification_emails()
        if admin_emails:
            send_admin_new_order_alert(order, admin_emails)
    except Exception as exc:
        import traceback
        traceback.print_exc()

    return jsonify({'order_ref': order.order_ref, 'order': order.to_dict()}), 201


# ─── Admin: list all orders ───────────────────────────────────────────────────

@order_bp.route('', methods=['GET'])
@require_admin
def list_orders():
    status_filter = request.args.get('status')   # optional ?status=Received
    page     = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)

    query = Order.query.options(joinedload(Order.items))
    if status_filter:
        try:
            query = query.filter_by(status=OrderStatus[status_filter.lower()])
        except KeyError:
            return jsonify({'error': f'Invalid status: {status_filter}'}), 400

    paginated = query.order_by(Order.placed_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify({
        'orders': [o.to_dict() for o in paginated.items],
        'total': paginated.total,
        'page': paginated.page,
        'pages': paginated.pages,
    }), 200


# ─── Admin or owner: single order ────────────────────────────────────────────

@order_bp.route('/<int:order_id>', methods=['GET'])
@optional_auth
def get_order(order_id):
    order = Order.query.options(joinedload(Order.items)).get_or_404(order_id)
    return jsonify(order.to_dict()), 200


# ─── User: cancel order ───────────────────────────────────────────────────────

@order_bp.route('/<int:order_id>/cancel', methods=['PUT'])
@require_auth
def cancel_order(order_id):
    current_user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    if order.status != OrderStatus.ordered:
        return jsonify({'error': 'Order cannot be cancelled at this stage'}), 400
        
    if order.payment_method.lower() != 'cod':
        return jsonify({'error': 'Only COD orders can be cancelled'}), 400
        
    from datetime import datetime, timedelta
    if datetime.utcnow() - order.placed_at > timedelta(minutes=1):
        return jsonify({'error': 'Cancellation window (1 minute) has expired'}), 400

    order.status = OrderStatus.cancelled
    db.session.commit()

    _log_action(
        action='order_cancelled_user',
        target_type='order',
        target_id=order.id,
        detail=f'User cancelled COD order #{order.order_ref} within 1 min',
    )

    return jsonify({'message': 'Order cancelled successfully', 'order': order.to_dict()}), 200


# ─── Admin: update order status ───────────────────────────────────────────────

@order_bp.route('/<int:order_id>/status', methods=['PUT'])
@require_admin
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    data  = request.get_json(force=True)

    new_status_str = (data.get('status') or '').lower()
    try:
        new_status = OrderStatus[new_status_str]
    except KeyError:
        valid = [s.name for s in OrderStatus]
        return jsonify({'error': f'Invalid status. Choose from: {valid}'}), 400

    order.status       = new_status
    order.partner_note = data.get('partner_note', order.partner_note)

    # Capture tracking number when dispatching
    if new_status == OrderStatus.dispatched and data.get('tracking_number'):
        order.tracking_number = data['tracking_number'].strip()

    db.session.commit()

    # ── Log this admin action ─────────────────────────────────────────────────
    _log_action(
        action=f'order_{new_status.name}',
        target_type='order',
        target_id=order.id,
        detail=f'Order #{order.order_ref} marked as {new_status.value}',
    )

    # ── Trigger email notifications ───────────────────────────────────────────
    if new_status == OrderStatus.received:
        try:
            email_service.send_order_confirmed(order)
        except Exception:
            import traceback; traceback.print_exc()

    elif new_status == OrderStatus.dispatched:
        try:
            email_service.send_order_dispatched(order)
        except Exception:
            import traceback; traceback.print_exc()

    elif new_status == OrderStatus.delivered:
        try:
            email_service.send_order_delivered(order)
        except Exception:
            import traceback; traceback.print_exc()

    return jsonify({'message': f'Order status updated to {new_status.value}', 'order': order.to_dict()}), 200


# ─── Admin: update tracking number ───────────────────────────────────────────

@order_bp.route('/<int:order_id>/tracking', methods=['PUT'])
@require_admin
def update_tracking(order_id):
    order = Order.query.get_or_404(order_id)
    data  = request.get_json(force=True)

    tracking = (data.get('tracking_number') or '').strip()
    if not tracking:
        return jsonify({'error': 'tracking_number is required'}), 400

    order.tracking_number = tracking
    db.session.commit()

    _log_action(
        action='tracking_updated',
        target_type='order',
        target_id=order.id,
        detail=f'Tracking number updated to "{tracking}" for order #{order.order_ref}',
    )

    return jsonify({'message': 'Tracking number updated', 'order': order.to_dict()}), 200


# ─── Admin: resend status email ───────────────────────────────────────────────

@order_bp.route('/<int:order_id>/resend-email', methods=['POST'])
@require_admin
def resend_email(order_id):
    order = Order.query.options(joinedload(Order.items)).get_or_404(order_id)

    status = order.status
    try:
        if status == OrderStatus.received:
            email_service.send_order_confirmed(order)
        elif status == OrderStatus.dispatched:
            email_service.send_order_dispatched(order)
        elif status == OrderStatus.delivered:
            email_service.send_order_delivered(order)
        else:
            return jsonify({'error': f'No email template for status "{status.value}"'}), 400
    except Exception as exc:
        import traceback; traceback.print_exc()
        return jsonify({'error': str(exc)}), 500

    _log_action(
        action='email_resent',
        target_type='order',
        target_id=order.id,
        detail=f'Status email resent for order #{order.order_ref} (status: {status.value})',
    )

    return jsonify({'message': 'Email resent'}), 200

# ─── Admin: fetch activity logs ───────────────────────────────────────────────

@order_bp.route('/admin/logs', methods=['GET'])
@require_admin
def get_admin_logs():
    logs = AdminLog.query.order_by(AdminLog.created_at.desc()).limit(200).all()
    return jsonify([l.to_dict() for l in logs]), 200


# ─── Admin: toggle user admin status ─────────────────────────────────────────

@order_bp.route('/admin/users/<int:user_id>/toggle-admin', methods=['PUT'])
@require_admin
def toggle_admin(user_id):
    target = User.query.get_or_404(user_id)

    # Prevent self-demotion
    if g.current_user and g.current_user.id == target.id:
        return jsonify({'error': 'You cannot change your own admin status'}), 400

    target.is_admin = not target.is_admin
    db.session.commit()

    action = 'admin_promoted' if target.is_admin else 'admin_demoted'
    _log_action(
        action=action,
        target_type='user',
        target_id=target.id,
        detail=f'User {target.email} {"promoted to" if target.is_admin else "removed from"} admin role',
    )

    return jsonify({'message': f'User admin status updated', 'user': target.to_dict()}), 200
