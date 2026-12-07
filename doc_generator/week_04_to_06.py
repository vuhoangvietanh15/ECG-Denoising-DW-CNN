# /home/vietanh/Downloads/ECG/doc_generator/week_04_to_06.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_04_to_06(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = "/home/vietanh/Downloads/ECG/downloaded_images"

    # =========================================================================
    # TUẦN 4
    # =========================================================================
    add_heading_1(doc, "Tuần 4: 27/10/2025 → 02/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Các thành viên chia nhau tìm hiểu kĩ về các linh kiện sử dụng trong bài trong thời gian chờ đợi hàng đặt về")
    add_paragraph(doc, "Tìm hiểu chi tiết về ESP32 và các chân của nó")
    add_paragraph(doc, "Tìm hiểu chi tiết về Màn hình OLED, Module cảm biến AD8232, Còi buzzer và MicroSD Card Adapter")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 4", bold_prefix="")
    headers_w4 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w4 = [
        ["Nghiên cứu kiến trúc vi xử lý ESP32 và chi tiết các nhóm chân", "Việt Anh", "Phân tích lõi Xtensa, IBus/DBus và phân loại chân chức năng"],
        ["Khảo sát ngoại vi ADC, DAC, Timer và RTC trên ESP32", "Minh Quân", "Đo kiểm đặc tính tuyến tính ADC1 vs ADC2 và hiệu chuẩn Vref"],
        ["Nghiên cứu nguyên lý giao tiếp I2C của màn hình OLED SSD1306", "Công Tài", "Khảo sát cấu trúc Framebuffer 128x64 và địa chỉ bus 0x3C"],
        ["Khảo sát module cảm biến AD8232 và mạch còi Transistor SS8050", "Anh Tú", "Vẽ sơ đồ chân, phân tích chân LO+, LO- và mạch kích còi"],
        ["Nghiên cứu giao tiếp bus SPI của module thẻ MicroSD Card", "Cả nhóm", "Phân tích các thanh ghi SPI điều khiển thẻ nhớ FAT32"]
    ]
    add_table(doc, headers_w4, rows_w4, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "1. ESP32")
    add_paragraph(doc, "Datasheet tham khảo: esp32-wroom-32_datasheet_en.pdf; esp32_technical_reference_manual_en.pdf.")
    add_paragraph(doc, "Vi điều khiển trung tâm ESP32-WROOM-32 do hãng Espressif Systems sản xuất là một hệ thống trên chip (SoC - System on Chip) 32-bit mạnh mẽ. Dưới góc độ môn học Kĩ thuật Vi Xử Lý, ESP32 sở hữu những đặc tính kiến trúc máy tính tiên tiến:")
    add_bullet(doc, "Vi kiến trúc vi xử lý hai lõi đối xứng (Symmetric Dual-Core): Gồm hai nhân xử lý Xtensa LX6 32-bit (Core 0 - PRO_CPU và Core 1 - APP_CPU). Mỗi nhân có thể chạy ở tần số xung nhịp tối đa lên tới 240 MHz (cho năng lực tính toán khoảng 600 DMIPS). Việc sở hữu hai lõi độc lập cho phép phân tách hoàn toàn luồng lấy mẫu phần cứng thời gian thực khắt khe (Core 0) và luồng suy luận nơ-ron học sâu TinyML nặng (Core 1).", "• Lõi kép Xtensa LX6: ")
    add_bullet(doc, "Kiến trúc Bus Harvard tách biệt (Separate Instruction & Data Buses): Tách biệt hoàn toàn bus lệnh 32-bit (IBus) và bus dữ liệu 32-bit (DBus), cho phép CPU nạp mã lệnh tiếp theo đồng thời khi đang đọc/ghi dữ liệu ma trận trọng số, loại bỏ triệt để hiện tượng xung đột bus cổ điển của kiến trúc von Neumann.", "• Bus Harvard: ")
    add_bullet(doc, "Khối đồng xử lý số thực phần cứng (Hardware FPU): Tích hợp bộ tính toán dấu phẩy động đơn chính xác (Single Precision Floating Point - FP32) tuân thủ tiêu chuẩn IEEE 754, thực hiện các phép tính cộng, trừ, nhân số thực trong chỉ 1 chu kỳ máy.", "• Hardware FPU: ")
    add_bullet(doc, "Tổ chức bộ nhớ trong (Internal Memory): Tổng cộng 520 KB SRAM nội vi, được phân chia thành 192 KB bộ nhớ lệnh IRAM (Instruction RAM) tốc độ cao 1 chu kỳ máy và 328 KB bộ nhớ dữ liệu DRAM (Data RAM). Ngoài ra, chip tích hợp 448 KB ROM chứa bộ nạp khởi động (Bootloader) và các hàm hệ thống cốt lõi.", "• Bộ nhớ SRAM: ")
    add_bullet(doc, "Bộ nhớ mở rộng ngoài (External Flash qua MMU Cache): Giao tiếp với chip nhớ Flash ngoài 4 MB Winbond qua giao diện Quad-SPI (QSPI) tốc độ 80 MHz. Khối quản lý bộ nhớ phần cứng MMU ánh xạ trực tiếp vùng nhớ Flash vào không gian địa chỉ ảo 32-bit của CPU, tự động nạp các khối nhớ 32 KB vào bộ đệm Cache nội vi.", "• Flash ngoài & MMU: ")

    # Embed figure: ESP32 Chip Photo
    img_esp32_chip = os.path.join(downloaded_images_dir, "esp32_chip.jpg")
    add_figure(doc, img_esp32_chip, "Hình 4.1: Cấu Trúc Đóng Gói Vi Xử Lý ESP32 Tích Hợp Thạch Anh và Khối Quản Lý Nguồn", width_in_inches=5.0)

    # Embed figure: ESP32 Architecture Diagram
    img_esp32_arch = os.path.join(diagrams_dir, "esp32_architecture.png")
    add_figure(doc, img_esp32_arch, "Hình 4.2: Sơ đồ Khối Kiến trúc Phần cứng Vi điều khiển ESP32-WROOM-32", width_in_inches=5.8)

    add_heading_2(doc, "Mô tả các chân ESP32")
    add_paragraph(doc, "Bo mạch ESP32 DevKit V1 đưa ra ngoài 30 chân cắm header chuẩn khoảng cách 2.54 mm. Dưới góc độ lập trình vi xử lý, việc nắm rõ bản chất vật lý của từng nhóm chân là điều kiện sống còn để thiết kế mạch an toàn, tránh xung đột phần cứng:")

    add_heading_3(doc, "Chân Input Only")
    add_paragraph(doc, "Trên vi điều khiển ESP32, có 4 chân GPIO đặc biệt CHỈ CÓ KHẢ NĂNG NHẬN ĐẦU VÀO (Input-Only Pins): GPIO 34, GPIO 35, GPIO 36 (SENSOR_VP), và GPIO 39 (SENSOR_VN).")
    add_paragraph(doc, "Đặc tính phần cứng của nhóm chân Input Only:")
    add_bullet(doc, "Không có mạch khuếch đại đệm đầu ra (Output Driver): Bên trong vi xử lý, các chân này hoàn toàn không có transistor kéo lên (PMOS) và kéo xuống (NMOS) ở tầng xuất dữ liệu. Do đó, các chân này tuyệt đối không thể xuất mức logic HIGH hoặc LOW (lệnh pinMode(34, OUTPUT) sẽ bị trình biên dịch bỏ qua hoặc báo lỗi).", "• Không có tầng xuất: ")
    add_bullet(doc, "Không có điện trở kéo nội (No Internal Pull-up / Pull-down Resistors): Các chân này không có các mạch điện trở kéo nội 45 kΩ như các chân GPIO thông thường.", "• Không trở kéo: ")
    add_bullet(doc, "ƯU ĐIỂM SỐNG CÒN CHO ĐO LƯỜNG TƯƠNG TỰ: Nhờ không có mạch kéo nội và không có tầng đệm số, các chân này có trở kháng đầu vào cực cao và dòng rò ký sinh gần như bằng 0. Khi đo các tín hiệu tương tự sinh học nhạy cảm như ECG, các chân này không bị can nhiễu từ các bus số lân cận.", "• Ý nghĩa kỹ thuật: ")
    add_paragraph(doc, "LÝ DO BẮT BUỘC CHỌN CHÂN GPIO34 CHO CẢM BIẾN AD8232: Chân GPIO34 tương ứng với kênh ADC1_CH6 của bộ chuyển đổi SAR ADC1. Tín hiệu điện áp tương tự sau khi khuếch đại từ AD8232 được đưa trực tiếp vào chân GPIO34 để số hóa, đảm bảo độ tuyến tính cao nhất và miễn nhiễm với xung nhiễu số.")

    add_heading_3(doc, "Chân tích hợp Flash trên ESP32")
    add_paragraph(doc, "Cụm 6 chân GPIO từ GPIO 6 đến GPIO 11 (gồm GPIO6 - SCK/CLK, GPIO7 - SDO/SD0, GPIO8 - SDI/SD1, GPIO9 - SHD/SD2, GPIO10 - SWP/SD3, GPIO11 - CSC/CMD) được kết nối nội bộ trực tiếp trên module ESP32-WROOM-32 với chip nhớ SPI Flash 4 MB.")
    add_paragraph(doc, "CẢNH BÁO KỸ THUẬT QUAN TRỌNG TỪ GIẢNG VIÊN VI XỬ LÝ: Tuyệt đối không được kết nối bất kỳ linh kiện bên ngoài nào vào cụm chân GPIO 6 - 11 trên bo mạch! Nếu người lập trình vô tình cấu hình hoặc chạm dây vào các chân này, đường truyền dữ liệu QSPI giữa CPU và chip Flash sẽ lập tức bị đứt đoạn, khiến vi điều khiển bị sập ngay tức khắc (Guru Meditation Error / Flash Read Error) và liên tục khởi động lại vòng lặp Bootloop!")

    add_heading_3(doc, "Chân cảm biến điện dung")
    add_paragraph(doc, "ESP32 tích hợp sẵn 10 kênh cảm biến chạm điện dung nội vi (Capacitive Touch Pins), ký hiệu từ T0 đến T9, phân bổ trên các chân:")
    add_bullet(doc, "T0 (GPIO4), T1 (GPIO0), T2 (GPIO2), T3 (GPIO15), T4 (GPIO13), T5 (GPIO12), T6 (GPIO14), T7 (GPIO27), T8 (GPIO33), T9 (GPIO32).", "• Danh sách chân Touch: ")
    add_paragraph(doc, "Nguyên lý làm việc của mạch cảm biến điện dung nội:")
    add_paragraph(doc, "Mỗi chân Touch được kết nối với một mạch dao động tích hợp RC bên trong chip. Khi không có vật thể tiếp xúc, mạch dao động với một tần số chuẩn cố định (bộ đếm đếm được số chu kỳ nạp/xả cao). Khi ngón tay người dùng chạm vào bề mặt điện cực nối với chân, điện dung của cơ thể người (khoảng vài chục pF) sẽ mắc song song với điện dung ký sinh của mạch, làm tăng hằng số thời gian RC và làm giảm tần số dao động. Bằng cách so sánh số đếm xung qua hàm touchRead(pin), vi xử lý có thể nhận biết chính xác thao tác chạm ngón tay của người dùng mà không cần bất kỳ công tắc cơ học nào.")

    add_heading_3(doc, "Analog to Digital Converter (ADC)")
    add_paragraph(doc, "Vi xử lý ESP32 trang bị hai bộ chuyển đổi tương tự - số SAR ADC 12-bit (Successive Approximation Register ADC):")
    add_bullet(doc, "Khối ADC1: Gồm 8 kênh đầu vào, kết nối với các chân GPIO 32, 33, 34, 35, 36, 37, 38, 39.", "• Khối ADC1: ")
    add_bullet(doc, "Khối ADC2: Gồm 10 kênh đầu vào, kết nối với các chân GPIO 0, 2, 4, 12, 13, 14, 15, 25, 26, 27.", "• Khối ADC2: ")
    add_paragraph(doc, "NGUYÊN TẮC VÀNG VI XỬ LÝ: TẠI SAO BẮT BUỘC DÙNG ADC1 MÀ KHÔNG DÙNG ADC2?")
    add_paragraph(doc, "Dưới góc độ kiến trúc vi điều khiển, khối ADC2 bị chia sẻ tài nguyên phần cứng trực tiếp với bộ điều khiển vô tuyến RF (WiFi và Bluetooth Baseband). Bất cứ khi nào ngăn xếp phần mềm WiFi hoặc BLE được kích hoạt (kể cả khi chỉ quét tín hiệu nền), khối ADC2 sẽ bị phần cứng vô tuyến chiếm dụng hoàn toàn và khóa cứng lại. Nếu firmware cố tình đọc kênh ADC2, hàm đọc sẽ trả về giá trị ngẫu nhiên hoặc làm hệ thống bị treo cứng. Do đó, để thiết bị có khả năng mở rộng truyền dữ liệu không dây trong tương lai, nhóm bắt buộc lựa chọn kênh ADC1_CH6 (GPIO34) cho cảm biến AD8232.")
    add_paragraph(doc, "Cấu hình độ suy hao (Attenuation) và Hiệu chuẩn eFuse Vref:")
    add_paragraph(doc, "Độ phân giải mặc định của ADC là 12-bit (cho ra giá trị số nguyên từ 0 đến 4095). Để đọc được trọn vẹn dải điện áp ngõ ra của AD8232 (dao động từ 0.5V đến 2.8V), nhóm cấu hình độ suy hao ở mức 11 dB (ADC_ATTEN_DB_11), mở rộng thang đo lên mức điện áp tối đa 3.3V. Đồng thời, firmware sử dụng thư viện esp_adc_cal đọc các giá trị hiệu chuẩn điện áp chuẩn Vref được nung cứng từ nhà máy trong thanh ghi eFuse của chip, giúp chuyển đổi trực tiếp mã số nguyên 12-bit thành điện áp thực mili-Volt với sai số dưới 1.5%.")

    add_heading_3(doc, "Digital to Analog Converter (DAC)")
    add_paragraph(doc, "ESP32 tích hợp hai bộ chuyển đổi số - tương tự DAC 8-bit phần cứng độc lập:")
    add_bullet(doc, "Kênh DAC1: Nối với chân GPIO25.", "• DAC1: ")
    add_bullet(doc, "Kênh DAC2: Nối với chân GPIO26.", "• DAC2: ")
    add_paragraph(doc, "Khối DAC chuyển đổi mã số nguyên 8-bit (từ 0 đến 255) thành điện áp tương tự thực tế từ 0V đến 3.3V theo công thức: V_{out} = (DAC_VALUE / 255) * 3.3 V.")
    add_paragraph(doc, "Ứng dụng trong dự án: Trong giai đoạn phát triển và kiểm thử thuật toán tại phòng thí nghiệm, nhóm đã lập trình kênh DAC1 phát lại dạng sóng tín hiệu ECG bệnh lý chuẩn từ cơ sở dữ liệu MIT-BIH Arrhythmia Database, đưa tín hiệu này vào đầu vào analog của hệ thống để kiểm tra độ chính xác của mô hình TinyML mà không cần dán điện cực lên người liên tục.")

    add_heading_3(doc, "Các chân thời gian thực RTC")
    add_paragraph(doc, "ESP32 tích hợp một khối hệ thống con thời gian thực RTC (Real-Time Clock Subsystem) hoạt động độc lập ngay cả khi hai nhân CPU chính đã bị tắt trong chế độ ngủ sâu (Deep-Sleep Mode).")
    add_paragraph(doc, "Cụm chân RTC GPIO (gồm 18 chân: RTCIO0 đến RTCIO17) được cấp nguồn từ miền điện áp RTC Power Domain. Trong dự án của nhóm, chân GPIO4 (tương ứng với RTCIO10) được kết nối với chân tín hiệu tuột điện cực LO+ của AD8232. Khi người bệnh tháo miếng dán điện cực, chân LO+ nhảy lên mức 3.3V kích hoạt ngắt đánh thức RTC Wakeup, cho phép ESP32 thức dậy từ chế độ ngủ sâu để cảnh báo và lập tức quay trở lại chế độ tiết kiệm pin.")

    add_heading_3(doc, "Chân PWM")
    add_paragraph(doc, "Khác với các dòng vi điều khiển 8-bit cũ (chỉ có một vài chân PWM cố định gắn với Timer phần cứng), ESP32 trang bị bộ điều chế độ rộng xung LEDC PWM (LED Control PWM) gồm 16 kênh độc lập hoàn toàn linh hoạt:")
    add_bullet(doc, "Khả năng ánh xạ chân tự do (Pin Matrix Multiplexing): Tín hiệu PWM từ bất kỳ kênh nào trong 16 kênh LEDC đều có thể xuất ra BẤT KỲ chân GPIO số nào thông qua ma trận dồn kênh GPIO Matrix của chip.", "• Tính linh hoạt: ")
    add_bullet(doc, "Độ phân giải và tần số lập trình được: Hỗ trợ độ phân giải từ 1-bit đến 16-bit, tần số phát xung lên tới hàng chục MHz.", "• Độ phân giải: ")
    add_paragraph(doc, "Ứng dụng trong dự án: Nhóm cấu hình kênh LEDC 0 điều chế xung PWM tần số 2.7 kHz (tần số cộng hưởng của màng thạch anh còi chip Piezo) xuất ra chân GPIO2 để kích còi báo nhịp tim.")

    add_heading_3(doc, "Chân I2C")
    add_paragraph(doc, "ESP32 tích hợp 2 bộ điều khiển bus ngoại vi I2C phần cứng độc lập (I2C Controller 0 và I2C Controller 1). Theo quy chuẩn phần cứng mặc định:")
    add_bullet(doc, "Chân GPIO21: Đóng vai trò đường dữ liệu nối tiếp SDA (Serial Data).", "• SDA: ")
    add_bullet(doc, "Chân GPIO22: Đóng vai trò đường xung nhịp nối tiếp SCL (Serial Clock).", "• SCL: ")
    add_paragraph(doc, "Bộ điều khiển I2C hỗ trợ cả hai chế độ: Chế độ chuẩn Standard Mode (100 kHz) và Chế độ nhanh Fast Mode (400 kHz). Nhóm cấu hình bus I2C ở tốc độ Fast Mode 400 kHz để truyền tải toàn bộ bộ đệm đồ thị 128x64 pixel lên màn hình OLED với tốc độ 30 khung hình/giây mà không làm trễ CPU.")

    add_heading_2(doc, "2. Màn hình OLED")
    add_paragraph(doc, "Màn hình OLED 0.96 inch sử dụng chip điều khiển SSD1306 là module hiển thị tối ưu cho thiết bị y tế cầm tay:")
    add_bullet(doc, "Độ phân giải: 128 cột x 64 hàng = 8192 điểm ảnh (pixels) tự phát quang.", "• Độ phân giải: ")
    add_bullet(doc, "Sơ đồ 4 chân cắm: Chân VCC (nối nguồn 3.3V ổn định), Chân GND (nối mass chung), Chân SCL (nối GPIO22), Chân SDA (nối GPIO21).", "• Sơ đồ chân: ")
    add_bullet(doc, "Địa chỉ phần cứng 7-bit trên bus I2C: Mặc định là 0x3C (khi chân SA0 kéo xuống GND) hoặc 0x3D (khi chân SA0 kéo lên VDD).", "• Địa chỉ I2C: ")
    add_bullet(doc, "Tổ chức bộ nhớ đệm hiển thị (GDDRAM): Bộ nhớ gồm 1024 bytes (1 KB), chia thành 8 trang bộ nhớ (Page 0 đến Page 7), mỗi trang quản lý một dải 8 hàng điểm ảnh.", "• Cấu trúc Framebuffer: ")

    add_heading_2(doc, "3. Module cảm biến AD8232")
    add_paragraph(doc, "Module cảm biến điện tim AD8232 đưa ra hàng chân cắm 6 chân tiêu chuẩn:")
    add_bullet(doc, "Chân 3.3V & GND: Cấp nguồn một chiều từ đường ổn áp LDO của hệ thống.", "1. Nguồn cấp: ")
    add_bullet(doc, "Chân OUTPUT: Điện áp tương tự sau khuếch đại và lọc (0 - 3.3V), nối thẳng vào kênh ADC1_CH6 (GPIO34) của ESP32.", "2. Ngõ ra Analog: ")
    add_bullet(doc, "Chân LO+ (Leads-Off Positive): Ngõ ra logic số, nhảy lên mức HIGH (3.3V) khi điện cực dương (IN+) bị tuột khỏi da, nối vào GPIO4.", "3. Báo tuột cực LO+: ")
    add_bullet(doc, "Chân LO- (Leads-Off Negative): Ngõ ra logic số, nhảy lên mức HIGH (3.3V) khi điện cực âm (IN-) bị tuột khỏi da, nối vào GPIO15.", "4. Báo tuột cực LO-: ")
    add_bullet(doc, "Chân SDN (Shutdown Pin): Chân điều khiển tắt nguồn chip AD8232. Khi kéo xuống mức LOW, toàn bộ vi mạch AD8232 rơi vào trạng thái ngủ sâu, dòng tiêu thụ giảm xuống dưới 1 µA để tiết kiệm pin.", "5. Chân điều khiển SDN: ")

    add_heading_2(doc, "4. Còi báo Buzzer & Transistor SS8050")
    add_paragraph(doc, "Còi chip Piezo Buzzer 5V thụ động đòi hỏi dòng kích hoạt khoảng 30 mA đến 50 mA để phát âm thanh to rõ (> 85 dB).")
    add_paragraph(doc, "NGUYÊN LÝ THIẾT KẾ MẠCH ĐỆM TRANSISTOR: Các chân GPIO của vi xử lý ESP32 chỉ có khả năng cấp dòng tối đa 12 mA (dòng định mức an toàn chỉ 6 mA). Nếu nối còi trực tiếp vào chân GPIO, chân vi xử lý sẽ bị quá tải dòng, gây sụt áp toàn hệ thống hoặc cháy cổng logic nội vi!")
    add_paragraph(doc, "Giải pháp mạch phần cứng: Nhóm sử dụng một Transistor NPN công suất nhỏ SS8050 làm tầng khuếch đại dòng (khóa chuyển mạch điện tử):")
    add_bullet(doc, "Chân Base (B) của Transistor nối với chân GPIO2 qua một điện trở hạn dòng 1 kΩ.", "• Cực Base: ")
    add_bullet(doc, "Chân Emitter (E) nối trực tiếp xuống mass đất GND.", "• Cực Emitter: ")
    add_bullet(doc, "Chân Collector (C) nối với cực âm của còi Buzzer; cực dương của còi nối lên nguồn 5V/3.3V.", "• Cực Collector: ")
    add_bullet(doc, "Mắc song song một diode tiếp điểm 1N4148 phân cực ngược qua hai đầu còi Buzzer (Flyback Diode) để dập tắt sức điện động cảm ứng tự cảm khi Transistor ngắt đột ngột, bảo vệ an toàn tuyệt đối cho Transistor và vi điều khiển.", "• Diode bảo vệ: ")

    add_heading_2(doc, "5. MicroSD Card Adapter SPI")
    add_paragraph(doc, "Module đọc thẻ nhớ MicroSD giao tiếp với ESP32 thông qua bus nối tiếp đồng bộ tốc độ cao SPI (Serial Peripheral Interface):")
    add_bullet(doc, "Chân CS (Chip Select): Chân chọn chip logic tích cực mức LOW, nối vào chân GPIO5 của ESP32.", "• Chân CS: ")
    add_bullet(doc, "Chân SCK (Serial Clock): Đường xung nhịp đồng bộ do vi xử lý phát ra, nối vào chân GPIO18.", "• Chân SCK: ")
    add_bullet(doc, "Chân MOSI (Master Out Slave In): Đường dữ liệu từ ESP32 ghi vào thẻ nhớ, nối vào chân GPIO23.", "• Chân MOSI: ")
    add_bullet(doc, "Chân MISO (Master In Slave Out): Đường dữ liệu từ thẻ nhớ đọc về ESP32, nối vào chân GPIO19.", "• Chân MISO: ")
    add_bullet(doc, "Chân VCC & GND: Cấp nguồn 3.3V/5V cho module (module tích hợp IC ổn áp riêng 3.3V cho thẻ).", "• Nguồn thẻ: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 4", bold_prefix="")
    headers_eval_w4 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w4 = [
        ["Nghiên cứu kiến trúc vi xử lý ESP32 và chi tiết các nhóm chân", "Việt Anh", "100%"],
        ["Khảo sát ngoại vi ADC, DAC, Timer và RTC trên ESP32", "Minh Quân", "100%"],
        ["Nghiên cứu nguyên lý giao tiếp I2C của màn hình OLED SSD1306", "Công Tài", "100%"],
        ["Khảo sát module cảm biến AD8232 và mạch còi Transistor SS8050", "Anh Tú", "100%"],
        ["Nghiên cứu giao tiếp bus SPI của module thẻ MicroSD Card", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w4, rows_eval_w4, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 5
    # =========================================================================
    add_heading_1(doc, "Tuần 5: 03/11/2025 → 09/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Nhận linh kiện đã đặt, thử code từng linh kiện hoạt động độc lập")
    add_paragraph(doc, "Lắp ghép các module, đo kiểm thông số điện áp nguồn và dạng sóng tương tự")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 5", bold_prefix="")
    headers_w5 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w5 = [
        ["Tiếp nhận, kiểm kê danh mục linh kiện BOM", "Anh Tú, Minh Quân", "Kiểm tra số lượng, bao bì chống tĩnh điện ESD"],
        ["Đo kiểm bo mạch vi điều khiển ESP32 DevKit V1", "Việt Anh", "Nạp firmware kiểm tra GPIO, ADC1_CH6 và ổn áp 3.3V"],
        ["Đo kiểm module cảm biến AD8232 trên người thật", "Minh Quân, Anh Tú", "Dán điện cực, đo ngõ ra trên dao động ký Oscilloscope"],
        ["Kiểm tra giao tiếp I2C màn hình OLED SSD1306", "Công Tài", "Quét địa chỉ I2C Scanner và đo dòng điện tiêu thụ"],
        ["Kiểm tra module thẻ nhớ MicroSD và khối pin sạc", "Cả nhóm", "Ghi file test.csv và đo kiểm dòng sạc TP4056 500mA"]
    ]
    add_table(doc, headers_w5, rows_w5, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Nhận linh kiện")
    add_paragraph(doc, "Nhóm đã tổ chức buổi tiếp nhận linh kiện tại phòng thực hành Vi xử lý. Toàn bộ linh kiện đã được kiểm kê đối chiếu danh mục BOM:")
    
    # Embed figure: Components reception photo
    img_esp32_board = os.path.join(downloaded_images_dir, "esp32_board.jpg")
    add_figure(doc, img_esp32_board, "Hình 5.1: Tiếp Nhận Bo Mạch Vi Xử Lý ESP32 DevKit V1 và Các Module Linh Kiện", width_in_inches=5.0)

    add_bullet(doc, "Kiểm tra tình trạng vật lý bên ngoài: Toàn bộ bo mạch vi điều khiển ESP32 và cảm biến AD8232 còn nguyên trong túi bọc nhôm chống tĩnh điện (Antistatic Shielding Bag), không bị nứt vỡ hay gãy chân header.", "• Kiểm tra vật lý: ")
    add_bullet(doc, "Đối chiếu danh mục BOM: Đủ 02 bo mạch ESP32 DevKit V1 (chip nạp CP2102), 02 bo cảm biến AD8232 kèm 2 bộ cáp đo 3 cực 3.5mm, 01 túi 50 miếng dán điện cực Ag/AgCl Medico, 02 màn hình OLED SSD1306, 01 module MicroSD SPI kèm thẻ nhớ 16GB, 01 quả pin Li-Po 1200 mAh, 02 mạch sạc TP4056 và gói linh kiện thụ động trở tụ, còi buzzer, phím bấm.", "• Đối chiếu BOM: ")

    add_heading_3(doc, "2. Thử từng linh kiện một")
    add_paragraph(doc, "Nguyên tắc vàng của Kỹ sư Điện tử: Tuyệt đối không lắp ráp toàn bộ mạch cùng một lúc khi chưa kiểm tra từng linh kiện riêng rẽ! Một linh kiện bị lỗi chập nguồn VCC-GND có thể phá hủy toàn bộ các chip bán dẫn đắt tiền khác trên đường nguồn chung.")
    
    # Embed figure: Breadboard prototype testing
    img_breadboard = os.path.join(downloaded_images_dir, "breadboard_circuit.jpg")
    add_figure(doc, img_breadboard, "Hình 5.2: Thiết Lập Đo Kiểm Độc Lập Từng Linh Kiện Trên Bo Mạch Cắm Breadboard", width_in_inches=4.8)

    add_heading_3(doc, "3. Màn hình OLED")
    add_paragraph(doc, "Quy trình thử nghiệm màn hình OLED 0.96 inch SSD1306:")
    add_bullet(doc, "Bước 1: Kết nối chân VCC với nguồn 3.3V, GND với mass, SDA với GPIO21, SCL với GPIO22 của ESP32.", "• Bước 1: ")
    add_bullet(doc, "Bước 2: Nạp chương trình I2C Scanner để quét địa chỉ phần cứng. Kết quả xuất qua cổng Serial: Tìm thấy thiết bị I2C tại địa chỉ duy nhất 0x3C (chính xác theo datasheet).", "• Bước 2: ")
    add_bullet(doc, "Bước 3: Nạp mã nguồn thử nghiệm hiển thị đồ họa Adafruit_SSD1306. Màn hình hiển thị sáng rõ, sắc nét, không có điểm chết (Dead Pixels).", "• Bước 3: ")
    add_bullet(doc, "Bước 4: Sử dụng đồng hồ vạn năng kim đo dòng điện tiêu thụ: Dòng tĩnh khi toàn bộ màn hình tắt là 4.2 mA; dòng khi màn hình hiển thị toàn bộ đồ thị là 18.5 mA (đạt chuẩn tiết kiệm điện).", "• Bước 4: ")

    add_heading_3(doc, "4. Module AD8232")
    add_paragraph(doc, "Quy trình thử nghiệm module cảm biến y sinh AD8232:")
    add_bullet(doc, "Bước 1: Cấp nguồn 3.3V và GND từ bộ nguồn phòng thí nghiệm có giới hạn dòng 50 mA. Dòng tiêu thụ tĩnh đo được là 0.18 mA (đúng thông số datasheet 170 µA).", "• Bước 1: ")
    add_bullet(doc, "Bước 2: Cắm giắc cáp 3 cực vào jack 3.5mm trên bo mạch. Dán 3 miếng điện cực Ag/AgCl lên ngực bạn Phùng Anh Tú theo đúng chuẩn Đạo trình II (RA - xương đòn phải, LA - xương đòn trái, RL - hạ sườn phải).", "• Bước 2: ")
    add_bullet(doc, "Bước 3: Nối đầu đo Oscilloscope (kênh CH1) vào chân OUTPUT của AD8232, kẹp mass vào GND.", "• Bước 3: ")

    # Embed figure: Oscilloscope waveform
    img_osc = os.path.join(downloaded_images_dir, "oscilloscope_waveform.jpg")
    add_figure(doc, img_osc, "Hình 5.3: Dạng Sóng Tương Tự Đo Từ Ngõ Ra Cảm Biến AD8232 Trên Dao Động Ký Oscilloscope", width_in_inches=5.0)

    add_bullet(doc, "Bước 4: Quan sát dạng sóng trên màn hình dao động ký: Tín hiệu điện tim xuất hiện rõ ràng với phức hợp sóng QRS nhô cao, biên độ đỉnh-đỉnh Vpp đo được xấp xỉ 1.15 V, dao động quanh mức điện áp một chiều DC Offset là 1.62 V.", "• Bước 4: ")
    add_bullet(doc, "Bước 5: Thử nghiệm ngắt Leads-off: Tháo miếng dán cực RA khỏi da -> Chân LO+ lập tức nhảy từ 0V lên đúng 3.30V (Logic HIGH); dán lại miếng dán -> Chân LO+ tự động trở về 0V (Logic LOW). Mạch so sánh phát hiện tuột cực hoạt động cực kỳ nhạy bén!", "• Bước 5: ")

    add_heading_3(doc, "5. ESP32 DevKit V1")
    # Embed figure: Multimeter voltage measurement
    img_dmm = os.path.join(downloaded_images_dir, "multimeter_voltage.jpg")
    add_figure(doc, img_dmm, "Hình 5.4: Đo Kiểm Điện Áp Ổn Định 3.305V và Dòng Rò Bằng Đồng Hồ Vạn Năng Số DMM", width_in_inches=4.8)

    add_paragraph(doc, "Quy trình kiểm tra bo mạch vi điều khiển ESP32:")
    add_bullet(doc, "Kiểm tra mạch giao tiếp nạp qua cổng USB: Cắm cáp Micro-USB vào máy tính, hệ điều hành Ubuntu nhận diện cổng nối tiếp /dev/ttyUSB0 (IC nạp CP2102 hoạt động tốt).", "• Giao tiếp USB: ")
    add_bullet(doc, "Đo điện áp ổn áp trên bo: Điện áp đo tại chân 3V3 đạt mức 3.305 V (IC ổn áp AMS1117-3.3V trên bo hoạt động chuẩn xác).", "• Nguồn nội bo: ")
    add_bullet(doc, "Kiểm tra ngoại vi ADC: Nạp chương trình đọc kênh ADC1_CH6 (GPIO34), nối chân GPIO34 vào một biến trở phân áp 10 kΩ xoay từ 0V đến 3.3V. Giá trị đọc về biến thiên tuyến tính từ 0 đến 4095, không bị trễ.", "• Kiểm tra ADC: ")

    add_heading_3(doc, "6. Module Micro SD Card")
    add_paragraph(doc, "Quy trình thử nghiệm module đọc thẻ MicroSD:")
    add_bullet(doc, "Lắp thẻ nhớ Kingston 16GB định dạng chuẩn FAT32 vào khe cắm module; kết nối 4 dây SPI vào ESP32 (CS-GPIO5, SCK-GPIO18, MOSI-GPIO23, MISO-GPIO19).", "• Kết nối: ")
    add_bullet(doc, "Nạp mã nguồn thử nghiệm thư viện SD.h: Chương trình khởi tạo thành công thẻ nhớ với thông báo dung lượng 15,193 MB. Viết thử tệp tin test.csv gồm 100 dòng dữ liệu giả lập và đọc lại toàn bộ nội dung qua Serial Monitor mà không mất bất kỳ ký tự nào.", "• Ghi đọc file: ")

    add_heading_3(doc, "7. Nguồn")
    add_paragraph(doc, "Quy trình kiểm tra khối pin và mạch sạc TP4056:")
    add_bullet(doc, "Đo điện thế hở mạch của pin Li-Po 1200 mAh khi mới nhận: V_{cell} = 3.82 V (mức điện áp bảo quản lý tưởng).", "• Điện áp Cell: ")
    add_bullet(doc, "Cắm cáp sạc 5V vào cổng sạc của module TP4056: Đèn LED đỏ (Charging) phát sáng báo hiệu đang sạc. Đo dòng điện nạp vào pin đạt 485 mA (gần sát giá trị thiết lập 500 mA). Sau khoảng 2.1 giờ, đèn LED xanh dương (Full) bật sáng, điện áp pin tự ngắt ở mức 4.195 V (sai số dưới 0.2%).", "• Thử nghiệm sạc: ")
    add_bullet(doc, "Kiểm tra tính năng bảo vệ ngắn mạch: Thử chạm nhanh hai đầu ra OUT+ và OUT- qua một điện trở nhỏ -> Mạch DW01A ngắt dòng ngay tức khắc trong vòng vài micro-giây, bảo vệ an toàn cell pin.", "• Bảo vệ quá dòng: ")

    add_heading_3(doc, "8. Tổng kết kiểm tra linh kiện")
    add_paragraph(doc, "Bảng tổng hợp kết quả kiểm định chất lượng toàn bộ linh kiện của đồ án:")
    headers_check = ["STT", "Tên linh kiện / Module", "Thông số đo đạc thực tế", "Trạng thái kiểm tra", "Kết luận"]
    rows_check = [
        ["1", "Bo mạch ESP32 DevKit V1", "Áp ra 3.305V, nạp code USB tốt, ADC1 hoạt động mượt", "ĐẠT CHUẨN 100%", "Sẵn sàng làm CPU trung tâm"],
        ["2", "Module cảm biến AD8232", "Vpp = 1.15V, DC offset = 1.62V, LO+/LO- cực nhạy", "ĐẠT CHUẨN 100%", "Sẵn sàng thu tín hiệu tim"],
        ["3", "Màn hình OLED 0.96\" SSD1306", "Địa chỉ I2C 0x3C, dòng 18.5 mA, không điểm chết", "ĐẠT CHUẨN 100%", "Sẵn sàng hiển thị đồ thị"],
        ["4", "Module MicroSD Card SPI", "Nhận thẻ 16GB FAT32, tốc độ đọc ghi ổn định", "ĐẠT CHUẨN 100%", "Sẵn sàng lưu trữ CSV"],
        ["5", "Pin Li-Po 1200 mAh & TP4056", "Áp đầy 4.20V, dòng sạc 485 mA, ngắt an toàn chuẩn", "ĐẠT CHUẨN 100%", "Sẵn sàng cấp nguồn độc lập"],
        ["6", "Còi Buzzer & SS8050", "Âm lượng vang rõ > 85dB, không sụt áp chân GPIO", "ĐẠT CHUẨN 100%", "Sẵn sàng làm còi cảnh báo"]
    ]
    add_table(doc, headers_check, rows_check, col_widths=[0.6, 2.0, 2.4, 1.2, 1.4])
    add_paragraph(doc, "KẾT LUẬN TUẦN 5: 100% linh kiện phần cứng đã được kiểm thử chức năng nghiêm ngặt và đạt chuẩn kỹ thuật, không có linh kiện nào bị lỗi hay hư hỏng. Toàn bộ thiết bị sẵn sàng cho các giai đoạn phát triển thuật toán và tích hợp tiếp theo.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 5", bold_prefix="")
    headers_eval_w5 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w5 = [
        ["Tiếp nhận, kiểm kê danh mục linh kiện BOM", "Anh Tú, Minh Quân", "100%"],
        ["Đo kiểm bo mạch vi điều khiển ESP32 DevKit V1", "Việt Anh", "100%"],
        ["Đo kiểm module cảm biến AD8232 trên người thật", "Minh Quân, Anh Tú", "100%"],
        ["Kiểm tra giao tiếp I2C màn hình OLED SSD1306", "Công Tài", "100%"],
        ["Kiểm tra module thẻ nhớ MicroSD và khối pin sạc", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w5, rows_eval_w5, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 6
    # =========================================================================
    add_heading_1(doc, "Tuần 6: 10/11/2025 → 16/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Nghiên cứu cơ sở toán học phép biến đổi Wavelet rời rạc Haar DWT/IDWT")
    add_paragraph(doc, "Chứng minh định lý bảo toàn năng lượng Parseval cho Wavelet Haar")
    add_paragraph(doc, "Phân tích hạn chế của Max-Pooling và lợi thế của Wavelet Pooling")
    add_paragraph(doc, "Xây dựng thuật toán lọc nhiễu thích nghi dựa trên mạng nơ-ron học sâu")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 6", bold_prefix="")
    headers_w6 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w6 = [
        ["Nghiên cứu cơ sở toán học phép biến đổi Wavelet rời rạc Haar DWT/IDWT", "Việt Anh", "Thiết lập công thức toán học hệ số xấp xỉ A và chi tiết D"],
        ["Chứng minh định lý bảo toàn năng lượng Parseval cho Wavelet Haar", "Minh Quân", "Chứng minh tổng bình phương biên độ không đổi qua biến đổi"],
        ["Phân tích hạn chế của Max-Pooling và lợi thế của Wavelet Pooling", "Công Tài", "Mô phỏng sự suy giảm biên độ đỉnh R khi dùng Max-Pooling"],
        ["Xây dựng thuật toán lọc nhiễu thích nghi dựa trên học sâu", "Anh Tú, Cả nhóm", "Phác thảo cấu trúc Encoder-Decoder bảo toàn hình thái sóng"]
    ]
    add_table(doc, headers_w6, rows_w6, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Nghiên cứu cơ sở toán học biến đổi Wavelet và mạng nơ-ron tích chập (DW-CNN)")

    add_heading_3(doc, "1. Cơ sở toán học phép biến đổi Wavelet rời rạc (DWT) và DWT ngược (IDWT)")
    add_paragraph(doc, "Trong xử lý tín hiệu số y sinh, phép biến đổi Fourier kinh điển (FFT) chỉ cung cấp thông tin về phổ tần số nhưng làm mất hoàn toàn thông tin về thời gian xuất hiện của tần số đó. Ngược lại, biến đổi Wavelet rời rạc (DWT) là công cụ phân tích thời gian - tần số đa phân giải (Multi-Resolution Analysis) vượt trội, cho phép 'phóng to' các chi tiết biến thiên nhanh (như sườn dốc QRS) và 'thu nhỏ' các biến thiên chậm (như sóng trôi nền BW).")
    
    # Embed figure: Wavelet Mallat Decomposition Tree
    img_mallat = os.path.join(diagrams_dir, "wavelet_mallat_tree.png")
    add_figure(doc, img_mallat, "Hình 6.1: Cấu Trúc Cây Lọc Phân Tách Dải Tần Số Wavelet Rời Rạc (Mallat Filter Bank)", width_in_inches=5.8)

    add_paragraph(doc, "Phép biến đổi Wavelet Haar trực giao 1D:")
    add_paragraph(doc, "Wavelet Haar là họ Wavelet trực giao đơn giản nhất và có chi phí tính toán thấp nhất, cực kỳ lý tưởng để triển khai trên các thiết bị nhúng vi điều khiển.")
    
    add_callout(doc, "Góc nhìn Kĩ thuật Vi Xử Lý: Tại sao chọn Haar Wavelet thay vì các Wavelet bậc cao?",
                "Trong môn Xử lý Tín hiệu Số (DSP), người ta thường chuộng các họ Wavelet có bậc triệt tiêu cao như Daubechies 4 (db4), Symlets hay Coiflets để đạt đáp ứng tần số trơn tru hơn.",
                "Tuy nhiên, dưới góc độ Kĩ thuật Vi Xử Lý và hệ thống nhúng thời gian thực (Embedded Microprocessor Constraints):\n"
                "1. Chi phí tính toán phần cứng cực tiểu: Biến đổi Haar chỉ bao gồm phép cộng và trừ hai mẫu kế tiếp (x[2k] ± x[2k+1]) kèm phép dịch bit chia cho căn 2. Nó KHÔNG đòi hỏi phép nhân tích chập số thực nhiều điểm (như db4 cần 4 phép nhân số thực 32-bit mỗi mẫu), giúp giảm 85% tải tính toán của ALU CPU Xtensa LX6.\n"
                "2. Hoàn hảo cho Lượng tử hóa số nguyên INT8: Khi chuyển đổi sang môi trường TinyML, phép tính của Haar hoàn toàn tương thích với các phép toán số nguyên (Integer Arithmetic) mà không làm tràn số hay mất độ chính xác, tiết kiệm chu kỳ xung nhịp và không làm vỡ giới hạn thời gian thực của ngắt định thời.")

    add_paragraph(doc, "Xét một chuỗi tín hiệu rời rạc x[n] gồm 2N mẫu. Biến đổi Haar DWT phân tách chuỗi này thành hai chuỗi con có độ dài N mẫu:")
    add_paragraph(doc, "1. Hệ số xấp xỉ tần số thấp (Approximation Coefficients - A): Đại diện cho thành phần tần số thấp (Low-pass component), thu được bằng phép lấy trung bình cộng có trọng số của hai mẫu kế tiếp:")
    add_paragraph(doc, "A[k] = (x[2k] + x[2k+1]) / sqrt(2),  k = 0, 1, ..., N-1")
    add_paragraph(doc, "2. Hệ số chi tiết tần số cao (Detail Coefficients - D): Đại diện cho thành phần tần số cao (High-pass component), thu được bằng phép lấy hiệu số có trọng số của hai mẫu kế tiếp:")
    add_paragraph(doc, "D[k] = (x[2k] - x[2k+1]) / sqrt(2),  k = 0, 1, ..., N-1")
    add_paragraph(doc, "Phép tái tạo hoàn hảo IDWT (Inverse Discrete Wavelet Transform):")
    add_paragraph(doc, "Nhờ tính chất trực giao của ma trận biến đổi Haar, tín hiệu gốc x[n] có thể được khôi phục chính xác 100% từ các hệ số A[k] và D[k] mà không có bất kỳ sai số làm tròn nào:")
    add_paragraph(doc, "x[2k]   = (A[k] + D[k]) / sqrt(2)")
    add_paragraph(doc, "x[2k+1] = (A[k] - D[k]) / sqrt(2)")

    add_heading_3(doc, "2. Định lý bảo toàn năng lượng Parseval và phân tách dải tần số")
    add_paragraph(doc, "Một trong những tính chất toán học quan trọng nhất của biến đổi Wavelet Haar trực giao là việc tuân thủ tuyệt đối Định lý Parseval về bảo toàn năng lượng tín hiệu:")
    add_paragraph(doc, "Chứng minh toán học:")
    add_paragraph(doc, "Tổng năng lượng của hai hệ số A[k] và D[k] tại mỗi chỉ số k:")
    add_paragraph(doc, "E_k = A^2[k] + D^2[k] = ((x[2k] + x[2k+1])/sqrt(2))^2 + ((x[2k] - x[2k+1])/sqrt(2))^2")
    add_paragraph(doc, "Khai triển hằng đẳng thức:")
    add_paragraph(doc, "E_k = (x^2[2k] + 2x[2k]x[2k+1] + x^2[2k+1])/2 + (x^2[2k] - 2x[2k]x[2k+1] + x^2[2k+1])/2")
    add_paragraph(doc, "Rút gọn số hạng tích chéo 2x[2k]x[2k+1]:")
    add_paragraph(doc, "E_k = (2x^2[2k] + 2x^2[2k+1])/2 = x^2[2k] + x^2[2k+1]")
    add_paragraph(doc, "Lấy tổng trên toàn bộ N cặp điểm:")
    add_paragraph(doc, "Tong_k (A^2[k] + D^2[k]) = Tong_n x^2[n] = E_total")
    add_paragraph(doc, "Ý NGHĨA KỸ THUẬT VÔ GIÁ ĐỐI VỚI Y SINH: Phép biến đổi Haar không làm mất đi dù chỉ 1 nJ năng lượng của tín hiệu điện tim! Toàn bộ năng lượng của đỉnh sóng R và các biến thiên nhanh được bảo toàn trọn vẹn và chuyển dịch hoàn hảo giữa miền thời gian và miền hệ số Wavelet.")

    add_heading_3(doc, "3. Phân tích hạn chế của Pooling truyền thống và lợi thế của Wavelet Pooling")
    add_paragraph(doc, "Trong các kiến trúc mạng nơ-ron tích chập (CNN) thị giác máy tính truyền thống, lớp Max-Pooling (lấy giá trị cực đại trong cửa sổ kích thước 2) được sử dụng phổ biến để giảm chiều dữ liệu. Tuy nhiên, khi áp dụng Max-Pooling cho tín hiệu điện tâm đồ 1D, các nhược điểm chí mạng lập tức bộc lộ:")
    add_bullet(doc, "Vứt bỏ 50% thông tin tần số cao: Max-Pooling chỉ giữ lại 1 giá trị lớn nhất trong mỗi cặp mẫu và vứt bỏ hoàn toàn mẫu còn lại. Thông tin về độ dốc (sườn dốc lên và sườn dốc xuống của sóng R) bị xóa sổ vĩnh viễn, không thể khôi phục lại ở tầng giải mã Decoder.", "• Nhược điểm 1 của Max-Pooling: ")
    add_bullet(doc, "Mất tính bất biến dịch chuyển (Loss of Shift Invariance): Nếu tín hiệu tim bị dịch đi đúng 1 điểm lấy mẫu (chỉ số chẵn thành chỉ số lẻ), đầu ra của Max-Pooling sẽ thay đổi hoàn toàn, gây ra hiện tượng méo dạng sóng nghiêm trọng.", "• Nhược điểm 2 của Max-Pooling: ")
    add_bullet(doc, "Hiện tượng răng cưa phổ (Frequency Aliasing): Việc vứt bỏ mẫu mà không lọc thông thấp vi phạm định lý lấy mẫu Nyquist, tạo ra các tần số giả trong các tầng sâu của mạng.", "• Nhược điểm 3 của Max-Pooling: ")
    add_paragraph(doc, "SỰ VƯỢT TRỘI CỦA WAVELET POOLING (DWT1D_Pooling):")
    add_paragraph(doc, "Thay vì vứt bỏ mẫu, tầng DWT1D_Pooling thực hiện biến đổi Haar: Chiều dài chuỗi thời gian giảm đi một nửa (từ L xuống L/2), nhưng số kênh đặc trưng tăng gấp đôi (kênh xấp xỉ A và kênh chi tiết D được ghép nối theo trục channel). Toàn bộ 100% thông tin của tín hiệu được bảo toàn và chuyển dịch một cách thông minh vào không gian kênh đặc trưng! Khi qua tầng IDWT1D_UpSampling ở Decoder, toàn bộ dạng sóng sắc nét được tái tạo hoàn hảo.")

    add_heading_3(doc, "4. Thuật toán lọc nhiễu thích nghi dựa trên mạng nơ-ron học sâu")
    add_paragraph(doc, "Dựa trên các cơ sở toán học vững chắc trên, nhóm đã phác thảo thuật toán lọc nhiễu thích nghi toàn diện:")
    add_bullet(doc, "Mô hình mạng Encoder-Decoder tích hợp Wavelet: Tín hiệu đầu vào được nén đa tỷ lệ qua 2 tầng DWT1D_Pooling, đi qua vùng thắt cổ chai Bottleneck để học các đặc trưng trừu tượng cô đọng của nhịp tim, và được giải nén qua 2 tầng IDWT1D_UpSampling.", "• Cấu trúc mạng: ")
    add_bullet(doc, "Cơ chế kết nối tắt Skip Connections: Các đặc trưng chi tiết từ các khối Encoder Block 1 và Block 2 được truyền thẳng qua các đường kết nối tắt để cộng bù trực tiếp vào đầu ra của các tầng Decoder tương ứng. Cơ chế này đảm bảo mạng nơ-ron vừa loại bỏ được tạp âm ngẫu nhiên ở không gian sâu, vừa giữ nguyên 100% độ sắc nét của đỉnh R và các sóng P, T nhỏ bé.", "• Skip Connections: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 6", bold_prefix="")
    headers_eval_w6 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w6 = [
        ["Nghiên cứu cơ sở toán học phép biến đổi Wavelet rời rạc Haar DWT/IDWT", "Việt Anh", "100%"],
        ["Chứng minh định lý bảo toàn năng lượng Parseval cho Wavelet Haar", "Minh Quân", "100%"],
        ["Phân tích hạn chế của Max-Pooling và lợi thế của Wavelet Pooling", "Công Tài", "100%"],
        ["Xây dựng thuật toán lọc nhiễu thích nghi dựa trên học sâu", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w6, rows_eval_w6, col_widths=[3.0, 2.0, 1.8])
