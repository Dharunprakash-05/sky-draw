
import cv2
import numpy as np


class DrawingCanvas:

    def __init__(self, width=1280, height=720):

        self.width = width
        self.height = height

        # White drawing canvas
        self.canvas = np.ones(
            (height, width, 3),
            dtype=np.uint8
        ) * 255

        # Available tools
        self.selected_tool = "BRUSH"

        # Available colours (BGR format for OpenCV)
        self.colors = {
            "BLACK": (0, 0, 0),
            "RED": (0, 0, 255),
            "BLUE": (255, 0, 0),
            "GREEN": (0, 255, 0),
            "YELLOW": (0, 255, 255)
        }

        self.selected_color = "BLACK"
        self.brush_color = self.colors[self.selected_color]

        # Brush and eraser sizes
        self.brush_size = 8
        self.eraser_size = 35

        self.previous_point = None

    # ---------------------------------
    # TOOL SELECTION
    # ---------------------------------

    def set_tool(self, tool):

        if tool in ("BRUSH", "ERASER"):

            self.selected_tool = tool
            self.stop_drawing()

    def set_color(self, color):

        if color in self.colors:

            self.selected_color = color
            self.brush_color = self.colors[color]

            # Choosing a colour automatically selects brush
            self.set_tool("BRUSH")

    # ---------------------------------
    # BRUSH
    # ---------------------------------

    def draw(self, point):

        if point is None:
            self.previous_point = None
            return

        if self.previous_point is not None:

            cv2.line(
                self.canvas,
                self.previous_point,
                point,
                self.brush_color,
                self.brush_size,
                cv2.LINE_AA
            )

        self.previous_point = point

    # ---------------------------------
    # ERASER
    # ---------------------------------

    def erase(self, point):

        if point is None:
            self.previous_point = None
            return

        cv2.circle(
            self.canvas,
            point,
            self.eraser_size,
            (255, 255, 255),
            -1
        )

    # ---------------------------------
    # APPLY SELECTED TOOL
    # ---------------------------------

    def apply_tool(self, point):

        if self.selected_tool == "BRUSH":

            self.draw(point)

        elif self.selected_tool == "ERASER":

            self.erase(point)

    # ---------------------------------
    # STOP DRAWING
    # ---------------------------------

    def stop_drawing(self):

        self.previous_point = None

    # ---------------------------------
    # CLEAR CANVAS
    # ---------------------------------

    def clear(self):

        self.canvas[:] = 255
        self.previous_point = None

    # ---------------------------------
    # GET CANVAS
    # ---------------------------------

    def get_canvas(self):

        return self.canvas.copy()
