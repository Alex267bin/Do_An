"""Forward MQTT driver states to the portable C++ alert-state controller.

Build the controller first:
  c++ -std=c++17 -O2 alert_engine/main.cpp -o alert_engine/alert_engine

Run:
  CPP_ENGINE_PATH=./alert_engine/alert_engine python -m iot_simulator.mqtt_cpp_bridge
"""
import json
import os
import subprocess
import sys

import paho.mqtt.client as mqtt


HOST = os.getenv("MQTT_HOST", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = os.getenv("MQTT_TOPIC", "driver/alerts")
ENGINE = os.getenv("CPP_ENGINE_PATH", "./alert_engine/alert_engine")

controller = None


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        client.subscribe(TOPIC)
        print(f"[C++ BRIDGE] subscribed to {TOPIC}")
    else:
        print(f"[C++ BRIDGE] MQTT connection failed: {reason_code}")


def on_message(client, userdata, message):
    try:
        payload = json.loads(message.payload.decode("utf-8"))
        status = str(payload.get("status", "")).upper()
        if status not in {"NORMAL", "DROWSY", "DISTRACTED", "NO_FACE"}:
            print(f"[C++ BRIDGE] ignored unknown status: {status!r}")
            return

        # NO_FACE is treated as safe/idle by the current C++ controller.
        command = "NORMAL" if status == "NO_FACE" else status
        if controller.stdin is None or controller.poll() is not None:
            print("[C++ BRIDGE] C++ controller is not running")
            return
        controller.stdin.write(command + "\n")
        controller.stdin.flush()
    except (ValueError, KeyError, OSError) as exc:
        print("[C++ BRIDGE] invalid MQTT message:", exc)


def main():
    global controller

    if not os.path.isfile(ENGINE) or not os.access(ENGINE, os.X_OK):
        raise RuntimeError(
            f"C++ engine not found or not executable: {ENGINE}. "
            "Build it with the command in README.md."
        )

    controller = subprocess.Popen(
        [ENGINE],
        stdin=subprocess.PIPE,
        text=True,
        bufsize=1,
    )

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(HOST, PORT, 60)
        print("[C++ BRIDGE] waiting for MQTT states")
        client.loop_forever()
    except KeyboardInterrupt:
        print("\n[C++ BRIDGE] stopping")
    finally:
        try:
            client.disconnect()
        except Exception:
            pass
        if controller and controller.poll() is None:
            if controller.stdin:
                controller.stdin.write("QUIT\n")
                controller.stdin.flush()
                controller.stdin.close()
            try:
                controller.wait(timeout=2)
            except subprocess.TimeoutExpired:
                controller.terminate()
                controller.wait(timeout=2)


if __name__ == "__main__":
    main()
