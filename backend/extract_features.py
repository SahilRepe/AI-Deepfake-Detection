import torch
import os
import numpy as np
from tqdm import tqdm
import glob
import pickle
import sys
import random

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.imagebind_wrapper import ImageBindDetector


class FeatureExtractor:
    def __init__(self, device="cuda" if torch.cuda.is_available() else "cpu"):
        self.device = device
        print(f"🖥️ Using device: {device}")

        print("📥 Loading ImageBind model...")
        self.model = ImageBindDetector(device=device)

        if not self.model.is_ready():
            raise Exception("❌ ImageBind model not loaded!")

        self.features_dir = "features"
        os.makedirs(self.features_dir, exist_ok=True)
        print(f"📁 Features will be saved to: {self.features_dir}")

    def extract_video_features(self, video_path):
        """Extract ImageBind features from video"""
        try:

            features = self.model.extract_video_features(video_path)
            return features
        except Exception as e:
            print(f"❌ Error extracting features from {video_path}: {e}")
            return None

    def process_split(self, data_dir, split):
        print(f"\n{'='*50}")
        print(f"📥 Processing {split} split...")
        print(f"{'='*50}")

        real_files = []
        fake_files = []

        for ext in ["*.mp4", "*.avi", "*.mov", "*.mkv"]:
            real_files.extend(glob.glob(os.path.join(data_dir, split, "real", ext)))
            fake_files.extend(glob.glob(os.path.join(data_dir, split, "fake", ext)))

        real_files = list(set(real_files))
        fake_files = list(set(fake_files))

        if split == "train":

            random.shuffle(real_files)
            random.shuffle(fake_files)

            real_files = real_files[:500]  # 500 REAL videos
            fake_files = fake_files[:3000]  # 3000 FAKE videos

            print(f"\n🎯 Using SUBSET for faster training:")
            print(f"   REAL: {len(real_files)} videos (from 800)")
            print(f"   FAKE: {len(fake_files)} videos (from 4000)")
        elif split == "val":
            print(f"\n📊 Using full validation set:")

        elif split == "test":
            print(f"\n📊 Using full test set:")

        print(f"\nFound {len(real_files)} REAL videos")
        print(f"Found {len(fake_files)} FAKE videos")

        if len(real_files) == 0 and len(fake_files) == 0:
            print(f"⚠️ No videos found in {split} split!")
            return None, None

        features = []
        labels = []
        failed = []

        if len(real_files) > 0:
            print(f"\n🎬 Processing REAL videos...")
            for file in tqdm(real_files, desc=f"REAL videos"):
                feat = self.extract_video_features(file)
                if feat is not None:
                    features.append(feat)
                    labels.append(0)
                else:
                    failed.append(file)

        if len(fake_files) > 0:
            print(f"\n🎬 Processing FAKE videos...")
            for file in tqdm(fake_files, desc=f"FAKE videos"):
                feat = self.extract_video_features(file)
                if feat is not None:
                    features.append(feat)
                    labels.append(1)
                else:
                    failed.append(file)

        if len(features) == 0:
            print(f"❌ No features extracted from {split} split!")
            return None, None

        features = np.array(features)
        labels = np.array(labels)

        save_path = os.path.join(self.features_dir, f"{split}_features.pkl")
        with open(save_path, "wb") as f:
            pickle.dump({"features": features, "labels": labels}, f)

        print(f"\n✅ {split} split processed:")
        print(f"  Total samples: {len(features)}")
        print(f"  REAL: {np.sum(labels == 0)}")
        print(f"  FAKE: {np.sum(labels == 1)}")
        print(f"  Failed: {len(failed)}")
        print(f"  Saved to: {save_path}")

        if failed and len(failed) > 0:
            print(f"\n⚠️ Failed files ({len(failed)}):")
            for f in failed[:5]:  # Show first 5
                print(f"  - {os.path.basename(f)}")

        return features, labels


def main():
    print("=" * 60)
    print("🔧 ImageBind Feature Extractor")
    print("=" * 60)

    data_dir = "D:/datasets/faceforensics_processed"

    if not os.path.exists(data_dir):
        print(f"❌ Dataset directory not found: {data_dir}")
        print("Please run prepare_dataset.py first")
        return

    train_real = glob.glob(os.path.join(data_dir, "train", "real", "*.*"))
    if len(train_real) == 0:
        print("❌ No training videos found! Run prepare_dataset.py first.")
        return

    print(f"\n📊 Dataset statistics before processing:")
    print(
        f"  Train REAL: {len(glob.glob(os.path.join(data_dir, 'train', 'real', '*.*')))}"
    )
    print(
        f"  Train FAKE: {len(glob.glob(os.path.join(data_dir, 'train', 'fake', '*.*')))}"
    )
    print(f"  Val REAL: {len(glob.glob(os.path.join(data_dir, 'val', 'real', '*.*')))}")
    print(f"  Val FAKE: {len(glob.glob(os.path.join(data_dir, 'val', 'fake', '*.*')))}")
    print(
        f"  Test REAL: {len(glob.glob(os.path.join(data_dir, 'test', 'real', '*.*')))}"
    )
    print(
        f"  Test FAKE: {len(glob.glob(os.path.join(data_dir, 'test', 'fake', '*.*')))}"
    )

    try:
        extractor = FeatureExtractor()
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return

    for split in ["train", "val", "test"]:
        extractor.process_split(data_dir, split)

    print("\n" + "=" * 60)
    print("✅ Feature extraction complete!")
    print("=" * 60)
    print("\n📁 Next step: Run train_classifier.py")
    print("\n📊 Expected training time: ~10 hours")
    print("   - Train REAL (500 videos): 3 hours")
    print("   - Train FAKE (3000 videos): 6 hours")
    print("   - Val/Test (600 videos): 1 hour")


if __name__ == "__main__":
    main()
