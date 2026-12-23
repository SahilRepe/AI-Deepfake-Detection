import os
import random
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader, Subset

train_dir = r"D:\AI_Deepfake_Detection\datasets\video_dataset\1000_videos\train"
val_dir = r"D:\AI_Deepfake_Detection\datasets\video_dataset\1000_videos\validation"
save_path = r"D:\AI_Deepfake_Detection\backend\trained_models\deepfake_video_model.pth"

batch_size = 16
num_epochs = 3
learning_rate = 0.0001
image_size = 224

# sample control
train_sample_size = 4000
val_sample_size = 800

random.seed(42)
torch.manual_seed(42)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

train_transform = transforms.Compose(
    [
        transforms.Resize((image_size, image_size)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(8),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)

val_transform = transforms.Compose(
    [
        transforms.Resize((image_size, image_size)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)

full_train_dataset = datasets.ImageFolder(train_dir, transform=train_transform)
full_val_dataset = datasets.ImageFolder(val_dir, transform=val_transform)

if len(full_train_dataset) == 0:
    raise ValueError(f"No training images found in: {train_dir}")

if len(full_val_dataset) == 0:
    raise ValueError(f"No validation images found in: {val_dir}")

actual_train_sample = min(train_sample_size, len(full_train_dataset))
actual_val_sample = min(val_sample_size, len(full_val_dataset))

train_indices = random.sample(range(len(full_train_dataset)), actual_train_sample)
val_indices = random.sample(range(len(full_val_dataset)), actual_val_sample)

train_dataset = Subset(full_train_dataset, train_indices)
val_dataset = Subset(full_val_dataset, val_indices)

train_loader = DataLoader(
    train_dataset, batch_size=batch_size, shuffle=True, num_workers=0
)
val_loader = DataLoader(
    val_dataset, batch_size=batch_size, shuffle=False, num_workers=0
)

print("Classes:", full_train_dataset.classes)
print("Train frame images:", len(train_dataset))
print("Validation frame images:", len(val_dataset))

model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
model.fc = nn.Linear(model.fc.in_features, 2)
model = model.to(device)

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=learning_rate)

best_val_acc = 0.0

for epoch in range(num_epochs):
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0

    for images, labels in train_loader:
        images = images.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        running_loss += loss.item()
        _, predicted = torch.max(outputs, 1)
        total += labels.size(0)
        correct += (predicted == labels).sum().item()

    train_acc = 100 * correct / total if total > 0 else 0
    avg_train_loss = running_loss / len(train_loader) if len(train_loader) > 0 else 0

    model.eval()
    val_correct = 0
    val_total = 0

    with torch.no_grad():
        for images, labels in val_loader:
            images = images.to(device)
            labels = labels.to(device)

            outputs = model(images)
            _, predicted = torch.max(outputs, 1)

            val_total += labels.size(0)
            val_correct += (predicted == labels).sum().item()

    val_acc = 100 * val_correct / val_total if val_total > 0 else 0

    print(f"Epoch [{epoch + 1}/{num_epochs}]")
    print(f"Train Loss: {avg_train_loss:.4f}")
    print(f"Train Accuracy: {train_acc:.2f}%")
    print(f"Validation Accuracy: {val_acc:.2f}%")
    print("-" * 40)

    if val_acc > best_val_acc:
        best_val_acc = val_acc
        torch.save(model.state_dict(), save_path)
        print("Best video model saved.")

print("Video frame training completed.")
print("Best Validation Accuracy:", round(best_val_acc, 2), "%")
print("Model saved at:", save_path)
