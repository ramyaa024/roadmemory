
import cv2
from pathlib import Path

# --------------------------------
# 1. VIDEO PATH
# --------------------------------

VIDEO_PATH = Path(
    r"C:\Users\harna\Desktop\Road safety hackathon\dataset\0269_20231122_122447\sequence_overview_video.mp4"
)


OUTPUT_FOLDER = Path("extracted_frames")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# --------------------------------
# 2. OPEN VIDEO
# --------------------------------

cap = cv2.VideoCapture(str(VIDEO_PATH))

if not cap.isOpened():
    print("Error: Could not open video.")
    print("Check the video file path.")
    exit()

# --------------------------------
# 3. GET VIDEO INFORMATION
# --------------------------------

fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

duration = total_frames / fps if fps > 0 else 0

print("VIDEO INFORMATION")
print("-----------------")
print("FPS:", fps)
print("Total frames:", total_frames)
print("Resolution:", width, "x", height)
print("Duration:", round(duration, 2), "seconds")

# --------------------------------
# 4. EXTRACT SAMPLE FRAMES
# --------------------------------

frame_interval = max(1, int(fps))

frame_number = 0
saved_frames = 0

while True:

    success, frame = cap.read()

    if not success:
        break

    if frame_number % frame_interval == 0:

        filename = OUTPUT_FOLDER / f"frame_{saved_frames:04d}.jpg"

        cv2.imwrite(str(filename), frame)

        saved_frames += 1

    frame_number += 1

# --------------------------------
# 5. RELEASE VIDEO
# --------------------------------

cap.release()

print("\nVIDEO PROCESSING COMPLETE")
print("Frames processed:", frame_number)
print("Frames saved:", saved_frames)
print("Saved in:", OUTPUT_FOLDER.resolve())
