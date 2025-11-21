from extensions import db
from models import User
from utils.hashing import hash_password
from config import Config

def create_admin_user():
    admin = User.query.filter_by(email=Config.ADMIN_EMAIL).first()
    
    if not admin:
        admin = User(
            name=Config.ADMIN_NAME,
            email=Config.ADMIN_EMAIL,
            mobile=Config.ADMIN_MOBILE,
            password_hash=hash_password(Config.ADMIN_PASSWORD),
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print(f"Admin user created: {Config.ADMIN_EMAIL}")
    else:
        print("Admin user already exists")

def init_database(app):
    with app.app_context():
        db.create_all()
        create_admin_user()
        print("Database initialized successfully")
