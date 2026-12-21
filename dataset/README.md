# Dataset - Driver Monitoring & Offline Navigation

Thư mục này mô tả dữ liệu đầu vào, dữ liệu kiểm thử và mẫu ghi kết quả của đồ án. **Không nhầm các file template/test case với dữ liệu thực nghiệm đã thu thập.**

## Trạng thái hiện tại

- Pipeline DMS xử lý trực tiếp hình ảnh từ webcam; repository hiện không phân phối video/ảnh khuôn mặt của người tham gia.
- Face landmarks được trích xuất bằng MediaPipe Face Mesh pretrained.
- Phát hiện điện thoại là tùy chọn, dùng YOLO model do người chạy cung cấp/tải riêng. Repository không chứa YOLO weights.
- Bộ test case và CSV template trong thư mục này hỗ trợ tổ chức đánh giá; chúng không phải kết quả đo đã chạy.
- Dữ liệu bản đồ offline phải được tạo cho khu vực demo và lưu trên MicroSD. Repository chỉ cung cấp hướng dẫn và mẫu GPS, chưa kèm bộ tile bản đồ hoàn chỉnh.

## Cấu trúc

    dataset/
    ├── README.md
    ├── driver_monitoring/
    │   ├── README.md
    │   ├── test_cases.csv
    │   └── test_results_template.csv
    └── offline_maps/
        ├── README.md
        └── gps_samples_template.csv

## Nguồn dữ liệu và mô hình

| Thành phần | Nguồn / cách sử dụng | Ghi chú |
|---|---|---|
| Camera frames | Webcam của máy chạy demo | Dữ liệu đầu vào thời gian thực, không mặc định lưu ảnh/video |
| Face landmarks | MediaPipe Face Mesh | Mô hình pretrained; dự án tính EAR, MAR và head pose từ landmarks |
| Phone detection | YOLO + COCO class cell phone (ID 67 trong cấu hình hiện tại) | Tùy chọn; cần weights tương thích, không có weights trong repo |
| Offline map | OpenStreetMap hoặc nguồn bản đồ được cấp phép phù hợp | Phải ghi attribution và tuân thủ điều khoản giấy phép |
| GPS | GPS receiver hoặc tọa độ mô phỏng có ghi rõ | File CSV hiện tại chỉ là template |

## Quy trình bổ sung dữ liệu thực nghiệm

1. Thu thập dữ liệu kiểm thử có sự đồng ý của người tham gia; ưu tiên dữ liệu mô phỏng và không ghi thông tin nhận dạng.
2. Ghi rõ ngày thu thập, thiết bị/camera, điều kiện ánh sáng, phiên bản code và cấu hình ngưỡng.
3. Gán nhãn tham chiếu độc lập cho từng đoạn kiểm thử (NORMAL, DROWSY, DISTRACTED, NO_FACE).
4. Chạy hệ thống và điền kết quả thực tế vào driver_monitoring/test_results_template.csv.
5. Báo cáo confusion matrix, precision, recall, F1-score theo từng lớp. Không tự điền số liệu ước lượng.
6. Với bản đồ, ghi nguồn dữ liệu, khu vực, ngày tải/tạo tile, zoom levels và attribution; chỉ đưa các tile nhỏ cần thiết cho demo.

## Quyền riêng tư và giấy phép

- Chỉ đưa ảnh/video có quyền sử dụng và sự đồng ý phù hợp vào repository.
- Không commit video khuôn mặt, thông tin cá nhân, file GPS nhạy cảm hoặc dữ liệu định danh.
- Kiểm tra giấy phép và yêu cầu attribution của mọi dataset/bản đồ bên ngoài trước khi phân phối.
- Không coi kết quả prototype là chứng nhận an toàn lái xe.

## Tài liệu liên quan

- [README dự án](../README.md)
- [Thiết lập AI Camera](../docs/AI_CAMERA_SETUP.md)
- [Kiến trúc tích hợp](../docs/INTEGRATED_SYSTEM_ARCHITECTURE.md)
- [MediaPipe](https://developers.google.com/mediapipe)
- [Ultralytics COCO dataset](https://docs.ultralytics.com/datasets/detect/coco/)
- [OpenStreetMap Copyright and License](https://www.openstreetmap.org/copyright)
