
import cv2
import time

from hand_tracker import HandTracker, draw_landmarks
from gestures import GestureRecognizer


def main():
    cap = cv2.VideoCapture(0)
    tracker = HandTracker()
    recognizer = GestureRecognizer()

    if not cap.isOpened():
        print("Could not access webcam.")
        tracker.close()
        return

    print("Sky Draw - Improved Gesture Recognition")
    print("Press Q to quit.")

    start_time = time.perf_counter()

    try:
        while True:
            success, frame = cap.read()

            if not success:
                break

            frame = cv2.flip(frame, 1)

            timestamp_ms = int(
                (time.perf_counter() - start_time) * 1000
            )

            result = tracker.detect(frame, timestamp_ms)

            if result.hand_landmarks:
                landmarks = result.hand_landmarks[0]

                draw_landmarks(frame, landmarks)

                gesture = recognizer.update(landmarks)

            else:
                gesture = recognizer.update(None)

            # Display confirmed gesture
            cv2.putText(
                frame,
                gesture,
                (20, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "Sky Draw - Improved Gesture Recognition",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        tracker.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
