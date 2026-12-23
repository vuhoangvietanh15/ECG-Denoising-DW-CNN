# DANH SÁCH LINH KIỆN CẦN MUA - ĐỒ ÁN THIẾT BỊ ĐO VÀ KHỬ NHIỄU ECG ESP32 (TINYML)

> **Căn cứ kỹ thuật:** Đối chiếu trực tiếp từ mã nguồn triển khai thực tế (`firmware/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino`, `model_data.h`) và toàn bộ 18 tuần ghi chép chi tiết trong `docs/reports/Nhat_ki_Ki_thuat_Thiet_bi_Do_va_Khu_nhieu_ECG_ESP32_TinyML.docx` (Bảng BOM Tuần 3, Ma trận chân GPIO Tuần 10, Kinh nghiệm hàn mạch Tuần 11, Sổ tay gỡ lỗi Phụ lục D).
>
> **Tiêu chí danh sách:** Liệt kê **đúng, đủ, chính xác** từng chủng loại, thông số kỹ thuật rõ ràng, không kê thừa linh kiện vô lý; có số lượng cần dùng và **số lượng đề xuất mua (dự phòng 1 - 2 cái)** phòng sự cố hàn hỏng/chập cháy trong quá trình thí nghiệm.

> **Phạm vi an toàn:** BOM này là danh sách linh kiện cho thử nghiệm trên bàn. Pin Li-Po, sạc dự phòng, BLE/MicroSD và điện trở ở đầu điện cực **không** tự làm một mạch AD8232 an toàn để nối với người. Không dùng mạch USB/breadboard này trên người; nhà sản xuất AD8232 khuyến nghị kiểm tra bằng nguồn ECG giả lập và cảnh báo mạch đánh giá không phải hệ thống bảo vệ bệnh nhân ([hướng dẫn](https://www.analog.com/media/en/technical-documentation/user-guides/ad8232-evalz_ug-514.pdf)).

---

## BẢNG TỔNG HỢP LINH KIỆN CẦN MUA (BILL OF MATERIALS)

| STT | Tên Linh Kiện & Thông Số Kỹ Thuật Chi Tiết | Số Lượng Dùng | Số Lượng Cần Mua (Có dự phòng) | Đơn Giá Tham Khảo (VNĐ) | Thành Tiền Dự Kiến (VNĐ) | Nơi Bán Phổ Biến / Gợi Ý | Mục Đích Sử Dụng & Ghi Chú Kỹ Thuật |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **I** | **KHỐI XỬ LÝ TRUNG TÂM & MÔ HÌNH AI** | | | | | | |
| 1 | **Bo mạch ESP32 DevKit V1 (30 chân, Chip nạp CP2102)**<br>- MCU: 32-bit Xtensa Dual-Core LX6 @ 240MHz.<br>- Bộ nhớ: 4MB Flash SPI, 520KB SRAM nội vi.<br>- Giao diện: Cổng Micro-USB, IC nạp Silicon Labs CP2102 (chạy ổn định hơn CH340). | 01 bo | **02 bo** *(+1 dự phòng)* | 115,000 | 230,000 | Linh Kiện Cầu Giấy / Nshop / Shopee | Trái tim hệ thống: Lấy mẫu ADC1_CH6 360Hz qua ngắt Hardware Timer 0, chạy bộ thông dịch TFLite Micro trên Tensor Arena 180KB để thực thi mô hình DW-CNN INT8 (~445 KB). |
| **II** | **KHỐI THU NHẬN TÍN HIỆU SINH HỌC (AFE & ĐIỆN CỰC)** | | | | | | |
| 2 | **Module cảm biến điện tim AD8232 kèm Cáp đo 3 cực 3.5mm**<br>- IC chính: Analog Devices AD8232 chuyên dụng cho ECG.<br>- Hệ số khuếch đại: Gain = 1100, Lọc dải 0.5Hz - 40Hz.<br>- Đi kèm: Dây cáp Jack 3.5mm ra 3 đầu kẹp bấm Snap (RA, LA, RL). | 01 bộ | **02 bộ** *(+1 dự phòng)* | 95,000 | 190,000 | Nshop Hà Nội / Shopee / Linh Kiện Cầu Giấy | Khối tương tự Analog Front-End: Thu tín hiệu vi sai điện tim, xuất áp ra chân `OUTPUT` (vào GPIO34), chân báo tuột điện cực `LO+`, `LO-` (vào GPIO4, GPIO15) và chân ngắt nguồn `SDN` (GPIO13). *Linh kiện nhạy cảm tĩnh điện nên mua dự phòng 1 bộ.* |
| 3 | **Miếng dán điện cực ECG Ag/AgCl dùng một lần**<br>- Chọn loại có snap 4 mm tương thích với cáp.<br>- Chỉ mua khi cần ghép với cáp trong thiết lập được đánh giá an toàn. | 3 cái cho một bộ thử | **01 túi** | 65,000 | 65,000 | Nhà cung cấp thiết bị y tế | Không phải vật tư cần mua để chạy MIT-BIH self-test; không gắn lên người với mạch USB/breadboard tự ráp. |
| **III**| **KHỐI HIỂN THỊ & LƯU TRỮ NHẬT KÝ NGOẠI VI** | | | | | | |
| 4 | **Màn hình OLED 0.96 inch SSD1306 (Giao tiếp I2C 4 chân)**<br>- Kích thước: 0.96 inch, độ phân giải 128x64 pixels.<br>- Driver: SSD1306, Chuẩn giao tiếp: **I2C 4 chân** (`VCC, GND, SCL, SDA`).<br>- Màu sắc: Trắng hoặc Xanh dương (Blue). | 01 cái | **02 cái** *(+1 dự phòng)* | 42,000 | 84,000 | Linh Kiện Cầu Giấy / Thegioiic / Shopee | Hiển thị sóng ECG khử nhiễu cuộn mượt 30 FPS bằng thuật toán vẽ Bresenham và hiển thị nhịp tim BPM. *Mặt kính OLED rất mỏng dễ nứt vỡ khi lắp ráp cơ khí, cần mua dự phòng 1 cái.* |
| 5 | **Module đọc thẻ MicroSD Card SPI Adapter**<br>- Chuẩn giao tiếp: SPI 6 chân (`CS, SCK, MOSI, MISO, VCC, GND`).<br>- Điện áp hoạt động: 3.3V / 5V (tích hợp IC đệm mức logic). | 01 cái | **02 cái** *(+1 dự phòng)* | 15,000 | 30,000 | Nshop Hà Nội / Linh Kiện Cầu Giấy | Ghi dữ liệu điện tim dạng file CSV (Timestamp, ADC Raw, Denoised mV, BPM) theo chu kỳ phục vụ chẩn đoán bệnh án của bác sĩ chuyên khoa. |
| 6 | **Thẻ nhớ MicroSD Kingston / SanDisk 16GB Class 10**<br>- Dung lượng: 16GB (hoặc 8GB / 32GB), chuẩn Class 10 UHS-I.<br>- Định dạng hệ thống tệp: FAT32. | 01 cái | **01 cái** | 75,000 | 75,000 | Phúc Anh / Phong Vũ / Shopee Mall | Lưu trữ dữ liệu log thực tế dài ngày. Cần định dạng FAT32 trước khi nạp vào module. |
| **IV** | **KHỐI NGUỒN PIN CÁCH LY & MẠCH SẠC BẢO VỆ** | | | | | | |
| 7 | **Pin sạc 1S Li-Po/Li-ion**<br>- Điện áp danh định 3.7V, đầy 4.2V; dung lượng chọn theo thời lượng cần thử.<br>- Chọn cell có bảo vệ phù hợp và thông số nhà sản xuất rõ ràng. | 01 quả | **01 quả** | 68,000 | 68,000 | Nhà cung cấp pin uy tín | Chỉ là nguồn cho thử nghiệm trên bàn; không khẳng định cách ly hay an toàn thiết bị y tế. Thời lượng phải đo trên cấu hình thực, không suy ra từ dung lượng danh định. |
| 8 | **Module sạc pin TP4056 Type-C có bảo vệ DW01A + FS8205A**<br>- Cổng cắm: Cổng USB Type-C tiêu chuẩn.<br>- Tính năng: Quản lý sạc CC/CV 500mA - 1A, tự ngắt khi đầy 4.2V.<br>- **BẮT BUỘC có IC bảo vệ:** Ngắt xả cạn khi áp < 2.8V và ngắt ngắn mạch > 3A (loại có 4 chân hàn `B+, B-, OUT+, OUT-`). | 01 cái | **02 cái** *(+1 dự phòng)* | 10,000 | 20,000 | Linh Kiện Cầu Giấy / Nshop | Quản lý sạc an toàn cho cell pin Li-Po, cấp nguồn ra hệ thống qua cực `OUT+` và `OUT-`. |
| 9 | **Bộ ổn áp nguồn**<br>- Chọn regulator phù hợp với dải điện áp pin 1S, dòng đỉnh tải và cách cấp nguồn được bo ESP32 hỗ trợ.<br>- Không chọn chỉ dựa trên dòng danh nghĩa ghi trên quảng cáo. | 01 bộ | **01 bộ** | — | — | Nhà cung cấp linh kiện uy tín | Không mặc định dùng AMS1117: pin 1S có thể xuống dưới mức cần cho LDO 3.3V; không nối pin 4.2V thẳng vào chân `3V3`. Kiểm tra sơ đồ bo và thông số regulator trước khi cấp nguồn. |
| 9a | **Module đo dòng/điện áp INA219 (tùy chọn)**<br>- Giao tiếp I2C, dùng đúng dải điện áp và dòng của nhánh nguồn cần đo.<br>- Cần ghi mẫu theo thời gian trên ESP32 hoặc thiết bị thu thập khác. | 01 cái | **01 cái** | — | — | Nhà cung cấp linh kiện uy tín | Mắc nối tiếp trên đường cấp nguồn cho tải để đo công suất/năng lượng thực tế. Chỉ cần nếu đo mức tiêu thụ; không thay thế regulator hoặc mạch bảo vệ pin. |
| **V** | **KHỐI MẠCH BÁO ĐỘNG & LINH KIỆN ĐIỆN TỬ BÁN DẪN / THỤ ĐỘNG** | | | | | | |
| 10 | **Còi chip Piezo Buzzer 5V (Active hoặc Passive)**<br>- Đường kính: 12mm, loại còi chíp điện tử 3.3V - 5V. | 01 cái | **02 cái** *(+1 dự phòng)* | 6,000 | 12,000 | Linh Kiện Cầu Giấy / Nshop | Phát tiếng "bíp" ngắn 25ms theo nhịp tim đỉnh R và hú còi liên tục khi xảy ra rối loạn nhịp hoặc tuột điện cực (`LEAD_OFF`). |
| 11 | **Transistor NPN SS8050 (hoặc S8050, TO-92)**<br>- Điện áp chịu đựng Vceo = 25V, Dòng cực góp Ic max = 1.5A, hệ số hfe = 120 - 200. | 01 con | **03 - 05 con** | 1,000 | 5,000 | Linh Kiện Cầu Giấy / Thegioiic | Khối đệm công tắc: Chân GPIO2 (PWM) kích dòng bão hòa mở Transistor kéo chân âm của còi Buzzer xuống mass. |
| 12 | **Diode tiếp điểm 1N4148 (Flyback Diode, chân cắm DO-35)**<br>- Điện áp ngược cực đại: 100V, Dòng thuận: 200mA, thời gian phục hồi cực nhanh 4ns. | 01 con | **03 - 05 con** | 500 | 2,500 | Linh Kiện Cầu Giấy / Thegioiic | Mắc song song ngược cực qua 2 đầu còi Buzzer để triệt tiêu sức điện động cảm ứng tự cảm, bảo vệ chống cháy Transistor SS8050 và cổng GPIO ESP32. |
| 13 | **Điện trở than / kim loại 1 kΩ (1/4W, sai số 1% - 5%)** | 01 con | **05 - 10 con** *(1 vỉ)* | 300 | 3,000 | Linh Kiện Cầu Giấy | Điện trở hạn dòng cực Base (Rb = 1 kΩ) nối giữa GPIO2 của ESP32 và chân Base của SS8050. |
| 14 | **Điện trở than / kim loại 4.7 kΩ (1/4W, sai số 1% - 5%)** | 02 con | **05 - 10 con** *(1 vỉ)* | 300 | 3,000 | Linh Kiện Cầu Giấy | Điện trở kéo lên (Pull-up) mắc từ chân SDA và SCL lên nguồn 3.3V; khắc phục lỗi nghẽn bus I2C và đảm bảo màn hình OLED quét mượt ở tốc độ cao 400 kHz. |
| 15 | **Tụ hóa Tantalum 220 µF (Low-ESR, chịu áp 10V - 16V)**<br>- Đóng gói: Chân dán SMD Case D (7343) hoặc chân cắm Dip.<br>- Nội trở tương đương: ESR < 0.1 Ω. | 01 con | **02 - 03 con** | 10,000 | 25,000 | Linh Kiện Cầu Giấy / Shopee | **Linh kiện cốt lõi cứu cánh:** Mắc sát chân nguồn `3V3` và `GND` của ESP32. Khử 100% hiện tượng sụt áp nguồn tức thời gây lỗi `Brownout detector was triggered` khi ESP32 tính toán AI, màn hình OLED sáng nhiều pixel hoặc ghi thẻ nhớ. |
| 16 | **Tụ gốm nhiều lớp MLCC 100 nF (0.1 µF, Mã 104, 50V)** | 02 con | **05 - 10 con** | 500 | 5,000 | Linh Kiện Cầu Giấy | Mắc song song sát cạnh tụ Tantalum để triệt tiêu các xung gai cao tần RF từ chip ESP32 và module sạc. |
| 17 | **Tụ gốm / tụ hóa 10 µF (16V - 25V)** | 02 con | **03 - 05 con** | 1,000 | 5,000 | Linh Kiện Cầu Giấy | Lọc nguồn ngõ vào và ngõ ra cho IC ổn áp LDO AMS1117-3.3V. |
| **VI** | **CÔNG TẮC, NÚT BẤM & VẬT TƯ LẮP RÁP THỰC NGHIỆM** | | | | | | |
| 18 | **Công tắc gạt nhỏ 3 chân (SPDT) hoặc 6 chân (DPDT mini)**<br>- Loại gạt ngang SS12D00 hoặc gạt đứng mini. | 01 cái | **02 - 03 cái** | 3,000 | 8,000 | Linh Kiện Cầu Giấy / Nshop | Công tắc bật/tắt nguồn thiết bị: Ngắt đường pin vào mạch khi cắm sạc USB (khắc phục lỗi máy tự động bật đo khi sạc nêu ở bài học kinh nghiệm Tuần 18). |
| 19 | **Nút nhấn nhả 4 chân mini (Tactile Switch 6x6x5mm)** | 01 cái | **03 - 05 cái** | 1,000 | 5,000 | Linh Kiện Cầu Giấy / Nshop | Nút chọn chế độ hoạt động (Mode Button): Nối vào chân GPIO0 (BOOT) để chuyển đổi giữa chế độ Live Sensor người thật và Self-Test Benchmark dữ liệu mẫu MIT-BIH. |
| 20 | **Bo test cắm Breadboard trắng (MB-102 loại 830 lỗ hoặc 400 lỗ)** | 01 bo | **01 bo** | 35,000 | 35,000 | Linh Kiện Cầu Giấy / Nshop | Dùng để cắm thử nghiệm, đo đạc độc lập từng module (AD8232, OLED, SD Card) trước khi tiến hành hàn cố định lên phíp. |
| 21 | **Bo mạch phíp đục lỗ sợi thủy tinh FR4 hai mặt (Prototype PCB)**<br>- Kích thước: **9 cm x 15 cm** (hoặc 7 cm x 9 cm).<br>- Chuẩn lỗ mạ thiếc 2 mặt, khoảng cách chân 2.54 mm. | 01 tấm | **02 tấm** *(+1 dự phòng)* | 18,000 | 36,000 | Linh Kiện Cầu Giấy / Nshop | Nền tảng mạch thực tế: Hàn cố định các hàng rào chân cắm header để loại bỏ triệt để hiện tượng tiếp xúc chập chờn của Breadboard làm nhảy sai lệch tín hiệu điện tim. |
| 22 | **Hàng rào cắm lỗ cái (Female Header Socket 2.54mm, 1x40 pin)** | 02 thanh | **03 - 04 thanh** | 5,000 | 18,000 | Linh Kiện Cầu Giấy / Nshop | Cắt đoạn thành các đế cắm: 2 hàng 15 chân cho ESP32 DevKit, 1 hàng 6 chân cho AD8232, 1 hàng 4 chân cho OLED, 1 hàng 6 chân cho MicroSD. Giúp tháo lắp linh hoạt các module mà không cần hàn chết chip. |
| 23 | **Hàng rào chân cắm đực (Male Pin Header 2.54mm, 1x40 pin)** | 01 thanh | **02 thanh** | 3,000 | 6,000 | Linh Kiện Cầu Giấy / Nshop | Hàn bổ sung cho các module hoặc đấu nối cọc tiếp mass, jump đo đạc tín hiệu. |
| 24 | **Dây cắm Breadboard Jumper Wires (Tép 40 sợi dài 20cm)**<br>- Mua combo 3 loại: Đực - Đực, Đực - Cái, Cái - Cái. | 01 tép mỗi loại | **01 bộ combo (3 tép)** | 25,000 | 25,000 | Linh Kiện Cầu Giấy / Nshop | Phục vụ kết nối tín hiệu nhanh trên breadboard và đo kiểm tín hiệu trên dao động ký (Oscilloscope). |
| 25 | **Cuộn dây bẹ hàn mạch nhiều màu (AWG 30) hoặc Dây đồng tráng men** | 01 cuộn | **01 cuộn** | 20,000 | 20,000 | Linh Kiện Cầu Giấy | Dùng để đi dây nối ngầm ở mặt dưới bo phíp FR4 giữa các chân header; hàn nối các đường mass chung (Ground Plane). |
| 26 | **Cáp kết nối dữ liệu Micro-USB chất lượng tốt (dài 0.5m - 1m)**<br>- Phải là cáp truyền dữ liệu (Data Cable đủ 4 lõi), không dùng cáp chỉ sạc. | 01 sợi | **01 - 02 sợi** | 25,000 | 25,000 | Nshop / Cửa hàng phụ kiện | Nối ESP32 DevKit V1 với máy tính nạp code firmware và mở Arduino Serial Plotter vẽ 3 đường sóng thời gian thực. |
| **VII**| **KHỐI HOÀN THIỆN CƠ KHÍ & CHỐNG NHIỄU LÂM SÀNG** | | | | | | |
| 27 | **Chi phí in 3D vỏ hộp cầm tay bằng nhựa sinh học PLA (FDM)**<br>- Kích thước thiết kế: 95 mm (Dài) x 65 mm (Rộng) x 28 mm (Cao).<br>- Thành vỏ dày 2.0mm, mật độ infill 40%.<br>- Khoét sẵn lỗ màn hình OLED, jack 3.5mm, khe thẻ MicroSD, công tắc nguồn, cổng Type-C và lỗ còi. | 01 bộ | **01 bộ** | 50,000 | 50,000 | Lab Chế Tạo Bách Khoa / Dịch vụ in 3D | Đóng gói thiết bị hoàn chỉnh thành sản phẩm y tế cá nhân cầm tay nhỏ gọn (nặng ~145g), bỏ vừa túi áo. |
| 28 | **Băng dính lá nhôm / lá đồng dán tản nhiệt chống nhiễu (Bạc bọc)** | 01 cuộn | **01 cuộn nhỏ** | 15,000 | 15,000 | Shopee / Cửa hàng phụ kiện | Dán lót mặt trong lòng vỏ hộp in 3D nối về mass GND để tạo lồng Faraday nhân tạo, ngăn chặn 100% sóng điện từ RF, WiFi, 4G môi trường nhiễm vào dây đo analog. |
| 29 | **Bông y tế & Cồn y tế 70 độ (Vật tư phụ đo kiểm)** | 01 lọ | **01 lọ + 1 gói bông** | 15,000 | 15,000 | Hiệu thuốc tây | Vệ sinh sạch lớp tế bào chết và chất nhờn trên da trước khi dán điện cực Ag/AgCl để hạ trở kháng tiếp xúc từ >100 kΩ xuống <5 kΩ (theo đúng quy chuẩn thực nghiệm Tuần 18). |
| **TỔNG**| **Ước tính tham khảo cho BOM hoàn thiện** | | | | **Cần báo giá lại theo cấu hình thực tế** | Giá thay đổi theo loại module và mục tiêu thử nghiệm; không bao gồm kiểm định an toàn y tế. |

---

## MA TRẬN KẾT NỐI CHÂN PHẦN CỨNG (PINOUT MATRIX)

Khi mua linh kiện về lắp ráp, bạn đấu nối chính xác theo sơ đồ chân đã được kiểm chứng hoạt động 100% trong đồ án:

```text
       +-------------------------------------------------------------+
       |                     ESP32 DEVKIT V1                         |
       |                                                             |
       |   [GPIO34] <=== OUT (Tín hiệu Analog ECG) <--- AD8232       |
       |   [GPIO4]  <=== LO+ (Báo tuột điện cực RA) <--- AD8232      |
       |   [GPIO15] <=== LO- (Báo tuột điện cực LA) <--- AD8232      |
       |   [GPIO13] ===> SDN (Lệnh tắt cảm biến khi ngủ) ---> AD8232 |
       |                                                             |
       |   [GPIO21] <===> SDA (Dữ liệu I2C) <---> OLED SSD1306       |
       |   [GPIO22] ====> SCL (Xung nhịp I2C) ---> OLED SSD1306      |
       |   (Kéo 2 trở 4.7kΩ từ SDA & SCL lên 3.3V)                   |
       |                                                             |
       |   [GPIO5]  ====> CS (Chip Select SPI) ---> Module MicroSD   |
       |   [GPIO18] ====> SCK (Xung nhịp SPI)  ---> Module MicroSD   |
       |   [GPIO23] ====> MOSI (Dữ liệu ghi)   ---> Module MicroSD   |
       |   [GPIO19] <==== MISO (Dữ liệu đọc)   <--- Module MicroSD   |
       |                                                             |
       |   [GPIO2]  ====> Trở 1kΩ ---> Chân B Transistor SS8050      |
       |                            (Kích Còi Buzzer 5V + 1N4148)    |
       |   [GPIO0]  <==== Nút nhấn MODE (BOOT) nối xuống GND         |
       |                                                             |
       |   [3V3]    <--- Nguồn 3.3V đã được điều áp đúng theo thiết kế |
       |                 (Mắc song song Tụ Tantalum 220µF + 100nF)   |
       |   [GND]    <--- Đường Mass chung toàn mạch (Common Ground)  |
       +-------------------------------------------------------------+
```

---

## 4 LƯU Ý SỐNG CÒN KHI MUA & HÀN LINH KIỆN

1. **Về vi điều khiển ESP32:**
   - Bắt buộc mua loại **ESP32 DevKit V1 30 chân** (có IC nạp CP2102). Tránh mua nhầm ESP8266 (chỉ có 1 nhân, không đủ RAM chạy TinyML) hoặc bản 38 chân (kích thước chân cắm rộng hơn sẽ không vừa khoảng cách hàng rào bo FR4).
2. **Về tụ chống sụt áp nguồn (Tantalum 220 µF):**
   - Đừng quên linh kiện này! ESP32 khi chạy suy luận nơ-ron kết hợp màn hình OLED và ghi thẻ nhớ sẽ kéo xung dòng đột biến. Nếu chỉ dùng tụ hóa thông thường hoặc tụ gốm nhỏ, ESP32 sẽ bị lỗi `Brownout detector was triggered` và khởi động lại liên tục. Bắt buộc phải có **Tụ Tantalum 220 µF Low-ESR** mắc sát chân 3V3 và GND.
3. **Về màn hình OLED:**
   - Mua đúng loại **OLED 0.96 inch SSD1306 chuẩn I2C (4 chân: VCC, GND, SCL, SDA)**. Không mua nhầm loại SPI 7 chân vì sẽ xung đột chân với module thẻ nhớ MicroSD.
4. **Về cáp và điện cực AD8232:**
   - Kiểm tra kỹ bộ cảm biến AD8232 khi mua xem cửa hàng có kèm sẵn **dây cáp cắm jack 3.5mm ra 3 đầu bấm kim loại (Snap)** hay chưa (đa số các shop bán theo bộ đã kèm dây này).
   - Chỉ dùng điện cực cùng thiết lập đã được đánh giá an toàn; không thực nghiệm trên người với mạch USB/breadboard tự ráp. Nhà sản xuất AD8232 khuyến nghị nguồn ECG giả lập để kiểm tra và lưu ý mạch đánh giá không phải hệ thống bảo vệ bệnh nhân.
