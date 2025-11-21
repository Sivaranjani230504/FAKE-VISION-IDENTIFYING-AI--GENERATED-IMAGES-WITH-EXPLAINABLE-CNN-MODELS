from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import User
from extensions import db
from utils.validators import validate_email, validate_mobile, validate_password, validate_name
from utils.hashing import hash_password, check_password

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        mobile = request.form.get('mobile', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        valid_name, name_msg = validate_name(name)
        if not valid_name:
            return render_template('register.html', error=name_msg)
        
        valid_email, email_msg = validate_email(email)
        if not valid_email:
            return render_template('register.html', error=email_msg)
        
        valid_mobile, mobile_msg = validate_mobile(mobile)
        if not valid_mobile:
            return render_template('register.html', error=mobile_msg)
        
        valid_password, password_msg = validate_password(password)
        if not valid_password:
            return render_template('register.html', error=password_msg)
        
        if password != confirm_password:
            return render_template('register.html', error="Passwords do not match")
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template('register.html', error="Email already registered")
        
        new_user = User(
            name=name,
            email=email,
            mobile=mobile,
            password_hash=hash_password(password),
            is_admin=False
        )
        
        try:
            db.session.add(new_user)
            db.session.commit()
            return render_template('login.html', success="Registration successful! Please login.")
        except Exception as e:
            db.session.rollback()
            return render_template('register.html', error=f"Registration failed: {str(e)}")
    
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not email or not password:
            return render_template('login.html', error="Email and password are required")
        
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return render_template('login.html', error="Invalid email or password")
        
        if not check_password(password, user.password_hash):
            return render_template('login.html', error="Invalid email or password")
        
        session['user_id'] = user.id
        session['user_name'] = user.name
        session['is_admin'] = user.is_admin
        
        return redirect(url_for('dashboard.index'))
    
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))
