import json
import logging
from flask import Blueprint, jsonify, request, g
from extensions import db
from models import SiteSetting
from auth import require_admin
from services import cloudinary_service

log = logging.getLogger('app.settings')

setting_bp = Blueprint('settings', __name__, url_prefix='/api/settings')

DEFAULT_HERO = {
    "label": "Est. 2026 — Kya Haal Hai?",
    "title_line1": "Art That Wears",
    "title_line2": "Your Story",
    "description": "Hand-painted sneakers, bespoke canvas art & custom streetwear — each piece crafted from scratch, just for you.",
    "button_text": "Explore the Collection",
    "button_link": "#catalog",
    # "image_back": "https://images.unsplash.com/photo-1579783902614-a3fb3927b6a5?w=600&auto=format&fit=crop",
    # "image_front": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&auto=format&fit=crop",
    "badge_text": "100% Hand-painted",
    "stats": [
        { "value": "200+", "label": "Happy Customers" },
        { "value": "100%", "label": "Hand-painted" },
        { "value": "4–6", "label": "Days to Create" },
        { "value": "5★", "label": "Average Rating" }
    ]
}

@setting_bp.route('/hero', methods=['GET'])
def get_hero_settings():
    """Retrieve hero section settings. Seeds defaults if not present."""
    setting = SiteSetting.query.filter_by(key='hero_section').first()
    if not setting:
        setting = SiteSetting(key='hero_section', value=json.dumps(DEFAULT_HERO))
        db.session.add(setting)
        db.session.commit()
    
    try:
        data = json.loads(setting.value)
        # Migrate old format to split format if necessary
        if 'title' in data and ('title_line1' not in data or 'title_line2' not in data):
            title = data['title']
            if '<br' in title:
                parts = title.split('<br')
                line1 = parts[0].strip()
                # strip em, br, backslashes, etc
                line2 = parts[1].split('>', 1)[-1] if '>' in parts[1] else parts[1]
                line2 = line2.replace('<em>', '').replace('</em>', '').replace('</br>', '').replace('/>', '').replace('>', '').strip()
                data['title_line1'] = line1
                data['title_line2'] = line2
            else:
                data['title_line1'] = title
                data['title_line2'] = ""
            # Save migrated data to db
            setting.value = json.dumps(data)
            db.session.commit()
    except Exception:
        data = DEFAULT_HERO
        
    return jsonify(data), 200

@setting_bp.route('/hero', methods=['PUT'])
@require_admin
def update_hero_settings():
    """Update hero section settings (Admin only)."""
    data = request.get_json(force=True) or {}
    log.info("UPDATE  hero settings  [keys=%s]", list(data.keys()))
    
    # Simple validation of keys to ensure basic structure is kept
    required_keys = ['label', 'title_line1', 'title_line2', 'description', 'button_text', 'image_back', 'image_front', 'badge_text', 'stats']
    for k in required_keys:
        if k not in data:
            log.warning("UPDATE  hero rejected — missing key: %s", k)
            return jsonify({'error': f'Missing required key: {k}'}), 400
            
    if not isinstance(data.get('stats'), list) or len(data['stats']) != 4:
        log.warning("UPDATE  hero rejected — stats must be exactly 4 items")
        return jsonify({'error': 'stats must be an array of exactly 4 items'}), 400

    setting = SiteSetting.query.filter_by(key='hero_section').first()
    if not setting:
        setting = SiteSetting(key='hero_section')
        db.session.add(setting)
        
    setting.value = json.dumps(data)
    db.session.commit()
    log.info("UPDATE  hero settings saved")
    return jsonify(data), 200

@setting_bp.route('/hero/image', methods=['POST'])
@require_admin
def upload_hero_image():
    """Upload a hero card image (Admin only). Returns URL."""
    if 'image' not in request.files:
        log.warning("UPLOAD  hero image rejected — no image key in form")
        return jsonify({'error': 'No image file provided (key: "image")'}), 400
        
    file = request.files['image']
    key = request.args.get('type', 'front') # 'front' or 'back'
    log.info("UPLOAD  hero image  [type=%s  filename=%s]", key, file.filename)
    result = cloudinary_service.upload_setting_image(file, f"hero_{key}")
    log.info("UPLOAD  hero image OK  [type=%s  url=%s]", key, result.get('url'))
    return jsonify({'url': result['url']}), 200

