import os
os.environ["DATABASE_URL"]="sqlite:///./test_driver_monitor.db"
from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_health():
 r=client.get("/health"); assert r.status_code==200 and r.json()["status"]=="ok"
def test_event_create():
 r=client.post("/api/events",json={"status":"DROWSY","ear":0.15,"perclos":0.7})
 assert r.status_code==201 and r.json()["status"]=="DROWSY"
 assert client.get("/api/events").status_code==200
