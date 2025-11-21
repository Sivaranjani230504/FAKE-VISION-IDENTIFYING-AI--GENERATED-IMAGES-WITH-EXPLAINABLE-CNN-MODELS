import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename

def generate_unique_filename(original_filename):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    extension = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
    return f"{timestamp}_{unique_id}.{extension}"

def ensure_dir_exists(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)
    return directory

def clean_uploads_folder(upload_folder):
    if os.path.exists(upload_folder):
        for filename in os.listdir(upload_folder):
            file_path = os.path.join(upload_folder, filename)
            try:
                if os.path.isfile(file_path):
                    os.unlink(file_path)
            except Exception as e:
                print(f"Error deleting {file_path}: {e}")
        return True
    return False

def format_confidence(confidence):
    return round(confidence * 100, 2)
