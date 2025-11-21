import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from PIL import Image
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml.model import create_model

class CIFAKEDataset(Dataset):
    def __init__(self, root_dir, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.images = []
        self.labels = []
        
        real_dir = os.path.join(root_dir, 'real')
        ai_dir = os.path.join(root_dir, 'ai')
        
        if os.path.exists(real_dir):
            for img_name in os.listdir(real_dir):
                if img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    self.images.append(os.path.join(real_dir, img_name))
                    self.labels.append(0)
        
        if os.path.exists(ai_dir):
            for img_name in os.listdir(ai_dir):
                if img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    self.images.append(os.path.join(ai_dir, img_name))
                    self.labels.append(1)
        
        print(f"Loaded {len(self.images)} images from {root_dir}")
        print(f"  Real images: {self.labels.count(0)}")
        print(f"  AI images: {self.labels.count(1)}")
    
    def __len__(self):
        return len(self.images)
    
    def __getitem__(self, idx):
        img_path = self.images[idx]
        label = self.labels[idx]
        
        try:
            image = Image.open(img_path).convert('RGB')
            
            if self.transform:
                image = self.transform(image)
            
            return image, torch.tensor(label, dtype=torch.float32)
        except Exception as e:
            print(f"Error loading image {img_path}: {e}")
            dummy_image = torch.zeros((3, 32, 32))
            return dummy_image, torch.tensor(label, dtype=torch.float32)

def train_model(dataset_path='../dataset', model_save_path='ml/cifake_cnn.pt', epochs=10, batch_size=32, learning_rate=0.0001):
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    transform = transforms.Compose([
        transforms.Resize((32, 32)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5])
    ])
    
    train_dir = os.path.join(dataset_path, 'train')
    test_dir = os.path.join(dataset_path, 'test')
    
    print("\nLoading training dataset...")
    train_dataset = CIFAKEDataset(train_dir, transform=transform)
    
    print("\nLoading test dataset...")
    test_dataset = CIFAKEDataset(test_dir, transform=transform)
    
    if len(train_dataset) == 0:
        print("\n" + "="*50)
        print("ERROR: No training images found!")
        print("="*50)
        print("\nPlease add images to the following directories:")
        print(f"  - {os.path.join(train_dir, 'real')}  (for real images)")
        print(f"  - {os.path.join(train_dir, 'ai')}    (for AI-generated images)")
        print(f"  - {os.path.join(test_dir, 'real')}   (for real test images)")
        print(f"  - {os.path.join(test_dir, 'ai')}     (for AI test images)")
        print("\nRecommended: 250 real + 250 AI images for training")
        print("             50 real + 50 AI images for testing")
        print("="*50)
        return
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
    
    model = create_model().to(device)
    criterion = nn.BCEWithLogitsLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    
    print(f"\nStarting training for {epochs} epochs...")
    print("="*50)
    
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            labels = labels.unsqueeze(1)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item()
            
            predictions = torch.sigmoid(outputs) >= 0.5
            correct += (predictions == labels).sum().item()
            total += labels.size(0)
        
        epoch_loss = running_loss / len(train_loader)
        epoch_acc = 100 * correct / total
        
        print(f"Epoch [{epoch+1}/{epochs}] - Loss: {epoch_loss:.4f} - Accuracy: {epoch_acc:.2f}%")
    
    print("\nEvaluating on test set...")
    model.eval()
    test_correct = 0
    test_total = 0
    
    with torch.no_grad():
        for images, labels in test_loader:
            images, labels = images.to(device), labels.to(device)
            labels = labels.unsqueeze(1)
            
            outputs = model(images)
            predictions = torch.sigmoid(outputs) >= 0.5
            test_correct += (predictions == labels).sum().item()
            test_total += labels.size(0)
    
    test_acc = 100 * test_correct / test_total if test_total > 0 else 0
    print(f"Test Accuracy: {test_acc:.2f}%")
    
    print(f"\nSaving model to {model_save_path}...")
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    torch.save(model.state_dict(), model_save_path)
    print("Model saved successfully!")
    print("="*50)

if __name__ == '__main__':
    train_model()
