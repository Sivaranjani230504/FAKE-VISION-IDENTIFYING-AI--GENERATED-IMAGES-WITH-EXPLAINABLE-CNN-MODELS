from flask import Blueprint, render_template, request, redirect, url_for, session
from models import Review, Prediction, User
from extensions import db
from utils.decorators import login_required
from datetime import datetime

review_bp = Blueprint('review', __name__, url_prefix='/reviews')


# -----------------------------
# VIEW REVIEWS (SORTED)
# -----------------------------
@review_bp.route('/view/<int:prediction_id>')
@login_required
def view_reviews(prediction_id):
    prediction = Prediction.query.get_or_404(prediction_id)

    total_reviews = Review.query.filter_by(
        prediction_id=prediction_id,
        is_approved=True
    ).count()

    query = Review.query.filter_by(
        prediction_id=prediction_id,
        is_approved=True
    )

    # protect early stage
    if total_reviews < 5:
        query = query.filter(Review.rating >= 3)

    reviews = query.order_by(
        (Review.rating * 2 + Review.trust_score + Review.helpful_count).desc(),
        Review.created_at.desc()
    ).all()

    return render_template(
        'reviews.html',
        prediction=prediction,
        reviews=reviews
    )


# -----------------------------
# SUBMIT REVIEW
# -----------------------------
@review_bp.route('/submit/<int:prediction_id>', methods=['POST'])
@login_required
def submit_review(prediction_id):
    rating = int(request.form.get('rating'))
    comment = request.form.get('comment', '').strip()

    user = User.query.get(session['user_id'])
    prediction = Prediction.query.get_or_404(prediction_id)

    # trust score
    trust_score = 1
    if (datetime.utcnow() - user.created_at).days > 7:
        trust_score += 1
    if user.predictions:
        trust_score += 1

    review = Review(
        user_id=user.id,
        prediction_id=prediction.id,
        rating=rating,
        comment=comment,
        trust_score=trust_score
    )

    db.session.add(review)
    db.session.commit()

    return redirect(url_for('review.view_reviews', prediction_id=prediction_id))
