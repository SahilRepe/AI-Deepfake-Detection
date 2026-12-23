import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image


class ImageDeepfakeDetector:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_path = (
            r"D:\AI_Deepfake_Detection\backend\trained_models\deepfake_image_model.pth"
        )

        self.transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(
                    [0.485, 0.456, 0.406],
                    [0.229, 0.224, 0.225],
                ),
            ]
        )

        self.model = models.resnet18(weights=None)
        self.model.fc = nn.Linear(self.model.fc.in_features, 2)
        self.model.load_state_dict(
            torch.load(
                self.model_path,
                map_location=self.device,
                weights_only=True,
            )
        )
        self.model = self.model.to(self.device)
        self.model.eval()

        self.class_names = ["fake", "real"]

    def predict(self, image_path):
        image = Image.open(image_path).convert("RGB")
        image = self.transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            outputs = self.model(image)
            probabilities = torch.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)

        predicted_class = self.class_names[predicted.item()]
        confidence_score = round(confidence.item() * 100, 2)

        if predicted_class == "real":
            verdict = "REAL"
        else:
            verdict = "FAKE"

        return verdict, confidence_score
