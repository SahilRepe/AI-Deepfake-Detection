import cv2


def extract_frames(video_path, max_frames=20):
    cap = cv2.VideoCapture(video_path)

    frames = []
    count = 0

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        frames.append(frame)
        count += 1

        if count >= max_frames:
            break

    cap.release()
    return frames
