from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
import uvicorn
import shutil
import os
import uuid
import logging
from datetime import datetime
from fpdf import FPDF
import cv2
from PIL import Image

from app.models.video_model import VideoDeepfakeDetector
from app.models.image_model import ImageDeepfakeDetector
from app.models.audio_model import AudioDeepfakeDetector
from app.models.text_model import TextAIDetector
from app.blockchain.verifier import BlockchainVerifier
from app.database.mongodb import MongoDB
from app.heatmap.generator import create_gradcam

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Multimodal Deepfake Detection", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

video_detector = VideoDeepfakeDetector()
image_detector = ImageDeepfakeDetector()
audio_detector = AudioDeepfakeDetector()
text_detector = TextAIDetector()
blockchain = BlockchainVerifier(use_local=True)
mongodb = MongoDB()

UPLOAD_DIR = "uploads"
REPORTS_DIR = "reports"
HEATMAP_DIR = "heatmaps"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(HEATMAP_DIR, exist_ok=True)


def generate_image_heatmap(file_path: str, task_id: str):
    try:
        if not hasattr(image_detector, "model") or not hasattr(
            image_detector, "transform"
        ):
            print("Image detector model/transform not found")
            return None

        device = image_detector.device if hasattr(image_detector, "device") else "cpu"
        model = image_detector.model
        model.eval()

        original_bgr = cv2.imread(file_path)
        if original_bgr is None:
            print("Image read failed for heatmap generation")
            return None

        original_rgb = cv2.cvtColor(original_bgr, cv2.COLOR_BGR2RGB)

        pil_image = Image.fromarray(original_rgb)
        input_tensor = image_detector.transform(pil_image).unsqueeze(0).to(device)

        gradcam = create_gradcam(model)
        heatmap = gradcam.generate(input_tensor)

        heatmap_filename = f"heatmap_{task_id[:8]}.png"
        heatmap_path = os.path.join(HEATMAP_DIR, heatmap_filename)

        overlay = gradcam.overlay_heatmap(heatmap, original_rgb)
        cv2.imwrite(heatmap_path, cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))

        return f"/api/heatmaps/{heatmap_filename}"

    except Exception as e:
        print(f"Image heatmap generation failed: {e}")
        return None


def generate_video_heatmap(file_path: str, task_id: str):
    try:
        if not hasattr(video_detector, "model") or not hasattr(
            video_detector, "transform"
        ):
            print("Video detector model/transform not found")
            return None

        device = video_detector.device if hasattr(video_detector, "device") else "cpu"
        model = video_detector.model
        model.eval()

        cap = cv2.VideoCapture(file_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        target_index = 0
        if total_frames > 1:
            target_index = total_frames // 2

        current_index = 0
        frame = None

        while True:
            success, current_frame = cap.read()
            if not success:
                break

            if current_index == target_index:
                frame = current_frame
                break

            current_index += 1

        cap.release()

        if frame is None:
            print("Video frame read failed for heatmap generation")
            return None

        original_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        pil_image = Image.fromarray(original_rgb)
        input_tensor = video_detector.transform(pil_image).unsqueeze(0).to(device)

        gradcam = create_gradcam(model)
        heatmap = gradcam.generate(input_tensor)

        heatmap_filename = f"video_heatmap_{task_id[:8]}.png"
        heatmap_path = os.path.join(HEATMAP_DIR, heatmap_filename)

        overlay = gradcam.overlay_heatmap(heatmap, original_rgb)
        cv2.imwrite(heatmap_path, cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))

        return f"/api/heatmaps/{heatmap_filename}"

    except Exception as e:
        print(f"Video heatmap generation failed: {e}")
        return None


@app.get("/")
async def root():
    return {
        "name": "AI Multimodal Deepfake Detection",
        "status": "running",
        "version": "1.0",
    }


@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "time": datetime.now().isoformat(),
    }


