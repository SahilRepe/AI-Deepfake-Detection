from fastapi import APIRouter, UploadFile, File, HTTPException, Form
import shutil
import uuid
import os

from app.models.video_model import VideoDeepfakeDetector
from app.models.image_model import ImageDeepfakeDetector
from app.models.audio_model import AudioDeepfakeDetector
from app.models.text_model import TextAIDetector

router = APIRouter()

video_detector = VideoDeepfakeDetector()
image_detector = ImageDeepfakeDetector()
audio_detector = AudioDeepfakeDetector()
text_detector = TextAIDetector()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/detect")
async def detect(
    modality: str,
    file: UploadFile = File(None),
    text: str = Form(None),
):
    task_id = str(uuid.uuid4())

    if modality == "text":
        if not text:
            raise HTTPException(status_code=400, detail="Text required")

        prediction, confidence = text_detector.predict(text)

        return {
            "task_id": task_id,
            "prediction": prediction,
            "confidence": confidence,
        }

    if not file:
        raise HTTPException(status_code=400, detail="File required")

    file_path = f"{UPLOAD_DIR}/{task_id}_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        if modality == "video":
            prediction, confidence = video_detector.predict(file_path)

        elif modality == "image":
            prediction, confidence = image_detector.predict(file_path)

        elif modality == "audio":
            prediction, confidence = audio_detector.predict(file_path)

        else:
            raise HTTPException(status_code=400, detail="Invalid modality")

        return {
            "task_id": task_id,
            "prediction": prediction,
            "confidence": confidence,
        }

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
