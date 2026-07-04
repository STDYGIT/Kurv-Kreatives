"""
Clerk JWT authentication middleware.

Usage:
    @require_auth
    def my_route():
        user_id = g.clerk_user_id  # the Clerk user ID from the token
        ...

    @require_admin
    def admin_route():
        ...  # only users with is_admin=True in DB can access
"""

import os
from functools import wraps
from flask import request, jsonify, g, current_app
import jwt
import requests as http_requests

# Cache the JWKS so we don't fetch on every request
_jwks_cache = {}


def _get_clerk_public_key(token: str):
    """Fetch Clerk's JWKS and find the key matching the token's kid."""
    header = jwt.get_unverified_header(token)
    kid = header.get('kid')

    if kid in _jwks_cache:
        return _jwks_cache[kid]

    # Try resolving domain from publishable key
    pub_key = current_app.config.get('CLERK_PUBLISHABLE_KEY', '') or os.environ.get('CLERK_PUBLISHABLE_KEY', '')
    jwks_url = None
    headers = {}

    if pub_key:
        try:
            import base64
            parts = pub_key.split('_')
            if len(parts) >= 3:
                domain_part = parts[2]
                domain_part += '=' * (4 - len(domain_part) % 4)
                domain = base64.b64decode(domain_part).decode('utf-8').rstrip('$')
                jwks_url = f"https://{domain}/.well-known/jwks.json"
        except Exception as e:
            current_app.logger.warning(f"[auth] Failed to parse CLERK_PUBLISHABLE_KEY: {e}")

    if not jwks_url:
        jwks_url = 'https://api.clerk.com/v1/jwks'
        secret_key = current_app.config.get('CLERK_SECRET_KEY', '')
        headers['Authorization'] = f'Bearer {secret_key}'

    resp = http_requests.get(
        jwks_url,
        headers=headers,
        timeout=5,
    )
    resp.raise_for_status()
    jwks = resp.json()

    for key_data in jwks.get('keys', []):
        if key_data.get('kid') == kid:
            public_key = jwt.algorithms.RSAAlgorithm.from_jwk(key_data)
            _jwks_cache[kid] = public_key
            return public_key

    return None


def _decode_clerk_token(token: str) -> dict | None:
    """Decode and verify a Clerk JWT. Returns payload dict or None."""
    try:
        public_key = _get_clerk_public_key(token)
        if not public_key:
            return None

        payload = jwt.decode(
            token,
            public_key,
            algorithms=['RS256'],
            options={"verify_exp": True, "verify_aud": False},
        )
        return payload
    except Exception as exc:
        current_app.logger.warning(f'[auth] Token decode failed: {exc}')
        return None


def get_token_from_request() -> str | None:
    """Extract Bearer token from Authorization header."""
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        return auth_header[len('Bearer '):]
    return None


def require_auth(f):
    """Decorator: reject requests without a valid Clerk JWT."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = get_token_from_request()
        if not token:
            return jsonify({'error': 'Authorization token required'}), 401

        payload = _decode_clerk_token(token)
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401

        g.clerk_user_id = payload.get('sub')
        g.clerk_payload = payload
        return f(*args, **kwargs)
    return decorated


def require_admin(f):
    """Decorator: only allow users marked is_admin=True in the DB."""
    @wraps(f)
    @require_auth
    def decorated(*args, **kwargs):
        from models import User
        user = User.query.filter_by(clerk_user_id=g.clerk_user_id).first()
        if not user or not user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        g.current_user = user
        return f(*args, **kwargs)
    return decorated


def optional_auth(f):
    """
    Decorator: populate g.clerk_user_id if a valid token is present,
    but don't reject the request if one isn't (useful for public routes
    that show extra info to logged-in users).
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = get_token_from_request()
        if token:
            payload = _decode_clerk_token(token)
            g.clerk_user_id = payload.get('sub') if payload else None
        else:
            g.clerk_user_id = None
        return f(*args, **kwargs)
    return decorated
