import torch
import os
from ml.model import load_model
from torchvision import transforms
from PIL import Image


class ImagePredictor:
    def __init__(self, model_path):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None

        if os.path.exists(model_path):
            self.model = load_model(model_path, self.device)
            self.model.to(self.device)
            self.model.eval()
        else:
            print(f"Model not found at {model_path}")

        self.transform = transforms.Compose([
            transforms.Resize((128, 128)),  # ✅ MUST match training
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5]*3, std=[0.5]*3)
        ])

    def predict(self, image_path):
        if self.model is None:
            return {
                "classification": "Model Not Loaded",
                "confidence": 0.0,
                "raw_output": 0.0,
                "error": "Model file missing"
            }

        try:
            image = Image.open(image_path).convert("RGB")
            image_tensor = self.transform(image).unsqueeze(0).to(self.device)

            with torch.no_grad():
                output = self.model(image_tensor)
                probability = torch.sigmoid(output).item()

            if probability >= 0.5:
                return {
                    "classification": "AI-Generated Image",
                    "confidence": probability,
                    "raw_output": probability,
                    "error": None
                }
            else:
                return {
                    "classification": "Real Image",
                    "confidence": 1 - probability,
                    "raw_output": probability,
                    "error": None
                }

        except Exception as e:
            return {
                "classification": "Error",
                "confidence": 0.0,
                "raw_output": 0.0,
                "error": str(e)
            }
