import os

os.environ["DATABASE_URL"] = "sqlite:///./test_driver_monitor.db"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_event_create():
    response = client.post(
        "/api/events",
        json={"status": "DROWSY", "ear": 0.15, "perclos": 0.7},
    )
    assert response.status_code == 201
    assert response.json()["status"] == "DROWSY"
    assert client.get("/api/events").status_code == 200


def test_realtime_state_updates_without_adding_history():
    before = client.get("/api/events?limit=100").json()

    update = client.put(
        "/api/state",
        json={"status": "NO_FACE", "source": "test-camera"},
    )
    assert update.status_code == 200
    assert update.json()["status"] == "NO_FACE"

    current = client.get("/api/state")
    assert current.status_code == 200
    assert current.json()["status"] == "NO_FACE"

    after = client.get("/api/events?limit=100").json()
    assert len(after) == len(before)
