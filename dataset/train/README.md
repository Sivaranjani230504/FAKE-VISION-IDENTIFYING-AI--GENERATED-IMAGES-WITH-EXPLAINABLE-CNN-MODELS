# Training Dataset

Add your training images to these folders:

## real/ folder
- Add **250 real images** (photographs from cameras, smartphones, etc.)
- Supported formats: PNG, JPG, JPEG

## ai/ folder  
- Add **250 AI-generated images** (from DALL-E, Midjourney, Stable Diffusion, etc.)
- Supported formats: PNG, JPG, JPEG

**Total training images**: 500 images (250 real + 250 AI)

After adding images, run: `python backend/ml/train_model.py`
