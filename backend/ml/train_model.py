import os
import sys
import json
import time
from PIL import Image

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms

# Allow importing from backend/ml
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

        def add_images_from(dir_path, label):
            if not os.path.exists(dir_path):
                print(f"(missing) {dir_path}")
                return
            for fname in os.listdir(dir_path):
                if fname.lower().endswith(('.png', '.jpg', '.jpeg')):
                    self.images.append(os.path.join(dir_path, fname))
                    self.labels.append(label)

        add_images_from(real_dir, 0)
        add_images_from(ai_dir, 1)

        print(f"Loaded {len(self.images)} images from {root_dir}")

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
            print(f"Error loading {img_path}: {e}")
            # ✅ FIXED: dummy image updated to 128×128
            dummy_image = torch.zeros((3, 128, 128), dtype=torch.float32)
            return dummy_image, torch.tensor(label, dtype=torch.float32)


def train_model(dataset_path=None, model_save_path=None,
                epochs=10, batch_size=32, learning_rate=1e-4):

    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    dataset_path = dataset_path or os.path.join(project_root, 'dataset')

    if model_save_path is None:
        model_save_path = os.path.join(os.path.dirname(__file__), 'cifake_cnn.pt')

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")

    transform = transforms.Compose([
        transforms.Resize((128, 128)),  # ✅ 128×128
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5]*3, std=[0.5]*3)
    ])

    train_dataset = CIFAKEDataset(os.path.join(dataset_path, 'train'), transform)
    test_dataset = CIFAKEDataset(os.path.join(dataset_path, 'test'), transform)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=batch_size)

    model = create_model().to(device)
    criterion = nn.BCEWithLogitsLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    print("Starting training...")
    start_time = time.time()

    for epoch in range(epochs):
        model.train()
        running_loss, correct, total = 0.0, 0, 0

        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.to(device).unsqueeze(1)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            preds = (torch.sigmoid(outputs) >= 0.5).float()
            correct += (preds == labels).sum().item()
            total += labels.size(0)

        print(f"Epoch [{epoch+1}/{epochs}] "
              f"Loss: {running_loss/total:.4f} "
              f"Accuracy: {(correct/total)*100:.2f}%")

    print("Evaluating on test set...")
    model.eval()
    test_correct, test_total = 0, 0

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            labels = labels.to(device).unsqueeze(1)
            outputs = model(images)
            preds = (torch.sigmoid(outputs) >= 0.5).float()
            test_correct += (preds == labels).sum().item()
            test_total += labels.size(0)

    print(f"Test Accuracy: {(test_correct/test_total)*100:.2f}%")

    torch.save(model.state_dict(), model_save_path)
    print(f"Model saved at {model_save_path}")


if __name__ == "__main__":
    train_model()
