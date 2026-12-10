import cv2
import time
import os
from datetime import datetime

from hand_tracker import HandTracker, draw_landmarks
from gestures import GestureRecognizer
from drawing import DrawingCanvas


class SkyDraw:

    def __init__(self):

        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():
            raise RuntimeError("Could not access webcam.")

        self.tracker = HandTracker()
        self.recognizer = GestureRecognizer()
        self.drawing = DrawingCanvas()

        self.smoothed_point = None
        self.smoothing_factor = 0.35

        self.start_time = time.perf_counter()

        # Camera interaction boundaries
        self.left_boundary = 0.10
        self.right_boundary = 0.90

        self.toolbar_top = 0.08
        self.toolbar_bottom = 0.23

        self.drawing_top = 0.30
        self.drawing_bottom = 0.90

        # Permanent preview / toolbar
        self.preview_height = 80

        # Toolbar controls (Brush button removed)
        self.toolbar_items = [
            ("ERASER", "ERASER"),
            ("BLACK", "BLACK"),
            ("RED", "RED"),
            ("BLUE", "BLUE"),
            ("GREEN", "GREEN"),
            ("YELLOW", "YELLOW"),
            ("CLEAR", "CLEAR"),
            ("SNAP", "SNAP")
        ]

        # Hover selection
        self.hover_item = None
        self.hover_start = None
        self.activated_item = None
        self.hover_delay = 0.65

        # Require the selection cursor to enter a button after activation
        self.selection_active = False
        self.selection_ready = False

        # Output folder
        project_folder = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        self.output_folder = os.path.join(
            project_folder,
            "output"
        )

        os.makedirs(self.output_folder, exist_ok=True)

    # -----------------------------------------
    # INTERACTION ZONES
    # -----------------------------------------

    def get_zone(self, landmark):

        x = landmark.x
        y = landmark.y

        if (
            self.left_boundary <= x <= self.right_boundary
            and self.toolbar_top <= y <= self.toolbar_bottom
        ):
            return "TOOLBAR"

        if (
            self.left_boundary <= x <= self.right_boundary
            and self.drawing_top <= y <= self.drawing_bottom
        ):
            return "DRAWING"

        return "OUTSIDE"

    # -----------------------------------------
    # DRAWING COORDINATES
    # -----------------------------------------

    def map_drawing_coordinates(self, landmark):

        normalized_x = (
            (landmark.x - self.left_boundary)
            / (self.right_boundary - self.left_boundary)
        )

        normalized_y = (
            (landmark.y - self.drawing_top)
            / (self.drawing_bottom - self.drawing_top)
        )

        x = int(normalized_x * self.drawing.width)

        usable_height = (
            self.drawing.height - self.preview_height
        )

        y = self.preview_height + int(
            normalized_y * usable_height
        )

        x = max(0, min(x, self.drawing.width - 1))

        y = max(
            self.preview_height,
            min(y, self.drawing.height - 1)
        )

        return (x, y)

    # -----------------------------------------
    # SELECTION COORDINATES
    # -----------------------------------------

    def map_selection_coordinates(self, landmark):

        x = int(landmark.x * self.drawing.width)
        y = self.preview_height // 2

        x = max(0, min(x, self.drawing.width - 1))

        return (x, y)

    # -----------------------------------------
    # POINTER SMOOTHING
    # -----------------------------------------

    def smooth_coordinates(self, point):

        if self.smoothed_point is None:

            self.smoothed_point = point

        else:

            alpha = self.smoothing_factor

            old_x, old_y = self.smoothed_point
            new_x, new_y = point

            smooth_x = int(
                alpha * new_x + (1 - alpha) * old_x
            )

            smooth_y = int(
                alpha * new_y + (1 - alpha) * old_y
            )

            self.smoothed_point = (smooth_x, smooth_y)

        return self.smoothed_point

    # -----------------------------------------
    # TOOLBAR BUTTON POSITIONS
    # -----------------------------------------

    def get_toolbar_buttons(self):

        buttons = []

        total = len(self.toolbar_items)

        button_width = 100
        gap = 12

        total_width = (
            total * button_width
            + (total - 1) * gap
        )

        # Centre the entire button group
        start_x = (
            self.drawing.width - total_width
        ) // 2

        for i, (key, label) in enumerate(self.toolbar_items):

            x1 = start_x + i * (button_width + gap)
            x2 = x1 + button_width

            buttons.append({
                "key": key,
                "label": label,
                "x1": x1,
                "x2": x2,
                "y1": 7,
                "y2": self.preview_height - 7
            })

        return buttons

    # -----------------------------------------
    # DRAW TOOLBAR
    # -----------------------------------------

    def draw_toolbar(self, canvas):

        buttons = self.get_toolbar_buttons()

        for button in buttons:

            key = button["key"]

            x1 = button["x1"]
            x2 = button["x2"]

            y1 = button["y1"]
            y2 = button["y2"]

            selected = (
                (key == self.drawing.selected_tool)
                or (
                    key == self.drawing.selected_color
                )
            )

            background = (
                (205, 225, 255)
                if selected
                else (250, 250, 250)
            )

            border_color = (
                (255, 100, 0)
                if selected
                else (160, 160, 160)
            )

            cv2.rectangle(
                canvas,
                (x1, y1),
                (x2, y2),
                background,
                -1
            )

            cv2.rectangle(
                canvas,
                (x1, y1),
                (x2, y2),
                border_color,
                2
            )

            if key in self.drawing.colors:

                color = self.drawing.colors[key]

                center = (
                    (x1 + x2) // 2,
                    (y1 + y2) // 2
                )

                cv2.circle(
                    canvas,
                    center,
                    13,
                    color,
                    -1
                )

                cv2.circle(
                    canvas,
                    center,
                    13,
                    (100, 100, 100),
                    1
                )

            else:

                text_size = cv2.getTextSize(
                    button["label"],
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.42,
                    1
                )[0]

                text_x = (
                    x1 + (x2 - x1 - text_size[0]) // 2
                )

                text_y = (
                    y1 + (y2 - y1 + text_size[1]) // 2
                )

                cv2.putText(
                    canvas,
                    button["label"],
                    (text_x, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.42,
                    (40, 40, 40),
                    1,
                    cv2.LINE_AA
                )

        return buttons

    # -----------------------------------------
    # PERMANENT PREVIEW BOX
    # -----------------------------------------

    def draw_preview_box(self, canvas):

        cv2.rectangle(
            canvas,
            (0, 0),
            (self.drawing.width, self.preview_height),
            (235, 235, 235),
            -1
        )

        buttons = self.draw_toolbar(canvas)

        cv2.line(
            canvas,
            (0, self.preview_height),
            (self.drawing.width, self.preview_height),
            (150, 150, 150),
            2
        )

        return buttons

    # -----------------------------------------
    # SNAPSHOT
    # -----------------------------------------

    def save_snapshot(self):

        filename = (
            "sky_draw_"
            + datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            + ".png"
        )

        filepath = os.path.join(
            self.output_folder,
            filename
        )

        success = cv2.imwrite(
            filepath,
            self.drawing.get_canvas()
        )

        if success:
            print(f"Snapshot saved: {filepath}")
        else:
            print("Could not save snapshot.")

    # -----------------------------------------
    # SELECT TOOLBAR ITEM
    # -----------------------------------------

    def select_toolbar_item(self, key):

        if key == "ERASER":

            self.drawing.set_tool("ERASER")
            print("Selected: Eraser")

        elif key in self.drawing.colors:

            self.drawing.set_color(key)
            print(f"Selected colour: {key}")

        elif key == "CLEAR":

            self.drawing.clear()
            print("Canvas cleared.")

        elif key == "SNAP":

            self.save_snapshot()

    # -----------------------------------------
    # HOVER SELECTION
    # -----------------------------------------

    def update_toolbar_selection(self, pointer):

        selection_point = self.map_selection_coordinates(
            pointer
        )

        x = selection_point[0]

        hovered = None

        for button in self.get_toolbar_buttons():

            if button["x1"] <= x <= button["x2"]:
                hovered = button["key"]
                break

        if hovered != self.hover_item:

            self.hover_item = hovered
            self.hover_start = time.perf_counter()
            self.activated_item = None

        if hovered is not None:

            elapsed = (
                time.perf_counter() - self.hover_start
            )

            if (
                elapsed >= self.hover_delay
                and self.activated_item != hovered
            ):

                self.select_toolbar_item(hovered)
                self.activated_item = hovered

        return selection_point, hovered

    # -----------------------------------------
    # CAMERA INTERACTION ZONES
    # -----------------------------------------

    def draw_interaction_zones(self, frame):

        height, width = frame.shape[:2]

        toolbar_start = (
            int(self.left_boundary * width),
            int(self.toolbar_top * height)
        )

        toolbar_end = (
            int(self.right_boundary * width),
            int(self.toolbar_bottom * height)
        )

        cv2.rectangle(
            frame,
            toolbar_start,
            toolbar_end,
            (255, 180, 0),
            2
        )

        cv2.putText(
            frame,
            "TOOLBAR SELECTION AREA",
            (toolbar_start[0] + 10, toolbar_start[1] + 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 180, 0),
            2
        )

        drawing_start = (
            int(self.left_boundary * width),
            int(self.drawing_top * height)
        )

        drawing_end = (
            int(self.right_boundary * width),
            int(self.drawing_bottom * height)
        )

        cv2.rectangle(
            frame,
            drawing_start,
            drawing_end,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "DRAWING AREA",
            (drawing_start[0] + 10, drawing_start[1] + 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    # -----------------------------------------
    # PROCESS CAMERA FRAME
    # -----------------------------------------

    def process_frame(self, frame):

        timestamp_ms = int(
            (time.perf_counter() - self.start_time) * 1000
        )

        result = self.tracker.detect(
            frame,
            timestamp_ms
        )

        world_landmarks = (
            result.hand_world_landmarks[0]
            if result.hand_world_landmarks
            else None
        )

        gesture = self.recognizer.update(
            world_landmarks
        )

        self.draw_interaction_zones(frame)

        interaction_status = "WAITING"

        canvas_display = self.drawing.get_canvas()

        buttons = self.draw_preview_box(canvas_display)

        if result.hand_landmarks:

            landmarks = result.hand_landmarks[0]

            draw_landmarks(frame, landmarks)

            # SELECTION MODE

            if gesture == "SELECTION":

                pointer = landmarks[12]

                self.drawing.stop_drawing()
                self.smoothed_point = None

                # On activation, ignore any button already under the cursor.
                # The cursor must first leave all buttons, then enter one.
                if not self.selection_active:
                    self.selection_active = True
                    self.selection_ready = False
                    self.hover_item = None
                    self.hover_start = None
                    self.activated_item = None

                selection_point = self.map_selection_coordinates(pointer)
                pointer_over_button = any(
                    button["x1"] <= selection_point[0] <= button["x2"]
                    for button in self.get_toolbar_buttons()
                )

                if not self.selection_ready:
                    if not pointer_over_button:
                        self.selection_ready = True

                    self.hover_item = None
                    self.hover_start = None
                    self.activated_item = None
                    hovered = None

                else:
                    selection_point, hovered = (
                        self.update_toolbar_selection(pointer)
                    )

                canvas_display = self.drawing.get_canvas()
                self.draw_preview_box(canvas_display)

                cv2.circle(
                    canvas_display,
                    selection_point,
                    13,
                    (255, 100, 0),
                    3
                )

                cv2.circle(
                    canvas_display,
                    selection_point,
                    4,
                    (255, 100, 0),
                    -1
                )

                if hovered is not None:

                    elapsed = (
                        time.perf_counter() - self.hover_start
                    )

                    progress = min(
                        elapsed / self.hover_delay,
                        1.0
                    )

                    button = next(
                        b for b in buttons
                        if b["key"] == hovered
                    )

                    progress_width = int(
                        (button["x2"] - button["x1"]) * progress
                    )

                    cv2.rectangle(
                        canvas_display,
                        (button["x1"], self.preview_height - 4),
                        (
                            button["x1"] + progress_width,
                            self.preview_height
                        ),
                        (255, 100, 0),
                        -1
                    )

                    interaction_status = (
                        f"SELECTING: {hovered}"
                    )

                else:

                    interaction_status = "SELECTION ACTIVE"

                cv2.circle(
                    frame,
                    (
                        int(pointer.x * frame.shape[1]),
                        int(pointer.y * frame.shape[0])
                    ),
                    12,
                    (255, 100, 0),
                    3
                )

            # DRAW MODE

            elif gesture == "DRAW":

                self.selection_active = False
                self.selection_ready = False

                pointer = landmarks[8]

                zone = self.get_zone(pointer)

                if zone == "DRAWING":

                    point = self.map_drawing_coordinates(
                        pointer
                    )

                    point = self.smooth_coordinates(point)

                    self.drawing.apply_tool(point)

                    canvas_display = self.drawing.get_canvas()

                    self.draw_preview_box(canvas_display)

                    cv2.circle(
                        canvas_display,
                        point,
                        6,
                        (0, 0, 255),
                        -1
                    )

                    cv2.circle(
                        frame,
                        (
                            int(pointer.x * frame.shape[1]),
                            int(pointer.y * frame.shape[0])
                        ),
                        9,
                        (0, 0, 255),
                        -1
                    )

                    interaction_status = (
                        f"DRAWING: {self.drawing.selected_tool}"
                    )

                else:

                    self.drawing.stop_drawing()
                    self.smoothed_point = None

                    interaction_status = "OUTSIDE DRAWING AREA"

            # OTHER GESTURES

            else:

                self.selection_active = False
                self.selection_ready = False

                self.drawing.stop_drawing()
                self.smoothed_point = None

                self.hover_item = None
                self.hover_start = None
                self.activated_item = None

                interaction_status = "WAITING"

        else:

            self.selection_active = False
            self.selection_ready = False

            self.drawing.stop_drawing()
            self.smoothed_point = None

            self.hover_item = None
            self.hover_start = None
            self.activated_item = None

        cv2.putText(
            frame,
            f"GESTURE: {gesture}",
            (20, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"STATUS: {interaction_status}",
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 255),
            2
        )

        return frame, canvas_display

    # -----------------------------------------
    # MAIN LOOP
    # -----------------------------------------

    def run(self):

        print("SKY DRAW STARTED!")
        print("-----------------------------")
        print("INDEX FINGER: Use selected tool")
        print("INDEX + MIDDLE: Select toolbar items")
        print("Hold over an item briefly to select.")
        print("C: Clear canvas")
        print("S: Save snapshot")
        print("Q: Quit")
        print("-----------------------------")

        try:

            while True:

                success, frame = self.cap.read()

                if not success:

                    print("Camera frame unavailable.")
                    break

                frame = cv2.flip(frame, 1)

                camera_display, canvas_display = (
                    self.process_frame(frame)
                )

                cv2.imshow(
                    "Sky Draw - Camera",
                    camera_display
                )

                cv2.imshow(
                    "Sky Draw - Canvas",
                    canvas_display
                )

                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break

                elif key == ord("c"):
                    self.drawing.clear()
                    print("Canvas cleared.")

                elif key == ord("s"):
                    self.save_snapshot()

        finally:

            self.cap.release()
            self.tracker.close()
            cv2.destroyAllWindows()


if __name__ == "__main__":

    app = SkyDraw()
    app.run()
