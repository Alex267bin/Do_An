# Driver Monitoring System with IoT

Đồ án: Hệ thống giám sát tài xế và cảnh báo mất tập trung thông qua Camera tích hợp IoT.

## Kiến trúc
Laptop Webcam -> Python AI Engine (MediaPipe, EAR, PERCLOS, MAR, Head Pose, optional YOLO phone detection) -> FastAPI -> MySQL -> React Dashboard. AI Engine publishes MQTT alerts to the IoT simulator. The C++ alert engine is a portable console controller.

## Các phase đã được triển khai trong repository
1. Phase 1: Webcam, Face Mesh landmarks, EAR, PERCLOS, cảnh báo nhắm mắt kéo dài và CSV log (ai_engine/main.py).
2. Phase 2: MAR/ngáp, head pose, heuristic nhìn lệch, tùy chọn YOLO phát hiện điện thoại (ai_engine/detectors.py, ai_engine/run.py).
3. Phase 3: C++ alert-state controller và MQTT software IoT simulator (alert_engine/, iot_simulator/).
4. Phase 4: FastAPI event/summary API, SQLAlchemy và MySQL qua PyMySQL (backend/).
5. Phase 5: React/Vite dashboard, counters, chart và event table (frontend/).
6. Phase 6: Docker Compose, Mosquitto, pytest và Makefile.

## Chạy toàn bộ hạ tầng bằng Docker
Yêu cầu Docker Desktop:
```bash
cp .env.example .env
docker compose up --build
```
Dashboard: http://localhost:3000 | API docs: http://localhost:8000/docs | Health: http://localhost:8000/health | MQTT: localhost:1883.
AI camera process chạy trên host vì cần quyền truy cập webcam.

## Chạy AI trên macOS
Khuyến nghị Python 3.11:
```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m ai_engine.run
```
Cài thêm MQTT client: pip install paho-mqtt. Cấp quyền Camera cho Terminal/IDE tại System Settings > Privacy & Security > Camera. Nếu camera mặc định không hoạt động, đặt CAMERA_INDEX=1. Nhấn Q để thoát.

YOLO phone detection là tùy chọn: cài ultralytics và đặt YOLO_MODEL tới file .pt tương thích. COCO class 67 là cell phone; nhận diện điện thoại trong khung hình không chứng minh tài xế đang sử dụng điện thoại.

## Chạy riêng từng thành phần
Backend: cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload
Frontend: cd frontend && npm install && npm run dev
IoT simulator: pip install paho-mqtt && python iot_simulator/simulator.py
C++ alert engine: c++ -std=c++17 -O2 alert_engine/main.cpp -o alert_engine/alert_engine && ./alert_engine
Tests: cd backend && pytest -q

## Giới hạn và lưu ý
- Docker chạy MySQL, Mosquitto, API và frontend. Backend local mặc định dùng SQLite nếu không đặt DATABASE_URL.
- PERCLOS hiện là tỷ lệ frame mắt nhắm trong cửa sổ trượt, chưa phải phép đo time-weighted.
- Nhìn lệch được ước lượng từ head pose, không phải eye-gaze tracking chính xác.
- YOLO cần model weights riêng; không có weights được commit trong repository.
- IoT hiện được mô phỏng bằng phần mềm; chưa kết nối ESP32/GPIO thật. C++ controller hiện chạy console.
- Các ngưỡng cần hiệu chỉnh theo camera, ánh sáng và người lái. Đây là prototype học thuật, không phải thiết bị an toàn được chứng nhận.