@setting_bp.route('/email/send-custom', methods=['POST'])
@require_admin
def send_custom_email_route():
    """Send a custom email via the Resend notification service (Admin only)."""
    data = request.get_json(force=True) or {}
    to_email = data.get('to')
    subject = data.get('subject')
    body = data.get('body')
    log.info("EMAIL  custom send requested  [to=%s  subject=%s]", to_email, subject)
    
    if not to_email or not subject or not body:
        log.warning("EMAIL  rejected — missing to/subject/body")
        return jsonify({'error': 'Missing recipient (to), subject, or body'}), 400
        
    from services.email_service import send_custom_email
    try:
        send_custom_email(to_email, subject, body)
        log.info("EMAIL  sent successfully  [to=%s]", to_email)
        return jsonify({'message': 'Custom email sent successfully!'}), 200
    except Exception as exc:
        log.error("EMAIL  send failed  [to=%s  error=%s]", to_email, exc)
        return jsonify({'error': str(exc)}), 500


@setting_bp.route('/email/admin-notifications', methods=['GET'])
@require_admin
def get_admin_notification_emails_route():
    """Retrieve the list of admin emails to notify about new orders (Admin only)."""
    setting = SiteSetting.query.filter_by(key='admin_order_emails').first()
    if not setting:
        return jsonify({'emails': []}), 200
    try:
        emails = json.loads(setting.value)
        if not isinstance(emails, list):
            emails = []
    except Exception:
        emails = []
    return jsonify({'emails': emails}), 200


@setting_bp.route('/email/admin-notifications', methods=['PUT'])
@require_admin
def update_admin_notification_emails_route():
    """Update the list of admin emails to notify about new orders (Admin only)."""
    data = request.get_json(force=True) or {}
    emails = data.get('emails')
    log.info("UPDATE  admin notification emails  [raw_count=%s]", len(emails) if isinstance(emails, list) else 'invalid')
    
    if not isinstance(emails, list):
        log.warning("UPDATE  admin emails rejected — emails must be a list")
        return jsonify({'error': 'emails must be a list of email addresses'}), 400
        
    cleaned_emails = []
    for email in emails:
        if not isinstance(email, str):
            continue
        email = email.strip()
        if email and '@' in email:
            cleaned_emails.append(email)
            
    setting = SiteSetting.query.filter_by(key='admin_order_emails').first()
    if not setting:
        setting = SiteSetting(key='admin_order_emails')
        db.session.add(setting)
        
    setting.value = json.dumps(cleaned_emails)
    db.session.commit()
    log.info("UPDATE  admin notification emails saved  [count=%s  emails=%s]", len(cleaned_emails), cleaned_emails)
    return jsonify({'emails': cleaned_emails}), 200

DEFAULT_REVIEW_SECTION = {
    "text": "We deliver memories, not just products. Every piece is handcrafted with love and care.",
    "videos": []
}

@setting_bp.route('/review_section', methods=['GET'])
def get_review_section_settings():
    """Retrieve review section settings. Seeds defaults if not present."""
    setting = SiteSetting.query.filter_by(key='review_section').first()
    if not setting:
        setting = SiteSetting(key='review_section', value=json.dumps(DEFAULT_REVIEW_SECTION))
        db.session.add(setting)
        db.session.commit()
    
    try:
        data = json.loads(setting.value)
    except Exception:
        data = DEFAULT_REVIEW_SECTION
        
    return jsonify(data), 200

@setting_bp.route('/review_section', methods=['PUT'])
@require_admin
def update_review_section_settings():
    """Update review section settings (Admin only)."""
    data = request.get_json(force=True) or {}
    video_count = len(data.get('videos', []))
    log.info("UPDATE  review section  [video_slots=%s]", video_count)
    
    setting = SiteSetting.query.filter_by(key='review_section').first()
    if not setting:
        setting = SiteSetting(key='review_section')
        db.session.add(setting)
        
    setting.value = json.dumps(data)
    db.session.commit()
    log.info("UPDATE  review section saved")
    return jsonify(data), 200

def _extract_cloudinary_video_public_id(url: str) -> str | None:
    """
    Extract the Cloudinary public_id from a video URL.
    Cloudinary video URLs look like:
      https://res.cloudinary.com/<cloud>/video/upload/v<ver>/<folder>/<name>.<ext>
    The public_id is everything after /upload/v<version>/ (without the extension).
    Falls back to None for local:// or non-Cloudinary URLs.
    """
    if not url or url.startswith('local:') or 'res.cloudinary.com' not in url:
        return None
    try:
        import re
        # Strip version segment: /upload/v1234567890/...  OR  /upload/...
        match = re.search(r'/upload/(?:v\d+/)?(.+)', url)
        if not match:
            return None
        path_with_ext = match.group(1)
        # Strip file extension
        public_id, _ = path_with_ext.rsplit('.', 1) if '.' in path_with_ext.split('/')[-1] else (path_with_ext, '')
        return public_id
    except Exception:
        return None


