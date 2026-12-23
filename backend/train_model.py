import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import cv2
import numpy as np
import os
from glob import glob


class DeepfakeDataset(Dataset):
    def __init__(self, real_path, fake_path, transform=None):
        self.real_videos = glob(os.path.join(real_path, "*.mp4"))
        self.fake_videos = glob(os.path.join(fake_path, "*.mp4"))
        self.transform = transform

    def __len__(self):
        return len(self.real_videos) + len(self.fake_videos)

    def __getitem__(self, idx):
        if idx < len(self.real_videos):
            video_path = self.real_videos[idx]
            label = 0  # REAL
        else:
            video_path = self.fake_videos[idx - len(self.real_videos)]
            label = 1  # FAKE

        cap = cv2.VideoCapture(video_path)
        frames = []
        for _ in range(30):
            ret, frame = cap.read()
            if ret:
                frame = cv2.resize(frame, (224, 224))
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(frame)
            else:
                frames.append(np.zeros((224, 224, 3)))
        cap.release()

        video_tensor = torch.FloatTensor(np.array(frames)).permute(0, 3, 1, 2) / 255.0
        label_tensor = torch.tensor(label, dtype=torch.long)

        return video_tensor, label_tensor


def train_model():
    from app.models.deepfake_model import DeepfakeDetector

    model = DeepfakeDetector()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)

    train_dataset = DeepfakeDataset(
        real_path="datasets/faceforensics/real", fake_path="datasets/faceforensics/fake"
    )

    train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.0001)

    num_epochs = 10
    for epoch in range(num_epochs):
        running_loss = 0.0
        correct = 0
        total = 0

        for i, (videos, labels) in enumerate(train_loader):
            videos = videos.to(device)
            labels = labels.to(device)

            outputs = model(videos)
            loss = criterion(outputs, labels)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()

            if (i + 1) % 10 == 0:
                print(
                    f"Epoch [{epoch+1}/{num_epochs}], Step [{i+1}/{len(train_loader)}], Loss: {loss.item():.4f}"
                )

        accuracy = 100 * correct / total
        print(f"Epoch [{epoch+1}/{num_epochs}] Accuracy: {accuracy:.2f}%")

        torch.save(model.state_dict(), f"trained_models/deepfake_epoch_{epoch+1}.pth")

    print("Training finished!")
    torch.save(model.state_dict(), "trained_models/deepfake_final.pth")


if __name__ == "__main__":
    train_model()
