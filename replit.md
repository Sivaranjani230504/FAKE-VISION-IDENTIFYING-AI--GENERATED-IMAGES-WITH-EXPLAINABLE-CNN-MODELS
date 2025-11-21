# CIFAKE-X v5.0 - AI vs Real Image Detection System

## Overview

CIFAKE-X is a production-grade AI detection system that distinguishes between AI-generated and real images. The system uses a custom PyTorch CNN architecture with GradCAM visualization to provide explainable predictions. Built with Flask backend and SQLite database, it includes user authentication, admin management, and PDF report generation capabilities.

The application processes uploaded images through a trained convolutional neural network, generates confidence scores, and produces visual heatmaps showing which regions of the image influenced the AI's decision.

**Current Status**: Application fully deployed and running on port 5000. All UI content is visible with dark theme (#0A0F1F background) and white text. Model training required before predictions work - clear UI warning displays when model is not trained.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with server-side rendering
- **Styling**: Custom CSS with dark theme (#0A0F1F background)
- **UI Components**: 
  - Base template inheritance pattern for consistent layout
  - Form-based interactions with client-side password visibility toggle
  - Responsive table layouts for data display
  - Alert system for user feedback (error, success, info)

### Backend Architecture
- **Framework**: Flask 3.0.3 with blueprint-based routing
- **Application Structure**: Modular design with separate blueprints for:
  - Authentication (`auth_routes.py`)
  - Dashboard (`dashboard_routes.py`)
  - Machine Learning predictions (`ml_routes.py`)
  - Admin panel (`admin_routes.py`)
  - Report generation (`report_routes.py`)
- **Session Management**: Flask sessions with server-side user state tracking
- **Authentication Pattern**: Decorator-based route protection (`@login_required`, `@admin_required`)
- **File Upload Handling**: Secure filename generation with UUID and timestamp-based unique naming

### Machine Learning Architecture
- **Model**: Custom PyTorch CNN (CIFAKECNN class)
  - 2 convolutional layers (3→32→64 channels)
  - ReLU activations and MaxPooling
  - Fully connected layers (64→1 output)
  - Binary classification with sigmoid activation
- **Input Processing**: Images resized to 32x32, normalized [-1, 1]
- **Explainability**: GradCAM implementation for visual attribution
  - Hooks into second convolutional layer
  - Generates heatmaps showing decision-relevant regions
  - Superimposes heatmap on original image
- **Training Pipeline**: Custom dataset loader for balanced real/AI image classification
- **Prediction Flow**: Singleton predictor pattern with lazy model loading

### Data Storage
- **Database**: SQLite with SQLAlchemy ORM
- **Schema Design**:
  - `User` table: Authentication, profile, admin flag
  - `Prediction` table: Foreign key relationship to User with cascade delete
- **File Storage**:
  - Uploaded images: `backend/static/uploads/`
  - GradCAM visualizations: Same directory as uploads
  - PDF reports: `backend/static/reports/`
  - Trained model: `backend/ml/cifake_cnn.pt`
- **Database Initialization**: Automatic schema creation and default admin user seeding

### Security & Validation
- **Password Hashing**: bcrypt with automatic salt generation
- **Input Validation**:
  - Email: Gmail-only restriction with regex pattern matching
  - Mobile: Exactly 10 digits
  - Password: Minimum 8 characters, requires uppercase and number
  - File uploads: Extension whitelist (PNG, JPG, JPEG)
- **Authorization**: Session-based with role checking (admin vs regular user)
- **CSRF Protection**: Implicit through session-based POST forms

### Report Generation
- **Library**: ReportLab for PDF creation
- **Report Contents**:
  - User information table
  - Prediction metadata (classification, confidence)
  - Original image and GradCAM heatmap side-by-side
  - Professional styling with custom color scheme
- **File Naming**: `report_{prediction_id}_{user_id}.pdf`

### Configuration Management
- **Config Class**: Centralized settings in `config.py`
- **Environment Support**: Secret key from environment variable with fallback
- **Path Management**: Absolute path resolution from BASE_DIR
- **Default Admin**: Hardcoded credentials for initial setup (should be changed in production)

### Design Patterns & Decisions
- **Blueprint Pattern**: Modular route organization for maintainability
- **Factory Pattern**: `create_app()` function for application initialization
- **Singleton Pattern**: Global ML predictor and model instances
- **Repository Pattern**: SQLAlchemy models abstract database operations
- **Decorator Pattern**: Route protection through wrapper functions

### Error Handling
- **Graceful Degradation**: Model-not-trained state handled with user-friendly messages
- **File Safety**: Secure filename generation prevents directory traversal
- **Exception Management**: Try-catch blocks in prediction and report generation
- **User Feedback**: Template-based error pages with actionable messages

## External Dependencies

### Machine Learning Stack
- **PyTorch 2.5.0**: Core deep learning framework for CNN implementation
- **torchvision 0.20.0**: Image transformations and preprocessing utilities
- **torchcam 0.5.5**: GradCAM implementation (Note: Currently unused, custom implementation exists)

### Computer Vision & Image Processing
- **Pillow 10.4.0**: Image loading and basic manipulation
- **OpenCV 4.10.0.84**: Heatmap colorization and image blending
- **scikit-image 0.24.0**: Advanced image processing utilities
- **NumPy 1.26.4**: Numerical operations and array handling
- **Matplotlib 3.9.2**: Visualization backend for GradCAM output

### Web Framework & Database
- **Flask 3.0.3**: Core web application framework
- **Flask-CORS 4.0.1**: Cross-origin resource sharing support
- **Flask-SQLAlchemy 3.1.1**: ORM integration and database management
- **SQLite**: Embedded database (no external service required)

### Security & Authentication
- **bcrypt 4.2.0**: Password hashing algorithm
- **PyJWT 2.9.0**: JSON Web Token support (configured but not actively used in favor of sessions)

### Report Generation
- **ReportLab 4.2.2**: PDF document creation and layout

### Utilities
- **python-dotenv 1.0.1**: Environment variable management

### Dataset Requirements
- **Custom Dataset**: 600 images (500 train, 100 test) split between real and AI-generated
- **Image Sources**: User-provided (not included in repository)
- **Training Trigger**: Manual execution of `train_model.py` required before first use

### Deployment Considerations
- **No External APIs**: All processing happens locally
- **No Cloud Services**: Self-contained application
- **Database**: Single-file SQLite (no server required)
- **Model Persistence**: PyTorch state dict saved to disk
- **Port**: Runs on 0.0.0.0:5000 by default