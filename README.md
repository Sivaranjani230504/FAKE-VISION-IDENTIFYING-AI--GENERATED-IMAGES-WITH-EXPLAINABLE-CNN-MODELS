# 🚀 CIFAKE-X v5.0 - AI vs Real Image Detection System

A production-grade AI detection system that identifies AI-generated images vs real images using PyTorch CNN with GradCAM visualization.

## ✨ Features

- **AI Detection**: Accurately classifies images as AI-generated or real
- **GradCAM Visualization**: Visual explanation of model decisions
- **User Authentication**: Secure registration with Gmail validation, password requirements
- **Admin Panel**: User management, prediction monitoring, system cleanup
- **PDF Reports**: Professional reports with images, heatmaps, and analysis
- **Dark Theme UI**: Modern interface with complete visibility (all text visible)
- **Password Toggle**: Show/hide password functionality for security

- **Training History**: View detailed history of the model's training, including loss and accuracy for each epoch.

## 📁 Project Structure

```
cifake_x_project/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration settings
│   ├── models.py              # Database models
│   ├── extensions.py          # Flask extensions
│   ├── requirements.txt       # Python dependencies
│   │
│   ├── routes/                # API routes
│   │   ├── auth_routes.py
│   │   ├── ml_routes.py
│   │   ├── dashboard_routes.py
│   │   ├── admin_routes.py
│   │   └── report_routes.py
│   │
│   ├── ml/                    # Machine learning module
│   │   ├── model.py           # PyTorch CNN architecture
│   │   ├── preprocess.py      # Image preprocessing
│   │   ├── predictor.py       # Prediction logic
│   │   ├── gradcam_generator.py # GradCAM heatmaps
│   │   ├── train_model.py     # Training script
│   │   ├── cifake_cnn.pt      # Trained model (created after training)
│   │   └── training_history.json # Training history
│   │
│   ├── utils/                 # Utility functions
│   │   ├── validators.py
│   │   ├── hashing.py
│   │   ├── db_utils.py
│   │   ├── report_generator.py
│   │   └── helpers.py
│   │
│   ├── templates/             # HTML templates
│   │   ├── history.html       # Training history page
│   ├── static/                # Static files
│   └── database/              # SQLite database
│
├── dataset/                   # Training/test dataset
│   ├── train/
│   │   ├── real/             # Add 250 real images here
│   │   └── ai/               # Add 250 AI-generated images here
│   └── test/
│       ├── real/             # Add 50 real images here
│       └── ai/               # Add 50 AI-generated images here
│
└── README.md
```

## 🛠️ Setup Instructions

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Add Your Dataset

**IMPORTANT**: You need to add your 600 images to the dataset folders:

- `dataset/train/real/` - Add 250 real images
- `dataset/train/ai/` - Add 250 AI-generated images
- `dataset/test/real/` - Add 50 real images
- `dataset/test/ai/` - Add 50 AI-generated images

**Supported formats**: PNG, JPG, JPEG

### 3. Train the Model

Once you've added the images, train the model:

```bash
python backend/ml/train_model.py
```

This will:
- Load your dataset
- Train the PyTorch CNN model for 10 epochs
- Save the model to `backend/ml/cifake_cnn.pt`
- Display training progress and accuracy
- Save the training history to `backend/ml/training_history.json`

### 4. Run the Application

```bash
python backend/app.py
```

The server will start on: `http://localhost:5000`

## 👤 Admin Credentials

- **Email**: admin@cifakeai.com
- **Password**: Admin@123

## 📋 User Registration Requirements

- **Name**: Minimum 2 characters
- **Email**: Gmail addresses only (@gmail.com)
- **Mobile**: Exactly 10 digits
- **Password**: Minimum 8 characters, at least 1 uppercase letter, at least 1 number

## 🎨 UI Features

- **Dark Theme**: Professional dark background (#0A0F1F)
- **Visible Content**: All text, labels, inputs are white/visible
- **Password Toggle**: Click the eye icon to show/hide passwords
- **Responsive Design**: Works on all screen sizes

## 🧠 Model Details

### CNN Architecture
- Input: 32×32 RGB images
- 2× Conv2D layers with ReLU activation and MaxPooling
- Fully connected layers with 64 neurons
- Sigmoid output for binary classification

### Training Parameters
- Learning Rate: 0.0001
- Epochs: 10
- Loss Function: BCEWithLogitsLoss
- Optimizer: Adam

### Classification Logic
- Output ≥ 0.5 → **AI-Generated Image**
- Output < 0.5 → **Real Image**

## 📊 Features Breakdown

### For Users
- Upload images for AI detection
- View prediction history
- See GradCAM heatmaps
- View training history
- Download PDF reports

### For Admins
- View all users
- Delete users (except admin)
- View all predictions
- Clean uploads folder
- System monitoring

## 🔒 Security

- **Password Hashing**: bcrypt with salt
- **Session Management**: Flask sessions
- **Input Validation**: Email, mobile, password validation
- **Admin Protection**: Cannot delete admin account

## 📄 PDF Reports Include

- Original uploaded image
- GradCAM heatmap visualization
- Classification result (AI/Real)
- Confidence percentage
- User details
- Timestamp

## ⚠️ Important Notes

1. **Model Training Required**: The model must be trained before predictions work
2. **Dataset Required**: Add your 600 images before training
3. **First Run**: Admin account is created automatically
4. **Uploads**: Images are stored in `static/uploads/`
5. **Database**: SQLite database in `backend/database/cifake.db`

## 🐛 Troubleshooting

### "Model Not Trained" Error
- Make sure you've added images to the dataset folders
- Run the training script: `python backend/ml/train_model.py`
- Check that `backend/ml/cifake_cnn.pt` exists

### UI Content Not Visible
- The CSS has been fixed with `!important` rules
- All text should be white on dark background
- Clear browser cache if issues persist

### Import Errors
- Make sure all dependencies are installed
- Check Python version (3.11+ recommended)
- Verify you're in the correct directory

## 📦 Dependencies

All dependencies are Python 3.13 compatible:
- Flask 3.0.3
- PyTorch 2.5.0
- bcrypt 4.2.0
- reportlab 4.2.2
- And more (see requirements.txt)

## 🚀 Ready to Deploy

Once setup is complete:
1. Add your 600 images to dataset folders
2. Train the model
3. Run the application
4. Register users or login as admin
5. Start detecting AI-generated images!

---

**Built with ❤️ for AI Image Detection**
