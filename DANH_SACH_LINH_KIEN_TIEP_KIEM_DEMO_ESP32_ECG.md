# BOM tiết kiệm để demo chính xác ESP32 TinyML ECG

## Phạm vi đã chốt

BOM này bám đúng sketch hiện có tại:

`esp32_deployment/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino`

Sketch hiện tại có hai chức năng chạy được:

1. `RUN_MODE 0`: tự kiểm tra model bằng dữ liệu ECG mẫu và xuất 3 đường lên Serial Plotter.
2. `RUN_MODE 1`: đọc tín hiệu thật từ AD8232, kiểm tra tuột điện cực, gom 512 mẫu, chạy DW-CNN và xuất tín hiệu thô/đã khử nhiễu qua USB Serial.

Sketch hiện tại **chưa có mã điều khiển OLED, MicroSD, buzzer, LED, nút nhấn hoặc pin**. Vì vậy không mua các phần đó trong gói demo tiết kiệm này.

## 1. Gói tối thiểu cần mua

| STT | Linh kiện | Quy cách phải chọn | Số lượng mua | Bắt buộc |
|---:|---|---|---:|:---:|
| 1 | ESP32 DevKit V1 | ESP32-WROOM-32, Flash tối thiểu 4 MB, USB-UART CP2102 hoặc CH340, chọn được board `ESP32 Dev Module` | 1 | Có |
| 2 | Module ECG AD8232 | Module có `OUTPUT`, `LO+`, `LO-`, `3.3V`, `GND`, jack điện cực 3.5 mm | 1 | Có |
| 3 | Cáp điện cực ECG | Cáp 3 cực, jack 3.5 mm, đầu bấm Snap tương thích điện cực ECG | 1 bộ | Có |
| 4 | Điện cực ECG Ag/AgCl | Điện cực gel dùng một lần, đầu bấm Snap 4 mm | 10 miếng | Có |
| 5 | Breadboard | Loại 400 hoặc 830 lỗ, chất lượng vừa phải | 1 | Khuyến nghị |
| 6 | Dây jumper Dupont | Bộ đực-đực, đực-cái, cái-cái; bước 2.54 mm | 1 bộ | Có |
| 7 | Cáp USB truyền dữ liệu | Đúng đầu nối ESP32; Micro-USB hoặc USB-C tùy bo, không phải cáp chỉ sạc | 1 | Có |

### Vì sao không cần mua thêm

- Không cần PCB custom, file Gerber hay đặt nhà máy in mạch.
- Không cần bo FR4 để demo; breadboard đủ cho cấu hình này.
- Không cần nguồn rời, TP4056, pin Li-Po hoặc AMS1117; cấp nguồn và nạp code qua USB.
- Không cần module ADC; ESP32 đã dùng ADC1 tại GPIO34.
- Không cần OLED, MicroSD, buzzer, SS8050, 1N4148, nút nhấn, LED và các tụ/điện trở phụ vì sketch hiện tại không sử dụng chúng.
- Không cần mua thêm module TensorFlow; chỉ cần cài thư viện/phần mềm trên máy tính.

## 2. Số lượng dự phòng hợp lý

Nếu muốn có một bộ dự phòng nhưng vẫn tiết kiệm, chỉ thêm:

| Linh kiện dự phòng | Số lượng thêm | Lý do |
|---|---:|---|
| ESP32 DevKit V1 | 1 | Có thể hỏng do đấu nhầm nguồn hoặc lỗi cổng USB |
| AD8232 | 1 | Module analog nhạy, khó sửa khi hỏng |
| Cáp điện cực | 1 bộ | Dây/jack dễ tiếp xúc chập chờn |
| Cáp USB data | 1 | Cáp hỏng thường gây nhầm là lỗi firmware |
| Điện cực Ag/AgCl | Mua túi 25 hoặc 50 miếng | Mỗi lần đo dùng 3 miếng, điện cực là vật tư dùng một lần |

Không cần mua dự phòng cho breadboard và dây jumper nếu mua bộ đầy đủ.

## 3. Đấu nối đúng với sketch hiện tại

| AD8232 | ESP32 |
|---|---|
| `OUTPUT` | GPIO34 / ADC1_CH6 |
| `LO+` | GPIO2 |
| `LO-` | GPIO4 |
| `3.3V` | 3V3 |
| `GND` | GND |

