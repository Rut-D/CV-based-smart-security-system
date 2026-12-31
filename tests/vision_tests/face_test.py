
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))
import cv2

from operator_app.computer_vision.face_detector import FaceDetector

detector = FaceDetector()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    raise RuntimeError("Unable to access webcam.")

print("Real-time face detection started.")
print("Press Q to stop.")

try:
    while True:
        success, frame = camera.read()

        if not success:
            print("Unable to read camera frame.")
            break

        faces = detector.detect_faces(frame)

        frame = detector.draw_faces(frame, faces)

        cv2.imshow("CV Based Smart Security System - Face Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
