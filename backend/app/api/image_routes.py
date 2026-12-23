"""
Image Detection API Routes
"""

from fastapi import APIRouter, File, UploadFile, HTTPException
import shutil
import os
from datetime import datetime
import uuid
import torch

from app.models.image_detector import ImageDeepfakeDetector

router = APIRouter(prefix="/api/image", tags=["Image Detection"])


image_detector = ImageDeepfakeDetector()
UPLOAD_DIR = "uploads/images"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/detect")
async def detect_deepfake_image(image: UploadFile = File(...)):
    """Detect deepfake in uploaded image"""
    
    task_id = str(uuid.uuid4())
    image_path = f"{UPLOAD_DIR}/{task_id}_{image.filename}"
    
    
    if not image.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    
    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    try:
        
        img_tensor = image_detector.preprocess_image(image_path)
        
        
        prediction, confidence, probabilities = image_detector.predict(img_tensor)
        
       
        
        return {
            "task_id": task_id,
            "filename": image.filename,
            "prediction": prediction,
            "confidence": round(confidence * 100, 2),
            "probabilities": {
                "real": round(probabilities[0] * 100, 2),
                "fake": round(probabilities[1] * 100, 2)
            },
            "timestamp": datetime.now().isoformat()
        }
        
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)