Chỉ cấp AD8232 bằng **3.3 V**. Không đưa tín hiệu OUTPUT vào 5 V và không đưa 5 V vào chân 3V3 của ESP32.

GPIO34 là chân input-only, phù hợp làm ADC. Không dùng GPIO34 để cấp nguồn hoặc làm output.

## 4. Cách demo đầy đủ bằng phần cứng tối thiểu

### Demo A: self-test model, không cần đeo điện cực

1. Chọn board `ESP32 Dev Module`.
2. Chọn partition `Huge APP (3MB No OTA/1MB SPIFFS)`.
3. Để `#define RUN_MODE 0`.
4. Nạp sketch qua USB.
5. Mở Serial Monitor hoặc Serial Plotter ở `115200 baud`.
6. Quan sát thời gian suy luận và ba đường: dữ liệu nhiễu, dữ liệu sau khử nhiễu, ground truth.

Demo này kiểm tra ESP32, Flash, Tensor Arena, model và TensorFlow Lite Micro.

### Demo B: đo ECG thật

1. Tắt nguồn USB trước khi đấu dây.
2. Đấu AD8232 theo bảng pinout ở trên.
3. Để `#define RUN_MODE 1`, sau đó nạp lại sketch.
4. Dán 3 điện cực theo hướng dẫn của bộ cáp AD8232; không dùng điện cực khô.
5. Mở Serial Plotter ở `115200 baud`.
6. Giữ người đo ngồi yên, quan sát dữ liệu sau khi đủ 512 mẫu, khoảng 1.42 giây.
7. Nếu thấy `LEAD_OFF`, kiểm tra điện cực, cáp và hai chân `LO+`, `LO-`.

Đây là mức demo đầy đủ mà sketch hiện tại thực sự hỗ trợ: thu ECG, phát hiện tuột điện cực, gom cửa sổ 512 mẫu, suy luận khử nhiễu và xuất tín hiệu qua Serial.

## 5. Gói mở rộng chỉ mua sau khi sửa firmware

Chỉ mua các món dưới đây nếu muốn phát triển bản thiết bị hoàn thiện và chấp nhận viết thêm firmware:

- OLED SSD1306 I2C 0.96 inch.
- Module MicroSD SPI và thẻ microSD.
- Buzzer thụ động, transistor SS8050, điện trở base 1 kOhm và diode 1N4148.
- Nút nhấn, LED và điện trở LED.
- Pin Li-Po 3.7 V, module TP4056 có bảo vệ và mạch nguồn phù hợp.
- Vỏ hộp và PCB đục lỗ FR4 sau khi mạch breadboard đã chạy ổn định.

Các món này **không thể tự hoạt động chỉ bằng sketch hiện tại**. Muốn dùng chúng phải bổ sung thư viện, mã khởi tạo, xử lý lỗi và kiểm thử pinout tương ứng.

## 6. Cảnh báo kỹ thuật quan trọng

- Không dùng nhầm pin `GPIO4/GPIO15` của bản firmware trong nhật ký khi đang chạy sketch hiện tại; sketch hiện tại dùng `GPIO2` cho `LO+` và `GPIO4` cho `LO-`.
- Không cấp nguồn pin Li-Po trực tiếp vào chân `3V3`.
- Không dùng người làm đối tượng đo khi đang cắm USB vào máy tính nếu hệ thống chưa được thiết kế/cách ly an toàn theo chuẩn thiết bị y tế. Trước mắt nên demo bằng self-test; khi đo người thật cần đánh giá an toàn điện và nguồn cách ly đúng quy định.
- AD8232 chỉ là front-end đo tín hiệu ECG phục vụ nghiên cứu/demo, không phải thiết bị chẩn đoán y tế.
- Đã kiểm tra trực tiếp file `.tflite`: model hiện tại có input/output `Float32`, shape `[1, 512, 1]`, và RMSE mẫu kiểm chứng khoảng `0.179348`. Firmware đã được sửa để kiểm tra shape/type lúc khởi động, dùng đúng đường dữ liệu `Float32`, đồng thời vẫn hỗ trợ `Int8` nếu sau này thay model có scale hợp lệ.
