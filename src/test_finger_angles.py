
import cv2
import time
import math

from hand_tracker import HandTracker


FINGERS = {
    "INDEX": (5, 6, 7, 8),
    "MIDDLE": (9, 10, 11, 12),
    "RING": (13, 14, 15, 16),
    "PINKY": (17, 18, 19, 20)
}

PIP_THRESHOLD = 145
DIP_THRESHOLD = 135


def calculate_angle(a, b, c):

    ba = [
        a.x - b.x,
        a.y - b.y,
        a.z - b.z
    ]

    bc = [
        c.x - b.x,
        c.y - b.y,
        c.z - b.z
    ]

    dot_product = sum(
        x * y for x, y in zip(ba, bc)
    )

    magnitude_ba = math.sqrt(
        sum(x * x for x in ba)
    )

    magnitude_bc = math.sqrt(
        sum(x * x for x in bc)
    )

    if magnitude_ba == 0 or magnitude_bc == 0:
        return 0

    cosine = dot_product / (
        magnitude_ba * magnitude_bc
    )

    cosine = max(-1.0, min(1.0, cosine))

    return math.degrees(math.acos(cosine))


def main():

    cap = cv2.VideoCapture(0)
    tracker = HandTracker()

    start_time = time.perf_counter()

    try:

        while True:

            success, frame = cap.read()

            if not success:
                print("Could not read camera frame.")
                break

            frame = cv2.flip(frame, 1)

            timestamp_ms = int(
                (time.perf_counter() - start_time) * 1000
            )

            result = tracker.detect(frame, timestamp_ms)

            if result.hand_landmarks:

                landmarks_3d = result.hand_world_landmarks[0]

                y_position = 40

                for finger, indices in FINGERS.items():

                    mcp, pip, dip, tip = indices

                    pip_angle = calculate_angle(
                        landmarks_3d[mcp],
                        landmarks_3d[pip],
                        landmarks_3d[dip]
                    )

                    dip_angle = calculate_angle(
                        landmarks_3d[pip],
                        landmarks_3d[dip],
                        landmarks_3d[tip]
                    )

                    extended = (
                        pip_angle >= PIP_THRESHOLD
                        and dip_angle >= DIP_THRESHOLD
                    )

                    status = "UP" if extended else "FOLDED"

                    color = (
                        (0, 255, 0)
                        if extended
                        else (0, 0, 255)
                    )

                    display_text = (
                        f"{finger}: "
                        f"PIP {pip_angle:.0f} | "
                        f"DIP {dip_angle:.0f} | "
                        f"{status}"
                    )

                    cv2.putText(
                        frame,
                        display_text,
                        (20, y_position),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.65,
                        color,
                        2
                    )

                    y_position += 35

            else:

                cv2.putText(
                    frame,
                    "NO HAND DETECTED",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )

            cv2.imshow(
                "Sky Draw - Finger Angle Test",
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
