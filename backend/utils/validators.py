import re

def validate_email(email):
    if not email:
        return False, "Email is required"
    
    if not email.lower().endswith('@gmail.com'):
        return False, "Only Gmail addresses are allowed"
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@gmail\.com$'
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    
    return True, "Valid email"

def validate_mobile(mobile):
    if not mobile:
        return False, "Mobile number is required"
    
    if not mobile.isdigit():
        return False, "Mobile number must contain only digits"
    
    if len(mobile) != 10:
        return False, "Mobile number must be exactly 10 digits"
    
    return True, "Valid mobile number"

def validate_password(password):
    if not password:
        return False, "Password is required"
    
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    
    return True, "Valid password"

def validate_name(name):
    if not name:
        return False, "Name is required"
    
    if len(name.strip()) < 2:
        return False, "Name must be at least 2 characters long"
    
    return True, "Valid name"

def allowed_file(filename, allowed_extensions):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions
