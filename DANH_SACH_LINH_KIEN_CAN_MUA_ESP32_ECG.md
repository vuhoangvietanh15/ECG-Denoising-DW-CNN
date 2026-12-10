# Danh sách linh kiện cần mua cho ESP32 TinyML ECG

Ngày đối chiếu: 2026-10-27  
Nguồn: thư mục `esp32_deployment` và nhật ký `Nhat_ki_Ki_thuat_Thiet_bi_Do_va_Khu_nhieu_ECG_ESP32_TinyML.docx`.

## Mua theo cấu hình bạn đang có

Bạn đã có ESP32, module AD8232, breadboard và cáp USB. Với các món đó, **không cần mua thêm gì để chạy chế độ tự kiểm tra MIT-BIH**: sketch đã nhúng mẫu dữ liệu trong `sample_ecg_data.h` và xử lý trực tiếp trên ESP32. Chế độ này không đi qua đầu vào analog của AD8232.

| Mục tiêu | Cần bổ sung | Ghi chú |
|---|---|---|
| Tự kiểm tra firmware/model với MIT-BIH | Không cần linh kiện thêm | Dùng `RUN_MODE 0`; dữ liệu mẫu đã nằm trong sketch. |
| Kiểm tra đường analog AD8232 trên bàn | Bộ phát tín hiệu ECG giả lập có đầu ra analog phù hợp; dây jumper nếu thiếu | MIT-BIH là dữ liệu số, không thể tự phát tín hiệu điện vào AD8232. Không dùng điện cực trên người cho bước này. |
| Đo năng lượng thực tế trên nguồn pin | Module đo dòng/áp INA219 (hoặc đồng hồ đo công suất DC tương đương), dây nối và nguồn pin/regulator của cấu hình cần đo | Đặt cảm biến nối tiếp trên đường nguồn cấp cho tải; ghi điện áp và dòng theo thời gian để tính năng lượng. Đồng hồ USB inline chỉ đo cấu hình USB, không đại diện cho cấu hình pin. |
| Chạy thử bằng pin trên bàn | Pin 1S có mạch bảo vệ, bộ sạc đúng loại và regulator phù hợp với bo ESP32 | Không nối pin Li-Po trực tiếp vào chân `3V3`. TP4056 là bộ sạc, không phải bộ ổn áp hay hệ thống bảo vệ bệnh nhân. |
| Thử với điện cực trên người | Không có danh sách linh kiện rời nào tự làm cấu hình hiện tại an toàn | Cần thiết kế và đánh giá an toàn điện phù hợp trước. Chạy pin hoặc truyền BLE/MicroSD không chứng minh thiết bị an toàn. |

**Chưa cần mua** OLED, microSD, còi, vỏ hoặc mạch hàn cố định nếu mục tiêu trước mắt chỉ là kiểm tra model, tín hiệu analog và năng lượng.

