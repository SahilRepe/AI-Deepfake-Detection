import os
import glob
import random
import shutil
from tqdm import tqdm

source_dir = "D:/FaceForensics++_C23"
target_dir = "D:/datasets/faceforensics_processed"

print(f"📁 Source: {source_dir}")
print(f"📁 Target: {target_dir}")
print("=" * 60)

if not os.path.exists(source_dir):
    print(f"❌ Source not found: {source_dir}")
    exit(1)

os.makedirs(target_dir, exist_ok=True)
for split in ["train", "val", "test"]:
    os.makedirs(f"{target_dir}/{split}/real", exist_ok=True)
    os.makedirs(f"{target_dir}/{split}/fake", exist_ok=True)

print("\n🔍 Searching for videos...")

# REAL videos
real_videos = glob.glob(f"{source_dir}/original/**/*.mp4", recursive=True)
real_videos += glob.glob(f"{source_dir}/original/**/*.avi", recursive=True)
real_videos += glob.glob(f"{source_dir}/original/**/*.mov", recursive=True)
real_videos = list(set(real_videos))
print(f"✅ REAL videos: {len(real_videos)}")

# FAKE videos
fake_dirs = ["Deepfakes", "Face2Face", "FaceShifter", "FaceSwap", "NeuralTextures"]
fake_videos = []

for fake_dir in fake_dirs:
    folder = f"{source_dir}/{fake_dir}"
    if os.path.exists(folder):
        videos = glob.glob(f"{folder}/**/*.mp4", recursive=True)
        videos += glob.glob(f"{folder}/**/*.avi", recursive=True)
        videos += glob.glob(f"{folder}/**/*.mov", recursive=True)
        videos = list(set(videos))
        fake_videos.extend(videos)
        print(f"✅ {fake_dir}: {len(videos)} videos")
    else:
        print(f"⚠️ {fake_dir} not found, skipping...")

fake_videos = list(set(fake_videos))
print(f"\n✅ TOTAL FAKE: {len(fake_videos)}")

if len(real_videos) == 0 or len(fake_videos) == 0:
    print("\n❌ No videos found! Exiting.")
    exit(1)

random.shuffle(real_videos)
random.shuffle(fake_videos)

real_train = real_videos[: int(len(real_videos) * 0.8)]
real_val = real_videos[int(len(real_videos) * 0.8) : int(len(real_videos) * 0.9)]
real_test = real_videos[int(len(real_videos) * 0.9) :]

fake_train = fake_videos[: int(len(fake_videos) * 0.8)]
fake_val = fake_videos[int(len(fake_videos) * 0.8) : int(len(fake_videos) * 0.9)]
fake_test = fake_videos[int(len(fake_videos) * 0.9) :]

print("\n📊 Split sizes:")
print(f"  REAL: Train={len(real_train)}, Val={len(real_val)}, Test={len(real_test)}")
print(f"  FAKE: Train={len(fake_train)}, Val={len(fake_val)}, Test={len(fake_test)}")


def copy_files(files, split, label):
    print(f"\n📋 Copying {len(files)} {label} to {split}...")
    for src in tqdm(files, desc=f"{split}/{label}"):
        dst = f"{target_dir}/{split}/{label}/{os.path.basename(src)}"
        shutil.copy2(src, dst)


copy_files(real_train, "train", "real")
copy_files(real_val, "val", "real")
copy_files(real_test, "test", "real")

copy_files(fake_train, "train", "fake")
copy_files(fake_val, "val", "fake")
copy_files(fake_test, "test", "fake")

print("\n" + "=" * 60)
print("✅ DATASET PREPARATION COMPLETE!")
print("=" * 60)
print(f"\n📁 Target: {target_dir}")
