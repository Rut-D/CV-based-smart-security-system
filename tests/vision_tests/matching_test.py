
import sys
import sqlite3
from pathlib import Path

import cv2

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from operator_app.computer_vision.face_recognizer import FaceRecognizer

DATABASE_PATH = (
    PROJECT_ROOT / "operator_app" / "database" / "security_system.db"
)

# Initialize recognition module
recognizer = FaceRecognizer()

# Retrieve registered watchlist image
connection = sqlite3.connect(DATABASE_PATH)

record = connection.execute(
    """
    SELECT full_name, reference_image_path
    FROM watchlist
    WHERE watchlist_id = 35
    """
).fetchone()

connection.close()

if not record or not record[1]:
    raise RuntimeError("Watchlist image not found.")

name, image_data = record

watchlist_image = recognizer.encode_image(image_data)

if watchlist_image is None:
    raise RuntimeError("Unable to decode watchlist image.")

# Start webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    raise RuntimeError("Unable to access webcam.")

print("Watchlist record:", name)
print("Show your face to the camera.")
print("Press SPACE to compare. Press Q to quit.")

try:
    while True:
        success, frame = camera.read()

        if not success:
            print("Unable to capture frame.")
            break

        cv2.putText(
            frame,
            "SPACE: Compare | Q: Quit",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.imshow("Watchlist Face Matching Test", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        elif key == 32:
            score = recognizer.match_images(frame, watchlist_image)

            if score is None:
                print("Comparison inconclusive: face not detected.")
            else:
                print(f"Cosine similarity score: {score:.4f}")
                print("Result requires operator verification.")

finally:
    camera.release()
    cv2.destroyAllWindows()
