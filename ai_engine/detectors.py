from collections import deque
import time

import cv2
import mediapipe as mp
import numpy as np

LE = [33, 160, 158, 133, 153, 144]
RE = [362, 385, 387, 263, 373, 380]


def d(a, b):
    return float(np.linalg.norm(np.asarray(a) - np.asarray(b)))


def p(landmarks, index, width, height):
    return np.array(
        [landmarks[index].x * width, landmarks[index].y * height],
        dtype=float,
    )


def ratio(landmarks, ids, width, height):
    points = [p(landmarks, index, width, height) for index in ids]
    horizontal = d(points[0], points[3])
    return (
        (d(points[1], points[5]) + d(points[2], points[4])) / (2 * horizontal)
        if horizontal else 0.0
    )


def pose(landmarks, width, height):
    ids = [1, 152, 33, 263, 61, 291]
    image = np.array([p(landmarks, index, width, height) for index in ids], dtype=float)
    model = np.array(
        [(0, 0, 0), (0, -63, -12), (-43, 32, -26), (43, 32, -26),
         (-28, -28, -24), (28, -28, -24)],
        dtype=float,
    )
    focal = float(width)
    camera = np.array(
        [[focal, 0, width / 2], [0, focal, height / 2], [0, 0, 1]],
        dtype=float,
    )
    ok, rotation, _ = cv2.solvePnP(model, image, camera, np.zeros((4, 1)))
    if not ok:
        return 0.0, 0.0, 0.0
    return tuple(
        float(value) for value in cv2.RQDecomp3x3(cv2.Rodrigues(rotation)[0])[0]
    )


class DriverDetector:
    def __init__(
        self, ear=0.21, mar=0.65, closed_s=2, window=30, threshold=0.6,
        yolo_model="",
    ):
        self.et = ear
        self.mt = mar
        self.cs = closed_s
        self.win = float(window)
        self.th = threshold
        # Samples are (monotonic timestamp, eyes_closed). Each observation is
        # weighted by the elapsed time until the next observation.
        self.hist = deque()
        self.since = None
        self.mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.yolo = None
        if yolo_model:
            try:
                from ultralytics import YOLO
                self.yolo = YOLO(yolo_model)
                print("YOLO phone detector loaded:", yolo_model)
            except Exception as exc:
                print("YOLO disabled:", exc)

    def _time_weighted_perclos(self, now):
        """Return closed-eye time / observed time within the sliding window."""
        if not self.hist:
            return 0.0

        window_start = now - self.win
        # Keep the last sample at/before the window boundary because its state
        # remains valid until the next observation.
        while len(self.hist) > 1 and self.hist[1][0] <= window_start:
            self.hist.popleft()

        samples = list(self.hist)
        closed_seconds = 0.0
        observed_seconds = 0.0

        for index, (timestamp, closed) in enumerate(samples):
            start = max(timestamp, window_start)
            end = samples[index + 1][0] if index + 1 < len(samples) else now
            end = min(end, now)
            elapsed = max(0.0, end - start)
            observed_seconds += elapsed
            if closed:
                closed_seconds += elapsed

        if observed_seconds <= 0.0:
            return float(samples[-1][1])
        return closed_seconds / observed_seconds

    def process(self, frame):
        now = time.monotonic()
        height, width = frame.shape[:2]
        result = self.mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        out = {
            "face_detected": False,
            "face_bbox": None,
            "phone_detected": False,
            "phone_boxes": [],
            "ear": None,
            "mar": None,
            "perclos": 0.0,
            "eye_closed_seconds": 0.0,
            "yawn": False,
            "head_yaw": None,
            "head_pitch": None,
            "head_roll": None,
            "looking_away": False,
            "status": "NO_FACE",
        }

        if result.multi_face_landmarks:
            landmarks = result.multi_face_landmarks[0].landmark
            xs = [landmark.x * width for landmark in landmarks]
            ys = [landmark.y * height for landmark in landmarks]
            x1 = max(0, int(min(xs)))
            y1 = max(0, int(min(ys)))
            x2 = min(width - 1, int(max(xs)))
            y2 = min(height - 1, int(max(ys)))

            out["face_bbox"] = [x1, y1, x2, y2]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 220, 80), 2)
            cv2.rectangle(
                frame, (x1, max(0, y1 - 25)), (min(width - 1, x1 + 165), y1),
                (0, 145, 55), -1,
            )
            cv2.putText(
                frame, "FACE DETECTED", (x1 + 5, max(17, y1 - 7)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA,
            )

            ear = (ratio(landmarks, LE, width, height)
                   + ratio(landmarks, RE, width, height)) / 2
            mar = d(p(landmarks, 13, width, height), p(landmarks, 14, width, height)) / max(
                1.0, d(p(landmarks, 78, width, height), p(landmarks, 308, width, height))
            )
            closed = ear < self.et
            self.hist.append((now, closed))
            perclos = self._time_weighted_perclos(now)

            if closed:
                self.since = self.since or now
                duration = now - self.since
            else:
                self.since = None
                duration = 0.0

            yaw, pitch, roll = pose(landmarks, width, height)
            away = abs(yaw) > 25 or abs(pitch) > 25
            yawn = mar > self.mt

            out.update(
                face_detected=True,
                ear=round(ear, 4),
                mar=round(mar, 4),
                perclos=round(perclos, 4),
                eye_closed_seconds=round(duration, 2),
                yawn=yawn,
                head_yaw=round(yaw, 2),
                head_pitch=round(pitch, 2),
                head_roll=round(roll, 2),
                looking_away=away,
            )
        else:
            self.hist.clear()
            self.since = None

        if self.yolo:
            try:
                for detection in self.yolo(frame, verbose=False, conf=0.40):
                    for box in detection.boxes:
                        if int(box.cls[0]) != 67:
                            continue
                        confidence = float(box.conf[0])
                        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                        x1 = max(0, x1)
                        y1 = max(0, y1)
                        x2 = min(width - 1, x2)
                        y2 = min(height - 1, y2)
                        out["phone_boxes"].append(
                            [x1, y1, x2, y2, round(confidence, 3)]
                        )
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                        label = f"PHONE DETECTED {confidence * 100:.1f}%"
                        cv2.rectangle(
                            frame, (x1, max(0, y1 - 25)),
                            (min(width - 1, x1 + 190), y1), (0, 0, 190), -1,
                        )
                        cv2.putText(
                            frame, label, (x1 + 5, max(17, y1 - 7)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.48,
                            (255, 255, 255), 1, cv2.LINE_AA,
                        )
                out["phone_detected"] = bool(out["phone_boxes"])
            except Exception as exc:
                print("YOLO inference error:", exc)

        if out["face_detected"]:
            duration = out["eye_closed_seconds"]
            perclos = out["perclos"]
            out["status"] = (
                "DROWSY"
                if duration >= self.cs or perclos >= self.th
                else (
                    "DISTRACTED"
                    if out["yawn"] or out["looking_away"] or out["phone_detected"]
                    else "NORMAL"
                )
            )
        return out

    def close(self):
        try:
            self.mesh.close()
        except Exception:
            pass