@setting_bp.route('/review_section/video', methods=['POST'])
@require_admin
def upload_review_section_video():
    """Upload a review section video (Admin only).
    Deletes the previous Cloudinary video for this slot before uploading.
    Returns {url, public_id}.
    """
    if 'video' not in request.files:
        log.warning("UPLOAD  review video rejected — no video key in form")
        return jsonify({'error': 'No video file provided (key: "video")'}), 400

    file = request.files['video']
    slot_key = request.args.get('slot', '1')  # '1', '2', or '3'
    slot_index = int(slot_key) - 1            # 0-based index into videos list
    log.info("UPLOAD  review video  [slot=%s  filename=%s  size=%s bytes]",
             slot_key, file.filename, request.content_length)

    # --- Look up previous public_id for this slot and delete it ---
    setting = SiteSetting.query.filter_by(key='review_section').first()
    if setting:
        try:
            current_data = json.loads(setting.value)
            videos = current_data.get('videos', [])
            if slot_index < len(videos):
                slot_data = videos[slot_index] or {}
                # Prefer stored public_id; fall back to extracting it from the URL
                old_public_id = slot_data.get('public_id') or _extract_cloudinary_video_public_id(slot_data.get('url', ''))
                if old_public_id:
                    log.info("DELETE  old review video  [slot=%s  public_id=%s]", slot_key, old_public_id)
                    deleted = cloudinary_service.delete_video(old_public_id)
                    if deleted:
                        log.info("DELETE  old review video removed from Cloudinary  [slot=%s]", slot_key)
                    else:
                        log.warning("DELETE  old review video not found or already removed  [slot=%s  public_id=%s]",
                                    slot_key, old_public_id)
                else:
                    log.info("DELETE  no previous video found for slot  [slot=%s]", slot_key)
        except Exception as exc:
            log.warning("DELETE  could not read old video public_id — skipping cleanup  [slot=%s  error=%s]",
                        slot_key, exc)

    # --- Upload new video ---
    result = cloudinary_service.upload_setting_video(file, f"review_video_{slot_key}")
    new_url = result.get('url')
    new_pid = result.get('public_id')
    log.info("UPLOAD  review video OK  [slot=%s  url=%s  public_id=%s]", slot_key, new_url, new_pid)

    # --- Persist the new url + public_id back into the setting ---
    if setting:
        try:
            current_data = json.loads(setting.value)
        except Exception:
            current_data = DEFAULT_REVIEW_SECTION.copy()
    else:
        setting = SiteSetting(key='review_section')
        db.session.add(setting)
        current_data = DEFAULT_REVIEW_SECTION.copy()

    videos = current_data.get('videos', [])
    # Pad the list up to slot_index if needed
    while len(videos) <= slot_index:
        videos.append(None)
    videos[slot_index] = {'url': new_url, 'public_id': new_pid}
    current_data['videos'] = videos
    setting.value = json.dumps(current_data)
    db.session.commit()
    log.info("UPLOAD  review section setting updated  [slot=%s]", slot_key)

    return jsonify({'url': new_url, 'public_id': new_pid}), 200

DEFAULT_FEATURED_SECTION = {
    "limit": 4,
    "product_ids": []
}

@setting_bp.route('/featured_section', methods=['GET'])
def get_featured_section_settings():
    """Retrieve featured section settings. Seeds defaults if not present."""
    setting = SiteSetting.query.filter_by(key='featured_section').first()
    if not setting:
        setting = SiteSetting(key='featured_section', value=json.dumps(DEFAULT_FEATURED_SECTION))
        db.session.add(setting)
        db.session.commit()
    
    try:
        data = json.loads(setting.value)
    except Exception:
        data = DEFAULT_FEATURED_SECTION
        
    return jsonify(data), 200


@setting_bp.route('/featured_section', methods=['PUT'])
@require_admin
def update_featured_section_settings():
    """Update featured section settings (Admin only)."""
    data = request.get_json(force=True) or {}
    
    setting = SiteSetting.query.filter_by(key='featured_section').first()
    if not setting:
        setting = SiteSetting(key='featured_section')
        db.session.add(setting)
        
    # Validation
    if 'limit' not in data:
        data['limit'] = 4
    if 'product_ids' not in data:
        data['product_ids'] = []
        
    setting.value = json.dumps(data)
    db.session.commit()
    
    return jsonify(data), 200
