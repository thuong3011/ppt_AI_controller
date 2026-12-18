Markdown
# PowerPoint AI Controller: Smart PowerPoint Controller 🖐️🖥️

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![PyTorch](https://img.shields.io/badge/PyTorch-Deep%20Learning-ee4c2c)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Computer%20Vision-00A67E)
![OpenCV](https://img.shields.io/badge/OpenCV-Image%20Processing-5C3EE8)

Hệ thống điều khiển bài thuyết trình PowerPoint hoàn toàn bằng cử chỉ tay không chạm, ứng dụng Computer Vision (MediaPipe) và Deep Learning (Mạng nơ-ron tích chập 1D CNN). Dự án tập trung vào tính mượt mà, độ phản hồi thời gian thực và khả năng chống nhiễu cao.

## 🚀 Tính Năng Nổi Bật

*   **Nhận Diện Real-time:** Phân loại 7 cử chỉ tay khác nhau với độ trễ cực thấp bằng mô hình 1D CNN nhẹ.
*   **Điều Khiển Laser Pointer:** Biến ngón tay trỏ thành con trỏ laser lơ lửng trên slide, áp dụng thuật toán làm mượt *Exponential Moving Average (EMA)*.
*   **Phòng Vệ 2 Lớp (Two-Layer Defense):** Kết hợp giữa ngưỡng tự tin Softmax (>75%) và luật hình học (Heuristics Override) để triệt tiêu hoàn toàn lỗi nhận diện chéo (ví dụ: nhầm lẫn góc chiếu giữa `Pointer` và `Zoom`).
*   **Ổn Định Tín Hiệu (Majority Vote):** Áp dụng hàng đợi đệm (Buffer size = 5) lấy biểu quyết số đông để tránh hiện tượng nhấp nháy nhãn do camera mất nét.
*   **Debounce & Hold-to-Confirm:** Yêu cầu giữ cử chỉ trong 0.7s để kích hoạt lệnh chuyển slide, chống lại các hành động lướt tay vô tình.
*   **Thu/Phóng Slide Thông Minh:** Zoom tại vị trí trỏ chuột và có thời gian nghỉ (Cooldown) để không bị mất kiểm soát.

## 🧠 Kiến Trúc Hệ Thống (Pipeline)

1. **Trích xuất đặc trưng (Feature Extraction):** MediaPipe trích xuất tọa độ 3D của 21 khớp xương bàn tay ($21 \times 3 = 63$ chiều).
2. **Chuẩn hóa (Normalization):** Dời gốc tọa độ về cổ tay và đồng nhất tỷ lệ dựa trên khoảng cách mốc (Cổ tay - Gốc ngón giữa) để loại bỏ sai số do tay xa/gần camera.
3. **Phân loại (Inference):** Dữ liệu được đưa qua mô hình 1D PyTorch để phân loại thành 7 trạng thái.
4. **Hậu xử lý (Post-processing):** Majority Vote, Heuristics Override và Debounce Logic.
5. **Thực thi (Action):** `pyautogui` và `win32com` giao tiếp với Windows/PowerPoint để điều khiển.

## 🗂️ Danh Sách Cử Chỉ (Gesture Mapping)

| ID | Nhãn (Label) | Hành Động | Cử Chỉ Của Tay                |
|:---:|:---|:---|:------------------------------|
| 0 | `Next` | Chuyển slide tiếp theo | Tay nghiêng sang phải         |
| 1 | `Prev` | Quay lại slide trước | Tay nghiêng sang trái         |
| 2 | `Stop` | Dừng trình chiếu | Nắm tay lại                   |
| 3 | `Neutral` | Không làm gì / Ngắt lệnh | Tay thả lỏng tự nhiên         |
| 4 | `Pointer` | Bật tia Laser di chuyển chuột | Chỉ một ngón trỏ              |
| 5 | `Zoom_In` | Phóng to slide | Mở rộng ngón cái và ngón trỏ  |
| 6 | `Zoom_Out`| Thu nhỏ slide | Chụm ngón cái và ngón trỏ lại |


