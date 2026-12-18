import time

import cv2

from ai_engine.config import *
from ai_engine.detectors import DriverDetector
from ai_engine.publisher import send_event, send_state
from ai_engine.sound_alert import SoundAlert
from ai_engine.stream_server import publish_frame, start_stream_server


def main():
    sound_alert = SoundAlert()
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        sound_alert.close()
        raise RuntimeError("Cannot open webcam; try CAMERA_INDEX=1")

    detector = DriverDetector(
        EAR_THRESHOLD,
        MAR_THRESHOLD,
        EYE_CLOSED_SECONDS,
        PERCLOS_WINDOW_SECONDS,
        PERCLOS_THRESHOLD,
        YOLO_MODEL,
    )
    server = start_stream_server(STREAM_HOST, STREAM_PORT)
    client = None

    try:
        import paho.mqtt.client as mqtt

        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.connect(MQTT_HOST, MQTT_PORT, 60)
        client.loop_start()
    except Exception as exc:
        print("MQTT offline:", exc)

    previous_state = None
    previous_alert = None
    last_alert_event = 0.0

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            event = detector.process(frame)
            state = event["status"]
            phone_detected = event["phone_detected"]
            now = time.time()
            event["source"] = "laptop-webcam"

            # Realtime state: publish every transition, including NORMAL and NO_FACE.
            if state != previous_state:
                send_state(API_URL, client, MQTT_TOPIC, event)
                previous_state = state

            # Alert history: only persist dangerous states, never NORMAL/NO_FACE.
            if state in ("DROWSY", "DISTRACTED") and (
                state != previous_alert or now - last_alert_event >= 5
            ):
                send_event(API_URL, event)
                previous_alert = state
                last_alert_event = now
            elif state not in ("DROWSY", "DISTRACTED"):
                previous_alert = None

            # MacBook audio alerts stop automatically for NORMAL and NO_FACE.
            sound_alert.update(state)

            color = (
                (0, 0, 255) if state == "DROWSY"
                else (0, 165, 255) if state == "DISTRACTED"
                else (0, 200, 0)
            )
            cv2.rectangle(frame, (10, 10), (445, 92), (25, 25, 25), -1)
            cv2.putText(
                frame,
                f"DRIVER STATUS: {state}",
                (22, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.62,
                color,
                2,
            )
            cv2.putText(
                frame,
                f"EAR:{event['ear']} PERCLOS:{event['perclos']} PHONE:{phone_detected}",
                (22, 72),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.43,
                (255, 255, 255),
                1,
            )

            if phone_detected:
                panel_width = min(frame.shape[1] - 20, 600)
                cv2.rectangle(
                    frame, (10, 105), (10 + panel_width, 185), (0, 0, 180), -1
                )
                cv2.rectangle(
                    frame, (10, 105), (10 + panel_width, 185), (0, 0, 255), 3
                )
                cv2.putText(
                    frame,
                    "WARNING: PHONE DETECTED",
                    (22, 137),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )
                cv2.putText(
                    frame,
                    "PLEASE PUT YOUR PHONE DOWN",
                    (22, 166),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

            publish_frame(frame)
            cv2.imshow("Driver Monitor AI", frame)

            if cv2.waitKey(1) & 255 in (ord("q"), 27):
                break

    finally:
        sound_alert.close()
        detector.close()
        cap.release()
        cv2.destroyAllWindows()
        server.shutdown()
        if client:
            client.loop_stop()
            client.disconnect()


if __name__ == "__main__":
    main()
