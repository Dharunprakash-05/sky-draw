
import cv2

from drawing import DrawingCanvas


def main():

    drawing = DrawingCanvas()

    print("Sky Draw - Canvas Test")
    print("Left mouse button: Draw")
    print("Right mouse button: Erase")
    print("C: Clear canvas")
    print("Q: Quit")

    def mouse_callback(event, x, y, flags, param):

        point = (x, y)

        if event == cv2.EVENT_LBUTTONDOWN:
            drawing.draw(point)

        elif event == cv2.EVENT_MOUSEMOVE:

            if flags & cv2.EVENT_FLAG_LBUTTON:
                drawing.draw(point)

            elif flags & cv2.EVENT_FLAG_RBUTTON:
                drawing.erase(point)

        elif event == cv2.EVENT_LBUTTONUP:
            drawing.stop_drawing()

    window = "Sky Draw - Canvas Test"

    cv2.namedWindow(window)
    cv2.setMouseCallback(window, mouse_callback)

    while True:

        canvas = drawing.get_canvas()

        cv2.imshow(window, canvas)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("c"):
            drawing.clear()

        elif key == ord("q"):
            break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
