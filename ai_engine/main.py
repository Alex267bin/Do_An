import csv
import os
import sys
import time
from collections import deque
from datetime import datetime

import cv2
import mediapipe as mp
import numpy as np

CAMERA_INDEX = 0
EAR_THRESHOLD = 0.21
DROWSY_SECONDS = 2.0
PERCLOS_WINDOW_SECONDS = 30.0
PERCLOS_WARNING_THRESHOLD = 0.60
ALERT_COOLDOWN_SECONDS = 3.0

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, "logs")
EVENT_FILE = os.path.join(LOG_DIR, "detection_events.csv")
os.makedirs(LOG_DIR, exist_ok=True)

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


def distance(a, b):
    return float(np.linalg.norm(np.array(a) - np.array(b)))


def calculate_ear(landmarks, indices, width, height):
    pts = [(landmarks[i].x * width, landmarks[i].y * height) for i in indices]
    horizontal = distance(pts[0], pts[3])
    if horizontal == 0:
        return 0.0
    return (distance(pts[1], pts[5]) + distance(pts[2], pts[4])) / (2 * horizontal)


def log_event(event_type, ear, perclos, duration):
    new_file = not os.path.exists(EVENT_FILE)
    with open(EVENT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["timestamp", "event_type", "ear", "perclos", "duration_seconds"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), event_type,
                         round(ear, 4), round(perclos, 4), round(duration, 2)])


def play_alert():
    try:
        if sys.platform.startswith("win"):
            import winsound
            winsound.Beep(1200, 350)
        else:
            print("\\a", end="", flush=True)
    except Exception:
        pass


def main():
    camera = cv2.VideoCapture(CAMERA_INDEX)
    if not camera.isOpened():
        raise RuntimeError("Cannot open webcam. Try CAMERA_INDEX = 1.")

    face_mesh = mp.solutions.face_mesh.FaceMesh(
        max_num_faces=1, refine_landmarks=True,
        min_detection_confidence=0.5, min_tracking_confidence=0.5
    )
    history = deque()
    eye_closed_since = None
    last_alert = 0.0
    last_logged_state = "NORMAL"

    print("Driver Monitoring System - Phase 1 | Press Q to quit")
    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                print("Unable to read webcam frame.")
                break

            now = time.time()
            h, w = frame.shape[:2]
            result = face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            status, color = "NO FACE", (160, 160, 160)
            ear = perclos = closed_duration = 0.0

            if result.multi_face_landmarks:
                landmarks = result.multi_face_landmarks[0].landmark
                ear = (calculate_ear(landmarks, LEFT_EYE, w, h) +
                       calculate_ear(landmarks, RIGHT_EYE, w, h)) / 2.0
                closed = ear < EAR_THRESHOLD
                history.append((now, closed))
                while history and now - history[0][0] > PERCLOS_WINDOW_SECONDS:
                    history.popleft()
                perclos = sum(flag for _, flag in history) / len(history) if history else 0.0

                if closed:
                    if eye_closed_since is None:
                        eye_closed_since = now
                    closed_duration = now - eye_closed_since
                else:
                    eye_closed_since = None

                for lm in landmarks:
                    cv2.circle(frame, (int(lm.x * w), int(lm.y * h)), 1, (80, 220, 120), -1)

                if closed_duration >= DROWSY_SECONDS:
                    status, color = "DROWSINESS DETECTED", (0, 0, 255)
                elif perclos >= PERCLOS_WARNING_THRESHOLD:
                    status, color = "FATIGUE WARNING", (0, 165, 255)
                elif closed:
                    status, color = "EYES CLOSED", (0, 200, 255)
                else:
                    status, color = "NORMAL", (0, 200, 0)

                if status in ("DROWSINESS DETECTED", "FATIGUE WARNING"):
                    if now - last_alert >= ALERT_COOLDOWN_SECONDS:
                        play_alert()
                        last_alert = now

                if status != last_logged_state and status in ("DROWSINESS DETECTED", "FATIGUE WARNING"):
                    log_event(status, ear, perclos, closed_duration)
                last_logged_state = status
            else:
                history.clear()
                eye_closed_since = None
                last_logged_state = "NO FACE"

            cv2.rectangle(frame, (10, 10), (430, 145), (25, 25, 25), -1)
            cv2.putText(frame, f"STATUS: {status}", (22, 42), cv2.FONT_HERSHEY_SIMPLEX,
                        0.65, color, 2, cv2.LINE_AA)
            cv2.putText(frame, f"EAR: {ear:.3f}", (22, 78), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(frame, f"PERCLOS: {perclos * 100:.1f}%", (22, 108),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(frame, f"Eye closure: {closed_duration:.1f}s", (22, 133),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.imshow("Driver Monitoring System - Phase 1", frame)

            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break
    finally:
        camera.release()
        face_mesh.close()
        cv2.destroyAllWindows()
        print(f"Event log: {EVENT_FILE}")


if __name__ == "__main__":
    main()
