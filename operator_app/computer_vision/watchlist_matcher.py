
from operator_app.backend import watchlist_manager
from operator_app.computer_vision.face_recognizer import FaceRecognizer


class WatchlistMatcher:

    def __init__(self):
        self.recognizer = FaceRecognizer()
        self.watchlist_features = []

        self.load_watchlist()

    def load_watchlist(self):

        self.watchlist_features = []

        records = watchlist_manager.get_records()

        for record in records:

            image_data = record.get("reference_image_path")

            if not image_data:
                continue

            image = self.recognizer.encode_image(image_data)

            if image is None:
                continue

            faces = self.recognizer.detect_faces(image)

            if faces is None or len(faces) == 0:
                continue

            try:
                features = self.recognizer.extract_features(
                    image, faces[0]
                )

                self.watchlist_features.append({
                    "watchlist_id": record["watchlist_id"],
                    "full_name": record["full_name"],
                    "features": features
                })

            except Exception as error:
                print(
                    f"Could not process watchlist record "
                    f"{record['watchlist_id']}: {error}"
                )

        print(
            f"Loaded {len(self.watchlist_features)} "
            "watchlist face records."
        )

    def match_frame(self, frame):

        live_faces = self.recognizer.detect_faces(frame)

        if live_faces is None or len(live_faces) == 0:
            return []

        results = []

        for face_index, face in enumerate(live_faces):

            try:
                live_features = self.recognizer.extract_features(
                    frame, face
                )

                for record in self.watchlist_features:

                    score = self.recognizer.compare_features(
                        live_features,
                        record["features"]
                    )

                    results.append({
                        "face_index": face_index,
                        "watchlist_id": record["watchlist_id"],
                        "full_name": record["full_name"],
                        "similarity_score": score,
                        "bounding_box": face[:4].astype(int).tolist()
                    })

            except Exception as error:
                print(f"Face comparison error: {error}")

        results.sort(
            key=lambda item: item["similarity_score"],
            reverse=True
        )

        return results
