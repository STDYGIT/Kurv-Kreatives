"""
Cloudinary service — wraps upload / delete helpers.

In development: saves uploaded images locally to the flask static/ directory 
and serves them using local URLs.
In production: uploads images to Cloudinary.
"""

import os
import uuid
import cloudinary
import cloudinary.uploader
import cloudinary.api
from flask import current_app, request
from werkzeug.utils import secure_filename


def _is_development() -> bool:
    return current_app.config.get('ENV') == 'development'


def _get_host_url() -> str:
    try:
        return request.host_url.rstrip('/')
    except RuntimeError:
        return 'http://localhost:5001'


def _configure():
    """Apply Cloudinary config from Flask app config."""
    cloudinary.config(
        cloud_name=current_app.config.get('CLOUDINARY_CLOUD_NAME'),
        api_key=current_app.config.get('CLOUDINARY_API_KEY'),
        api_secret=current_app.config.get('CLOUDINARY_API_SECRET'),
        secure=True,
    )


def _is_configured() -> bool:
    return bool(current_app.config.get('CLOUDINARY_CLOUD_NAME'))


# ─── Upload ───────────────────────────────────────────────────────────────────

def upload_product_image(file_obj, product_id: int) -> dict:
    """
    Upload a product image. In development, saves locally to static/uploads/products.
    In production, uploads to Cloudinary.
    Returns {'url': str, 'public_id': str}
    """
    if _is_development():
        try:
            filename = secure_filename(getattr(file_obj, 'filename', 'image.jpg') or 'image.jpg')
            ext = os.path.splitext(filename)[1]
            unique_name = f"{uuid.uuid4().hex}{ext}"
            
            static_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'products', str(product_id))
            os.makedirs(static_dir, exist_ok=True)
            
            file_path = os.path.join(static_dir, unique_name)
            file_obj.save(file_path)
            
            host = _get_host_url()
            url = f"{host}/static/uploads/products/{product_id}/{unique_name}"
            current_app.logger.info(f'[cloudinary - LOCAL] Saved product {product_id} image locally: {url}')
            return {
                'url': url,
                'public_id': f"local:products/{product_id}/{unique_name}",
            }
        except Exception as exc:
            current_app.logger.error(f'[cloudinary - LOCAL] Local upload failed: {exc}')
            return {
                'url': f'https://placehold.co/800x800?text=Product+{product_id}',
                'public_id': None,
            }

    if not _is_configured():
        current_app.logger.warning('[cloudinary] Not configured — returning placeholder.')
        return {
            'url': f'https://placehold.co/800x800?text=Product+{product_id}',
            'public_id': None,
        }

    _configure()
    result = cloudinary.uploader.upload(
        file_obj,
        folder=f'kurv/products/{product_id}',
        resource_type='image',
        transformation=[
            {'width': 1200, 'height': 1200, 'crop': 'limit', 'quality': 'auto', 'fetch_format': 'auto'}
        ],
    )
    return {
        'url': result['secure_url'],
        'public_id': result['public_id'],
    }


def upload_review_image(file_obj, review_id: int) -> dict:
    """Upload a review photo. Saves locally in dev, uploads to Cloudinary in prod."""
    if _is_development():
        try:
            filename = secure_filename(getattr(file_obj, 'filename', 'image.jpg') or 'image.jpg')
            ext = os.path.splitext(filename)[1]
            unique_name = f"{uuid.uuid4().hex}{ext}"
            
            static_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'reviews', str(review_id))
            os.makedirs(static_dir, exist_ok=True)
            
            file_path = os.path.join(static_dir, unique_name)
            file_obj.save(file_path)
            
            host = _get_host_url()
            url = f"{host}/static/uploads/reviews/{review_id}/{unique_name}"
            current_app.logger.info(f'[cloudinary - LOCAL] Saved review {review_id} image locally: {url}')
            return {
                'url': url,
                'public_id': f"local:reviews/{review_id}/{unique_name}",
            }
        except Exception as exc:
            current_app.logger.error(f'[cloudinary - LOCAL] Local review upload failed: {exc}')
            return {'url': None, 'public_id': None}

    if not _is_configured():
        return {'url': None, 'public_id': None}

    _configure()
    result = cloudinary.uploader.upload(
        file_obj,
        folder=f'kurv/reviews/{review_id}',
        resource_type='image',
        transformation=[
            {'width': 800, 'height': 800, 'crop': 'limit', 'quality': 'auto', 'fetch_format': 'auto'}
        ],
    )
    return {
        'url': result['secure_url'],
        'public_id': result['public_id'],
    }


