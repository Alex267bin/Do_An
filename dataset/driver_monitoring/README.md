# Driver Monitoring test data

## Dữ liệu đầu vào

AI Engine nhận frame từ webcam và dùng MediaPipe Face Mesh để trích xuất landmarks. Từ landmarks, code hiện tại tính:

- EAR: tỷ lệ hình học vùng mắt.
- MAR: tỷ lệ hình học vùng miệng.
- PERCLOS: tỷ lệ thời lượng mắt nhắm trong cửa sổ trượt.
- Head pose: yaw, pitch, roll ước lượng bằng solvePnP.
- Phone detection: tùy chọn, thông qua YOLO model do người dùng cấu hình.

Đây là pipeline suy luận trên dữ liệu camera, không phải mô hình được huấn luyện từ dataset riêng của đồ án.

## File trong thư mục

- test_cases.csv: kịch bản kiểm thử và trạng thái mong đợi theo logic/ngưỡng hiện tại; chưa phải kết quả thực nghiệm.
- test_results_template.csv: biểu mẫu trống để ghi kết quả chạy thực tế.

## Cách thực hiện đánh giá

1. Dùng webcam hoặc video kiểm thử mà nhóm có quyền sử dụng.
2. Mỗi lần chạy, ghi mã phiên, cấu hình ngưỡng, điều kiện ánh sáng và loại đầu vào.
3. Ghi trạng thái AI dự đoán vào cột predicted_status; trạng thái tham chiếu do người đánh giá gán vào ground_truth_status.
4. Điền các chỉ số và thời gian phản hồi nếu có log đo được. Để trống nếu không đo.
5. Tính confusion matrix và precision/recall/F1 từ các dòng có cả nhãn tham chiếu và dự đoán.

## Lưu ý

- Không dùng các kịch bản CSV làm bằng chứng rằng hệ thống đã đạt độ chính xác nhất định.
- Ngưỡng trong code có thể thay đổi qua biến môi trường; phải ghi lại cấu hình thực tế của từng lần thử.
- Khi không có khuôn mặt, code trả về NO_FACE. Khi có khuôn mặt, nhánh ưu tiên DROWSY trước DISTRACTED, sau đó mới là NORMAL.
- Kết quả phụ thuộc camera, ánh sáng, góc mặt và chất lượng frame.
