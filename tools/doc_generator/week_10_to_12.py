# /home/vietanh/Downloads/ECG/doc_generator/week_10_to_12.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_10_to_12(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "downloaded_images"))

    # =========================================================================
    # TUẦN 10
    # =========================================================================
    add_heading_1(doc, "Tuần 10: 08/12/2025 - 14/12/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thiết kế sơ đồ nguyên lý phân tách Cấu hình Demo Lõi (USB + AD8232) và Cấu hình Mở rộng Tham chiếu")
    add_paragraph(doc, "Phân tích khối nguồn pin Li-Po + TP4056 + DW01A + AMS1117-3.3V cho nhánh mở rộng cầm tay")
    add_paragraph(doc, "Thiết kế đường đo AD8232 - ESP32 (GPIO34, GPIO2/LO+, GPIO4/LO-) và mạch đệm còi SS8050 mở rộng")
    add_paragraph(doc, "Xây dựng bảng ma trận phân bổ chân GPIO (Pinout Matrix) và lưu ý chân boot GPIO2")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 10", bold_prefix="")
    headers_w10 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w10 = [
        ["Thiết kế sơ đồ khối phân tách Cấu hình Demo Lõi và Mở rộng Tham chiếu", "Minh Quân", "Demo bàn test cấp nguồn USB qua AMS1117-3.3V của DevKit"],
        ["Xây dựng bảng ma trận GPIO cho AD8232 thực tế và ngoại vi mở rộng", "Việt Anh", "Chốt OUTPUT=GPIO34, LO+=GPIO2 (chú ý boot), LO-=GPIO4"],
        ["Thiết kế mạch kích còi Buzzer Transistor SS8050 và diode 1N4148 mở rộng", "Công Tài", "Tính điện trở phân cực Base Rb = 1 kΩ bảo vệ chân GPIO"],
        ["Thiết kế mạch lọc nguồn tụ Tantalum 220 µF song song MLCC 100 nF", "Anh Tú, Minh Quân", "Giảm sụt áp tức thời trên đường 3.3V khi tải xung đỉnh"],
        ["Rà soát toàn diện an toàn điện và tổng kết tuần 10", "Cả nhóm", "Tuyệt đối không dùng adapter 220V trực tiếp lên thân người đo"]
    ]
    add_table(doc, headers_w10, rows_w10, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Thiết kế sơ đồ nguyên lý mạch (Schematic) và phân bổ chân phần cứng")

    add_heading_3(doc, "1. Nguyên lý khối nguồn cho nhánh Demo Lõi và nhánh Mở rộng Pin Li-Po")
    # Embed figure: TP4056 module photo
    img_tp4056_w10 = os.path.join(downloaded_images_dir, "tp4056_module.jpg")
    add_figure(doc, img_tp4056_w10, "Hình 10.1: Bo mạch sạc pin Lithium TP4056 tích hợp bảo vệ DW01A (dùng cho cấu hình mở rộng chạy pin)", width_in_inches=4.8)

    add_paragraph(doc, "Trên bàn thử nghiệm hiện tại (Cấu hình Demo Thực nghiệm Lõi), bo ESP32 DevKit V1 nhận nguồn 5V từ cổng USB máy tính (hoặc laptop chạy pin để cách ly nhiễu lưới) đi qua IC ổn áp 3.3V trên bo mạch cấp cho cả ESP32 lẫn module AD8232, đồng thời truyền thẳng dữ liệu qua UART0 về phần mềm plot_ecg_serial.py.")
    add_paragraph(doc, "Khi nâng cấp sang Cấu hình Mở rộng Tham chiếu chạy pin độc lập ngoài hiện trường, sơ đồ nguồn áp dụng giải pháp cách ly hoàn toàn khỏi điện lưới bằng cell Li-Po 3.7V:")
    add_bullet(doc, "Mạch sạc TP4056 vận hành theo chu trình CC/CV chuẩn Li-Po, ngắt sạc khi đạt ngưỡng 4.2V (lưu ý rút cáp USB khỏi cơ thể người đo trong lúc cắm sạc).")
    add_bullet(doc, "Mạch bảo vệ DW01A + cặp MOSFET FS8205A theo dõi áp từng cell, ngắt tải khi xả sâu dưới 2.8V và bảo vệ quá dòng/ngắn mạch.")
    add_bullet(doc, "IC LDO ổn áp 3.3V hạ áp từ dải 3.0V-4.2V xuống mức 3.30V ít gợn sóng cấp cho nhánh analog AD8232.")

    add_heading_3(doc, "2. Giao tiếp AFE AD8232 với ESP32 (Đang chạy thực tế trên mạch test)")
    # Embed figure: AD8232 architecture diagram
    img_ad8232_w10 = os.path.join(diagrams_dir, "ad8232_architecture.png")
    add_figure(doc, img_ad8232_w10, "Hình 10.2: Sơ đồ giao tiếp tín hiệu tương tự (OUTPUT) và báo tuột cực (LO+, LO-) từ AD8232 sang ESP32", width_in_inches=5.8)

    add_paragraph(doc, "Trên firmware đang nạp chạy thực tế (esp32_ecg_dwcnn.ino), bộ 3 tín hiệu từ bo AD8232 đấu nối vào ESP32 như sau:")
    add_bullet(doc, "Ngõ ra tương tự OUTPUT đưa vào chân GPIO34 (ADC1_CH6). Chân này thuộc nhóm Input-Only thuần ADC1 nên không có mạch pull-up/down nội gây sai lệch điện trở nguồn và không xung đột với khối Wi-Fi/ADC2.")
    add_bullet(doc, "Hai chân phát hiện tuột điện cực LO+ và LO- nối tương ứng vào GPIO2 và GPIO4. Khi mất tiếp xúc ở cực RA hoặc LA, bộ so sánh nội của AD8232 kéo chân tương ứng lên mức HIGH (3.3V).")
    add_bullet(doc, "Lưu ý cực kỳ quan trọng về chân GPIO2: trên ESP32 DevKit, GPIO2 là chân strapping boot (kiểm soát chế độ nạp flash). Khi AD8232 chưa dán điện cực lên người, chân LO+ tự động đẩy mức HIGH vào GPIO2 và có thể chặn quá trình nạp firmware mới qua UART. Do đó, phải rút tạm dây nối LO+ -> GPIO2 khi nhấn Upload code (hoặc chuyển chân LO+ sang chân an toàn khác trong các bản PCB sau).")
    add_bullet(doc, "Chân SDN (Shutdown): bỏ trống (NC) trong cấu hình demo USB liên tục; trên cấu hình mở rộng chạy pin có thể điều khiển qua GPIO13 để tắt nguồn AD8232 khi vào Deep-sleep.")

    add_heading_3(doc, "3. Mạch đệm kích còi Buzzer dùng Transistor SS8050 (Cấu hình mở rộng)")
    add_paragraph(doc, "Để phục vụ nhánh mở rộng phát âm thanh tại chỗ không cần máy tính, mạch còi chip sử dụng transistor NPN SS8050 (Rb = 1 kΩ tại cực Base cho dòng kích Ib ~ 2.6 mA, đủ bão hòa tải còi 40 mA) mắc kèm diode xung 1N4148 phân cực ngược triệt tiêu sức điện động tự cảm khi ngắt xung PWM.")

    add_heading_3(doc, "4. Bảng phân bổ chân kết nối phần cứng (Pinout Matrix)")
    add_paragraph(doc, "Bảng dưới đây phân tách rạch ròi các chân đã đấu nối trong Cấu hình Demo Lõi và các chân quy hoạch cho Cấu hình Mở rộng Tham chiếu:")
    headers_pinout = ["Chân ESP32", "Chức năng / Kết nối", "Phân loại", "Ghi chú & Ràng buộc kỹ thuật"]
    rows_pinout = [
        ["GPIO34", "ADC1_CH6 <- AD8232 OUTPUT", "Demo Lõi (Đang nối)", "Input-Only, sạch nhiễu số, cấu hình suy hao 11 dB (0-3.3V)"],
        ["GPIO2", "Digital Input <- AD8232 LO+", "Demo Lõi (Đang nối)", "Strapping pin: rút tạm dây LO+ khi nạp code để tránh lỗi flash"],
        ["GPIO4", "Digital Input <- AD8232 LO-", "Demo Lõi (Đang nối)", "Báo tuột điện cực nhánh trái LA mức logic HIGH 3.3V"],
        ["3V3 / GND", "Cấp nguồn & Mass chung cho AD8232", "Demo Lõi (Đang nối)", "Tuyệt đối KHÔNG cấp chân 5V/VIN vào AD8232 (cháy IC 3.6V max)"],
        ["UART0 (TX/RX)", "USB-Serial 115200 baud -> PC", "Demo Lõi (Đang nối)", "Truyền CSV live/self-test sang plot_ecg_serial.py (TX buf 4608 B)"],
        ["GPIO21 / GPIO22", "I2C SDA / SCL -> OLED SSD1306", "Mở rộng (Tham chiếu)", "Địa chỉ 0x3C, bus I2C Fast Mode 400 kHz"],
        ["GPIO5,18,23,19", "VSPI CS, SCK, MOSI, MISO -> MicroSD", "Mở rộng (Tham chiếu)", "Lưu trữ dài hạn bằng cơ chế gom khối RAM Ring Buffer"],
        ["GPIO18 (hoặc GPIO27)", "PWM -> Base SS8050 (Còi Buzzer)", "Mở rộng (Tham chiếu)", "Dùng GPIO18 ở cấu hình không SD; dời sang GPIO27 nếu chạy cùng MicroSD"],
        ["GPIO13", "Digital Out -> AD8232 SDN", "Mở rộng (Tham chiếu)", "Kéo LOW để ngắt nguồn cảm biến AD8232 ở Deep-sleep"],
        ["GPIO0", "Nút nhấn BOOT / Mode", "Mở rộng (Tham chiếu)", "Chuyển đổi chế độ hoạt động khi chạy độc lập không cắm PC"]
    ]
    add_table(doc, headers_pinout, rows_pinout, col_widths=[1.2, 2.0, 1.3, 2.5])

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 10", bold_prefix="")
    headers_eval_w10 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w10 = [
        ["Thiết kế sơ đồ khối phân tách Cấu hình Demo Lõi và Mở rộng Tham chiếu", "Minh Quân", "100%"],
        ["Xây dựng bảng ma trận GPIO cho AD8232 thực tế và ngoại vi mở rộng", "Việt Anh", "100%"],
        ["Thiết kế mạch kích còi Buzzer Transistor SS8050 và diode 1N4148 mở rộng", "Công Tài", "100%"],
        ["Thiết kế mạch lọc nguồn tụ Tantalum 220 µF song song MLCC 100 nF", "Anh Tú, Minh Quân", "100%"],
        ["Rà soát toàn diện an toàn điện và tổng kết tuần 10", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w10, rows_eval_w10, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 11
    # =========================================================================
    add_heading_1(doc, "Tuần 11: 15/12/2025 - 21/12/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Lắp ráp mạch thực nghiệm ESP32 + AD8232 trên Breadboard và phương án hàn cố định header")
    add_paragraph(doc, "Kiểm tra dải làm việc ADC1_CH6 (GPIO34), ngưỡng tham chiếu 2048 và tụ lọc nguồn Tantalum 220µF")
    add_paragraph(doc, "Kiểm chứng phát hiện tuột điện cực (LO+ trên GPIO2, LO- trên GPIO4) và xử lý lỗi nạp chip ở GPIO2")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 11", bold_prefix="")
    headers_w11 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w11 = [
        ["Lắp mạch thử nghiệm ESP32 DevKit V1 + AD8232 trên Breadboard", "Công Tài, Minh Quân", "Đấu gọn 5 dây cốt lõi: 3V3, GND, OUTPUT(34), LO+(2), LO-(4)"],
        ["Lập bản hướng dẫn hàn đế Female Header chống nhiễu tiếp xúc FR4", "Minh Quân, Anh Tú", "Phương án gia cố vật lý khi chuyển từ test bàn sang đóng hộp"],
        ["Kiểm tra thang đo ADC 12-bit (0-3.3V) và khử DC Offset tại midpoint 2048", "Việt Anh, Minh Quân", "Ánh xạ ((adc - 2048) * 3.3 / 4095) về biên độ đối xứng"],
        ["Thiết kế lọc nguồn tụ Tantalum 220 µF // MLCC 100 nF chống Brownout", "Anh Tú, Cả nhóm", "Ngăn sụt đường 3.3V khi dòng xung đỉnh tăng đột ngột"],
        ["Kiểm chứng ngõ ra Leads-off (LO+/LO-) và xử lý xung đột nạp GPIO2", "Cả nhóm", "Tạm tháo chân GPIO2 khi upload firmware không cắm điện cực"]
    ]
    add_table(doc, headers_w11, rows_w11, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Lắp ráp Breadboard thực nghiệm và phương án hàn cố định đế cắm FR4")
    # Embed figure: Real breadboard/solder wiring guide
    img_solder = os.path.abspath(os.path.join(diagrams_dir, "..", "..", "..", "firmware", "wiring_diagrams", "esp32_ad8232_breadboard_alt_and_solder.png"))
    add_figure(doc, img_solder, "Hình 11.1: Sơ đồ lắp ráp Breadboard thực nghiệm và phương án hàn cố định mạch ESP32 + AD8232", width_in_inches=5.4)

    add_paragraph(doc, "Ở giai đoạn kiểm thử bàn thí nghiệm, nhóm đấu nối ESP32 DevKit V1 và module AD8232 trên Breadboard theo sơ đồ 5 dây cốt lõi để dễ tháo lắp đo kiểm từng chân.")
    add_paragraph(doc, "Tuy nhiên, kinh nghiệm thực tế cho thấy khe kẹp đồng trên Breadboard giá rẻ có điện trở tiếp xúc biến thiên khi rung động dây jumper. Với phiên bản cố định lâu dài, giải pháp chuẩn là hàn hàng rào đế cắm cái (Female Header 2.54 mm) lên bo mạch phíp đục lỗ FR4 hai mặt và tách riêng đường mass analog với đường mass số để không làm nhiễu tín hiệu micro-Volt từ dây điện cực.")

    add_heading_3(doc, "2. Dải làm việc ADC1_CH6 (GPIO34) và mạch lọc nguồn tụ Tantalum 220µF")
    # Embed figure: Technical bench & decoupling diagram
    img_bench_w11 = os.path.join(diagrams_dir, "adc_decoupling_and_ecg_bench.png")
    add_figure(doc, img_bench_w11, "Hình 11.2: Dải làm việc kênh ADC1_CH6 (GPIO34) khi đấu AD8232 và mạch lọc nguồn Tantalum 220 µF // MLCC 100 nF", width_in_inches=5.8)

    add_paragraph(doc, "Mạch khuếch đại AD8232 đặt điểm làm việc DC ở mức nửa nguồn (~1.65 V) nhờ bộ tạo áp tham chiếu REFOUT. Trên ESP32, chân GPIO34 cấu hình suy hao ADC_11db và độ phân giải 12-bit (dải 0-4095 tương ứng 0-3.3V). Firmware trừ đi giá trị giữa thang 2048 theo công thức mv = ((float)adc - 2048.0f) * (3.3f / 4095.0f) để đưa đường đẳng điện về quanh 0 trước khi đi vào đầu vào mô hình DW-CNN.")
    add_paragraph(doc, "Bên cạnh đường tín hiệu, đường cấp nguồn 3.3V dễ xuất hiện gai sụt áp khi chip khởi động ngoại vi dòng đỉnh cao. Mạch mở rộng bố trí một tụ Tantalum 220 µF nội trở ESR thấp mắc song song tụ gốm MLCC 100 nF đặt sát chân 3V3 của ESP32 để giữ gợn sóng nguồn ổn định và tránh kích hoạt bộ Brownout Detector.")

    add_heading_3(doc, "3. Kiểm chứng phát hiện tuột điện cực (LO+ GPIO2, LO- GPIO4) và bẫy nạp code")
    add_paragraph(doc, "Khi chưa cắm jack điện cực 3 cực vào module AD8232 (trạng thái hở điện cực đang thử trên bàn), mạch so sánh nội lập tức đẩy mức HIGH (3.3V) ra chân LO+ (GPIO2) và LO- (GPIO4). Tác vụ ecg_sampler_task() trên ESP32 kiểm tra điều kiện digitalRead(LO_PLUS_PIN) == HIGH || digitalRead(LO_MINUS_PIN) == HIGH theo chu kỳ 360 Hz: hễ phát hiện hở cực sẽ đặt lại write_pos = 0, bật cờ lead_off_active = true và đẩy dòng 'LEAD_OFF' về plot_ecg_serial.py (được làm dịu log 2 giây/lần).")
    add_paragraph(doc, "Bài học thực tế trong lúc test bàn tuần 11: vì LO+ đấu vào GPIO2 mà khi chưa gắn người, AD8232 xuất liên tục mức 3.3V vào GPIO2 nên công cụ esptool không đưa được ESP32 vào chế độ nạp Flash UART. Nhóm ghi chú rõ vào quy trình thao tác: luôn tháo tạm dây LO+ khỏi GPIO2 trước khi Upload firmware mới rồi cắm lại để đo.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 11", bold_prefix="")
    headers_eval_w11 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w11 = [
        ["Lắp mạch thử nghiệm ESP32 DevKit V1 + AD8232 trên Breadboard", "Công Tài, Minh Quân", "100%"],
        ["Lập bản hướng dẫn hàn đế Female Header chống nhiễu tiếp xúc FR4", "Minh Quân, Anh Tú", "100%"],
        ["Kiểm tra thang đo ADC 12-bit (0-3.3V) và khử DC Offset tại midpoint 2048", "Việt Anh, Minh Quân", "100%"],
        ["Thiết kế lọc nguồn tụ Tantalum 220 µF // MLCC 100 nF chống Brownout", "Anh Tú, Cả nhóm", "100%"],
        ["Kiểm chứng ngõ ra Leads-off (LO+/LO-) và xử lý xung đột nạp GPIO2", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w11, rows_eval_w11, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 12
    # =========================================================================
    add_heading_1(doc, "Tuần 12: 22/12/2025 - 28/12/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Cấu hình phân vùng bộ nhớ Huge APP (3MB No OTA/1MB SPIFFS) cho ESP32 Dev Module")
    add_paragraph(doc, "Tích hợp thư viện TensorFlowLite_ESP32 với MicroMutableOpResolver<6>")
    add_paragraph(doc, "Cấp phát động Tensor Arena từ khối DRAM liên tiếp lớn nhất (107 KB; dùng thực 92,076 B)")
    add_paragraph(doc, "Đo kiểm chuẩn TFLM Reference C lần đầu trên chip: phát hiện nút thắt độ trễ 33,741.70 ms")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 12", bold_prefix="")
    headers_w12 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w12 = [
        ["Chuyển Partition Scheme sang Huge APP (3MB No OTA / 1MB SPIFFS)", "Việt Anh", "Mở rộng vùng app0 lên 3,145,728 bytes để chứa model & firmware"],
        ["Chuyển từ AllOpsResolver sang MicroMutableOpResolver<6>", "Việt Anh, Minh Quân", "Chỉ nạp 6 toán tử thực dùng, tiết kiệm đáng kể Flash"],
        ["Cấp phát khối DRAM cho Arena (đo 256 mẫu dùng 92,076 B / 107 KB)", "Công Tài", "Chứng minh cấu hình 512 mẫu bị từ chối AllocateTensors()"],
        ["Đo baseline TFLM Reference C trên ESP32 (mẫu MIT-BIH 256 điểm)", "Anh Tú, Cả nhóm", "Ghi nhận 33,741.70 ms (7.6 mẫu/giây) - đặt bài toán cho Tuần 19"]
    ]
    add_table(doc, headers_w12, rows_w12, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Cấu hình môi trường biên dịch và nhúng thử TFLite Micro (bản baseline chưa tối ưu)")

    add_heading_3(doc, "1. Cấu hình phân vùng bộ nhớ Huge APP (3MB No OTA) trong Arduino IDE / ESP-IDF")
    add_paragraph(doc, "Chip nhớ SPI Flash 4 MB trên ESP32 DevKit V1 mặc định chia vùng ứng dụng app0 khoảng 1.25 MB (1,310,720 bytes) để nhường chỗ cho phân vùng dự phòng OTA và SPIFFS. Trong dự án này, riêng mảng hằng số trọng số dw_cnn_ecg_tflite trong model_data.h đã chiếm 445,216 bytes (~435 KB); khi ghép cùng mã khởi tạo FreeRTOS và TensorFlow Lite Micro, trình biên dịch sẽ báo lỗi tràn không gian Flash nếu giữ phân vùng mặc định ('Sketch too big - text section exceeds available space in board').")
    add_paragraph(doc, "Giải pháp là chuyển mục Partition Scheme sang Huge APP (3MB No OTA/1MB SPIFFS), loại bỏ phân vùng app1 (OTA) để mở rộng app0 lên 3,145,728 bytes (0x300000). Với cấu hình thực tế của nhóm, file nhị phân sau biên dịch chiếm khoảng 803,941 bytes (chế độ Benchmark) tới 813,397 bytes (chế độ Live Sensor), chỉ dùng ~25-26% không gian 3 MB rất dư dả.")

    code_partition = """# Bảng phân vùng thực tế: Huge APP (3MB No OTA / 1MB SPIFFS)
# Name,   Type, SubType, Offset,   Size
nvs,      data, nvs,     0x9000,   0x5000
otadata,  data, ota,     0xe000,   0x2000
app0,     app,  ota_0,   0x10000,  0x300000
spiffs,   data, spiffs,  0x310000, 0xF0000
"""
    add_code_block(doc, code_partition, "Bảng phân vùng Huge APP (3MB) mở rộng không gian Flash cho mô hình AI")

    add_heading_3(doc, "2. Tích hợp TensorFlowLite_ESP32 với MicroMutableOpResolver<6>")
    add_paragraph(doc, "Thay vì dùng AllOpsResolver kéo toàn bộ hàng chục toán tử không cần thiết của TFLite Micro vào Flash, nhóm kiểm tra đồ thị tĩnh của dw_cnn_256_int8.tflite và chỉ đăng ký đúng 6 toán tử bằng MicroMutableOpResolver<6>: Add, Concatenation, Conv2D, Dequantize, Quantize và Reshape.")

    add_heading_3(doc, "3. Cấp phát động khối Tensor Arena liên tiếp và khởi tạo MicroInterpreter")
    add_paragraph(doc, "Trên ESP32, khai báo mảng tĩnh 180 KB cố định (uint8_t tensor_arena[180*1024]) gây tràn DRAM tĩnh (.bss) lúc liên kết do hệ thống phải chừa vùng cho FreeRTOS và driver. Trong setup(), firmware kiểm tra ESP.getMaxAllocHeap(), tính target_arena = (max_alloc - 4096) & ~15 bị chặn trần kMaxTensorArenaSize = 180 * 1024, rồi xin khối DRAM liên tục đầu tiên trước khi khởi tạo bất kỳ tác vụ hay buffer nào khác. Thực tế trên chip cấp phát được khối 107 KB (109,568 bytes) hoàn toàn đủ cho đỉnh 92,076 bytes của mô hình 256 mẫu.")

    code_tflm_setup = """// Trích đoạn từ esp32_ecg_dwcnn.ino: cấp phát Tensor Arena & MicroMutableOpResolver<6>
const size_t kMaxTensorArenaSize = 180 * 1024;
size_t max_alloc = ESP.getMaxAllocHeap();
size_t target_arena = (max_alloc > 4096) ? ((max_alloc - 4096) & ~((size_t)15)) : 0;
if (target_arena > kMaxTensorArenaSize) target_arena = kMaxTensorArenaSize;
while (target_arena >= 16384 && !tensor_arena) {
    tensor_arena = (uint8_t*)malloc(target_arena);
    if (!tensor_arena) target_arena -= 4096;
}

static tflite::MicroMutableOpResolver<6> resolver;
resolver.AddAdd();
resolver.AddConcatenation();
resolver.AddConv2D();      // Bản baseline Tuần 12 dùng Reference C mặc định
resolver.AddDequantize();
resolver.AddQuantize();
resolver.AddReshape();
"""
    add_code_block(doc, code_tflm_setup, "Chiến lược xin trọn khối DRAM liên tiếp lớn nhất và MicroMutableOpResolver<6>")

    add_heading_3(doc, "4. Kết quả thử nghiệm đầu tiên trên chip: thất bại bản 512 mẫu và nút thắt 33.74 giây ở bản 256 mẫu")
    add_paragraph(doc, "Việc đưa thẳng mô hình xuống phần cứng ESP32 không suôn sẻ ngay từ lần nạp đầu mà vướng hai rào cản thực tế quan trọng:")
    add_bullet(doc, "Thử nghiệm bản 512 mẫu (dw_cnn_512_int8.tflite): hàm AllocateTensors() báo lỗi thiếu bộ nhớ vì đồ thị yêu cầu 114,688 bytes, trong khi khối DRAM liên tiếp lớn nhất sau boot chỉ đạt 114,676 bytes (khả dụng thực tế tại bước AllocateTensors còn 85,712 bytes, thiếu 28,976 bytes). Đây là bằng chứng buộc nhóm chuyển về cấu hình 256 mẫu.")
    add_bullet(doc, "Chạy bản 256 mẫu bằng nhân TFLM Reference C thuần: AllocateTensors() thành công với 92,076 bytes (~90 KB / 107 KB đã xin), hàm Invoke() chạy đúng và không sập Watchdog. Tuy nhiên, đồng hồ micros() đo trực tiếp trên ESP32 ghi nhận thời gian xử lý một cửa sổ 256 mẫu lên tới 33,741.70 ms (~33.74 giây, tương đương tốc độ chỉ 7.6 mẫu/giây).")
    add_paragraph(doc, "Nhận định kỹ thuật cuối tuần 12: Với tốc độ lấy mẫu 360 Hz, một cửa sổ 256 mẫu chỉ cho phép quỹ thời gian thực tối đa 711.11 ms. Thời gian 33,741.70 ms chậm hơn chuẩn thời gian thực tới 47.4 lần, hoàn toàn chưa thể chạy demo trực tiếp. Trong các tuần 13-18 tiếp theo nhóm hoàn thiện toàn bộ hạ tầng thu thập, giao tiếp PC và cơ chế đóng gói phần mềm/phần cứng, sau đó dồn toàn lực giải bài toán tăng tốc từ 33.74 giây xuống dưới ngưỡng 711 ms bằng hợp ngữ Xtensa LX6 MAC16 và chạy 2 nhân trong Tuần 19.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 12", bold_prefix="")
    headers_eval_w12 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w12 = [
        ["Chuyển Partition Scheme sang Huge APP (3MB No OTA / 1MB SPIFFS)", "Việt Anh", "100%"],
        ["Chuyển từ AllOpsResolver sang MicroMutableOpResolver<6>", "Việt Anh, Minh Quân", "100%"],
        ["Cấp phát khối DRAM cho Arena (đo 256 mẫu dùng 92,076 B / 107 KB)", "Công Tài", "100%"],
        ["Đo baseline TFLM Reference C trên ESP32 (mẫu MIT-BIH 256 điểm)", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w12, rows_eval_w12, col_widths=[3.0, 2.0, 1.8])
