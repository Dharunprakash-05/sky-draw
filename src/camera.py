
import cv2


def start_camera():
    # Access the default MacBook webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not access webcam.")
        return

    print("Camera started! Press Q to quit.")

    while True:
        success, frame = cap.read()

        if not success:
            print("Error: Could not read camera frame.")
            break

        # Mirror the camera feed
        frame = cv2.flip(frame, 1)

        # Display camera feed
        cv2.imshow("Sky Draw - Camera Test", frame)

        # Quit when Q is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    start_camera()
