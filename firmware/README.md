# HƯỚNG DẪN TRIỂN KHAI MÔ HÌNH DW-CNN XUỐNG ESP32 (TINYML)

Thư mục này chứa toàn bộ các file đã được xử lý trên phần mềm, sẵn sàng nạp xuống ESP32.

---

## 1. CÁC FILE ĐÃ TẠO SẴN

| Tên File | Vai trò |
| :--- | :--- |
| `models/dw_cnn_256_int8.tflite` | Mô hình DW-CNN cửa sổ 256 mẫu lượng tử hóa INT8. |
| `models/dw_cnn_512_int8.tflite` | Mô hình DW-CNN cửa sổ 512 mẫu lượng tử hóa INT8 (Dung lượng: **445 KB**). |
| `export_model_for_esp32.py` | Script Python tự động nén, lượng tử hóa và xuất mã nguồn C. |
| `verify_cascade_pipeline.py` | Script kiểm định offline chuỗi Anti-Clip (Hermite) -> IIR -> DW-CNN INT8. |
| `plot_ecg_serial.py` | Script thu nhận, vẽ sóng ECG realtime và xuất báo cáo qua USB UART. |
| `tflite_verification.png` | Biểu đồ đối chứng sóng ECG: Input Nhiễu vs Denoised vs Ground Truth. |
| `captures/` | Các bản ghi đo thực tế (`ecg_capture_256x6/`, `ecg_capture_cascade/`, `ecg_run_30min/`). |
| `wiring_diagrams/` | Sơ đồ nối dây mạch ESP32 + AD8232 (`.drawio`, `.svg`, `.png`). |
| `esp32_ecg_dwcnn/` | **Thư mục Arduino Sketch hoàn chỉnh để nạp lên ESP32**, gồm: |
| ├── `esp32_ecg_dwcnn.ino` | Mã nguồn C++ Arduino (hỗ trợ cả Self-Test và Live Sensor). |
| ├── `conv_esp32_mac16.{h,cpp}` | Kernel tích chập tối ưu Xtensa LX6 MAC16 và đa nhân FreeRTOS. |
| ├── `model_data.h` | Mảng byte trọng số mô hình lưu trong Flash (`.rodata`). |
| └── `sample_ecg_data.h` | Mẫu dữ liệu thử nghiệm trích xuất từ tập MIT-BIH. |

---

## 2. KẾT QUẢ ĐO ĐẠC TRÊN PHẦN MỀM (BENCHMARK)

* **Số tham số:** 399,361 params.
* **Kích thước bộ weights INT8:** **445.66 KB** (Vừa khít bộ nhớ Flash 4MB của ESP32).
* **Bộ nhớ RAM tính toán (Tensor Arena):** **180 KB** (Vừa vặn trong 320 KB SRAM của ESP32).
* **Hiệu năng khử nhiễu (Test trên 1 cửa sổ 512 mẫu):**
  * SNR Tín hiệu nhiễu đầu vào: `-4.10 dB` (RMSE = 0.5784)
  * SNR Tín hiệu đã khử nhiễu TFLite: `+6.07 dB` (RMSE = 0.1793)
  * **Mức cải thiện chất lượng tín hiệu: +10.17 dB!**

---

## 3. CÁC BƯỚC NẠP LÊN ESP32 (KHI BẠN CÓ PHẦN CỨNG)

### Bước 1: Cài đặt Arduino IDE & Board ESP32
1. Mở Arduino IDE -> **File** -> **Preferences**.
2. Tại mục *Additional boards manager URLs*, dán đường dẫn sau:
   `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
3. Vào **Tools** -> **Board** -> **Boards Manager**, tìm kiếm `esp32` và bấm **Install**.

### Bước 2: Cài đặt thư viện TensorFlow Lite
1. Vào **Sketch** -> **Include Library** -> **Manage Libraries**.
2. Tìm kiếm và cài đặt một trong hai thư viện sau:
   * `EloquentTinyML` (Khuyên dùng, rất dễ dùng cho ESP32).
   * Hoặc `TensorFlowLite_ESP32` (by Tanmoy Mukherjee).

### Bước 3: Mở Sketch và Cấu hình bộ nhớ
1. Mở file `firmware/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino` bằng Arduino IDE.
2. Cắm cáp USB kết nối ESP32 vào máy tính.
3. Thiết lập các thông số trong menu **Tools**:
   * **Board:** `ESP32 Dev Module` (hoặc tên bo mạch ESP32 của bạn).
   * **Partition Scheme:** Chọn **`Huge APP (3MB No OTA/1MB SPIFFS)`** *(BẮT BUỘC để Flash chứa đủ mô hình!)*.
   * **Upload Speed:** `921600` (hoặc `115200`).
   * **Port:** Chọn đúng cổng COM của ESP32 (ví dụ: `/dev/ttyUSB0` trên Linux hoặc `COM3` trên Windows).

### Bước 4: Nạp code và xem kết quả
1. Bấm nút **Upload** (mũi tên trỏ sang phải).
2. Khi nạp xong, mở **Tools** -> **Serial Monitor** (chọn tốc độ **115200 baud**) để xem log thời gian suy luận.
3. Mở **Tools** -> **Serial Plotter** để ngắm 3 đường sóng ECG (Sóng nhiễu, Sóng đã lọc, Sóng gốc) được vẽ trực tiếp từ chip ESP32!
