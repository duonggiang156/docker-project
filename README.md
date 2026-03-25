### Bước 1: Build và Khởi động
- Chạy lệnh sau để Docker đóng gói image và tạo container:
        `docker-compose up --build -d`

### Bước 2: Kiểm tra trạng thái
- Chạy lệnh: `docker ps` . Nếu STATUS hiển thị là UP thì là container đang chạy

### Bước 3: Tương tác (Attach)
- chạy lệnh này trước: `chcp 65001`
- Chạy lệnh: `docker attach chatbot_pro_vip`
Lưu ý quan trọng: Để thoát ra mà không làm container bị dừng, hãy nhấn tổ hợp phím: Ctrl + P rồi đến Ctrl + Q. Nếu bạn nhấn Ctrl + C, container sẽ bị tắt luôn (vì process chính là Python bị kill).

