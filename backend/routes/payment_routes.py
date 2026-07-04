"""
Payment routes  (Razorpay Standard Checkout)
POST /api/payments/create-order   — create a Razorpay order
POST /api/payments/verify         — verify HMAC-SHA256 payment signature
"""

import os
import hmac
import hashlib
import logging

import razorpay
from flask import Blueprint, jsonify, request

log = logging.getLogger('app.payment')

payment_bp = Blueprint('payments', __name__, url_prefix='/api/payments')


def _razorpay_client():
    """Instantiate a Razorpay client using env credentials."""
    key_id     = os.environ.get('RAZORPAY_KEY_ID')
    key_secret = os.environ.get('RAZORPAY_KEY_SECRET')
    if not key_id or not key_secret:
        raise RuntimeError('RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET not set in environment')
    return razorpay.Client(auth=(key_id, key_secret))


# ─── Create Razorpay Order ────────────────────────────────────────────────────

@payment_bp.route('/create-order', methods=['POST'])
def create_order():
    """
    Body: { amount (paise, int), currency (str, default INR), receipt (str) }
    Returns: { order_id, amount, currency }
    """
    data = request.get_json(force=True) or {}

    # Validate amount
    amount = data.get('amount')
    if amount is None:
        return jsonify({'error': 'amount is required'}), 400
    try:
        amount = int(amount)
    except (ValueError, TypeError):
        return jsonify({'error': 'amount must be an integer (paise)'}), 400
    if amount < 100:
        return jsonify({'error': 'amount must be at least 100 paise (₹1)'}), 400

    currency = data.get('currency', 'INR')
    receipt  = data.get('receipt', 'receipt_default')

    try:
        client = _razorpay_client()
        order  = client.order.create({
            'amount':   amount,
            'currency': currency,
            'receipt':  receipt,
            'payment_capture': 1,
        })
        log.info('Razorpay order created: %s  amount=%s %s', order['id'], amount, currency)
        return jsonify({
            'order_id': order['id'],
            'amount':   order['amount'],
            'currency': order['currency'],
        }), 200

    except razorpay.errors.BadRequestError as exc:
        log.error('Razorpay bad request: %s', exc)
        return jsonify({'error': str(exc)}), 400
    except razorpay.errors.ServerError as exc:
        log.error('Razorpay server error: %s', exc)
        return jsonify({'error': 'Razorpay service error — please try again'}), 500
    except RuntimeError as exc:
        log.error('Razorpay config error: %s', exc)
        return jsonify({'error': str(exc)}), 500
    except Exception as exc:
        log.error('Unexpected error creating Razorpay order: %s', exc, exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500


# ─── Verify Payment Signature ─────────────────────────────────────────────────

@payment_bp.route('/verify', methods=['POST'])
def verify_payment():
    """
    Body: { razorpay_order_id, razorpay_payment_id, razorpay_signature }
    Verifies HMAC-SHA256(order_id + '|' + payment_id, KEY_SECRET)
    Returns: { success: true } or 400
    """
    data = request.get_json(force=True) or {}

    order_id   = data.get('razorpay_order_id')
    payment_id = data.get('razorpay_payment_id')
    signature  = data.get('razorpay_signature')

    if not all([order_id, payment_id, signature]):
        return jsonify({'error': 'razorpay_order_id, razorpay_payment_id and razorpay_signature are all required'}), 400

    key_secret = os.environ.get('RAZORPAY_KEY_SECRET', '').encode('utf-8')
    if not key_secret:
        log.error('RAZORPAY_KEY_SECRET not set')
        return jsonify({'error': 'Server misconfiguration'}), 500

    # Compute expected signature
    message  = f'{order_id}|{payment_id}'.encode('utf-8')
    expected = hmac.new(key_secret, message, hashlib.sha256).hexdigest()

    if not hmac.compare_digest(expected, signature):
        log.warning('Signature mismatch for order %s payment %s', order_id, payment_id)
        return jsonify({'error': 'Payment signature verification failed'}), 400

    log.info('Payment verified  order=%s  payment=%s', order_id, payment_id)
    return jsonify({'success': True, 'payment_id': payment_id, 'order_id': order_id}), 200
