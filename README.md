# Driver Monitoring System with IoT

Đồ án: Hệ thống giám sát tài xế và cảnh báo mất tập trung thông qua Camera tích hợp IoT.

## Kiến trúc
Laptop Webcam -> Python AI Engine (MediaPipe, EAR, time-weighted PERCLOS, MAR, Head Pose, optional YOLO phone detection) -> FastAPI -> MySQL -> React Dashboard. AI Engine publishes realtime state transitions to MQTT; alert history is stored separately through the API. The MQTT-to-C++ bridge forwards controller states to the portable C++ alert engine. ESP32 CYD firmware remains a separate hardware integration target.

## Các phase đã được triển khai trong repository
1. Phase 1 (legacy): Webcam, Face Mesh landmarks, EAR, frame-based PERCLOS, cảnh báo và CSV log. File `ai_engine/main.py` được giữ để tham khảo, không còn là entry point chính.
2. Phase 2 (current): MAR/ngáp, head pose, heuristic nhìn lệch, tùy chọn YOLO phát hiện điện thoại; entry point chính là `python -m ai_engine.run`.
3. Phase 3: C++ alert-state controller và MQTT software IoT simulator (alert_engine/, iot_simulator/).
4. Phase 4: FastAPI realtime state endpoint, alert-history/summary API, SQLAlchemy và MySQL qua PyMySQL (backend/).
5. Phase 5: React/Vite dashboard, realtime status, counters, chart và alert-history table (frontend/).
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
Cài thêm MQTT client: `pip install paho-mqtt`. Cấp quyền Camera cho Terminal/IDE tại System Settings > Privacy & Security > Camera. Nếu camera mặc định không hoạt động, đặt CAMERA_INDEX=1. Nhấn Q để thoát.

YOLO phone detection là tùy chọn: cài ultralytics và đặt YOLO_MODEL tới file .pt tương thích. COCO class 67 là cell phone; nhãn được hiển thị là PHONE DETECTED vì detection trong khung hình chưa chứng minh tài xế đang sử dụng điện thoại.

## Realtime state và lịch sử cảnh báo
- `PUT /api/state` cập nhật một bản ghi trạng thái hiện tại; `GET /api/state` đọc trạng thái mới nhất.
- AI gửi trạng thái khi có thay đổi, bao gồm `NORMAL` và `NO_FACE`.
- `POST /api/events` chỉ lưu lịch sử cảnh báo `DROWSY` và `DISTRACTED`; `/api/summary` thống kê lịch sử cảnh báo, không đếm trạng thái bình thường.
- MQTT topic mặc định `driver/alerts` nhận các lần chuyển trạng thái để bộ điều khiển có thể tắt còi/đèn khi trở về NORMAL hoặc NO_FACE.

## Chạy riêng từng thành phần
Backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`

Frontend: `cd frontend && npm install && npm run dev`

IoT simulator: `pip install paho-mqtt && python iot_simulator/simulator.py`

C++ alert engine (console): `c++ -std=c++17 -O2 alert_engine/main.cpp -o alert_engine/alert_engine && ./alert_engine`

C++ engine nhận trạng thái MQTT qua bridge (cần binary đã build và paho-mqtt):
```bash
c++ -std=c++17 -O2 alert_engine/main.cpp -o alert_engine/alert_engine
CPP_ENGINE_PATH=./alert_engine/alert_engine python -m iot_simulator.mqtt_cpp_bridge
```

Tests: `cd backend && pytest -q`

## Giới hạn và lưu ý
- Docker chạy MySQL, Mosquitto, API và frontend. Backend local mặc định dùng SQLite nếu không đặt DATABASE_URL.
- PERCLOS hiện đã chuyển sang tỷ lệ thời lượng mắt nhắm có trọng số theo timestamp trong cửa sổ trượt; chất lượng vẫn phụ thuộc timestamp và khả năng nhận diện từng frame.
- Nhìn lệch được ước lượng từ head pose, không phải eye-gaze tracking chính xác.
- YOLO cần model weights riêng; không có weights được commit trong repository.
- MQTT simulator và MQTT-to-C++ bridge là kiểm thử phần mềm; firmware ESP32 CYD hiện vẫn là scaffold serial-only, chưa điều khiển TFT/GPIO/Buzzer thật.
- API/MQTT hiện vẫn cần cấu hình xác thực và phân quyền trước khi triển khai ngoài môi trường phát triển.
- Các ngưỡng cần hiệu chỉnh theo camera, ánh sáng và người lái. Đây là prototype học thuật, không phải thiết bị an toàn được chứng nhận.
