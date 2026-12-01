# Hand Gesture Media Controller

Control your computer's media playback with hand gestures, using just a webcam. The project uses MediaPipe's pre-trained Hand Landmarker model to detect 21 hand landmarks in real time. Simple geometric rules on those landmarks identify the gesture, and PyAutoGUI sends the matching media key.

## Features

- Real-time hand tracking with MediaPipe Hand Landmarker
- Six gestures mapped to media keys
- Hold-to-trigger (0.5 s) to prevent accidental actions
- Live camera preview with hand skeleton, current gesture and action feedback
- Works with any player that responds to system media keys (YouTube, Spotify, VLC, etc.)

## Gestures

| Gesture | Action |
|---|---|
| Open palm | Play / Pause |
| Fist (thumb tucked in) | Mute / Unmute |
| Thumbs up | Volume up (repeats while held) |
| Thumbs down | Volume down (repeats while held) |
| Two fingers (index + middle) | Next track |
| Three fingers (index + middle + ring) | Previous track |

A gesture must be held for about 0.5 seconds before it fires. Only the volume gestures repeat while held. For the others, change the gesture or lower your hand to trigger again.

## Requirements

- Python 3.9 to 3.12 (3.12 recommended)
- A working webcam
- Windows (media keys on macOS and Linux may not all work)
- Internet connection on first run (the model file is downloaded once)

## Installation

```bat
python -m venv venv
venv\Scripts\activate
pip install mediapipe opencv-contrib-python pyautogui
```

## Usage

```bat
venv\Scripts\activate
python gesture_controller.py
```

1. Start a video or song in any media player.
2. Show your hand to the camera and hold a gesture for half a second.
3. Press `Q` in the camera window to quit.

On the first run, `hand_landmarker.task` is downloaded automatically into the project folder.

## How It Works

1. **Capture:** OpenCV reads and mirrors frames from the webcam.
2. **Detect:** MediaPipe Hand Landmarker (video mode) returns 21 landmarks per hand.
3. **Classify:** Distances between fingertips, knuckles and wrist decide which fingers are extended. The thumb direction separates thumbs up from thumbs down.
4. **Debounce:** `GestureTrigger` requires the gesture to be stable for 0.5 s, and repeats volume actions every 0.25 s while held.
5. **Act:** PyAutoGUI presses the mapped media key.

## Configuration

Edit these values at the top of `gesture_controller.py`:

- `HOLD_SECONDS`: how long to hold a gesture before it triggers
- `REPEAT_SECONDS`: gap between repeated volume changes
- `ACTIONS`: change which key each gesture presses

## Troubleshooting

| Problem | Fix |
|---|---|
| `python` not recognized | Reinstall Python and tick "Add Python to PATH" |
| `mediapipe` fails to install | Use Python 3.12 in a fresh virtual environment |
| `No module named ...` | Activate the virtual environment, then reinstall the libraries |
| Webcam does not open | Allow camera access in Windows settings and close other apps using the camera |
| Gesture not detected | Use good lighting and show the full hand to the camera |
| Thumbs up/down not working | Point the thumb straight up or down, with the other fingers closed |

## Tech Stack

Python, MediaPipe, OpenCV, PyAutoGUI

## Future Improvements

- Train a custom gesture classifier on collected landmark data
- Add gestures for seek forward/backward
- On-screen volume indicator
- Support for macOS and Linux

## License

MIT
