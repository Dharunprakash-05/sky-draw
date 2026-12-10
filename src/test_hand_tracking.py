
import cv2
import time

from hand_tracker import HandTracker, draw_landmarks


def main():
    cap = cv2.VideoCapture(0)
    tracker = HandTracker()

    if not cap.isOpened():
        print("Could not access webcam.")
        tracker.close()
        return

    print("Sky Draw hand tracking started!")
    print("Press Q to quit.")

    start_time = time.perf_counter()

    try:
        while True:
            success, frame = cap.read()

            if not success:
                print("Camera frame unavailable.")
                break

            frame = cv2.flip(frame, 1)

            timestamp_ms = int(
                (time.perf_counter() - start_time) * 1000
            )

            result = tracker.detect(frame, timestamp_ms)

            if result.hand_landmarks:
                for hand in result.hand_landmarks:
                    draw_landmarks(frame, hand)

                status = "HAND DETECTED"
            else:
                status = "SHOW YOUR HAND"

            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.imshow("Sky Draw - Hand Tracking", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        tracker.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
