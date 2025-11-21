# Dataset Folder

This folder should contain your training and testing images for the CIFAKE-X model.

## Required Structure

```
dataset/
├── train/
│   ├── real/        (Add 250 real images here)
│   └── ai/          (Add 250 AI-generated images here)
└── test/
    ├── real/        (Add 50 real images here)
    └── ai/          (Add 50 AI-generated images here)
```

## Image Requirements

- **Total Images**: 600 images
- **Format**: PNG, JPG, or JPEG
- **Training Set**: 500 images (250 real + 250 AI-generated)
- **Test Set**: 100 images (50 real + 50 AI-generated)

## Instructions

1. **Collect Real Images**: Gather 300 authentic photographs from cameras, smartphones, etc.
2. **Collect AI-Generated Images**: Gather 300 AI-generated images from tools like DALL-E, Midjourney, Stable Diffusion, etc.
3. **Organize Images**:
   - Place 250 real images in `train/real/`
   - Place 250 AI images in `train/ai/`
   - Place 50 real images in `test/real/`
   - Place 50 AI images in `test/ai/`

## After Adding Images

Once you've added all 600 images, train the model by running:

```bash
python backend/ml/train_model.py
```

This will:
- Process all images
- Train the CNN model for 10 epochs
- Save the trained model to `backend/ml/cifake_cnn.pt`
- Display training accuracy and test accuracy

## Tips

- Ensure images are diverse and representative
- Balance the dataset (equal number of real and AI images)
- Use high-quality images for better results
- Avoid corrupted or very small images
