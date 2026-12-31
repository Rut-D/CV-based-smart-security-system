
import cv2
from pathlib import Path


class FaceRecognizer:

    def __init__(self):

        model_dir = Path(__file__).resolve().parent / "models"

        yunet_path = model_dir / "face_detection_yunet_2023mar.onnx"
        sface_path = model_dir / "face_recognition_sface_2021dec.onnx"

        if not yunet_path.exists() or not sface_path.exists():
            raise FileNotFoundError("Face recognition model files are missing.")

        self.detector = cv2.FaceDetectorYN.create(
            str(yunet_path),
            "",
            (320, 320),
            0.9,
            0.3,
            5000
        )

        self.recognizer = cv2.FaceRecognizerSF.create(
            str(sface_path),
            ""
        )

        print("YuNet face detector loaded successfully.")
        print("SFace recognition model loaded successfully.")

    def detect_faces(self, frame):

        height, width = frame.shape[:2]

        self.detector.setInputSize((width, height))

        _, faces = self.detector.detect(frame)

        return faces

    def extract_features(self, frame, face):

        aligned_face = self.recognizer.alignCrop(frame, face)

        features = self.recognizer.feature(aligned_face)

        return features

    def compare_features(self, features1, features2):

        score = self.recognizer.match(
            features1,
            features2,
            cv2.FaceRecognizerSF_FR_COSINE
        )

        return float(score)

    def encode_image(self, image_data):

        import base64
        import numpy as np

        try:
            encoded_part = image_data.split(",", 1)[1]

            image_bytes = base64.b64decode(encoded_part)

            image = cv2.imdecode(
                np.frombuffer(image_bytes, dtype=np.uint8),
                cv2.IMREAD_COLOR
            )

            return image

        except Exception:
            return None

    def match_images(self, live_frame, watchlist_image):

        live_faces = self.detect_faces(live_frame)
        stored_faces = self.detect_faces(watchlist_image)

        if live_faces is None or stored_faces is None:
            return None

        if len(live_faces) == 0 or len(stored_faces) == 0:
            return None

        live_features = self.extract_features(
            live_frame, live_faces[0]
        )

        stored_features = self.extract_features(
            watchlist_image, stored_faces[0]
        )

        score = self.compare_features(
            live_features, stored_features
        )

        return score