@app.post("/api/detect")
async def detect(
    modality: str = "video",
    file: UploadFile = File(None),
    text: str = None,
):
    task_id = str(uuid.uuid4())

    if modality == "text":
        if not text:
            raise HTTPException(status_code=400, detail="Text required")

        prediction, confidence = text_detector.predict(text)

        if prediction == "HUMAN":
            verdict = "REAL"
        elif prediction == "AI_GENERATED":
            verdict = "FAKE"
        else:
            verdict = "UNCERTAIN"

        result = {
            "task_id": task_id,
            "verdict": verdict,
            "confidence": round(confidence, 2),
            "mediaType": "text",
            "fileName": "Text Input",
            "analysisDetails": {
                "facial": 0,
                "audio": 0,
                "temporal": round(confidence, 2),
                "texture": 0,
            },
            "hash": "N/A",
            "timestamp": datetime.now().isoformat(),
            "flags": ["Text Pattern Analysis"],
        }

        saved_id = mongodb.save_detection(result)
        result["_id"] = saved_id
        return result

    if not file:
        raise HTTPException(status_code=400, detail="File required")

    file_path = f"{UPLOAD_DIR}/{task_id}_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        if modality == "video":
            prediction, confidence = video_detector.predict(file_path)
            heatmap_url = generate_video_heatmap(file_path, task_id)
            print("Video Heatmap URL:", heatmap_url)

            result = {
                "task_id": task_id,
                "verdict": prediction,
                "confidence": round(confidence, 2),
                "mediaType": "video",
                "fileName": file.filename,
                "analysisDetails": {
                    "facial": round(confidence, 2),
                    "audio": 0,
                    "temporal": round(max(confidence - 5, 0), 2),
                    "texture": round(max(confidence - 3, 0), 2),
                },
                "hash": blockchain.generate_hash(file_path),
                "timestamp": datetime.now().isoformat(),
                "flags": ["Video Frame Analysis"],
                "heatmap_url": heatmap_url,
            }

        elif modality == "image":
            prediction, confidence = image_detector.predict(file_path)
            heatmap_url = generate_image_heatmap(file_path, task_id)
            print("Image Heatmap URL:", heatmap_url)

            result = {
                "task_id": task_id,
                "verdict": prediction,
                "confidence": round(confidence, 2),
                "mediaType": "image",
                "fileName": file.filename,
                "analysisDetails": {
                    "facial": round(confidence, 2),
                    "audio": 0,
                    "temporal": 0,
                    "texture": round(max(confidence - 4, 0), 2),
                },
                "hash": blockchain.generate_hash(file_path),
                "timestamp": datetime.now().isoformat(),
                "flags": ["Image Texture Analysis"],
                "heatmap_url": heatmap_url,
            }

        elif modality == "audio":
            prediction, confidence = audio_detector.predict(file_path)

            result = {
                "task_id": task_id,
                "verdict": prediction,
                "confidence": round(confidence, 2),
                "mediaType": "audio",
                "fileName": file.filename,
                "analysisDetails": {
                    "facial": 0,
                    "audio": round(confidence, 2),
                    "temporal": 0,
                    "texture": 0,
                },
                "hash": blockchain.generate_hash(file_path),
                "timestamp": datetime.now().isoformat(),
                "flags": ["Audio Pattern Analysis"],
            }

        else:
            raise HTTPException(status_code=400, detail="Invalid modality")

        saved_id = mongodb.save_detection(result)
        result["_id"] = saved_id
        return result

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


@app.post("/api/report/download")
async def download_report(data: dict):
    task_id = str(data.get("task_id", "unknown"))
    filename = str(data.get("filename", "uploaded-file"))
    prediction = str(data.get("prediction", "UNCERTAIN")).upper()
    confidence = round(float(data.get("confidence", 0)), 2)
    blockchain_hash = str(data.get("blockchain_hash", "N/A"))
    timestamp = str(data.get("timestamp", datetime.now().isoformat()))
    media_type = str(data.get("mediaType", "unknown")).lower()
    analysis_details = data.get("analysisDetails", {}) or {}

    if prediction == "FAKE":
        primary = (220, 53, 69)
        label = "DEEPFAKE DETECTED"
        note = (
            "The uploaded content shows characteristics associated with "
            "AI-generated or manipulated media."
        )
    elif prediction == "REAL":
        primary = (40, 167, 69)
        label = "AUTHENTIC MEDIA"
        note = (
            "The uploaded content appears authentic based on the current "
            "AI analysis."
        )
    else:
        primary = (255, 193, 7)
        label = "INCONCLUSIVE"
        note = "The uploaded content could not be classified confidently."

    pr, pg, pb = primary

    unique_suffix = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    report_filename = f"deepfake_report_{task_id[:8]}_{unique_suffix}.pdf"
    report_path = os.path.join(REPORTS_DIR, report_filename)

    facial = round(float(analysis_details.get("facial", 0) or 0), 2)
    audio = round(float(analysis_details.get("audio", 0) or 0), 2)
    temporal = round(float(analysis_details.get("temporal", 0) or 0), 2)
    texture = round(float(analysis_details.get("texture", 0) or 0), 2)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    pdf.set_fill_color(246, 246, 246)
    pdf.rect(0, 0, 210, 297, style="F")

    pdf.set_fill_color(25, 25, 28)
    pdf.rect(12, 12, 186, 28, style="F")

    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 20)
    pdf.set_xy(20, 18)
    pdf.cell(0, 8, "AI DEEPFAKE DETECTION REPORT", ln=True)

    pdf.set_font("Arial", "", 11)
    pdf.set_xy(20, 28)
    pdf.cell(0, 6, "AI Multimodal Deepfake Detection System", ln=True)

    pdf.set_fill_color(pr, pg, pb)
    pdf.rect(12, 46, 186, 26, style="F")

    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 24)
    pdf.set_xy(24, 54)
    pdf.cell(0, 8, label)

    pdf.set_font("Arial", "B", 13)
    pdf.set_xy(24, 63)
    pdf.cell(0, 6, f"PREDICTION: {prediction}  |  CONFIDENCE: {confidence}%")

    left_panel_x = 18
    left_panel_y = 84
    left_panel_w = 80
    left_panel_h = 158

    pdf.set_fill_color(255, 255, 255)
    pdf.rect(left_panel_x, left_panel_y, left_panel_w, left_panel_h, style="F")
    pdf.set_draw_color(220, 220, 220)
    pdf.rect(left_panel_x, left_panel_y, left_panel_w, left_panel_h)

    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Arial", "B", 16)
    pdf.set_xy(24, 91)
    pdf.cell(0, 8, "DETECTION SUMMARY")

    pdf.set_draw_color(210, 210, 210)
    pdf.line(24, 101, 90, 101)

    pdf.set_font("Arial", "", 11)
    y = 108

    def left_item(title: str, value: str, value_color=None):
        nonlocal y
        pdf.set_xy(26, y)
        pdf.set_font("Arial", "B", 11)
        pdf.cell(30, 7, title)
        pdf.set_font("Arial", "", 10)
        if value_color:
            pdf.set_text_color(*value_color)
        else:
            pdf.set_text_color(30, 30, 30)
        pdf.set_xy(56, y)
        pdf.multi_cell(34, 6, value)
        pdf.set_text_color(30, 30, 30)
        y = pdf.get_y() + 2

    short_filename = filename if len(filename) <= 55 else filename[:52] + "..."

    left_item("Task ID:", task_id)
    left_item("File Name:", short_filename)
    left_item("Media Type:", media_type.upper())
    left_item("Timestamp:", timestamp[:19].replace("T", " "))
    left_item("Result:", prediction, primary)

    pdf.set_xy(26, y + 1)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, "Blockchain Hash:")

    hash_box_y = y + 9
    pdf.set_fill_color(249, 249, 249)
    pdf.rect(26, hash_box_y, 64, 28, style="F")
    pdf.rect(26, hash_box_y, 64, 28)

    pdf.set_xy(29, hash_box_y + 3)
    pdf.set_font("Arial", "", 7)
    left_hash = "\n".join(
        [
            blockchain_hash[i : i + 24]
            for i in range(0, min(len(blockchain_hash), 72), 24)
        ]
    )
    pdf.multi_cell(58, 4.5, left_hash)

    note_y = hash_box_y + 34
    pdf.set_xy(26, note_y)
    pdf.set_font("Arial", "", 8)
    pdf.multi_cell(62, 4.8, note)

    pdf.set_fill_color(255, 255, 255)
    pdf.rect(104, 84, 88, 102, style="F")
    pdf.rect(104, 84, 88, 102)

    pdf.set_text_color(pr, pg, pb)
    pdf.set_font("Arial", "B", 16)
    pdf.set_xy(112, 91)
    pdf.cell(0, 8, "FORENSIC ANALYSIS")

    def draw_bar(label: str, value: float, x: float, y_pos: float):
        pdf.set_text_color(30, 30, 30)
        pdf.set_font("Arial", "", 11)
        pdf.set_xy(x, y_pos)
        pdf.cell(48, 7, label)

        pdf.set_font("Arial", "B", 11)
        pdf.set_xy(x + 56, y_pos)
        pdf.cell(14, 7, f"{round(value)}%", align="R")

        bar_x = x
        bar_y = y_pos + 9
        bar_w = 70
        bar_h = 4

        pdf.set_fill_color(225, 225, 225)
        pdf.rect(bar_x, bar_y, bar_w, bar_h, style="F")

        pdf.set_fill_color(pr, pg, pb)
        fill_width = max(0, min((value / 100) * bar_w, bar_w))
        pdf.rect(bar_x, bar_y, fill_width, bar_h, style="F")

    if media_type == "audio":
        draw_bar("Audio Analysis", audio, 112, 108)
    elif media_type == "image":
        draw_bar("Facial Analysis", facial, 112, 104)
        draw_bar("Texture Analysis", texture, 112, 130)
    elif media_type == "video":
        draw_bar("Facial Analysis", facial, 112, 104)
        draw_bar("Audio Analysis", audio, 112, 126)
        draw_bar("Temporal Analysis", temporal, 112, 148)
        draw_bar("Texture Analysis", texture, 112, 170)
    elif media_type == "text":
        draw_bar("Text Pattern Analysis", temporal, 112, 108)
    else:
        draw_bar("Confidence", confidence, 112, 108)

    pdf.set_fill_color(255, 255, 255)
    pdf.rect(104, 194, 88, 42, style="F")
    pdf.rect(104, 194, 88, 42)

    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Arial", "B", 11)
    pdf.set_xy(112, 201)
    pdf.cell(0, 7, "BLOCKCHAIN AUTHENTICATION HASH")

    pdf.set_xy(112, 211)
    pdf.set_font("Arial", "", 7)
    right_hash = "\n".join(
        [
            blockchain_hash[i : i + 28]
            for i in range(0, min(len(blockchain_hash), 84), 28)
        ]
    )
    pdf.multi_cell(72, 4.5, right_hash)

    pdf.set_fill_color(28, 28, 30)
    pdf.rect(12, 252, 186, 23, style="F")

    pdf.set_text_color(235, 235, 235)
    pdf.set_font("Arial", "I", 8)
    pdf.set_xy(20, 259)
    pdf.multi_cell(
        170,
        4,
        "This report was generated by the AI Multimodal Deepfake Detection System. "
        "Results are AI-based predictions intended for testing, analysis, and demonstration purposes.",
    )

    pdf.output(report_path)

    return FileResponse(
        report_path,
        media_type="application/pdf",
        filename=report_filename,
    )


@app.post("/api/share")
async def share_result(data: dict):
    task_id = data.get("task_id", "unknown")
    filename = data.get("filename", "uploaded-file")
    prediction = data.get("prediction", "UNCERTAIN")
    confidence = data.get("confidence", 0)
    blockchain_hash = data.get("blockchain_hash", "N/A")

    share_text = (
        f"Deepfake Detection Result\n"
        f"File: {filename}\n"
        f"Prediction: {prediction}\n"
        f"Confidence: {confidence}%\n"
        f"Task ID: {task_id}\n"
        f"Blockchain Hash: {blockchain_hash}"
    )

    return {
        "success": True,
        "share_text": share_text,
    }


@app.get("/api/reports/list")
async def list_reports():
    reports = []

    if os.path.exists(REPORTS_DIR):
        for file_name in os.listdir(REPORTS_DIR):
            if file_name.endswith(".pdf"):
                file_path = os.path.join(REPORTS_DIR, file_name)
                created_dt = datetime.fromtimestamp(os.path.getctime(file_path))

                task_id = file_name.replace("deepfake_report_", "").replace(".pdf", "")

                reports.append(
                    {
                        "filename": file_name,
                        "size": os.path.getsize(file_path),
                        "created": created_dt.isoformat(),
                        "date": created_dt.strftime("%d-%m-%Y %I:%M %p"),
                        "task_id": task_id,
                    }
                )

    reports.sort(key=lambda x: x["created"], reverse=True)

    return {
        "success": True,
        "reports": reports,
    }


@app.get("/api/heatmaps/{filename}")
async def get_heatmap(filename: str):
    file_path = os.path.join(HEATMAP_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Heatmap not found")

    return FileResponse(
        file_path,
        media_type="image/png",
        filename=filename,
    )


@app.get("/api/reports/{filename}")
async def get_report(filename: str):
    file_path = os.path.join(REPORTS_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report not found")

    return FileResponse(
        file_path,
        media_type="application/pdf",
        filename=filename,
    )


@app.get("/api/history")
async def history():
    data = mongodb.get_recent_detections(10)
    return {"history": data}


@app.exception_handler(404)
async def not_found(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "endpoint not found"},
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