def upload_setting_image(file_obj, key: str) -> dict:
    """Upload a site setting image. Saves locally in dev, uploads to Cloudinary in prod."""
    if _is_development():
        try:
            filename = secure_filename(getattr(file_obj, 'filename', 'image.jpg') or 'image.jpg')
            ext = os.path.splitext(filename)[1]
            unique_name = f"{uuid.uuid4().hex}{ext}"
            
            safe_key = secure_filename(key)
            static_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'settings', safe_key)
            os.makedirs(static_dir, exist_ok=True)
            
            file_path = os.path.join(static_dir, unique_name)
            file_obj.save(file_path)
            
            host = _get_host_url()
            url = f"{host}/static/uploads/settings/{safe_key}/{unique_name}"
            current_app.logger.info(f'[cloudinary - LOCAL] Saved setting {key} image locally: {url}')
            return {
                'url': url,
                'public_id': f"local:settings/{safe_key}/{unique_name}",
            }
        except Exception as exc:
            current_app.logger.error(f'[cloudinary - LOCAL] Local setting upload failed: {exc}')
            return {
                'url': f'https://placehold.co/800x800?text=Setting+{key}',
                'public_id': None,
            }

    if not _is_configured():
        current_app.logger.warning('[cloudinary] Not configured — returning placeholder.')
        return {
            'url': f'https://placehold.co/800x800?text=Setting+{key}',
            'public_id': None,
        }

    _configure()
    result = cloudinary.uploader.upload(
        file_obj,
        folder=f'kurv/settings/{key}',
        resource_type='image',
        transformation=[
            {'width': 1200, 'height': 1200, 'crop': 'limit', 'quality': 'auto', 'fetch_format': 'auto'}
        ],
    )
    return {
        'url': result['secure_url'],
        'public_id': result['public_id'],
    }


# ─── Delete ───────────────────────────────────────────────────────────────────

def delete_image(public_id: str) -> bool:
    """Delete an image. If it is local, removes from filesystem. If Cloudinary, calls API."""
    if not public_id:
        return False

    if public_id.startswith('local:'):
        try:
            relative_path = public_id.split('local:', 1)[1]
            parts = relative_path.split('/')
            if any(p == '..' or p == '' for p in parts):
                return False
            file_path = os.path.join(current_app.root_path, 'static', 'uploads', *parts)
            if os.path.exists(file_path):
                os.remove(file_path)
                current_app.logger.info(f'[cloudinary - LOCAL] Deleted local file: {file_path}')
                return True
        except Exception as exc:
            current_app.logger.error(f'[cloudinary - LOCAL] Failed to delete local file: {exc}')
            return False
        return False

    if not _is_configured():
        return False

    _configure()
    result = cloudinary.uploader.destroy(public_id, resource_type='image')
    return result.get('result') == 'ok'


def delete_video(public_id: str) -> bool:
    """Delete a video. If it is local, removes from filesystem. If Cloudinary, calls API."""
    if not public_id:
        return False

    if public_id.startswith('local:'):
        try:
            relative_path = public_id.split('local:', 1)[1]
            parts = relative_path.split('/')
            if any(p == '..' or p == '' for p in parts):
                return False
            file_path = os.path.join(current_app.root_path, 'static', 'uploads', *parts)
            if os.path.exists(file_path):
                os.remove(file_path)
                current_app.logger.info(f'[cloudinary - LOCAL] Deleted local video: {file_path}')
                return True
        except Exception as exc:
            current_app.logger.error(f'[cloudinary - LOCAL] Failed to delete local video: {exc}')
            return False
        return False

    if not _is_configured():
        return False

    _configure()
    result = cloudinary.uploader.destroy(public_id, resource_type='video')
    ok = result.get('result') == 'ok'
    current_app.logger.info(f'[cloudinary] Deleted video public_id={public_id} result={result.get("result")}')
    return ok

def upload_setting_video(file_obj, key: str) -> dict:
    """Upload a site setting video. Saves locally in dev, uploads to Cloudinary in prod."""
    if _is_development():
        try:
            filename = secure_filename(getattr(file_obj, 'filename', 'video.mp4') or 'video.mp4')
            ext = os.path.splitext(filename)[1]
            unique_name = f"{uuid.uuid4().hex}{ext}"
            
            safe_key = secure_filename(key)
            static_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'settings_videos', safe_key)
            os.makedirs(static_dir, exist_ok=True)
            
            file_path = os.path.join(static_dir, unique_name)
            file_obj.save(file_path)
            
            host = _get_host_url()
            url = f"{host}/static/uploads/settings_videos/{safe_key}/{unique_name}"
            current_app.logger.info(f'[cloudinary - LOCAL] Saved setting video {key} locally: {url}')
            return {
                'url': url,
                'public_id': f"local:settings_videos/{safe_key}/{unique_name}",
            }
        except Exception as exc:
            current_app.logger.error(f'[cloudinary - LOCAL] Local setting video upload failed: {exc}')
            return {'url': None, 'public_id': None}

    if not _is_configured():
        current_app.logger.warning('[cloudinary] Not configured — returning None.')
        return {'url': None, 'public_id': None}

    _configure()
    result = cloudinary.uploader.upload(
        file_obj,
        folder=f'kurv/settings_videos/{key}',
        resource_type='video',
    )
    return {
        'url': result['secure_url'],
        'public_id': result['public_id'],
    }
