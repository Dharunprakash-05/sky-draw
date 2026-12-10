
import cv2
import mediapipe as mp
from pathlib import Path


class HandTracker:

    def __init__(self):
        model_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "hand_landmarker.task"
        )

        if not model_path.exists():
            raise FileNotFoundError(
                f"Hand tracking model not found: {model_path}"
            )

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(model_path)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.landmarker = (
            mp.tasks.vision.HandLandmarker.create_from_options(options)
        )

    def detect(self, frame, timestamp_ms):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        return self.landmarker.detect_for_video(
            mp_image, timestamp_ms
        )

    def close(self):
        self.landmarker.close()


# Connections between the 21 hand landmarks
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


def draw_landmarks(frame, landmarks):
    height, width = frame.shape[:2]

    points = [
        (int(lm.x * width), int(lm.y * height))
        for lm in landmarks
    ]

    # Draw connecting lines
    for start, end in HAND_CONNECTIONS:
        cv2.line(
            frame,
            points[start],
            points[end],
            (0, 255, 0),
            2
        )

    # Draw all 21 landmarks
    for point in points:
        cv2.circle(frame, point, 5, (255, 255, 255), -1)

    # Highlight index fingertip (landmark 8)
    cv2.circle(
        frame,
        points[8],
        10,
        (0, 255, 255),
        -1
    )

    return points
