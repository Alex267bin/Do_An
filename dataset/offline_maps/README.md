# Offline Maps data

## Trạng thái

Nhánh firmware hiện mô tả kiến trúc đọc map tiles từ MicroSD, nhưng repository chưa chứa bộ tile bản đồ offline hoàn chỉnh. File này là hướng dẫn chuẩn bị dữ liệu, không khẳng định chức năng bản đồ đã được kiểm thử hoàn tất.

## Dữ liệu cần chuẩn bị cho demo

- Một khu vực nhỏ, xác định rõ phạm vi.
- Bộ tile ảnh theo cấu trúc mà firmware map renderer hỗ trợ.
- Thông tin zoom level, hệ tọa độ/phép chiếu và quy tắc đặt tên tile.
- Nguồn dữ liệu, ngày tạo/tải và nội dung attribution.
- Một số tọa độ GPS kiểm thử; dùng tọa độ mô phỏng nếu chưa có GPS receiver và ghi rõ là mô phỏng.

## Quy trình

1. Chọn nguồn dữ liệu bản đồ có giấy phép cho phép mục đích sử dụng.
2. Chuẩn bị một khu vực demo nhỏ trên máy tính bằng công cụ phù hợp.
3. Xuất tile đúng định dạng và quy tắc đường dẫn mà firmware thực tế hỗ trợ.
4. Chép tile vào MicroSD; kiểm tra đọc file và hiển thị khi thiết bị không có Internet.
5. Kiểm tra trường hợp thiếu tile hoặc GPS chưa có fix; UI phải thể hiện trạng thái không khả dụng thay vì hiển thị dữ liệu cũ như vị trí hiện tại.
6. Ghi thông tin bộ dữ liệu vào README này trước khi bàn giao.

## Attribution và giấy phép

Nếu sử dụng OpenStreetMap, phải hiển thị attribution phù hợp và tuân thủ ODbL. Dữ liệu từ nhà cung cấp tile bên thứ ba có thể có điều khoản riêng; không mặc định rằng mọi tile nhìn thấy trên website đều được phép tải hàng loạt hoặc phân phối lại.

Tham khảo: https://www.openstreetmap.org/copyright

## GPS sample template

Điền dữ liệu đã được phép chia sẻ vào gps_samples_template.csv. Không đưa lịch sử vị trí cá nhân hoặc tọa độ nhà riêng lên repository công khai.
