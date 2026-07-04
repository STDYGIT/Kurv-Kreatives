import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-prod')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CLERK_SECRET_KEY = os.environ.get('CLERK_SECRET_KEY', '')
    CLERK_PUBLISHABLE_KEY = os.environ.get('CLERK_PUBLISHABLE_KEY', '')
    CLOUDINARY_CLOUD_NAME = os.environ.get('CLOUDINARY_CLOUD_NAME', '')
    CLOUDINARY_API_KEY = os.environ.get('CLOUDINARY_API_KEY', '')
    CLOUDINARY_API_SECRET = os.environ.get('CLOUDINARY_API_SECRET', '')
    MAIL_SENDER = os.environ.get('MAIL_SENDER', 'noreply@kurvkreatives.com')
    FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://localhost:5173')
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }


class DevelopmentConfig(Config):
    """Development — uses local SQLite database."""
    DEBUG = True
    ENV = 'development'
    # Force local SQLite in development, or a local PostgreSQL if LOCAL_DATABASE_URL is set
    # (ignores the production/Neon DATABASE_URL environment variable to keep development fully local)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'LOCAL_DATABASE_URL',
        'sqlite:///kurv_dev.db'
    )


class ProductionConfig(Config):
    """Production — uses NeonDB (PostgreSQL)."""
    DEBUG = False
    ENV = 'production'
    # NeonDB connection string (must be set in environment)
    _db_url = os.environ.get('DATABASE_URL', '')
    # SQLAlchemy requires postgresql:// not postgres://
    if _db_url.startswith('postgres://'):
        _db_url = _db_url.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_DATABASE_URI = _db_url


# Map FLASK_ENV string to config class
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
}

def get_config():
    env = os.environ.get('FLASK_ENV', 'development')
    return config_map.get(env, DevelopmentConfig)
