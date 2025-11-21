import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SESSION_SECRET') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database/cifake.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    
    JWT_SECRET_KEY = SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    MODEL_PATH = 'ml/cifake_cnn.pt'
    DATASET_PATH = '../dataset'
    
    ADMIN_EMAIL = 'admin@cifakeai.com'
    ADMIN_PASSWORD = 'Admin@123'
    ADMIN_NAME = 'Admin'
    ADMIN_MOBILE = '9999999999'
