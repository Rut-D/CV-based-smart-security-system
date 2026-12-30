
import cv2
import numpy as np


class CameraCapture:

    def __init__(self, camera_index=0):
        self.camera = cv2.VideoCapture(camera_index)

        if not self.camera.isOpened():
            raise RuntimeError("Unable to access camera.")

        # Request HD resolution
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        # Higher JPEG quality
        self.jpeg_quality = 95

        width = self.camera.get(cv2.CAP_PROP_FRAME_WIDTH)
        height = self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT)
        print(f"Actual Camera Resolution: {int(width)} x {int(height)}")

        print(f"Camera Resolution: {int(width)} x {int(height)}")

    def get_frame(self):
        success, frame = self.camera.read()

        if not success:
            return None

        # Encode without reducing original resolution
        success, encoded_frame = cv2.imencode(
            ".jpg",
            frame,
            [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality]
        )

        if not success:
            return None

        return encoded_frame.tobytes()

    def release(self):
        self.camera.release()


if __name__ == "__main__":

    camera = CameraCapture()

    window_name = "CV Based Smart Security System"

    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(
        window_name,
        cv2.WND_PROP_FULLSCREEN,
        cv2.WINDOW_FULLSCREEN
)

    cv2.waitKey(500)

    try:
        print("HD Camera Started!")
        print("Press Q to stop.")

        while True:
            frame_data = camera.get_frame()

            if frame_data is None:
                print("Frame capture failed.")
                break

            frame = cv2.imdecode(
                np.frombuffer(frame_data, dtype=np.uint8),
                cv2.IMREAD_COLOR
            )

            cv2.imshow(window_name, frame)
            cv2.waitKey(1)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("Camera stopped.")
