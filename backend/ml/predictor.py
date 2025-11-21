import torch
import torch.nn.functional as F
from ml.model import load_model
from ml.preprocess import preprocess_image
import os

class ImagePredictor:
    def __init__(self, model_path):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        
        if os.path.exists(model_path):
            self.model = load_model(model_path, self.device)
            self.model.to(self.device)
        else:
            print(f"Model not found at {model_path}. Please train the model first.")
    
    def predict(self, image_path):
        if self.model is None:
            return {
                'classification': 'Model Not Trained',
                'confidence': 0.0,
                'raw_output': 0.0,
                'error': 'Model file not found. Please train the model first.'
            }
        
        try:
            image_tensor, original_image = preprocess_image(image_path)
            image_tensor = image_tensor.to(self.device)
            
            with torch.no_grad():
                output = self.model(image_tensor)
                probability = torch.sigmoid(output).item()
            
            if probability >= 0.5:
                classification = 'AI-Generated Image'
                confidence = probability
            else:
                classification = 'Real Image'
                confidence = 1 - probability
            
            return {
                'classification': classification,
                'confidence': confidence,
                'raw_output': probability,
                'error': None
            }
        
        except Exception as e:
            return {
                'classification': 'Error',
                'confidence': 0.0,
                'raw_output': 0.0,
                'error': str(e)
            }
