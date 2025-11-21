from flask import Blueprint, send_file, session, redirect, url_for, render_template
from models import User, Prediction
from utils.report_generator import generate_pdf_report
from utils.helpers import ensure_dir_exists
import os

report_bp = Blueprint('report', __name__, url_prefix='/report')

def login_required(f):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@report_bp.route('/generate/<int:prediction_id>')
@login_required
def generate(prediction_id):
    prediction = Prediction.query.get_or_404(prediction_id)
    
    if prediction.user_id != session['user_id'] and not session.get('is_admin', False):
        return render_template('error.html', error="Access denied", message="You don't have permission to generate this report")
    
    user = User.query.get(prediction.user_id)
    
    from config import Config
    reports_dir = ensure_dir_exists(Config.REPORTS_FOLDER)
    report_filename = f"report_{prediction_id}_{user.id}.pdf"
    report_path = os.path.join(reports_dir, report_filename)
    
    try:
        generate_pdf_report(prediction, user, report_path)
        return send_file(report_path, as_attachment=True, download_name=f"CIFAKE_Report_{prediction_id}.pdf")
    except Exception as e:
        return render_template('error.html', error="Report generation failed", message=str(e))
