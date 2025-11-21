from flask import Blueprint, render_template, session, redirect, url_for, request
from models import User, Prediction
from extensions import db
from utils.helpers import clean_uploads_folder
from config import Config

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        if not session.get('is_admin', False):
            return render_template('error.html', error="Access Denied", message="Admin privileges required")
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@admin_bp.route('/panel')
@admin_required
def panel():
    users = User.query.order_by(User.created_at.desc()).all()
    predictions = Prediction.query.order_by(Prediction.created_at.desc()).all()
    
    users_data = []
    for user in users:
        users_data.append({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'mobile': user.mobile,
            'is_admin': user.is_admin,
            'created_at': user.created_at.strftime('%Y-%m-%d %H:%M:%S') if user.created_at else 'N/A'
        })
    
    predictions_data = []
    for pred in predictions:
        predictions_data.append({
            'id': pred.id,
            'user_name': pred.user.name if pred.user else 'Unknown',
            'image_path': pred.image_path,
            'classification': pred.classification,
            'confidence': round(pred.confidence * 100, 2),
            'created_at': pred.created_at.strftime('%Y-%m-%d %H:%M:%S') if pred.created_at else 'N/A'
        })
    
    return render_template('admin_panel.html', users=users_data, predictions=predictions_data)

@admin_bp.route('/delete-user/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    
    if user.is_admin:
        return redirect(url_for('admin.panel', error="Cannot delete admin user"))
    
    try:
        db.session.delete(user)
        db.session.commit()
        return redirect(url_for('admin.panel'))
    except Exception as e:
        db.session.rollback()
        return render_template('admin_panel.html', error=f"Error deleting user: {str(e)}")

@admin_bp.route('/clean-uploads', methods=['POST'])
@admin_required
def clean_uploads():
    try:
        clean_uploads_folder(Config.UPLOAD_FOLDER)
        return redirect(url_for('admin.panel'))
    except Exception as e:
        return render_template('admin_panel.html', error=f"Error cleaning uploads: {str(e)}")
