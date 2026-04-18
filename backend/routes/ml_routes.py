from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
from models import User, Prediction, Review
from extensions import db
from utils.helpers import generate_unique_filename, ensure_dir_exists
from utils.validators import allowed_file
from utils.decorators import login_required
from ml.predictor import ImagePredictor
from ml.gradcam_generator import create_gradcam
from ml.model import load_model
from config import Config
import os
import json

ml_bp = Blueprint('ml', __name__, url_prefix='/ml')

predictor = None
model = None

def init_ml():
    global predictor, model
    if os.path.exists(Config.MODEL_PATH):
        predictor = ImagePredictor(Config.MODEL_PATH)
        model = predictor.model
    else:
        print(f"Model not found at {Config.MODEL_PATH}")

@ml_bp.route('/history')
@login_required
def history():
    history_path = os.path.join(os.path.dirname(__file__), '..', 'ml', 'training_history.json')
    history_data = None
    if os.path.exists(history_path):
        with open(history_path, 'r') as f:
            history_data = json.load(f)
    return render_template(
    'history.html',
    history=history_data,
    user=User.query.get(session['user_id'])
    )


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
    
    gradcam_filename = None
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
                gradcam_filename = None
        else:
            gradcam_filename = None
    
    new_prediction = Prediction(
        user_id=session['user_id'],
        image_path=filename,
        gradcam_path=gradcam_filename,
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
        'image_path': url_for('static', filename='uploads/' + os.path.basename(prediction.image_path)) if prediction.image_path else None,
        'gradcam_path': url_for('static', filename='uploads/' + os.path.basename(prediction.gradcam_path)) if prediction.gradcam_path else None,
        'classification': prediction.classification,
        'confidence': round(prediction.confidence * 100, 2),
        'created_at': prediction.created_at.strftime('%Y-%m-%d %H:%M:%S') if prediction.created_at else 'N/A',
        'user_name': prediction.user.name if prediction.user else 'Unknown'
    }
    
    return render_template('result.html', prediction=prediction_data)

@ml_bp.route('/<int:prediction_id>/reviews', methods=['POST'])
@login_required
def submit_review(prediction_id):
    prediction = Prediction.query.get_or_404(prediction_id)

    # Check if the user has already reviewed this prediction
    existing_review = Review.query.filter_by(user_id=session['user_id'], prediction_id=prediction_id).first()
    if existing_review:
        return {"error": "You have already reviewed this prediction."}, 400

    data = request.get_json()
    rating = data.get('rating')
    comment = data.get('comment')

    if not rating:
        return {"error": "Rating is required."}, 400
    
    if not 1 <= rating <= 5:
        return {"error": "Rating must be between 1 and 5."}, 400

    new_review = Review(
        user_id=session['user_id'],
        prediction_id=prediction.id,
        rating=rating,
        comment=comment
    )
    db.session.add(new_review)
    db.session.commit()

    return {"message": "Review submitted successfully", "review": new_review.to_dict()}, 201

@ml_bp.route('/<int:prediction_id>/reviews', methods=['GET'])
def get_reviews(prediction_id):
    prediction = Prediction.query.get_or_404(prediction_id)
    reviews = Review.query.filter_by(prediction_id=prediction_id).all()
    return {"reviews": [review.to_dict() for review in reviews]}, 200
