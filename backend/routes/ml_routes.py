from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
from models import User, Prediction
from extensions import db
from utils.helpers import generate_unique_filename, ensure_dir_exists
from utils.validators import allowed_file
from ml.predictor import ImagePredictor
from ml.gradcam_generator import create_gradcam
from ml.model import load_model
from config import Config
import os

ml_bp = Blueprint('ml', __name__, url_prefix='/ml')

predictor = None
model = None

def init_ml():
    global predictor, model
    model_path = os.path.join('backend', Config.MODEL_PATH)
    if os.path.exists(model_path):
        predictor = ImagePredictor(model_path)
        model = predictor.model
    else:
        print(f"Model not found at {model_path}")

def login_required(f):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@ml_bp.route('/predict', methods=['POST'])
@login_required
def predict():
    if 'image' not in request.files:
        return redirect(url_for('dashboard.index'))
    
    file = request.files['image']
    
    if file.filename == '':
        return render_template('dashboard.html', error="No file selected", user=User.query.get(session['user_id']), predictions=[])
    
    if not allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
        return render_template('dashboard.html', error="Invalid file type. Only PNG, JPG, JPEG allowed", user=User.query.get(session['user_id']), predictions=[])
    
    upload_dir = ensure_dir_exists(Config.UPLOAD_FOLDER)
    
    filename = generate_unique_filename(file.filename)
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)
    
    if predictor is None:
        init_ml()
    
    if predictor is None or predictor.model is None:
        prediction_result = {
            'classification': 'Model Not Trained',
            'confidence': 0.0,
            'error': 'Please train the model first by running: python backend/ml/train_model.py'
        }
    else:
        prediction_result = predictor.predict(filepath)
    
    gradcam_filename = f"gradcam_{filename}"
    gradcam_path = os.path.join(upload_dir, gradcam_filename)
    
    if model is not None and prediction_result.get('error') is None:
        try:
            create_gradcam(model, filepath, gradcam_path)
        except Exception as e:
            print(f"GradCAM generation failed: {e}")
            gradcam_path = None
    else:
        gradcam_path = None
    
    new_prediction = Prediction(
        user_id=session['user_id'],
        image_path=filepath,
        gradcam_path=gradcam_path,
        classification=prediction_result['classification'],
        confidence=prediction_result['confidence']
    )
    
    db.session.add(new_prediction)
    db.session.commit()
    
    return redirect(url_for('ml.result', prediction_id=new_prediction.id))

@ml_bp.route('/result/<int:prediction_id>')
@login_required
def result(prediction_id):
    prediction = Prediction.query.get_or_404(prediction_id)
    
    if prediction.user_id != session['user_id'] and not session.get('is_admin', False):
        return render_template('error.html', error="Access denied", message="You don't have permission to view this result")
    
    prediction_data = {
        'id': prediction.id,
        'image_path': prediction.image_path,
        'gradcam_path': prediction.gradcam_path,
        'classification': prediction.classification,
        'confidence': round(prediction.confidence * 100, 2),
        'created_at': prediction.created_at.strftime('%Y-%m-%d %H:%M:%S') if prediction.created_at else 'N/A',
        'user_name': prediction.user.name if prediction.user else 'Unknown'
    }
    
    return render_template('result.html', prediction=prediction_data)
