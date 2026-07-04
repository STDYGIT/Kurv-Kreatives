"""
Flask application entry point.
Boots with structured logging, DB connection verification, and auto table creation.
"""

import os
import sys
import logging
import time
from flask import Flask, jsonify
from flask_cors import CORS

from config import get_config
from extensions import db


# ── Structured Logging Setup ──────────────────────────────────────────────────
def setup_logging(debug: bool = False) -> logging.Logger:
    """Configure root logger for structured output (Docker-friendly)."""
    level = logging.DEBUG if debug else logging.INFO
    fmt = "[%(asctime)s] %(levelname)-8s %(name)s — %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(fmt, datefmt=datefmt))

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers = [handler]   # clear any default handlers

    # Quieten noisy libs
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy.engine').setLevel(
        logging.INFO if debug else logging.WARNING
    )

    return logging.getLogger('app')


log = setup_logging(debug=os.environ.get('FLASK_DEBUG', '0') == '1')


# ── DB Boot Helpers ───────────────────────────────────────────────────────────

def _wait_for_db(app: Flask, retries: int = 5, delay: float = 2.0) -> bool:
    """Ping the DB with retries. Returns True if successful."""
    from sqlalchemy import text
    for attempt in range(1, retries + 1):
        try:
            with app.app_context():
                db.session.execute(text('SELECT 1'))
                db.session.remove()
            log.info("[DB]  Connection OK")
            return True
        except Exception as exc:
            log.warning(
                "[DB]  Not ready (attempt %d/%d): %s",
                attempt, retries, exc
            )
            if attempt < retries:
                time.sleep(delay)
    log.error("[DB]  Could not connect after %d attempts.", retries)
    return False


def _ensure_tables(app: Flask) -> None:
    """
    Create any tables that are missing from the DB.
    Safe to call repeatedly — SQLAlchemy only creates tables that don't exist yet.
    """
    with app.app_context():
        # Import all models so their metadata is registered
        import models  # noqa: F401 (side-effect: registers models)
        try:
            db.create_all()
            
            # ── Migration: Add image_url and sort_order to categories ──
            # Uses SQLAlchemy Inspector to check column existence safely.
            # This avoids the "aborted transaction" issue in PostgreSQL that
            # occurs when a failed SELECT blocks subsequent ALTER TABLE commands.
            from sqlalchemy import text, inspect as sa_inspect
            inspector = sa_inspect(db.engine)
            
            # Only attempt migration if the 'categories' table exists
            if 'categories' in inspector.get_table_names():
                existing_cols = {col['name'] for col in inspector.get_columns('categories')}
                
                if 'image_url' not in existing_cols:
                    log.info("Migration: Adding image_url column to categories table")
                    with db.engine.begin() as conn:
                        conn.execute(text("ALTER TABLE categories ADD COLUMN image_url TEXT"))
                
                if 'sort_order' not in existing_cols:
                    log.info("Migration: Adding sort_order column to categories table")
                    with db.engine.begin() as conn:
                        conn.execute(text("ALTER TABLE categories ADD COLUMN sort_order INTEGER DEFAULT 0"))
            
            log.info("[DB]  All tables verified / created / migrated")
        except Exception as exc:
            log.error("[DB]  Initialization failed: %s", exc)
            raise



# ── Application Factory ───────────────────────────────────────────────────────

def create_app() -> Flask:
    app = Flask(__name__)

    # ── Load config ───────────────────────────────────────────────────────────
    cfg = get_config()
    app.config.from_object(cfg)

    debug = app.config.get('DEBUG', False)
    log.setLevel(logging.DEBUG if debug else logging.INFO)
    log.info("[APP]  Starting Kurv Kreatives API  [env=%s]", app.config.get('ENV', 'production'))

    # ── CORS ──────────────────────────────────────────────────────────────────
    frontend_url = app.config.get('FRONTEND_URL', 'http://localhost:5173')
    allowed_origins = [
        frontend_url,
        'http://localhost:5173',
        'http://localhost:5174',
        'http://localhost:5175',
        'http://kurvkreatives.in',
        'https://kurvkreatives.in',
        'https://www.kurvkreatives.in',
        'https://kurvkreatives.netlify.app'
    ]
    if app.config.get('ENV') == 'development':
        # Allow any origin in development to make testing over local network/IP seamless
        CORS(app, resources={r'/api/*': {'origins': '*'}})
        log.info("[CORS]  Enabled for all origins (development mode)")
    else:
        CORS(
            app,
            resources={r'/api/*': {'origins': allowed_origins}},
            supports_credentials=True,
        )
        log.info("[CORS]  Allowed origins: %s", allowed_origins)

    # ── Database ──────────────────────────────────────────────────────────────
    db.init_app(app)

    # Verify connection + auto-create missing tables (Neon-safe)
    db_ok = _wait_for_db(app)
    if not db_ok:
        log.critical("Database unavailable at startup — exiting.")
        sys.exit(1)

    _ensure_tables(app)

    # ── Register blueprints ───────────────────────────────────────────────────
    from routes.product_routes  import product_bp
    from routes.order_routes    import order_bp
    from routes.user_routes     import user_bp
    from routes.category_routes import category_bp
    from routes.review_routes   import review_bp
    from routes.setting_routes  import setting_bp
    from routes.payment_routes  import payment_bp

    app.register_blueprint(product_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(setting_bp)
    app.register_blueprint(payment_bp)
    log.info("[APP]  Blueprints registered: products, orders, users, categories, reviews, settings, payments")

    # ── Health check ──────────────────────────────────────────────────────────
    @app.route('/api/health')
    def health():
        from sqlalchemy import text
        try:
            db.session.execute(text('SELECT 1'))
            db.session.remove()
            db_status = 'ok'
        except Exception as exc:
            db_status = f'error: {exc}'
        return jsonify({
            'status': 'ok',
            'env': app.config.get('ENV', 'unknown'),
            'db': db_status,
        }), 200

    # ── Request logging ───────────────────────────────────────────────────────
    @app.before_request
    def log_request():
        from flask import request
        log.debug("→ %s %s", request.method, request.path)

    @app.after_request
    def log_response(response):
        from flask import request
        log.debug("← %s %s [%d]", request.method, request.path, response.status_code)
        return response

    # ── Global error handlers ─────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Not found'}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({'error': 'Method not allowed'}), 405

    @app.errorhandler(500)
    def internal_error(e):
        log.error("500 Internal Error: %s", e, exc_info=True)
        try:
            db.session.rollback()
        except Exception:
            pass
        return jsonify({'error': 'Internal server error'}), 500

    log.info("[APP]  Application ready")
    return app


# ── Dev entrypoint ────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5001))
    log.info("[APP]  Running on http://0.0.0.0:%d  (debug=%s)", port, app.config.get('DEBUG'))
    app.run(host='0.0.0.0', port=port, debug=app.config.get('DEBUG', False))
