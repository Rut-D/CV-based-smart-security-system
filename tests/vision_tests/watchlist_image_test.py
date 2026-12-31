
import sys
from pathlib import Path
import sqlite3
import base64
import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from operator_app.computer_vision.face_recognizer import FaceRecognizer

DATABASE_PATH = (
    PROJECT_ROOT / "operator_app" / "database" / "security_system.db"
)

recognizer = FaceRecognizer()

connection = sqlite3.connect(DATABASE_PATH)

record = connection.execute(
    "SELECT full_name, reference_image_path FROM watchlist WHERE watchlist_id = 35"
).fetchone()

connection.close()

if not record or not record[1]:
    raise RuntimeError("Watchlist record or image not found.")

name, image_data = record

image_bytes = base64.b64decode(image_data.split(",", 1)[1])

image = cv2.imdecode(
    np.frombuffer(image_bytes, dtype=np.uint8),
    cv2.IMREAD_COLOR
)

if image is None:
    raise RuntimeError("Unable to decode watchlist image.")

faces = recognizer.detect_faces(image)

print("Watchlist person:", name)

if faces is None or len(faces) == 0:
    print("No face detected in the watchlist image.")

else:
    features = recognizer.extract_features(image, faces[0])

    print("Face detected successfully.")
    print("Feature vector shape:", features.shape)

    x, y, w, h = faces[0][:4].astype(int)

    cv2.rectangle(image, (x, y), (x+w, y+h), (0, 255, 0), 2)

    cv2.imshow("Watchlist Face Test", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
