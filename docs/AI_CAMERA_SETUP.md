# Thiết lập Camera AI và Bounding Box

## 1. Chạy phiên bản nhận diện khuôn mặt
Từ thư mục gốc dự án, bật virtual environment rồi chạy:

```bash
python -m ai_engine.run
```

AI Engine mở webcam, vẽ khung xanh quanh khuôn mặt và cung cấp luồng MJPEG tại:

```
http://localhost:8765/stream.mjpg
```

Mở Dashboard tại `http://localhost:3000`. Khung video hiển thị ảnh đã được AI vẽ bounding box, không phải video thô.

## 2. Bật nhận diện điện thoại bằng YOLO
Nhận diện điện thoại sử dụng YOLO pretrained trên COCO (class ID 67 = cell phone). YOLO là thành phần tùy chọn, không nằm trong requirements cơ bản.

Cài thêm:

```bash
pip install -r requirements-ai-yolo.txt
```

Chạy AI với model YOLOv8 nano:

```bash
YOLO_MODEL=yolov8n.pt python -m ai_engine.run
```

Lần chạy đầu, Ultralytics có thể tự tải trọng số `yolov8n.pt`. Cần kết nối Internet ở lần tải đầu tiên. Nếu muốn dùng model khác, đặt `YOLO_MODEL` thành đường dẫn file trọng số tương ứng.

## 3. Quy ước Bounding Box
- Xanh lá: FACE DETECTED, khung lấy từ các landmark MediaPipe Face Mesh.
- Đỏ: PHONE, kèm Confidence %, khung lấy từ YOLO.
- Dashboard hiển thị trạng thái camera LIVE/OFFLINE.

## 4. Khắc phục lỗi thường gặp
- Camera không mở: thử `CAMERA_INDEX=1 python -m ai_engine.run`.
- Cổng 8765 đang được dùng: đặt `STREAM_PORT=8766` và đổi `VITE_STREAM_URL` ở frontend tương ứng.
- Dashboard không có video: phải chạy AI Engine trên máy host; camera không chạy trong Docker. Cho phép Python nhận kết nối mạng cục bộ nếu macOS Firewall hỏi.
- Không có khung đỏ: kiểm tra đã cài `requirements-ai-yolo.txt` và chạy với `YOLO_MODEL=yolov8n.pt` chưa.

Lưu ý: YOLO COCO nhận diện đối tượng điện thoại trong ảnh; đây là prototype học thuật, không phải hệ thống xác minh chắc chắn hành vi đang sử dụng điện thoại.
