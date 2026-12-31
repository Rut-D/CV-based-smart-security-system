import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import cv2

from operator_app.computer_vision.face_recognizer import FaceRecognizer

recognizer = FaceRecognizer()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    raise RuntimeError("Unable to access webcam.")

print("Show your face to the camera.")
print("Press Q to stop.")

try:
    while True:
        success, frame = camera.read()

        if not success:
            print("Unable to capture frame.")
            break

        faces = recognizer.detect_faces(frame)

        if faces is not None:
            for face in faces:
                features = recognizer.extract_features(frame, face)

                x, y, w, h = face[:4].astype(int)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "Features Extracted",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

                print("Feature vector shape:", features.shape)

        cv2.imshow("SFace Feature Extraction Test", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
