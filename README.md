# Sky Draw

### A Real-Time Virtual Painter Controlled by Hand Gestures

Sky Draw is a Python-based virtual drawing application that allows me to draw on a digital canvas using hand gestures captured through a webcam.

Built using **Python, OpenCV and MediaPipe**, the application tracks hand landmarks in real time and translates finger gestures into drawing and toolbar interactions.

The goal of this project was to create an intuitive, touch-free drawing experience without requiring a touchscreen, graphics tablet or external hardware.

## Features

- **Real-time hand tracking:** Detects and tracks hand landmarks through a webcam using MediaPipe.
- **Gesture-based drawing:** Use my index finger to draw on the virtual canvas.
- **Gesture-based selection:** Use my index and middle fingers to interact with toolbar controls.
- **Multiple colours:** Choose between black, red, blue, green and yellow.
- **Eraser:** Erase portions of the drawing using the toolbar.
- **Clear canvas:** Reset the entire drawing.
- **Save snapshots:** Export artwork as PNG images.
- **Cursor smoothing:** Reduces unwanted pointer movement for smoother drawing.
- **Interactive toolbar:** Select tools and colours by hovering over buttons.

## Gesture Controls

| Hand gesture | Action |
|---|---|
| Index finger extended | Draw using the selected tool |
| Index and middle fingers extended | Activate toolbar selection |
| Any other gesture | Stop the current action |

## Keyboard Shortcuts

| Key | Action |
|---|---|
| C | Clear canvas |
| S | Save artwork |
| Q | Quit application |

Saved snapshots are stored in the `output/` directory.

### Toolbar Interaction

The selection cursor appears in the toolbar preview area. To select a button, move the cursor over it and hold briefly. A progress indicator displays the selection delay.

The application also requires the cursor to enter a button after selection mode is activated, preventing accidental selections when the gesture first becomes active.

## Technologies Used

- **Python:** Core application logic.
- **OpenCV:** Webcam access, image processing, canvas rendering and visual interface.
- **MediaPipe:** Real-time hand landmark detection.
- **NumPy:** Canvas representation and pixel manipulation.

The application processes camera frames locally.

## Challenges Faced and How I Solved Them

Developing Sky Draw involved several practical challenges, particularly around making gesture recognition reliable enough for real-time interaction.

### 1. Detecting Finger Gestures Reliably

**Challenge:** Initially, identifying whether a finger was extended or folded using simple landmark positions caused occasional incorrect classifications. Finger positions can change depending on hand orientation and camera perspective.

**Solution:** I implemented a joint-angle-based approach using 3D hand landmarks.

Instead of relying only on fingertip positions, I calculated angles at the finger joints using vector mathematics:

- PIP joint angle
- DIP joint angle

I used thresholds of approximately 145° for the PIP joint and 135° for the DIP joint to distinguish extended fingers from folded ones.

This made gesture recognition more robust against variations in hand positioning.

### 2. Reducing Inconsistent Gesture Recognition

**Challenge:** Small movements and occasional landmark detection variations caused gestures to switch unexpectedly between frames.

**Solution:** I introduced temporal gesture stabilisation using a rolling history of recent predictions.

The recogniser stores the last five gesture predictions and uses majority-based confirmation, requiring at least three matching predictions before updating the active gesture.

This reduced flickering and made interactions more consistent.

### 3. Smooth Drawing and Pointer Movement

**Challenge:** Directly mapping fingertip coordinates to the canvas resulted in jittery movement, making drawn lines appear unstable.

**Solution:** I implemented coordinate smoothing using a weighted average of the previous and current pointer positions.

This reduces sudden movements while retaining responsive cursor tracking.

### 4. Mapping Webcam Coordinates to the Drawing Canvas

**Challenge:** The webcam feed and drawing canvas have different dimensions. Mapping coordinates directly caused inaccurate positioning and made it difficult to separate drawing and toolbar interactions.

**Solution:** I introduced separate coordinate-mapping functions for drawing and selection.

I also defined interaction zones within the camera feed:

- Toolbar selection zone
- Drawing zone
- Outside interaction zone

The drawing pointer is mapped to the canvas only when it enters the designated drawing area. Toolbar selection uses a separate mapping system.

### 5. Preventing Accidental Toolbar Selections

**Challenge:** A selection gesture could become active while the cursor was already positioned over a toolbar button, potentially triggering an unintended selection.

**Solution:** I introduced a fresh-entry requirement. After selection mode activates, the cursor must first move away from the buttons and then enter a button before its selection timer begins.

I also implemented a dwell-time mechanism of approximately 0.65 seconds, allowing users to select controls without clicking.

### 6. Maintaining Separate Drawing and Selection Interactions

**Challenge:** Drawing and toolbar selection needed different cursor positions, interaction rules and visual feedback.

**Solution:** I separated the two interaction modes:

- Drawing uses the index fingertip.
- Selection uses the middle fingertip.
- A red cursor indicates drawing.
- A blue cursor indicates selection.

The drawing system also stops the current stroke when I leave the drawing area or change gestures, preventing unwanted connecting lines.

### 7. Integrating Hand Tracking with the Application

**Challenge:** The project required real-time hand detection alongside gesture recognition, drawing operations and toolbar interaction. Keeping these components manageable in one application was important.

**Solution:** I divided the application into separate modules for camera access, hand tracking, gesture recognition, drawing and application control.

This modular structure made it easier to test individual components and debug problems independently.

## Project Structure

```text
sky-draw/
│
├── src/
│   ├── main.py
│   ├── camera.py
│   ├── hand_tracker.py
│   ├── gestures.py
│   ├── drawing.py
│   ├── test_hand_tracking.py
│   ├── test_gestures.py
│   ├── test_drawing.py
│   └── test_finger_angles.py
│
├── assets/
│   └── hand_landmarker.task
│
├── output/
│
└── README.md
```

## Installation and Setup

### Prerequisites

- Python installed on your system.
- A working webcam.
- Git is optional if downloading the repository as a ZIP.

### 1. Clone the Repository

```bash
git clone https://github.com/Dharunprakash-05/sky-draw.git
cd sky-draw
```

Alternatively, download the repository as a ZIP and extract it.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows**
```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install opencv-python mediapipe numpy
```

### 4. Check the Model File

Ensure the MediaPipe hand landmark model is present at:

```text
assets/hand_landmarker.task
```

The application requires this model to perform hand tracking.

### 5. Run Sky Draw

From the project root directory:

```bash
python src/main.py
```

Allow webcam access if your operating system requests permission.

---

**Developed by [Dharun Prakash](https://github.com/Dharunprakash-05)**