> **An toàn:** Không nối điện cực với người trong khi ESP32/AD8232 đang nối USB với máy tính, máy hiện sóng, bộ sạc hoặc thiết bị nối lưới. Không coi laptop chạy pin, sạc dự phòng hay pin Li-Po là bằng chứng an toàn. Analog Devices khuyến nghị dùng nguồn ECG giả lập để đánh giá AD8232 và cảnh báo điện trở ở đầu điện cực không thay thế hệ thống bảo vệ; xem [hướng dẫn AD8232-EVALZ](https://www.analog.com/media/en/technical-documentation/user-guides/ad8232-evalz_ug-514.pdf).

## 1. BOM tham khảo cho hệ thống hoàn thiện (không phải danh sách tối thiểu hiện tại)

| STT | Tên linh kiện cần mua | Loại / thông số phải chọn | Số lượng nên mua | Ghi chú |
|---:|---|---|---:|---|
| 1 | Bo mạch phát triển ESP32 DevKit V1 | ESP32-WROOM-32, bản có USB-UART CP2102, Flash 4 MB, chọn được `ESP32 Dev Module` | **2 bo** | Một bo dùng, một bo dự phòng; Flash 4 MB là cần thiết vì model khoảng 445.66 KB và firmware yêu cầu phân vùng Huge APP. Không mua ESP32-C3/C6 thay thế nếu chưa sửa firmware. |
| 2 | Module đo ECG AD8232 | Module Analog Front-End AD8232, có chân `OUTPUT`, `LO+`, `LO-`, `SDN`, `3.3V`, `GND`, jack điện cực 3.5 mm | **2 module** | Một module dùng, một module dự phòng. |
| 3 | Cáp điện cực ECG 3 cực | Cáp có đầu jack 3.5 mm tương thích module AD8232, đầu còn lại dành cho điện cực Ag/AgCl | **2 bộ** | Mỗi module một cáp; không mua cáp 2 cực. |
| 4 | Điện cực ECG dùng một lần | Điện cực gel ướt Ag/AgCl dạng foam, loại dùng cho ECG, tương thích đầu bấm của cáp | **50 miếng** | Nhật ký chọn túi 50 miếng; mỗi lần đo cần 3 miếng. Không thay bằng điện cực kim loại khô nếu muốn tín hiệu ổn định. |
| 5 | Màn hình OLED | OLED đơn sắc 0.96 inch, 128x64, driver SSD1306, giao tiếp I2C, địa chỉ thường `0x3C`, nguồn 3.3 V | **2 module** | Một dùng, một dự phòng. Chọn loại đã có chân VCC/GND/SDA/SCL. |
| 6 | Module đọc thẻ nhớ | MicroSD card adapter/module giao tiếp SPI, tương thích mức logic 3.3 V | **1 module** | Dùng các chân CS, SCK, MOSI, MISO theo thiết kế. Không mua module chỉ hỗ trợ giao tiếp khác. |
| 7 | Thẻ nhớ microSD | 16 GB, format FAT32, thẻ tốc độ phổ thông chính hãng | **1 thẻ** | Dùng lưu dữ liệu ECG; có thể mua thêm 1 thẻ dự phòng nếu cần lưu dữ liệu dài ngày, nhưng không bắt buộc cho chạy TinyML. |
| 8 | Pin Li-Po/Lithium-polymer 1 cell | 3.7 V danh định, dung lượng khoảng 1200 mAh, loại có dây `+/-` | **1 pin** | Đúng loại 1S 3.7 V; không nối trực tiếp pin Li-Po vào chân 3V3. |
| 9 | Module sạc và bảo vệ pin | TP4056 có mạch bảo vệ DW01A, có ngõ `B+`, `B-`, `OUT+`, `OUT-`; chọn bản có bảo vệ quá sạc/quá xả/quá dòng | **2 module** | Một dùng, một dự phòng theo BOM nhật ký. |
| 10 | Mạch ổn áp nguồn | Chọn theo bo ESP32 cụ thể: regulator phù hợp với dải pin 1S và dòng đỉnh ESP32; hoặc cấp đúng điện áp vào chân `5V/VIN` theo tài liệu của bo | **1 module** | Không mặc định dùng AMS1117 từ pin 1S: điện áp pin giảm khi xả và LDO cần headroom. Không cấp pin 4.2 V trực tiếp vào `3V3`; xác minh sơ đồ nguồn và dòng đỉnh của bo trước khi mua. |
| 11 | Còi báo | Còi chip piezo thụ động, khoảng 5 V, dòng khoảng 30-50 mA | **2 cái** | Một dùng, một dự phòng; không chọn loại active buzzer nếu firmware cần phát âm bằng `tone()`. |
| 12 | Transistor kích còi | NPN SS8050, loại công suất nhỏ, chân B-C-E đúng theo datasheet nhà bán | **3 cái** | 1 cái dùng, 2 cái dự phòng; không nối còi trực tiếp vào GPIO ESP32. |
| 13 | Diode dập xung | 1N4148, diode tín hiệu nhanh dùng làm flyback cho nhánh còi | **3 cái** | 1 cái dùng, 2 cái dự phòng. |
| 14 | Điện trở hạn dòng base transistor | 1 kOhm, 1/4 W, loại cắm hoặc chân xuyên lỗ | **5 cái** | Mạch cần 1 cái; mua thêm để thay thế/thử nghiệm. |
| 15 | Điện trở kéo lên I2C | 4.7 kOhm, 1/4 W, 1% hoặc 5% | **4 cái** | Mạch cần 2 cái: một cho SDA và một cho SCL; 2 cái dự phòng. Chỉ cần mua nếu module OLED/đường bus chưa có pull-up tích hợp. |
| 16 | Tụ lọc nguồn hóa hoặc tantalum | 220 uF, điện áp định mức từ 6.3 V trở lên | **3 cái** | Một tụ gần đường nguồn/module phát xung; mua thêm 2 cái dự phòng. |
| 17 | Tụ chống nhiễu gốm | 100 nF (0.1 uF), loại X7R hoặc tương đương | **5 cái** | Dùng ghép với tụ 220 uF để lọc nguồn; số còn lại dự phòng. |
| 18 | LED báo trạng thái | LED 5 mm, màu tùy chọn, loại thường | **3 cái** | Chỉ cần nếu lắp LED ngoài theo thiết kế; ESP32 DevKit đã có LED nguồn và một số bản có LED báo nạp. |
| 19 | Điện trở cho LED | 220-330 Ohm, 1/4 W | **5 cái** | 1 cái cho LED báo trạng thái; mua thêm để thay đổi độ sáng/dự phòng. |
| 20 | Nút nhấn momentary | Nút nhấn thường hở, loại 6x6 mm hoặc tương đương, dùng với `INPUT_PULLUP` | **3 cái** | 1 cái dùng, 2 cái dự phòng. |
| 21 | Bo mạch thử hàn | PCB đục lỗ FR4 hai mặt, lỗ 2.54 mm, khoảng 9 x 15 cm | **1 bo** | Nhật ký chọn bo hàn cố định để tín hiệu ECG ổn định hơn breadboard. |
| 22 | Hàng chân cái | Female header 2.54 mm, loại phù hợp các chân ESP32 DevKit, AD8232, OLED và MicroSD | **1 bộ dài** | Cắt theo từng module; nên đủ để gắn tháo các module khỏi PCB. |
| 23 | Dây jumper | Dây Dupont đực-đực, đực-cái và cái-cái, bước 2.54 mm | **1 bộ** | Dùng thử mạch và nối các module trước khi hàn. |
| 24 | Cáp USB nạp ESP32 | Cáp đúng đầu nối của bo ESP32 mua được, thường USB-C hoặc Micro-USB tùy phiên bản, có dây data | **2 sợi** | Một sợi dùng, một sợi dự phòng; phải là cáp truyền dữ liệu, không chỉ sạc. |
| 25 | Cáp USB cấp 5 V cho TP4056 | Cáp đúng đầu vào USB của module TP4056, có dây data/nguồn phù hợp | **1 sợi** | Chọn đúng đầu Micro-USB hoặc USB-C theo module TP4056 đã mua. |

## 2. Nối dây quan trọng để mua đúng loại

Các kết nối theo nhật ký thiết kế hoàn thiện:

- AD8232 `OUTPUT` -> ESP32 GPIO34 / ADC1_CH6.
- AD8232 `LO+` -> GPIO4; `LO-` -> GPIO15.
- AD8232 `SDN` -> GPIO13 nếu dùng chức năng tắt cảm biến khi ngủ.
- OLED `SDA` -> GPIO21; `SCL` -> GPIO22; cấp 3.3 V và GND.
- MicroSD SPI: `CS` -> GPIO5, `SCK` -> GPIO18, `MOSI` -> GPIO23, `MISO` -> GPIO19.
- Còi: GPIO điều khiển -> điện trở 1 kOhm -> base SS8050; emitter -> GND; collector -> cực âm còi; cực dương còi -> nguồn; diode 1N4148 mắc song song ngược cực với còi.
- Tất cả module phải dùng chung GND.
- Đường I2C cần hai điện trở kéo lên 4.7 kOhm về 3.3 V nếu các module không tích hợp sẵn.

## 3. Những thứ không cần mua

- File model `dw_cnn_512_int8.tflite`, `model_data.h`, `sample_ecg_data.h` và sketch Arduino: đã có trong thư mục dự án.
- Dữ liệu MIT-BIH/NSTDB: chỉ cần cho mô phỏng và huấn luyện, không phải linh kiện phần cứng.
- Màn hình LCD, cảm biến nhịp tim khác, module Wi-Fi/Bluetooth rời, Arduino Uno/STM32: không được mã và thiết kế này yêu cầu.
- Oscilloscope, đồng hồ vạn năng và bộ nguồn phòng thí nghiệm: chỉ là thiết bị kiểm tra; không thuộc danh sách linh kiện tối thiểu để lắp máy.
- Arduino IDE, ESP32 Board Package và thư viện TensorFlow Lite Micro/EloquentTinyML: là phần mềm, không mua phần cứng.

## 4. Lưu ý về hai phiên bản firmware

Sketch hiện đang có trong `esp32_deployment/esp32_ecg_dwcnn/` chỉ khai báo và sử dụng AD8232 qua GPIO34, GPIO2 và GPIO4, đồng thời xuất kết quả qua USB Serial. Sketch đó **chưa** sử dụng OLED, MicroSD, pinout SDN, nút nhấn, LED hoặc mạch còi.

Vì vậy:

- Nếu chỉ chạy sketch hiện tại ở chế độ `LIVE SENSOR` để đọc mạch trên bàn, phần tối thiểu là ESP32, AD8232, cáp USB và dây nối. Để đưa tín hiệu vào AD8232, dùng nguồn ECG giả lập phù hợp; cáp điện cực và miếng dán không cần cho tự kiểm tra MIT-BIH.
- Nếu lắp đúng hệ thống hoàn thiện được mô tả trong nhật ký, cần mua toàn bộ các mục 1-25 ở trên.
- Không mua thêm một module ADC rời: ESP32 đã dùng ADC1 tại GPIO34.
- Không lấy GPIO2/GPIO4/GPIO15 theo các đoạn mô tả cũ một cách máy móc nếu đang dùng bản firmware khác; hãy kiểm tra lại pin define của sketch trước khi cấp nguồn. Đặc biệt, bản sketch hiện tại dùng GPIO2 cho `LO+`, GPIO4 cho `LO-`, còn nhật ký bản hoàn thiện dùng GPIO4/GPIO15 cho hai đường leads-off.

> Không dùng hướng dẫn này để đo trên người. Việc chạy bằng pin và truyền BLE/MicroSD không thay thế đánh giá cách ly, dòng rò và an toàn điện của thiết bị tiếp xúc cơ thể.
