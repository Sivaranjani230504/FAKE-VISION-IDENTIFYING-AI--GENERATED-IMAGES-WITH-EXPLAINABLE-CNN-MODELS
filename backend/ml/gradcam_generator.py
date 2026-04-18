import torch
import cv2
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ml.preprocess import preprocess_image, denormalize_image

class GradCAMGenerator:
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        self.target_layer.register_forward_hook(self.save_activation)
        self.target_layer.register_backward_hook(self.save_gradient)
    
    def save_activation(self, module, input, output):
        self.activations = output.detach()
    
    def save_gradient(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()
    
    def generate(self, image_path, output_path):
        try:
            image_tensor, original_image = preprocess_image(image_path)
            image_tensor.requires_grad = True
            
            output = self.model(image_tensor)
            
            self.model.zero_grad()
            output.backward()
            
            pooled_gradients = torch.mean(self.gradients, dim=[0, 2, 3])
            
            for i in range(self.activations.shape[1]):
                self.activations[:, i, :, :] *= pooled_gradients[i]
            
            heatmap = torch.mean(self.activations, dim=1).squeeze()
            heatmap = torch.relu(heatmap)
            heatmap /= torch.max(heatmap)
            heatmap = heatmap.cpu().numpy()
            
            heatmap_resized = cv2.resize(heatmap, (original_image.width, original_image.height))
            heatmap_colored = cv2.applyColorMap(np.uint8(np.clip(255 * heatmap_resized, 0, 255)), cv2.COLORMAP_JET)
            
            original_array = np.array(original_image)
            superimposed = cv2.addWeighted(original_array, 0.6, heatmap_colored, 0.4, 0)
            
            plt.figure(figsize=(8, 8))
            plt.imshow(superimposed)
            plt.axis('off')
            plt.title('GradCAM Heatmap', fontsize=16, color='white', pad=20)
            plt.tight_layout()
            plt.savefig(output_path, bbox_inches='tight', facecolor='#0A0F1F')
            plt.close()
            
            return output_path
        
        except Exception as e:
            print(f"Error generating GradCAM: {e}")
            return None

def create_gradcam(model, image_path, output_path):
    try:
        target_layer = model.conv2
        
        gradcam = GradCAMGenerator(model, target_layer)
        result_path = gradcam.generate(image_path, output_path)
        
        return result_path
    except Exception as e:
        print(f"Error creating GradCAM: {e}")
        return None
