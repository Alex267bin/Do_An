import json
import urllib.request


def _request(api, path, method, event):
    request = urllib.request.Request(
        api.rstrip("/") + path,
        data=json.dumps(event).encode(),
        headers={"Content-Type": "application/json"},
        method=method,
    )
    with urllib.request.urlopen(request, timeout=2) as response:
        response.read()


def send_state(api, mqtt, topic, state):
    """Publish the latest state to the realtime API and MQTT topic."""
    try:
        _request(api, "/api/state", "PUT", state)
    except Exception as exc:
        print("Realtime state API unavailable:", exc)

    if mqtt:
        try:
            mqtt.publish(topic, json.dumps(state))
        except Exception as exc:
            print("MQTT state publish failed:", exc)


def send_event(api, event):
    """Persist an alert-history record only; realtime MQTT is handled by send_state."""
    try:
        _request(api, "/api/events", "POST", event)
    except Exception as exc:
        print("Alert history API unavailable:", exc)
