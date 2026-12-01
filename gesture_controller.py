"""AI Hand Gesture Media Controller (MediaPipe Tasks + OpenCV + PyAutoGUI)."""
import math
import os
import time
import urllib.request

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/latest/hand_landmarker.task")

HOLD_SECONDS = 0.5      # itni der gesture pakdo tab action hoga
REPEAT_SECONDS = 0.25   # volume gesture hold karne par repeat gap

# gesture -> (media key, label, hold karne par repeat?)
ACTIONS = {
    "OPEN_PALM": ("playpause", "Play / Pause", False),
    "FIST": ("volumemute", "Mute / Unmute", False),
    "THUMB_UP": ("volumeup", "Volume Up", True),
    "THUMB_DOWN": ("volumedown", "Volume Down", True),
    "PEACE": ("nexttrack", "Next Track", False),
    "THREE": ("prevtrack", "Previous Track", False),
}

CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (0, 17), (17, 18), (18, 19), (19, 20),
]


def classify(points):
    """21 landmarks [(x, y), ...] pixel coords -> gesture name ya None."""
    def dist(a, b):
        return math.dist(points[a], points[b])

    # index, middle, ring, pinky: tip wrist se PIP ke muqable door ho to finger khuli hai
    fingers = [dist(tip, 0) > dist(tip - 2, 0) * 1.15 for tip in (8, 12, 16, 20)]
    thumb = dist(4, 17) > dist(3, 17) * 1.1

    if all(fingers) and thumb:
        return "OPEN_PALM"
    if fingers == [True, True, False, False]:
        return "PEACE"
    if fingers == [True, True, True, False]:
        return "THREE"
    if not any(fingers):
        if not thumb:
            return "FIST"
        dx = points[4][0] - points[2][0]
        dy = points[4][1] - points[2][1]   # image mein y neeche ki taraf badhta hai
        palm = dist(0, 9)
        if abs(dy) > abs(dx) and abs(dy) > palm * 0.4:
            return "THUMB_UP" if dy < 0 else "THUMB_DOWN"
    return None


class GestureTrigger:
    """Accidental triggers rokta hai: pehle hold, phir ek baar fire (volume repeat)."""

    def __init__(self):
        self.current = None
        self.since = 0.0
        self.last_fire = None

    def update(self, gesture, now):
        if gesture != self.current:
            self.current, self.since, self.last_fire = gesture, now, None
            return False
        if gesture is None or now - self.since < HOLD_SECONDS:
            return False
        repeat = ACTIONS[gesture][2]
        if self.last_fire is None or (repeat and now - self.last_fire >= REPEAT_SECONDS):
            self.last_fire = now
            return True
        return False


def main():
    import cv2
    import mediapipe as mp
    import pyautogui

    if not os.path.exists(MODEL_PATH):
        print("Model download ho raha hai (sirf pehli baar)...")
        temp = MODEL_PATH + ".part"
        urllib.request.urlretrieve(MODEL_URL, temp)
        os.replace(temp, MODEL_PATH)

    vision = mp.tasks.vision
    options = vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    )

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise SystemExit("Webcam open nahi hua. Camera permission check karo.")

    trigger = GestureTrigger()
    message, message_until = "", 0.0
    start, last_ts = time.monotonic(), -1

    try:
        with vision.HandLandmarker.create_from_options(options) as landmarker:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                frame = cv2.flip(frame, 1)
                h, w = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

                # VIDEO mode ko hamesha badhta hua timestamp chahiye
                last_ts = max(last_ts + 1, int((time.monotonic() - start) * 1000))
                result = landmarker.detect_for_video(image, last_ts)

                gesture = None
                if result.hand_landmarks:
                    points = [(p.x * w, p.y * h) for p in result.hand_landmarks[0]]
                    gesture = classify(points)
                    pixels = [(int(x), int(y)) for x, y in points]
                    for a, b in CONNECTIONS:
                        cv2.line(frame, pixels[a], pixels[b], (0, 255, 0), 2)
                    for point in pixels:
                        cv2.circle(frame, point, 4, (0, 0, 255), -1)

                now = time.monotonic()
                if trigger.update(gesture, now):
                    key, label, _ = ACTIONS[gesture]
                    pyautogui.press(key)
                    message, message_until = label, now + 1.2

                cv2.putText(frame, f"Gesture: {gesture or '-'}", (10, 35),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
                if now < message_until:
                    cv2.putText(frame, message, (10, 75),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2)
                cv2.putText(frame, "Press Q to quit", (10, h - 15),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

                cv2.imshow("Gesture Media Controller", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
