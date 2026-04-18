import os
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.environ.get('SESSION_SECRET') or 'dev'

    DB_DIR = os.path.join(BASE_DIR, 'database')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(DB_DIR, "cifake.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    REPORTS_FOLDER = os.path.join(BASE_DIR, 'static', 'reports')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    
    JWT_SECRET_KEY = os.environ.get('SESSION_SECRET') or 'dev'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    MODEL_PATH = os.path.join(BASE_DIR, 'ml', 'cifake_cnn.pt')
    DATASET_PATH = os.path.join(os.path.dirname(BASE_DIR), 'dataset')
    
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@cifakeai.com')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'Admin@123')
    ADMIN_NAME = os.environ.get('ADMIN_NAME', 'Admin')
    ADMIN_MOBILE = os.environ.get('ADMIN_MOBILE', '1234567890')
