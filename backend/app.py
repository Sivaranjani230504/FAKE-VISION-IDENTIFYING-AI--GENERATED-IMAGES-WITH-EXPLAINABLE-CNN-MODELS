import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from extensions import db, cors
from config import Config
from utils.db_utils import init_database

from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.ml_routes import ml_bp, init_ml
from routes.admin_routes import admin_bp
from routes.report_routes import report_bp
from routes.review_routes import review_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    app.secret_key = Config.SECRET_KEY
    
    db.init_app(app)
    cors.init_app(app)
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(ml_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(review_bp)

    with app.app_context():
        os.makedirs(Config.DB_DIR, exist_ok=True)
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.REPORTS_FOLDER, exist_ok=True)
        
        init_database(app)
        
        init_ml()
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("\n" + "="*60)
    print("🚀 CIFAKE-X v5.0 - AI vs Real Image Detection System")
    print("="*60)
    print("\n📋 Server Information:")
    print(f"   • Server running on: http://0.0.0.0:5000")
    print(f"   • Environment: Development")
    print("\n👤 Admin Credentials:")
    print(f"   • Email: {Config.ADMIN_EMAIL}")
    print(f"   • Password: {Config.ADMIN_PASSWORD}")
    print("\n⚠️  Important Notes:")
    print("   • Add your 600 images to the dataset folders")
    print("   • Train the model using: python backend/ml/train_model.py")
    print("   • Model will be saved at: backend/ml/cifake_cnn.pt")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
