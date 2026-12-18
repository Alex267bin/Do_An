import time
import cv2
from ai_engine.config import *
from ai_engine.detectors import DriverDetector
from ai_engine.publisher import send_event
from ai_engine.sound_alert import SoundAlert
from ai_engine.stream_server import publish_frame, start_stream_server


def main():
    # MacBook speaker alerts are generated locally; no extra pip package needed.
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
    except Exception as e:
        print("MQTT offline:", e)

    previous = ""
    last = 0

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            event = detector.process(frame)
            state = event["status"]
            now = time.time()

            # Repeat the appropriate sound pattern while the alert state persists.
            # NORMAL stops playback immediately.
            sound_alert.update(state)

            if state in ("DROWSY", "DISTRACTED") and (state != previous or now - last > 5):
                event["source"] = "laptop-webcam"
                send_event(API_URL, client, MQTT_TOPIC, event)
                last = now

            previous = state
            color = (0, 0, 255) if state == "DROWSY" else (
                (0, 165, 255) if state == "DISTRACTED" else (0, 200, 0)
            )
            cv2.rectangle(frame, (10, 10), (445, 92), (25, 25, 25), -1)
            cv2.putText(
                frame, f"DRIVER STATUS: {state}", (22, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.62, color, 2
            )
            cv2.putText(
                frame,
                f"EAR:{event['ear']} PERCLOS:{event['perclos']} PHONE:{event['phone_detected']}",
                (22, 72), cv2.FONT_HERSHEY_SIMPLEX, 0.43, (255, 255, 255), 1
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
