
import sys
from pathlib import Path
import cv2

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from operator_app.computer_vision.watchlist_matcher import WatchlistMatcher

matcher = WatchlistMatcher()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    raise RuntimeError("Unable to access webcam.")

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

print("\nAutomatic Watchlist Matching Started")
print("Comparing detected faces against all watchlist records.")
print("Press Q to quit.\n")

frame_count = 0

try:
    while True:

        success, frame = camera.read()
        frame = cv2.flip(frame, 1)

        if not success:
            print("Unable to capture camera frame.")
            break

        results = matcher.match_frame(frame)

        # Keep only the highest-scoring candidate for each detected face
        best_results = {}

        for result in results:
            face_index = result["face_index"]

            if face_index not in best_results:
                best_results[face_index] = result

        for result in best_results.values():

            x, y, w, h = result["bounding_box"]

            name = result["full_name"]
            score = result["similarity_score"]

            # Draw face rectangle
            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 200, 255),
                2
            )

            # Draw readable label above the rectangle
            label = f"{name} | Score: {score:.3f}"

            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.65
            thickness = 2

            (text_width, text_height), baseline = cv2.getTextSize(
                label, font, font_scale, thickness
            )

            label_y = max(y, text_height + baseline + 10)

            cv2.rectangle(
                frame,
                (x, label_y - text_height - baseline - 8),
                (x + text_width + 12, label_y),
                (30, 30, 30),
                -1
            )

            cv2.putText(
                frame,
                label,
                (x + 6, label_y - baseline - 4),
                font,
                font_scale,
                (255, 255, 255),
                thickness
            )

            # Print results periodically instead of flooding terminal
            if frame_count % 30 == 0:
                print(
                    f"Face {result['face_index'] + 1}: "
                    f"Best candidate: {name}, "
                    f"Similarity: {score:.4f}"
                )

        cv2.imshow("Automatic Watchlist Matching", frame)

        frame_count += 1

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
