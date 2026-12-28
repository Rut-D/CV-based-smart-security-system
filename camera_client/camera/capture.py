import cv2


def start_camera():
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Unable to access camera.")
        return

    print("Camera started successfully!")
    print("Press Q to stop.")

    while True:
        success, frame = camera.read()

        if not success:
            print("Unable to capture frame.")
            break

        cv2.imshow("CV Based Smart Security System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()
    print("Camera stopped.")


if __name__ == "__main__":
    start_camera()