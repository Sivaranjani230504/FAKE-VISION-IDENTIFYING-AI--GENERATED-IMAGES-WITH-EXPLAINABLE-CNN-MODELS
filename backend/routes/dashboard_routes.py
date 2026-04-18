from flask import Blueprint, render_template, session, redirect, url_for
import os
from models import User, Prediction
from extensions import db
from utils.decorators import login_required

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for('auth.login'))
    
    predictions = Prediction.query.filter_by(user_id=user.id).order_by(Prediction.created_at.desc()).all()
    
    predictions_data = []
    for pred in predictions:
        predictions_data.append({
            'id': pred.id,
            'image_path': url_for('static', filename='uploads/' + os.path.basename(pred.image_path)) if pred.image_path else None,
            'gradcam_path': url_for('static', filename='uploads/' + os.path.basename(pred.gradcam_path)) if pred.gradcam_path else None,
            'classification': pred.classification,
            'confidence': round(pred.confidence * 100, 2),
            'created_at': pred.created_at.strftime('%Y-%m-%d %H:%M:%S') if pred.created_at else 'N/A'
        })
    
    from config import Config
    model_ready = os.path.exists(Config.MODEL_PATH)
    
    return render_template('dashboard.html', user=user, predictions=predictions_data, model_ready=model_ready)

@dashboard_bp.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
    return redirect(url_for('auth.login'))
