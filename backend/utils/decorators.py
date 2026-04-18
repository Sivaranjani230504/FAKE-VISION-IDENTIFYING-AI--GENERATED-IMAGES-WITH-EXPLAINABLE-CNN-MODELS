from flask import session, redirect, url_for, render_template

def login_required(f):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

def admin_required(f):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        if not session.get('is_admin', False):
            return render_template('error.html', error="Access Denied", message="Admin privileges required")
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper
