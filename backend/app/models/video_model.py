import os
import cv2
import numpy as np
import torch
import torch.nn as nn
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image


class VideoDeepfakeDetector:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_path = (
            r"D:\AI_Deepfake_Detection\backend\trained_models\deepfake_video_model.pth"
        )

        self.fake_threshold = 0.75
        self.real_threshold = 0.25

        self.model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        self.model.fc = nn.Linear(self.model.fc.in_features, 2)

        if os.path.exists(self.model_path):
            state_dict = torch.load(
                self.model_path, map_location=self.device, weights_only=True
            )
            self.model.load_state_dict(state_dict)
            print("Trained video model loaded")
        else:
            print("Trained video model not found, using default model")

        self.model = self.model.to(self.device)
        self.model.eval()

        self.transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225],
                ),
            ]
        )

    def extract_frames(self, video_path, max_frames=24):
        cap = cv2.VideoCapture(video_path)
        frames = []

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames <= 0:
            cap.release()
            return frames

        sample_indices = np.linspace(
            0,
            max(total_frames - 1, 0),
            num=min(max_frames, total_frames),
            dtype=int,
        )

        for idx in sample_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
            ret, frame = cap.read()

            if not ret:
                continue

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame)

        cap.release()
        return frames

    def predict(self, video_path):
        frames = self.extract_frames(video_path)

        if len(frames) == 0:
            return "UNCERTAIN", 0.0

        fake_scores = []

        for frame in frames:
            image = Image.fromarray(frame)
            tensor = self.transform(image).unsqueeze(0).to(self.device)

            with torch.no_grad():
                output = self.model(tensor)
                probs = torch.softmax(output, dim=1)[0]
                fake_prob = probs[0].item()
                fake_scores.append(fake_prob)

        avg_fake_score = float(np.mean(fake_scores))

        if avg_fake_score >= self.fake_threshold:
            prediction = "FAKE"
            confidence = avg_fake_score * 100

        elif avg_fake_score <= self.real_threshold:
            prediction = "REAL"
            confidence = (1 - avg_fake_score) * 100

        else:
            prediction = "UNCERTAIN"
            confidence = (0.5 - abs(avg_fake_score - 0.5)) * 200

        return prediction, round(confidence, 2)
