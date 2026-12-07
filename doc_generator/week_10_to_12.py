# /home/vietanh/Downloads/ECG/doc_generator/week_10_to_12.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_10_to_12(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = "/home/vietanh/Downloads/ECG/downloaded_images"

    # =========================================================================
    # TUẦN 10
    # =========================================================================
    add_heading_1(doc, "Tuần 10: 08/12/2025 → 14/12/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thiết kế sơ đồ nguyên lý phần cứng chi tiết (Hardware Schematic Design)")
    add_paragraph(doc, "Phân tích nguyên lý khối nguồn và sạc pin TP4056 + DW01A + AMS1117-3.3V")
    add_paragraph(doc, "Sơ đồ giao tiếp AFE AD8232 với kênh ADC ESP32 và mạch đệm còi SS8050")
    add_paragraph(doc, "Bảng phân bổ chân kết nối phần cứng toàn hệ thống (Pinout Matrix)")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 10", bold_prefix="")
    headers_w10 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w10 = [
        ["Thiết kế sơ đồ khối tổng thể và sơ đồ nguyên lý chi tiết Schematic", "Minh Quân", "Bố trí mạch rõ ràng, phân vùng analog và digital chống nhiễu"],
        ["Xây dựng bảng ma trận phân bổ chân GPIO Pinout Matrix", "Việt Anh", "Kiểm tra kỹ các chân Strapping Pin và Input-Only GPIO34"],
        ["Thiết kế mạch kích còi buzzer Transistor SS8050 và diode 1N4148", "Công Tài", "Tính chọn điện trở phân cực Base Rb = 1 kΩ an toàn"],
        ["Thiết kế mạng tụ lọc nguồn LC/RC dập xung gai RF của module phát sóng", "Anh Tú, Minh Quân", "Tụ hóa Tantalum 220 µF song song tụ gốm 100 nF sát chân VDD"],
        ["Rà soát toàn diện thiết kế phần cứng và tổng kết tuần 10", "Cả nhóm", "Đảm bảo tuân thủ các quy tắc an toàn điện y tế IEC 60601-1"]
    ]
    add_table(doc, headers_w10, rows_w10, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Thiết kế sơ đồ nguyên lý mạch (Schematic) và layout phần cứng")

    add_heading_3(doc, "1. Phân tích nguyên lý khối nguồn và sạc pin TP4056 + AMS1117-3.3V")
    # Embed figure: TP4056 module photo
    img_tp4056_w10 = os.path.join(downloaded_images_dir, "tp4056_module.jpg")
    add_figure(doc, img_tp4056_w10, "Hình 10.1: Bo Mạch Quản Lý Sạc Pin Lithium TP4056 Tích Hợp Bảo Vệ DW01A", width_in_inches=4.8)

    add_paragraph(doc, "Trong các thiết bị y tế đo tín hiệu điện sinh học biên độ micro-Volt, nguồn điện là nguồn gốc của hơn 80% các sự cố nhiễu ký sinh. Nếu sử dụng nguồn điện lưới xoay chiều 220V qua adapter biến áp xung, điện dung ký sinh giữa cuộn sơ cấp và thứ cấp sẽ truyền xung nhiễu 50 Hz biên độ hàng Volt trực tiếp vào cơ thể người bệnh.")
    add_paragraph(doc, "Do đó, nhóm bắt buộc lựa chọn giải pháp Nguồn pin di động cách ly hoàn toàn (Isolated Battery Power):")
    add_bullet(doc, "Khối quản lý sạc pin TP4056: Sử dụng thuật toán sạc CC/CV (Constant Current / Constant Voltage) chuẩn hóa cho pin Li-Po. Trong giai đoạn dòng không đổi (CC), dòng sạc được giữ ở mức 500 mA. Khi điện áp pin đạt 4.2V, mạch chuyển sang giai đoạn áp không đổi (CV), dòng nạp giảm dần về 0 và tự ngắt.", "• Mạch sạc TP4056: ")
    add_bullet(doc, "Mạch bảo vệ an toàn cell pin DW01A + FS8205A: Mạch liên tục giám sát điện áp và dòng xả của pin. Nếu điện áp pin tụt xuống dưới 2.8V (ngưỡng quá xả), DW01A ngắt cổng điều khiển MOSFET FS8205A để cô lập cell pin, ngăn chặn hiện tượng pin bị chết dung lượng. Nếu xảy ra hiện tượng chập tải ngắn mạch (dòng xả > 3A), mạch lập tức ngắt trong vòng 10 micro-giây.", "• Mạch bảo vệ DW01A: ")
    add_bullet(doc, "Mạch ổn áp điện áp rơi thấp LDO AMS1117-3.3V: Chuyển đổi điện áp pin (biến thiên từ 3.0V đến 4.2V) về mức điện áp ổn định chính xác 3.30V. IC LDO có hệ số triệt tiêu gợn sóng nguồn PSRR đạt trên 60 dB, cung cấp đường nguồn siêu sạch cho mạch analog AD8232.", "• Mạch ổn áp LDO: ")

    add_heading_3(doc, "2. Sơ đồ giao tiếp AFE AD8232 với kênh ADC ESP32")
    # Embed figure: AD8232 architecture diagram
    img_ad8232_w10 = os.path.join(diagrams_dir, "ad8232_architecture.png")
    add_figure(doc, img_ad8232_w10, "Hình 10.2: Sơ đồ Giao Tiếp Tín Hiệu Tương Tự và Ngõ Ra Số Của Chip AD8232 Với Vi Xử Lý ESP32", width_in_inches=5.8)

    add_paragraph(doc, "Đường truyền tín hiệu từ module cảm biến AD8232 sang ESP32 được thiết kế theo đúng nguyên tắc bảo toàn toàn vẹn tín hiệu (Signal Integrity):")
    add_bullet(doc, "Chân OUTPUT: Xuất điện áp tương tự sau khuếch đại (dao động từ 0.5V đến 2.8V). Đường mạch này được nối thẳng vào chân GPIO34 (ADC1_CH6) của ESP32. Chiều dài đường mạch được giữ ngắn nhất có thể (< 3 cm) và được bọc lót bởi hai đường mass GND hai bên (Coplanar Waveguide Shielding) để ngăn chặn hiện tượng cảm ứng xung từ các đường xung nhịp số.", "• Đường đo Analog: ")
    add_bullet(doc, "Chân LO+ và LO-: Xuất mức logic số (0V hoặc 3.3V). Được nối tương ứng vào GPIO4 và GPIO15. Khi xảy ra tuột miếng dán điện cực, các chân này kích hoạt ngắt phần cứng ngoài (External Interrupt) trên vi xử lý để chuyển ngay sang chế độ cảnh báo.", "• Đường báo Leads-off: ")
    add_bullet(doc, "Chân SDN: Nối với chân GPIO13 của ESP32 để vi điều khiển có thể chủ động ngắt nguồn chip AD8232 khi đưa hệ thống vào chế độ Deep-sleep.", "• Đường điều khiển SDN: ")

    add_heading_3(doc, "3. Mạch đệm kích còi báo động nhịp tim dùng Transistor SS8050")
    add_paragraph(doc, "Sơ đồ nguyên lý mạch kích còi chip Piezo Buzzer 5V:")
    add_bullet(doc, "Transistor công tắc NPN SS8050: Có khả năng chịu dòng cực góp tối đa lên tới 1.5A, độ lợi dòng hfe từ 120 đến 200, hoàn toàn dư sức gánh tải dòng 40 mA của còi chip.", "• Transistor SS8050: ")
    add_bullet(doc, "Điện trở hạn dòng cực Base (Rb = 1 kΩ): Tính toán dòng kích mở bão hòa Transistor: I_b = (3.3V - 0.7V) / 1000 = 2.6 mA. Với hệ số hfe = 120, dòng cực góp cho phép lên tới Ic_sat = 2.6 mA x 120 = 312 mA >> 40 mA, đảm bảo Transistor rơi vào vùng bão hòa hoàn toàn, điện áp rơi Vce_sat < 0.2V, còi kêu to nhất.", "• Điện trở Rb: ")
    add_bullet(doc, "Diode dập xung ngược Flyback 1N4148: Mắc song song phân cực ngược với còi Buzzer. Khi Transistor ngắt đột ngột, từ trường trong cuộn cảm còi sụp đổ sinh ra sức điện động ngược hàng chục Volt; diode 1N4148 sẽ mở thông để xả dòng tự cảm này về nguồn, bảo vệ an toàn cho Transistor và ESP32.", "• Diode Flyback: ")

    add_heading_3(doc, "4. Bảng phân bổ chân kết nối phần cứng toàn hệ thống (Pinout Matrix)")
    add_paragraph(doc, "Bảng tổng hợp ma trận phân bổ 30 chân cắm của vi xử lý ESP32 DevKit V1 trong đề tài:")
    headers_pinout = ["Chân ESP32", "Tên chức năng phần cứng", "Thiết bị kết nối ngoại vi", "Loại tín hiệu", "Giải trình lý do kỹ thuật"]
    rows_pinout = [
        ["GPIO34", "ADC1_CH6", "Chân OUTPUT của AD8232", "Analog Input", "Chân Input-Only thuần túy, thuộc ADC1, không bị xung đột WiFi"],
        ["GPIO4", "RTCIO10 / ADC2_CH0", "Chân LO+ của AD8232", "Digital Input (Ngắt)", "Hỗ trợ ngắt RTC đánh thức CPU từ chế độ Deep-sleep"],
        ["GPIO15", "RTCIO13 / ADC2_CH3", "Chân LO- của AD8232", "Digital Input (Ngắt)", "Chân ngắt ngoài báo tuột điện cực âm"],
        ["GPIO13", "RTCIO14 / TOUCH4", "Chân SDN của AD8232", "Digital Output", "Điều khiển kéo LOW tắt chip AD8232 khi ngủ sâu"],
        ["GPIO21", "I2C_SDA (Wire)", "Chân SDA của OLED SSD1306", "Digital I/O (I2C)", "Giao tiếp dữ liệu I2C tốc độ cao 400 kHz"],
        ["GPIO22", "I2C_SCL (Wire)", "Chân SCL của OLED SSD1306", "Digital Output (I2C)", "Xung nhịp đồng bộ giao tiếp I2C"],
        ["GPIO5", "VSPI_CS / SS", "Chân CS của Module MicroSD", "Digital Output (SPI)", "Chân chọn chip bus SPI thẻ nhớ"],
        ["GPIO18", "VSPI_SCK", "Chân SCK của Module MicroSD", "Digital Output (SPI)", "Xung nhịp bus SPI thẻ nhớ"],
        ["GPIO23", "VSPI_MOSI", "Chân MOSI của Module MicroSD", "Digital Output (SPI)", "Đường truyền dữ liệu từ ESP32 ghi vào thẻ"],
        ["GPIO19", "VSPI_MISO", "Chân MISO của Module MicroSD", "Digital Input (SPI)", "Đường nhận dữ liệu từ thẻ về ESP32"],
        ["GPIO2", "LEDC_CH0 / PWM", "Cực Base Transistor SS8050", "Digital Output (PWM)", "Phát xung PWM 2.7 kHz điều khiển còi chip Buzzer"],
        ["GPIO0", "RTCIO11 / BOOT", "Nút nhấn chọn chế độ Mode", "Digital Input (Pull-up)", "Nút nhấn chuyển chế độ LIVE / BENCHMARK"],
        ["3V3", "VCC_3V3", "Chân VCC của tất cả các module", "Power (3.3V)", "Đường nguồn 3.3V ổn định từ IC AMS1117-3.3V"],
        ["GND", "GND_SYSTEM", "Chân GND của tất cả các module", "Power (0V)", "Mặt phẳng mass chung toàn mạch (Common Ground)"]
    ]
    add_table(doc, headers_pinout, rows_pinout, col_widths=[0.9, 1.4, 1.8, 1.2, 1.9])

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 10", bold_prefix="")
    headers_eval_w10 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w10 = [
        ["Thiết kế sơ đồ khối tổng thể và sơ đồ nguyên lý chi tiết Schematic", "Minh Quân", "100%"],
        ["Xây dựng bảng ma trận phân bổ chân GPIO Pinout Matrix", "Việt Anh", "100%"],
        ["Thiết kế mạch kích còi buzzer Transistor SS8050 và diode 1N4148", "Công Tài", "100%"],
        ["Thiết kế mạng tụ lọc nguồn LC/RC dập xung gai RF của module phát sóng", "Anh Tú, Minh Quân", "100%"],
        ["Rà soát toàn diện thiết kế phần cứng và tổng kết tuần 10", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w10, rows_eval_w10, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 11
    # =========================================================================
    add_heading_1(doc, "Tuần 11: 15/12/2025 → 21/12/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Mua đồ về hàn mạch cho chắc chắn hơn")
    add_paragraph(doc, "Lắp ráp mô hình thực nghiệm trên Breadboard và đo kiểm tín hiệu analog")
    add_paragraph(doc, "Khảo sát hiện tượng sụt áp nguồn và giải pháp bổ sung tụ Tantalum 220µF")
    add_paragraph(doc, "Kiểm tra tín hiệu cảnh báo Leads-off (LO+, LO-) khi tuột điện cực")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 11", bold_prefix="")
    headers_w11 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w11 = [
        ["Mua phíp đồng đục lỗ FR4, dây bẹ và đế cắm header", "Minh Quân, Anh Tú", "Chuẩn bị đồ nghề mỏ hàn, thiếc chì và nhựa thông"],
        ["Cắm thử nghiệm toàn bộ mạch trên Breadboard", "Công Tài", "Kiểm tra các đường tiếp xúc cơ học và đo điện áp tĩnh VDD"],
        ["Đo kiểm tín hiệu điện tim thật trên Oscilloscope", "Việt Anh, Minh Quân", "Đo kiểm dạng sóng đỉnh R và biên độ Vpp 1.15V"],
        ["Khảo sát hiện tượng sụt áp và hàn bổ sung tụ Tantalum", "Anh Tú, Cả nhóm", "Mắc tụ Tantalum 220 µF dập tắt hoàn toàn sụt áp nguồn"],
        ["Kiểm tra ngắt Leads-off và tổng kết tuần 11", "Cả nhóm", "Xác nhận tín hiệu LO+ LO- nhảy logic chuẩn 3.3V"]
    ]
    add_table(doc, headers_w11, rows_w11, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Mua đồ về hàn mạch cho chắc chắn hơn")
    # Embed figure: Soldering PCB photo
    img_solder = os.path.join(downloaded_images_dir, "soldering_pcb.jpg")
    add_figure(doc, img_solder, "Hình 11.1: Quá Trình Gia Công Hàn Mạch Thực Nghiệm Lên Bo Mạch Phíp Thủy Tinh FR4", width_in_inches=5.0)

    add_paragraph(doc, "Trong giai đoạn đầu khi cắm mạch trên bo mạch thực nghiệm Breadboard màu trắng, nhóm nhận thấy các tiếp điểm lá đồng bên trong Breadboard có điện trở tiếp xúc dao động (khoảng 0.5 Ω đến 2 Ω) và điện dung ký sinh giữa các rãnh cắm lân cận lên tới 5 pF - 10 pF. Khi người thử nghiệm chỉ cần chạm nhẹ vào dây cắm jumper hoặc dịch chuyển bo mạch, tín hiệu analog trên màn hình dao động ký lập tức bị nhảy loạn xạ và mất kết nối bus I2C.")
    add_paragraph(doc, "Quyết định kỹ thuật của nhóm:")
    add_bullet(doc, "Mua bo mạch phíp thủy tinh đục lỗ chất lượng cao (FR4 Double-sided Prototype PCB) kích thước 9 cm x 15 cm với các lỗ mạ thiếc khoảng cách chuẩn 2.54 mm.", "• Mua bo FR4: ")
    add_bullet(doc, "Mua đầy đủ hàng rào cắm chân cắm (Female Header Sockets) để hàn cố định lên bo phíp. Nhờ đó, các module đắt tiền (ESP32 DevKit, AD8232, OLED SSD1306, MicroSD Adapter) vẫn có thể tháo lắp linh hoạt khi cần nạp mã hoặc thay thế mà mối nối vật lý vẫn chắc chắn tuyệt đối, không bao giờ bị lỏng lẻo.", "• Đế cắm Header: ")
    add_bullet(doc, "Mua dây đồng tráng men (Magnet Wire) và dây bẹ nhiều màu chuyên dụng để đi dây ở mặt dưới, hàn các đường mass chung (Ground Plane) bằng dây đồng trần bản rộng nhằm giảm tối đa trở kháng đường mass.", "• Dây dẫn & Thiếc hàn: ")

    add_heading_3(doc, "2. Lắp ráp mô hình thực nghiệm và đo kiểm tín hiệu analog bằng Oscilloscope")
    # Embed figure: Oscilloscope waveform
    img_osc_w11 = os.path.join(downloaded_images_dir, "oscilloscope_waveform.jpg")
    add_figure(doc, img_osc_w11, "Hình 11.2: Dạng Sóng Điện Tâm Đồ Sau Khi Hàn Mạch FR4 Đo Kiểm Trên Oscilloscope", width_in_inches=5.0)

    add_paragraph(doc, "Sau khi hoàn thành việc cắm và hàn đế cắm, nhóm tiến hành đo kiểm dạng sóng thực tế:")
    add_bullet(doc, "Kết quả đo trên Oscilloscope: Dạng sóng điện tim Đạo trình II hiển thị cực kỳ rõ ràng, đường nền ổn định ở mức DC Offset = 1.62 V.", "• Kết quả đo: ")
    add_bullet(doc, "Biên độ phức hợp QRS: Đo được Vpp = 1.15 V, các đỉnh sóng nhọn R hiển thị sắc nét với độ rộng khoảng 80 ms, sóng P và sóng T xuất hiện cân đối.", "• Đặc tính sóng: ")

    add_heading_3(doc, "3. Khảo sát hiện tượng sụt áp nguồn và giải pháp bổ sung tụ Tantalum 220µF")
    # Embed figure: Tantalum capacitor photo
    img_tantalum = os.path.join(downloaded_images_dir, "tantalum_capacitor.jpg")
    add_figure(doc, img_tantalum, "Hình 11.3: Tụ Hóa Tantalum SMD 220µF Nội Trở ESR Siêu Nhỏ Triệt Sụt Áp Nguồn", width_in_inches=4.8)

    add_paragraph(doc, "Trong quá trình chạy thử nghiệm, nhóm phát hiện một hiện tượng sụt áp nguồn bí hiểm:")
    add_paragraph(doc, "Hiện tượng: Cứ mỗi khi màn hình OLED bật sáng toàn bộ 8192 điểm ảnh (đồ thị có nhiều nét vẽ) hoặc khi thẻ MicroSD kích hoạt lệnh ghi khối Flash (Block Write), điện áp trên đường 3.3V của ESP32 bị sụt đột ngột xuống còn 2.85V trong khoảng thời gian 15 micro-giây. Cú sụt áp này khiến khối Brownout Detector của ESP32 lập tức kích hoạt ngắt Reset hệ thống!")
    add_paragraph(doc, "Giải pháp kỹ thuật của nhóm:")
    add_bullet(doc, "Bổ sung một tụ hóa Tantalum dung lượng 220 µF (điện áp định mức 10V, kích thước chân dán Case D) mắc song song với một tụ gốm nhiều lớp MLCC 100 nF đặt ngay sát chân cấp nguồn VDD của module ESP32.", "• Tụ Tantalum: ")
    add_bullet(doc, "Nguyên lý: Tụ Tantalum có nội trở tương đương ESR cực nhỏ (< 0.1 Ω) và khả năng phóng điện tức thời cực nhanh, hoạt động như một hồ chứa năng lượng dự phòng bù đắp dòng điện đỉnh 120 mA cho chip trong những micro-giây tải nặng.", "• Cơ chế bù áp: ")
    add_bullet(doc, "Kết quả sau khi bổ sung tụ: Dao động điện áp trên đường 3.3V giảm xuống dưới 15 mV, loại bỏ 100% hiện tượng sập nguồn Brownout Reset!", "• Kết quả: ")

    add_heading_3(doc, "4. Kiểm tra tín hiệu cảnh báo Leads-off (LO+, LO-) khi tuột điện cực")
    add_paragraph(doc, "Kiểm tra hoạt động của mạch so sánh phát hiện tuột điện cực:")
    add_bullet(doc, "Khi cả 3 điện cực tiếp xúc tốt với da người: Điện áp tại hai chân LO+ và LO- luôn duy trì ở mức 0.05 V (Logic LOW).", "• Tiếp xúc tốt: ")
    add_bullet(doc, "Khi bóc miếng dán RA khỏi da: Chân LO+ lập tức bật lên mức 3.30 V (Logic HIGH) trong vòng 2 mili-giây.", "• Tuột cực RA: ")
    add_bullet(doc, "Khi bóc miếng dán LA khỏi da: Chân LO- lập tức bật lên mức 3.30 V (Logic HIGH).", "• Tuột cực LA: ")
    add_paragraph(doc, "Firmware thiết lập ngắt ngoài trên hai chân GPIO4 và GPIO15 với chế độ RISING. Khi có ngắt, vi xử lý lập tức tạm dừng luồng suy luận AI, xuất thông báo 'LEAD OFF DETECTED' lên màn hình OLED và phát tiếng bíp cảnh báo.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 11", bold_prefix="")
    headers_eval_w11 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w11 = [
        ["Mua phíp đồng đục lỗ FR4, dây bẹ và đế cắm header", "Minh Quân, Anh Tú", "100%"],
        ["Cắm thử nghiệm toàn bộ mạch trên Breadboard", "Công Tài", "100%"],
        ["Đo kiểm tín hiệu điện tim thật trên Oscilloscope", "Việt Anh, Minh Quân", "100%"],
        ["Khảo sát hiện tượng sụt áp và hàn bổ sung tụ Tantalum", "Anh Tú, Cả nhóm", "100%"],
        ["Kiểm tra ngắt Leads-off và tổng kết tuần 11", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w11, rows_eval_w11, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 12
    # =========================================================================
    add_heading_1(doc, "Tuần 12: 22/12/2025 → 28/12/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Cấu hình phân vùng bộ nhớ Huge APP (3MB No OTA) trong Arduino IDE / ESP-IDF")
    add_paragraph(doc, "Tích hợp thư viện TensorFlow Lite for Microcontrollers (TFLM)")
    add_paragraph(doc, "Cấu hình con trỏ Tensor Arena 180 KB và khởi tạo MicroInterpreter")
    add_paragraph(doc, "Chạy bài kiểm tra suy luận giả lập (Dummy Inference Test) trên vi điều khiển")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 12", bold_prefix="")
    headers_w12 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w12 = [
        ["Cấu hình tệp phân vùng nhớ partitions.csv (Huge APP 3MB)", "Việt Anh", "Mở rộng Flash app0 từ 1.25 MB lên 3.0 MB loại bỏ OTA"],
        ["Tích hợp bộ khung thư viện TensorFlow Lite for Microcontrollers", "Việt Anh, Minh Quân", "Nhập khẩu AllOpsResolver và tối ưu hóa cờ biên dịch Xtensa"],
        ["Khai báo con trỏ Tensor Arena 180 KB tĩnh trong bộ nhớ DRAM", "Công Tài", "Khởi tạo đối tượng tĩnh static_interpreter chống phân mảnh Heap"],
        ["Lập trình script nạp vector dữ liệu giả lập Dummy Inference Test", "Anh Tú, Cả nhóm", "Đo thời gian thực thi hàm Invoke() và kiểm tra mã trả về"]
    ]
    add_table(doc, headers_w12, rows_w12, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Cấu hình môi trường phát triển và nhúng thư viện TFLite Micro trên ESP32")

    add_heading_3(doc, "1. Cấu hình phân vùng bộ nhớ Huge APP (3MB No OTA) trong Arduino IDE / ESP-IDF")
    add_paragraph(doc, "Mặc định, chip nhớ SPI Flash 4 MB (32 Mbit) trên ESP32 DevKit V1 được nhà sản xuất chia theo bảng phân vùng chuẩn (Default Partition Scheme):")
    add_bullet(doc, "Phân vùng ứng dụng chính (app0): Chỉ có dung lượng 1.25 MB (1,310,720 bytes).", "• Cấu hình mặc định: ")
    add_bullet(doc, "Phân vùng ứng dụng dự phòng (app1 - OTA): Chiếm 1.25 MB để nạp firmware qua sóng WiFi không dây.", "• Phân vùng OTA: ")
    add_bullet(doc, "Phân vùng hệ thống tệp SPIFFS/LittleFS: Chiếm 1.4 MB.", "• Phân vùng SPIFFS: ")
    add_paragraph(doc, "VẤN ĐỀ KỸ THUẬT NẢY SINH: Trong dự án của nhóm, mảng hằng số mô hình học sâu model_data.h đã chiếm tới 445 KB Flash. Khi biên dịch cùng với toàn bộ mã nguồn hệ điều hành FreeRTOS, thư viện TensorFlow Lite Micro, thư viện đồ họa Adafruit SSD1306 và thư viện thẻ nhớ SD, tổng dung lượng tệp nhị phân .bin lên tới 1.48 MB. Nếu để cấu hình mặc định, trình biên dịch sẽ báo lỗi nghiêm trọng:")
    add_paragraph(doc, "'region `irom0_0_seg' overflowed by 234192 bytes - Error compiling for board ESP32 Dev Module!'")
    add_paragraph(doc, "Giải pháp kỹ thuật của nhóm:")
    add_paragraph(doc, "Nhóm chuyển sang cấu hình phân vùng bộ nhớ tùy biến mang tên Huge APP (3MB No OTA):")
    add_bullet(doc, "Loại bỏ hoàn toàn phân vùng OTA không cần thiết (vì đây là thiết bị y tế hoạt động độc lập).", "• Bỏ OTA: ")
    add_bullet(doc, "Mở rộng phân vùng ứng dụng app0 lên tới 3,145,728 bytes (đúng 3.0 MB).", "• Mở rộng app0: ")
    add_bullet(doc, "Phần dung lượng còn lại 1.0 MB dành cho phân vùng NVS (Non-Volatile Storage) và SPIFFS để lưu cấu hình người dùng.", "• Phân vùng NVS: ")
    add_paragraph(doc, "Nội dung tệp cấu hình phân vùng partitions.csv:")

    code_partition = """# Tệp cấu hình phân vùng: partitions.csv (Huge APP 3MB)
# Name,   Type, SubType, Offset,  Size,     Flags
nvs,      data, nvs,     0x9000,  0x5000,
otadata,  data, ota,     0xe000,  0x2000,
app0,     app,  ota_0,   0x10000, 0x300000,
spiffs,   data, spiffs,  0x310000,0xF0000,
"""
    add_code_block(doc, code_partition, "Bảng phân vùng Huge APP (3MB) mở rộng không gian Flash cho mô hình AI")

    add_heading_3(doc, "2. Tích hợp thư viện TensorFlow Lite for Microcontrollers (TFLM)")
    add_paragraph(doc, "TensorFlow Lite for Microcontrollers (TFLM) là bộ khung phần mềm mã nguồn mở được thiết kế riêng để chạy các mô hình học máy trên các vi điều khiển và bộ xử lý số tín hiệu DSP không có hệ điều hành chuẩn.")
    add_paragraph(doc, "Quy trình tích hợp vào dự án:")
    add_bullet(doc, "Nhập khẩu các tệp tiêu đề cốt lõi của TFLite Micro:", "• Khai báo thư viện: ")
    add_bullet(doc, "#include <TensorFlowLite_ESP32.h>", "- Header 1: ")
    add_bullet(doc, "#include \"tensorflow/lite/micro/all_ops_resolver.h\"", "- Header 2: ")
    add_bullet(doc, "#include \"tensorflow/lite/micro/micro_interpreter.h\"", "- Header 3: ")
    add_bullet(doc, "#include \"tensorflow/lite/schema/schema_generated.h\"", "- Header 4: ")
    add_bullet(doc, "Sử dụng bộ giải quyết toán tử AllOpsResolver: Đăng ký toàn bộ các toán tử tích chập Conv1D, cộng Add, kích hoạt ReLU và biến đổi mảng đã được tối ưu hóa tập lệnh cho vi kiến trúc Xtensa LX6.", "• AllOpsResolver: ")

    add_heading_3(doc, "3. Cấu hình con trỏ Tensor Arena 180 KB và khởi tạo MicroInterpreter")
    add_paragraph(doc, "Mã nguồn C++ khởi tạo bộ thông dịch viên TFLite Micro trong hàm setup():")

    code_tflm_setup = """// Trích đoạn mã nguồn khởi tạo TFLite Micro trong esp32_ecg_dwcnn.ino
#include "model_data.h"

// 1. Cấp phát tĩnh Tensor Arena 180 KB trong SRAM nội vi
constexpr int kTensorArenaSize = 180 * 1024;
alignas(16) static uint8_t tensor_arena[kTensorArenaSize];

// 2. Khai báo các đối tượng con trỏ TFLite Micro
const tflite::Model* model = nullptr;
tflite::MicroInterpreter* interpreter = nullptr;
TfLiteTensor* input_tensor = nullptr;
TfLiteTensor* output_tensor = nullptr;

void init_tinyml_engine() {
    Serial.println("[*] Dang khoi tao dong co TinyML TFLite Micro...");
    
    // 3. Nạp mô hình FlatBuffer từ mảng PROGMEM trong Flash
    model = tflite::GetModel(g_model_data);
    if (model->version() != TFLITE_SCHEMA_VERSION) {
        Serial.println("[!] Loi: Phien ban Schema TFLite khong khop!");
        while (1);
    }
    
    // 4. Khởi tạo Op Resolver đăng ký các toán tử
    static tflite::AllOpsResolver resolver;
    
    // 5. Khởi tạo đối tượng MicroInterpreter
    static tflite::MicroInterpreter static_interpreter(
        model, resolver, tensor_arena, kTensorArenaSize, nullptr
    );
    interpreter = &static_interpreter;
    
    // 6. Cấp phát bộ nhớ cho các tensor trong Tensor Arena
    TfLiteStatus allocate_status = interpreter->AllocateTensors();
    if (allocate_status != kTfLiteOk) {
        Serial.println("[!] Loi nghiem trong: AllocateTensors() that bai!");
        while (1);
    }
    
    // 7. Lấy con trỏ truy xuất trực tiếp vào Tensor đầu vào và đầu ra
    input_tensor = interpreter->input(0);
    output_tensor = interpreter->output(0);
    
    Serial.printf("[*] Khoi tao TinyML thanh cong! Kich thuoc Tensor Arena da dung: %d bytes\\n",
                  interpreter->arena_used_bytes());
}
"""
    add_code_block(doc, code_tflm_setup, "Khởi tạo TFLite MicroInterpreter và cấp phát Tensor Arena trên ESP32")

    add_heading_3(doc, "4. Chạy bài kiểm tra suy luận giả lập (Dummy Inference Test) trên vi điều khiển")
    add_paragraph(doc, "Trước khi đưa dữ liệu cảm biến thật vào suy luận, nhóm đã nạp một vector 512 mẫu số nguyên giả lập (Dummy Input Vector) vào input_tensor và gọi hàm interpreter->Invoke() để kiểm tra độ ổn định của hệ thống:")
    add_bullet(doc, "Kết quả gọi hàm Invoke(): Trả về mã trạng thái kTfLiteOk (0) thành công mỹ mãn.", "• Mã trạng thái: ")
    add_bullet(doc, "Dung lượng bộ nhớ Arena thực tế tiêu tốn: interpreter->arena_used_bytes() báo cáo chính xác 174,112 bytes (~ 170.03 KB), hoàn toàn nằm gọn trong 180 KB đã cấp phát.", "• Bộ nhớ sử dụng: ")
    add_bullet(doc, "Thời gian thực thi suy luận đo bằng hàm micros(): 412,230 micro-giây (tương đương 412.23 ms tại tần số xung nhịp CPU 240 MHz).", "• Thời gian suy luận: ")
    add_paragraph(doc, "KẾT LUẬN TUẦN 12: Động cơ Trí tuệ nhân tạo biên TinyML đã vận hành hoàn hảo và trơn tru trên vi điều khiển ESP32, khẳng định tính khả thi tuyệt đối của việc nhúng mô hình học sâu khử nhiễu điện tâm đồ trong một hệ thống nhúng thời gian thực.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 12", bold_prefix="")
    headers_eval_w12 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w12 = [
        ["Cấu hình tệp phân vùng nhớ partitions.csv (Huge APP 3MB)", "Việt Anh", "100%"],
        ["Tích hợp bộ khung thư viện TensorFlow Lite for Microcontrollers", "Việt Anh, Minh Quân", "100%"],
        ["Khai báo con trỏ Tensor Arena 180 KB tĩnh trong bộ nhớ DRAM", "Công Tài", "100%"],
        ["Lập trình script nạp vector dữ liệu giả lập Dummy Inference Test", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w12, rows_eval_w12, col_widths=[3.0, 2.0, 1.8])
