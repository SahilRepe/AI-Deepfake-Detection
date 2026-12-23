import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
import pickle
import os
from tqdm import tqdm
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import sys


class DeepfakeClassifier(nn.Module):
    """Neural network classifier for deepfake detection"""

    def __init__(
        self, input_dim=1024, hidden_dims=[512, 256], num_classes=2, dropout=0.3
    ):
        super().__init__()

        layers = []
        prev_dim = input_dim

        for hidden_dim in hidden_dims:
            layers.extend(
                [
                    nn.Linear(prev_dim, hidden_dim),
                    nn.BatchNorm1d(hidden_dim),
                    nn.ReLU(),
                    nn.Dropout(dropout),
                ]
            )
            prev_dim = hidden_dim

        layers.append(nn.Linear(prev_dim, num_classes))

        self.classifier = nn.Sequential(*layers)

        print(f"✅ Classifier created:")
        print(f"  Input dim: {input_dim}")
        print(f"  Hidden layers: {hidden_dims}")
        print(f"  Output classes: {num_classes}")

    def forward(self, x):
        return self.classifier(x)


class Trainer:
    def __init__(self, device="cuda" if torch.cuda.is_available() else "cpu"):
        self.device = device
        self.model = None
        self.train_losses = []
        self.val_losses = []
        self.val_accuracies = []

        print(f"🖥️ Using device: {device}")

    def load_data(self, features_dir="features"):
        """Load pre-extracted features"""
        print("\n📂 Loading features...")

        data = {}
        for split in ["train", "val", "test"]:
            file_path = os.path.join(features_dir, f"{split}_features.pkl")

            if not os.path.exists(file_path):
                print(f"❌ File not found: {file_path}")
                return None, None, None, None

            with open(file_path, "rb") as f:
                data[split] = pickle.load(f)

            print(f"  {split}: {len(data[split]['features'])} samples")

        train_features = torch.FloatTensor(data["train"]["features"])
        train_labels = torch.LongTensor(data["train"]["labels"])

        val_features = torch.FloatTensor(data["val"]["features"])
        val_labels = torch.LongTensor(data["val"]["labels"])

        test_features = torch.FloatTensor(data["test"]["features"])
        test_labels = torch.LongTensor(data["test"]["labels"])

        print(f"\n📊 Data summary:")
        print(f"  Train: {len(train_features)} samples")
        print(f"  Val: {len(val_features)} samples")
        print(f"  Test: {len(test_features)} samples")

        return (
            train_features,
            train_labels,
            val_features,
            val_labels,
            test_features,
            test_labels,
        )

    def create_dataloaders(
        self, train_features, train_labels, val_features, val_labels, batch_size=32
    ):
        """Create PyTorch dataloaders"""

        train_dataset = TensorDataset(train_features, train_labels)
        val_dataset = TensorDataset(val_features, val_labels)

        train_loader = DataLoader(
            train_dataset, batch_size=batch_size, shuffle=True, num_workers=0
        )

        val_loader = DataLoader(
            val_dataset, batch_size=batch_size, shuffle=False, num_workers=0
        )

        return train_loader, val_loader

    def train(
        self,
        train_features,
        train_labels,
        val_features,
        val_labels,
        epochs=50,
        batch_size=32,
        lr=0.001,
    ):

        train_loader, val_loader = self.create_dataloaders(
            train_features, train_labels, val_features, val_labels, batch_size
        )

        input_dim = train_features.shape[1]
        self.model = DeepfakeClassifier(input_dim=input_dim).to(self.device)

        criterion = nn.CrossEntropyLoss()
        optimizer = optim.AdamW(self.model.parameters(), lr=lr, weight_decay=1e-5)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode="min", factor=0.5, patience=5, verbose=True
        )

        print(f"\n🚀 Starting training...")
        print(f"  Epochs: {epochs}")
        print(f"  Batch size: {batch_size}")
        print(f"  Learning rate: {lr}")
        print("-" * 50)

        best_val_acc = 0
        best_model_state = None

        for epoch in range(epochs):

            self.model.train()
            train_loss = 0
            train_correct = 0
            train_total = 0

            train_bar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs} [Train]")
            for features, labels in train_bar:
                features, labels = features.to(self.device), labels.to(self.device)

                optimizer.zero_grad()
                outputs = self.model(features)
                loss = criterion(outputs, labels)

                loss.backward()
                optimizer.step()

                # Statistics
                train_loss += loss.item()
                _, predicted = outputs.max(1)
                train_total += labels.size(0)
                train_correct += predicted.eq(labels).sum().item()

                train_bar.set_postfix(
                    {
                        "loss": f"{loss.item():.4f}",
                        "acc": f"{100.*train_correct/train_total:.2f}%",
                    }
                )

            avg_train_loss = train_loss / len(train_loader)
            train_acc = 100.0 * train_correct / train_total

            self.model.eval()
            val_loss = 0
            val_correct = 0
            val_total = 0

            with torch.no_grad():
                val_bar = tqdm(val_loader, desc=f"Epoch {epoch+1}/{epochs} [Val]")
                for features, labels in val_bar:
                    features, labels = features.to(self.device), labels.to(self.device)

                    outputs = self.model(features)
                    loss = criterion(outputs, labels)

                    val_loss += loss.item()
                    _, predicted = outputs.max(1)
                    val_total += labels.size(0)
                    val_correct += predicted.eq(labels).sum().item()

                    val_bar.set_postfix(
                        {
                            "loss": f"{loss.item():.4f}",
                            "acc": f"{100.*val_correct/val_total:.2f}%",
                        }
                    )

            avg_val_loss = val_loss / len(val_loader)
            val_acc = 100.0 * val_correct / val_total

            scheduler.step(avg_val_loss)

            # Save metrics
            self.train_losses.append(avg_train_loss)
            self.val_losses.append(avg_val_loss)
            self.val_accuracies.append(val_acc)

            print(f"\n📊 Epoch {epoch+1} Summary:")
            print(f"  Train Loss: {avg_train_loss:.4f}, Train Acc: {train_acc:.2f}%")
            print(f"  Val Loss: {avg_val_loss:.4f}, Val Acc: {val_acc:.2f}%")

            # Save best model
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                best_model_state = self.model.state_dict().copy()
                self.save_model("best_model.pth")
                print(f"  ✅ New best model! Accuracy: {val_acc:.2f}%")

            if val_acc > 98:
                print(f"\n🎯 Target accuracy reached! Stopping early.")
                break

        if best_model_state is not None:
            self.model.load_state_dict(best_model_state)

        print(f"\n✅ Training complete!")
        print(f"Best validation accuracy: {best_val_acc:.2f}%")

        return best_val_acc

    def evaluate(self, test_features, test_labels):
        """Evaluate model on test set"""
        print("\n" + "=" * 50)
        print("📊 Final Evaluation on Test Set")
        print("=" * 50)

        self.model.eval()

        with torch.no_grad():
            features = test_features.to(self.device)
            labels = test_labels.to(self.device)

            outputs = self.model(features)
            _, predicted = outputs.max(1)

            pred_cpu = predicted.cpu().numpy()
            labels_cpu = labels.cpu().numpy()

            accuracy = accuracy_score(labels_cpu, pred_cpu)
            cm = confusion_matrix(labels_cpu, pred_cpu)
            report = classification_report(
                labels_cpu, pred_cpu, target_names=["REAL", "FAKE"]
            )

            print(f"\n🎯 Test Accuracy: {accuracy*100:.2f}%")
            print(f"\n📊 Confusion Matrix:")
            print(f"              Predicted")
            print(f"              REAL  FAKE")
            print(f"Actual REAL    {cm[0,0]:4d}  {cm[0,1]:4d}")
            print(f"       FAKE    {cm[1,0]:4d}  {cm[1,1]:4d}")

            print(f"\n📈 Classification Report:")
            print(report)

            return accuracy, cm, report

    def plot_training_curves(self):
        """Plot training and validation curves"""
        plt.figure(figsize=(12, 4))

        plt.subplot(1, 2, 1)
        plt.plot(self.train_losses, label="Train Loss", color="blue")
        plt.plot(self.val_losses, label="Val Loss", color="red")
        plt.xlabel("Epoch")
        plt.ylabel("Loss")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.title("Training & Validation Loss")

        plt.subplot(1, 2, 2)
        plt.plot(self.val_accuracies, label="Val Accuracy", color="green")
        plt.xlabel("Epoch")
        plt.ylabel("Accuracy (%)")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.title("Validation Accuracy")

        plt.tight_layout()
        plt.savefig("training_curves.png", dpi=150)
        print("\n📈 Training curves saved as 'training_curves.png'")
        plt.show()

    def save_model(self, filename):
        os.makedirs("trained_models", exist_ok=True)
        torch.save(
            {
                "model_state_dict": self.model.state_dict(),
                "val_accuracy": self.val_accuracies[-1] if self.val_accuracies else 0,
            },
            os.path.join("trained_models", filename),
        )
        print(f"✅ Model saved: trained_models/{filename}")

    def load_model(self, filename):
        checkpoint = torch.load(os.path.join("trained_models", filename))
        self.model.load_state_dict(checkpoint["model_state_dict"])
        print(f"✅ Model loaded: {filename}")
        print(f"   Validation accuracy: {checkpoint['val_accuracy']:.2f}%")


def main():
    print("=" * 60)
    print("🔧 Deepfake Detection - Classifier Training")
    print("=" * 60)

    features_dir = "features"
    if not os.path.exists(features_dir):
        print(f"❌ Features directory not found: {features_dir}")
        print("Please run extract_features.py first")
        return

    trainer = Trainer()

    result = trainer.load_data(features_dir)
    if result[0] is None:
        return

    (
        train_features,
        train_labels,
        val_features,
        val_labels,
        test_features,
        test_labels,
    ) = result

    best_acc = trainer.train(
        train_features,
        train_labels,
        val_features,
        val_labels,
        epochs=30,
        batch_size=32,
        lr=0.001,
    )

    trainer.evaluate(test_features, test_labels)

    trainer.plot_training_curves()

    print("\n" + "=" * 60)
    print("✅ Training complete!")
    print("=" * 60)
    print("\n📁 Next steps:")
    print("  1. Update imagebind_wrapper.py to use fine-tuned model")
    print("  2. Test with new videos")


if __name__ == "__main__":
    main()
