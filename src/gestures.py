
from collections import Counter, deque
import math


class GestureRecognizer:

    PIP_THRESHOLD = 145
    DIP_THRESHOLD = 135

    def __init__(self):
        self.history = deque(maxlen=5)
        self.current_gesture = "OTHER"
        self.confirmation_frames = 3

    @staticmethod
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

    def is_finger_extended(self, landmarks, mcp, pip, dip, tip):

        pip_angle = self.calculate_angle(
            landmarks[mcp],
            landmarks[pip],
            landmarks[dip]
        )

        dip_angle = self.calculate_angle(
            landmarks[pip],
            landmarks[dip],
            landmarks[tip]
        )

        return (
            pip_angle >= self.PIP_THRESHOLD
            and dip_angle >= self.DIP_THRESHOLD
        )

    def detect_raw_gesture(self, landmarks):

        index_up = self.is_finger_extended(
            landmarks, 5, 6, 7, 8
        )

        middle_up = self.is_finger_extended(
            landmarks, 9, 10, 11, 12
        )

        ring_up = self.is_finger_extended(
            landmarks, 13, 14, 15, 16
        )

        pinky_up = self.is_finger_extended(
            landmarks, 17, 18, 19, 20
        )

        if (
            index_up
            and not middle_up
            and not ring_up
            and not pinky_up
        ):
            return "DRAW"

        if (
            index_up
            and middle_up
            and not ring_up
            and not pinky_up
        ):
            return "SELECTION"

        return "OTHER"

    def update(self, landmarks):

        if landmarks is None:
            raw_gesture = "OTHER"
        else:
            raw_gesture = self.detect_raw_gesture(landmarks)

        self.history.append(raw_gesture)

        counts = Counter(self.history)
        candidate, count = counts.most_common(1)[0]

        if count >= self.confirmation_frames:
            self.current_gesture = candidate

        return self.current_gesture

    def reset(self):
        self.history.clear()
        self.current_gesture = "OTHER"
