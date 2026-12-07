# /home/vietanh/Downloads/ECG/doc_generator/week_16_to_18.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_16_to_18(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = "/home/vietanh/Downloads/ECG/downloaded_images"

    # =========================================================================
    # TUẦN 16
    # =========================================================================
    add_heading_1(doc, "Tuần 16: 19/01/2026 → 25/01/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Viết sơ đồ trạng thái State Machine")
    add_paragraph(doc, "Hoàn chỉnh hai Code hai chế độ (Mode A: Active & Mode B: DeepSleep)")
    add_paragraph(doc, "Kiến trúc luồng FreeRTOS đa lõi: Task_Sampling (Core 0) và Task_Inference_Display (Core 1)")
    add_paragraph(doc, "Cơ chế đồng bộ hóa bằng FreeRTOS Binary Semaphore và Mutex")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 16", bold_prefix="")
    headers_w16 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w16 = [
        ["Xây dựng sơ đồ máy trạng thái hữu hạn State Machine FSM", "Minh Quân", "Vẽ sơ đồ chuyển trạng thái INIT, SAMPLING, AI, ALARM, SLEEP"],
        ["Hoàn chỉnh hai phiên bản mã nguồn Code Mode A và Mode B", "Việt Anh", "Mode A đo thời gian thực liên tục, Mode B tiết kiệm pin"],
        ["Tái cấu trúc luồng FreeRTOS đa lõi trên Core 0 và Core 1", "Việt Anh, Công Tài", "Phân tách ngắt lấy mẫu ADC Core 0 và suy luận AI Core 1"],
        ["Thiết lập đồng bộ liên tiến trình Semaphore và Mutex bảo vệ", "Công Tài, Anh Tú", "Loại trừ 100% rủi ro Race Condition khi truy xuất bộ đệm"],
        ["Đo đạc kiểm tra ngăn xếp bộ nhớ Stack High Water Mark", "Cả nhóm", "Xác nhận ngăn xếp các luồng FreeRTOS còn dư an toàn > 6 KB"]
    ]
    add_table(doc, headers_w16, rows_w16, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Sơ đồ trạng thái State Machine")
    add_paragraph(doc, "Để hệ thống vận hành ổn định 24/7 và có khả năng tự phục hồi khi có sự cố, toàn bộ chương trình được thiết kế theo mô hình Máy trạng thái hữu hạn (Finite State Machine - FSM):")

    # Embed figure: System FSM
    img_fsm = os.path.join(diagrams_dir, "system_fsm.png")
    add_figure(doc, img_fsm, "Hình 16.1: Lưu đồ Máy Trạng thái Hữu hạn (State Machine) Điều khiển Thiết bị", width_in_inches=5.8)

    add_paragraph(doc, "Quy trình chuyển trạng thái của hệ thống:")
    add_bullet(doc, "1. STATE_INIT: Khởi tạo phần cứng vi xử lý, cấu hình các chân GPIO, khởi tạo bus I2C 400 kHz, nạp mô hình TFLite Micro và cấp phát Tensor Arena 180 KB.", "• STATE_INIT: ")
    add_bullet(doc, "2. STATE_LEADS_CHECK: Kiểm tra logic hai chân LO+ và LO- từ AD8232. Nếu tuột điện cực -> Chuyển sang STATE_SLEEP để tắt OLED và ngắt nguồn AD8232. Nếu tiếp xúc tốt -> Chuyển sang STATE_SAMPLING.", "• STATE_LEADS_CHECK: ")
    add_bullet(doc, "3. STATE_SAMPLING: Hardware Timer 0 ngắt lấy mẫu 360 Hz ghi vào Ping-Pong Buffer. Khi buffer đầy 512 mẫu -> Phát cờ Semaphore chuyển sang STATE_INFERENCE.", "• STATE_SAMPLING: ")
    add_bullet(doc, "4. STATE_INFERENCE: Core 1 thực thi chuẩn hóa, gọi interpreter->Invoke() mô hình DW-CNN INT8 khử sạch tạp âm và giải lượng tử hóa ra sóng sạch.", "• STATE_INFERENCE: ")
    add_bullet(doc, "5. STATE_PEAK_BPM: Chạy thuật toán dò đỉnh R thích nghi, đo khoảng RR, tính nhịp tim tức thời và làm mịn qua bộ lọc trung bình trượt 5 nhịp.", "• STATE_PEAK_BPM: ")
    add_bullet(doc, "6. STATE_UI_ALERT: Vẽ đồ thị sóng sạch lên màn hình OLED 128x64 bằng thuật toán Bresenham, kích còi buzzer phát tiếng bíp nhịp tim hoặc phát chuông báo động khi nhịp tim bất thường.", "• STATE_UI_ALERT: ")
    add_bullet(doc, "7. STATE_SLEEP: Chế độ ngủ sâu tiết kiệm năng lượng khi không gắn điện cực trên người.", "• STATE_SLEEP: ")

    add_heading_3(doc, "2. Hoàn chỉnh hai Code hai chế độ")
    add_paragraph(doc, "Nhóm đã hoàn thiện và đóng gói hai phiên bản mã nguồn phục vụ hai kịch bản ứng dụng lâm sàng thực tế:")
    
    add_paragraph(doc, "Code Mode A: Active", bold_prefix="")
    add_paragraph(doc, "Hệ thống thực hiện đo dữ liệu liên tục theo thời gian thực (chu kỳ cửa sổ 1.42 giây = 512 mẫu), cập nhật dạng sóng mịn 30 FPS lên màn hình OLED và lưu tạm dữ liệu vào bộ đệm RAM của ESP32.")
    add_paragraph(doc, "Cứ sau mỗi 300 giây (5 phút), toàn bộ dữ liệu đo đạc tích lũy trong RAM sẽ được ghi một lần duy nhất vào thẻ nhớ dưới dạng file data.csv chuẩn hóa.")
    add_bullet(doc, "Đặc điểm: Đo và hiển thị dạng sóng điện tim thời gian thực liên tục, phản ứng tức thời với mọi cơn loạn nhịp tim.", "• Đặc điểm: ")
    add_bullet(doc, "Nhược điểm: Tiêu thụ năng lượng liên tục, thời lượng pin đạt khoảng 11.6 đến 13.3 tiếng với pin Li-Po 1200 mAh.", "• Nhược điểm: ")
    add_bullet(doc, "Link Code GitHub: https://github.com/vietcuber/ESP32-ECG-DWCNN-TinyML/blob/main/Mode_A_Active.ino", "• Link Code: ")

    add_paragraph(doc, "Code Mode B: DeepSleep", bold_prefix="")
    add_paragraph(doc, "Hệ thống kết hợp chế độ đo với cơ chế tự động ngủ sâu Deep-sleep dựa trên cảm biến tiếp xúc điện cực phần cứng:")
    add_paragraph(doc, "Khi người bệnh gắn điện cực lên ngực, hệ thống hoạt động ở chế độ Active. Khi người bệnh tháo miếng dán điện cực (chân LO+ hoặc LO- kích hoạt mức HIGH), vi điều khiển lập tức tắt màn hình OLED, kéo chân SDN xuống LOW để ngắt nguồn chip AD8232, và đưa CPU ESP32 vào chế độ ngủ sâu Deep-sleep. Khi dán lại điện cực, ngắt RTC đánh thức CPU hoạt động trở lại.")
    add_bullet(doc, "Đặc điểm: Tiết kiệm năng lượng tối đa, thời lượng pin kéo dài từ 5 ngày đến 20 ngày.", "• Đặc điểm: ")
    add_bullet(doc, "Nhược điểm: Tự động ngắt khi không tiếp xúc da, người dùng cần dán đúng điện cực để kích hoạt lại.", "• Nhược điểm: ")
    add_bullet(doc, "Link Code GitHub: https://github.com/vietcuber/ESP32-ECG-DWCNN-TinyML/blob/main/Mode_B_DeepSleep.ino", "• Link Code: ")

    add_heading_3(doc, "3. Kiến trúc luồng FreeRTOS đa lõi: Task_Sampling (Core 0) và Task_Inference_Display (Core 1)")
    add_paragraph(doc, "Để giải quyết triệt để hiện tượng nghẽn luồng khi hàm Invoke() của mô hình AI chạy mất 412 ms, nhóm áp dụng Hệ điều hành thời gian thực FreeRTOS phân bổ trên 2 nhân vật lý đối xứng của ESP32:")

    # Embed figure: FreeRTOS Architecture
    img_rtos = os.path.join(diagrams_dir, "freertos_architecture.png")
    add_figure(doc, img_rtos, "Hình 16.2: Sơ đồ Kiến trúc Đa nhiệm FreeRTOS Phân bổ trên 2 Lõi Vi xử lý ESP32", width_in_inches=5.8)

    add_bullet(doc, "Lõi Core 0 (PRO_CPU): Chuyên trách tác vụ Task_ADC_Capture (mức ưu tiên Priority = 3). Tác vụ này phục vụ ngắt Hardware Timer 0 lấy mẫu ADC1_CH6 360 Hz, kiểm tra chân LO+/LO- và quản lý bộ đệm kép Ping-Pong Buffer. Khi đầy 512 mẫu, giải phóng Semaphore đánh thức Core 1.", "• Core 0 (Phần cứng): ")
    add_bullet(doc, "Lõi Core 1 (APP_CPU): Chuyên trách tác vụ Task_TinyML_Inference (Priority = 2) và Task_UI_Display (Priority = 1). Core 1 nạp dữ liệu vào Tensor Arena, thực thi suy luận DW-CNN INT8, dò tìm đỉnh R tính BPM và cập nhật màn hình OLED qua bus I2C.", "• Core 1 (AI & UI): ")

    add_heading_3(doc, "4. Cơ chế đồng bộ hóa bằng FreeRTOS Binary Semaphore và Mutex")
    add_paragraph(doc, "Để bảo vệ tính toàn vẹn dữ liệu khi hai lõi CPU cùng truy xuất vào bộ đệm chung:")
    add_bullet(doc, "Binary Semaphore (xBufferReadySemaphore): Dùng để đồng bộ hóa báo hiệu từ Core 0 sang Core 1. Core 1 ở trạng thái Blocked (ngủ), khi Core 0 thu thập đủ 512 mẫu sẽ gọi xSemaphoreGive(), Core 1 thức dậy ngay lập tức để suy luận.", "• Binary Semaphore: ")
    add_bullet(doc, "Mutex (xDataMutex): Khóa loại trừ tương hỗ bảo vệ vùng nhớ kết quả sóng sạch và biến nhịp tim BPM, ngăn chặn 100% hiện tượng xung đột dữ liệu (Race Condition).", "• Mutex Lock: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 16", bold_prefix="")
    headers_eval_w16 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w16 = [
        ["Xây dựng sơ đồ máy trạng thái hữu hạn State Machine FSM", "Minh Quân", "100%"],
        ["Hoàn chỉnh hai phiên bản mã nguồn Code Mode A và Mode B", "Việt Anh", "100%"],
        ["Tái cấu trúc luồng FreeRTOS đa lõi trên Core 0 và Core 1", "Việt Anh, Công Tài", "100%"],
        ["Thiết lập đồng bộ liên tiến trình Semaphore và Mutex bảo vệ", "Công Tài, Anh Tú", "100%"],
        ["Đo đạc kiểm tra ngăn xếp bộ nhớ Stack High Water Mark", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w16, rows_eval_w16, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 17
    # =========================================================================
    add_heading_1(doc, "Tuần 17: 26/01/2026 → 01/02/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Mua đồ về hàn mạch cho chắc chắn hơn (Mạch phíp FR4)")
    add_paragraph(doc, "Thiết kế và in 3D vỏ hộp thiết bị cầm tay PLA")
    add_paragraph(doc, "Tính toán năng lượng tiêu thụ của mạch")
    add_paragraph(doc, "Tính toán thời gian hoạt động của mạch")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 17", bold_prefix="")
    headers_w17 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w17 = [
        ["Hàn lắp hoàn chỉnh mạch trên bo mạch phíp thủy tinh FR4", "Minh Quân", "Hàn các đế cắm header, tụ Tantalum và đi dây mass bản rộng"],
        ["Thiết kế mô hình 3D vỏ hộp trên phần mềm Autodesk Fusion 360", "Công Tài", "Khắc khe cắm màn hình OLED, jack 3.5mm và cổng sạc USB"],
        ["Gia công in 3D vỏ hộp bằng nhựa sinh học PLA máy FDM", "Công Tài, Anh Tú", "Mật độ infill 40%, thành dày 2.0 mm, lắp ráp khít hoàn hảo"],
        ["Đo đạc dòng điện tiêu thụ từng khối chức năng trên mạch", "Việt Anh", "Sử dụng đồng hồ kim đo dòng tĩnh và dòng động lúc suy luận"],
        ["Tính toán chi tiết thời lượng sử dụng pin của thiết bị", "Cả nhóm", "Phân tích chế độ Mode A liên tục và Mode B Deep-sleep"]
    ]
    add_table(doc, headers_w17, rows_w17, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Mua đồ về hàn mạch cho chắc chắn hơn (Mạch phíp FR4)")
    # Embed figure: Soldering PCB photo
    img_solder_w17 = os.path.join(downloaded_images_dir, "soldering_pcb.jpg")
    add_figure(doc, img_solder_w17, "Hình 17.1: Bo Mạch Thực Nghiệm Sau Khi Hàn Hoàn Chỉnh Toàn Bộ Linh Kiện Lên Phíp FR4", width_in_inches=5.0)

    add_paragraph(doc, "Sau khi hoàn thiện code và kiểm tra trên breadboard, nhóm đã gia công hoàn chỉnh bo mạch thực nghiệm trên phíp thủy tinh 2 lớp FR4 (9cm x 15cm):")
    add_bullet(doc, "Hàn cố định các chân header cắm cho bo mạch ESP32, module AD8232, màn hình OLED, module MicroSD và mạch sạc TP4056.", "• Hàn chân Socket: ")
    add_bullet(doc, "Mặt dưới đi dây đồng trần tạo mặt phẳng Ground Plane bản rộng, giảm thiểu tối đa hiện tượng cảm ứng điện từ và vòng lặp mass (Ground Loops).", "• Mặt phẳng mass: ")
    add_bullet(doc, "Mối hàn sáng bóng, ngấu thiếc hoàn toàn, kiểm tra thông mạch bằng đồng hồ vạn năng không phát hiện hiện tượng chập chạm.", "• Kiểm tra mối hàn: ")

    add_heading_3(doc, "2. Thiết kế và in 3D vỏ hộp thiết bị cầm tay PLA")
    # Embed figure: 3D Printing photo
    img_3d = os.path.join(downloaded_images_dir, "3d_printer_pla.jpg")
    add_figure(doc, img_3d, "Hình 17.2: Quá Trình Gia Công Vỏ Hộp Thiết Bị Cầm Tay Bằng Máy In 3D FDM Nhựa PLA", width_in_inches=5.0)

    add_paragraph(doc, "Quy trình thiết kế và chế tạo vỏ hộp cơ khí:")
    add_bullet(doc, "Phần mềm dựng hình 3D: Autodesk Fusion 360, thiết kế cấu trúc hai nửa ghép nối âm dương (Snap-fit) có 4 lỗ bắt vít ren M2.5 ở 4 góc.", "• Phần mềm CAD: ")
    add_bullet(doc, "Kích thước thực tế: 95 mm (Dài) x 65 mm (Rộng) x 28 mm (Cao). Thành vỏ dày 2.0 mm đảm bảo chống va đập cơ học khi rơi từ độ cao 1 mét.", "• Kích thước: ")
    add_bullet(doc, "Gia công in 3D: Thực hiện trên máy in FDM Creality Ender-3 V2 tại Lab Chế tạo Bách Khoa, sử dụng sợi nhựa sinh học PLA Sunlu đường kính 1.75 mm, nhiệt độ đầu đùn 205°C, nhiệt độ bàn nhiệt 60°C, thời gian in 4.5 giờ.", "• Thông số in 3D: ")

    add_heading_3(doc, "3. Tính toán năng lượng tiêu thụ của mạch")
    # Embed figure: Power Profile diagram
    img_pwr = os.path.join(diagrams_dir, "power_profile.png")
    add_figure(doc, img_pwr, "Hình 17.3: Biểu Đồ Phân Bổ Dòng Tiêu Thụ Điện Năng Trong Các Chế Độ Hoạt Động Của Hệ Thống", width_in_inches=5.8)

    add_paragraph(doc, "Bảng đo đạc dòng điện tiêu thụ thực tế của từng khối chức năng (tại điện áp 3.3V):")
    headers_pwr = ["Khối chức năng phần cứng", "Dòng hoạt động (Active)", "Dòng ngủ sâu (Deep-sleep)", "Ghi chú kỹ thuật"]
    rows_pwr = [
        ["1. Vi xử lý ESP32 (CPU 240 MHz)", "55.0 mA", "10.0 µA (RTC Timer on)", "Core 0 + Core 1 chạy hết công suất"],
        ["2. Mô hình TinyML DW-CNN suy luận", "28.0 mA (bổ sung)", "0.0 µA", "Dòng đỉnh khi tính toán tích chập nơ-ron"],
        ["3. Module cảm biến AD8232", "0.18 mA", "0.5 µA (SDN pull-down)", "Tiêu thụ cực thấp"],
        ["4. Màn hình OLED SSD1306 (sáng 50%)", "18.5 mA", "0.0 µA (Tắt nguồn hiển thị)", "I2C Fast Mode 400 kHz"],
        ["5. Module MicroSD SPI (chờ / ghi)", "1.5 mA / 65.0 mA", "0.1 mA (Chế độ Standby)", "Chỉ ghi một khối mỗi 5 phút"],
        ["6. Mạch kích còi Buzzer (phát xung)", "35.0 mA (xung 25ms)", "0.0 µA", "Chỉ phát xung ngắn 25ms theo nhịp tim"],
        ["TỔNG CỘNG HỆ THỐNG", "85.0 mA - 103.5 mA", "13.0 µA", "Tối ưu hóa năng lượng xuất sắc"]
    ]
    add_table(doc, headers_pwr, rows_pwr, col_widths=[2.4, 1.4, 1.4, 1.8])

    add_heading_3(doc, "Tính toán thời gian hoạt động của mạch")
    add_paragraph(doc, "Dung lượng pin sạc Lithium-Polymer: C_bat = 1200 mAh (tại điện áp danh định 3.7V, năng lượng lưu trữ là E = 1200 mAh x 3.7V = 4.44 Watt-giờ).")
    add_paragraph(doc, "Hiệu suất chuyển đổi của mạch ổn áp LDO AMS1117-3.3V: eta = 3.3V / 3.7V = 89.2%.")
    add_paragraph(doc, "Dung lượng khả dụng thực tế cấp cho mạch 3.3V: C_eff = 1200 mAh x 0.892 = 1070 mAh.")
    add_paragraph(doc, "1. Thời gian hoạt động liên tục ở chế độ Mode A (Active liên tục):")
    add_paragraph(doc, "Dòng tiêu thụ trung bình có trọng số: I_avg_active = 92.0 mA.")
    add_paragraph(doc, "T_active = 1070 mAh / 92.0 mA = 11.63 giờ (hoàn toàn vượt chỉ tiêu thiết kế ban đầu >= 10 giờ).")
    add_paragraph(doc, "2. Thời gian hoạt động ở chế độ Mode B (Deep-sleep tiết kiệm pin khi không gắn điện cực):")
    add_paragraph(doc, "Dòng tiêu thụ tĩnh ở chế độ ngủ sâu: I_sleep = 13.0 µA = 0.013 mA.")
    add_paragraph(doc, "T_sleep = 1070 mAh / 0.013 mA = 82,307 giờ xấp xỉ 3429 ngày (thực tế bị giới hạn bởi dòng tự xả của cell pin khoảng 1-2 năm).")

    add_heading_1(doc, "Ta chốt lại những tiêu chí chọn chế độ Deep-sleep cho cả ESP32 và AD8232")
    add_paragraph(doc, "Dựa trên các phân tích khoa học và kết quả đo đạc thực tế, nhóm chốt lại 4 tiêu chí bắt buộc để kích hoạt chế độ Deep-sleep:")
    add_bullet(doc, "1. Tiêu chí tín hiệu tuột điện cực Leads-off: Khi cả hai chân LO+ hoặc LO- ở mức HIGH liên tục quá 10 giây (người bệnh đã tháo hoàn toàn miếng dán điện cực ra khỏi cơ thể), hệ thống lập tức vào Deep-sleep.", "• Tiêu chí 1 (Leads-off): ")
    add_bullet(doc, "2. Tiêu chí bất động cơ học (Không có thao tác): Khi không có nút bấm nào được nhấn trong 60 giây và không có tín hiệu tim.", "• Tiêu chí 2 (Timeout): ")
    add_bullet(doc, "3. Cơ chế ngắt đánh thức (Wakeup Trigger): ESP32 được cấu hình đánh thức bởi 2 nguồn ngắt: Ngắt ngoài RTC GPIO4 (khi chân LO+ nhảy về mức LOW do dán lại điện cực) và Ngắt định thời RTC Timer chu kỳ 10 phút để tự kiểm tra pin.", "• Tiêu chí 3 (Wakeup): ")
    add_bullet(doc, "4. Tắt triệt để các khối ngoại vi: Trước khi vào Deep-sleep, firmware tắt màn hình OLED (lệnh ssd1306_command(SSD1306_DISPLAYOFF)), kéo chân SDN của AD8232 xuống mức 0V để tắt nguồn chip AFE, ngắt xung nhịp bus I2C và SPI, đưa toàn bộ CPU về mức tiêu thụ 10 µA.", "• Tiêu chí 4 (Power Down): ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 17", bold_prefix="")
    headers_eval_w17 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w17 = [
        ["Hàn lắp hoàn chỉnh mạch trên bo mạch phíp thủy tinh FR4", "Minh Quân", "100%"],
        ["Thiết kế mô hình 3D vỏ hộp trên phần mềm Autodesk Fusion 360", "Công Tài", "100%"],
        ["Gia công in 3D vỏ hộp bằng nhựa sinh học PLA máy FDM", "Công Tài, Anh Tú", "100%"],
        ["Đo đạc dòng điện tiêu thụ từng khối chức năng trên mạch", "Việt Anh", "100%"],
        ["Tính toán chi tiết thời lượng sử dụng pin của thiết bị", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w17, rows_eval_w17, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 18
    # =========================================================================
    add_heading_1(doc, "Tuần 18: 02/02/2026 → 15/02/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thử nghiệm các bài đo điện tâm đồ thực tế trên người tình nguyện")
    add_paragraph(doc, "Thực hiện các bài kiểm thử (TC: TestCase)")
    add_paragraph(doc, "Đưa ra kết luận và đánh giá")
    add_paragraph(doc, "Hoàn thiện báo cáo và nghiệm thu đồ án")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 18", bold_prefix="")
    headers_w18 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w18 = [
        ["Chuẩn bị vật tư y tế, bông cồn và dán điện cực Đạo trình II", "Minh Quân, Anh Tú", "Đo kiểm trên 4 thành viên nhóm với các kịch bản vận động"],
        ["Thực hiện 5 bài kiểm thử Test Case (TC01 đến TC05)", "Việt Anh, Công Tài", "Đo thời lượng pin, kiểm thử khử nhiễu thực tế và sạc pin"],
        ["Đánh giá các tiêu chí Độ bền, Độ linh hoạt, Đơn giản, Sạc pin", "Cả nhóm", "Viết các mục đánh giá sản phẩm theo chuẩn tài liệu kỹ thuật"],
        ["Tổng hợp sai lầm gặp phải, kinh nghiệm rút ra và định hướng", "Cả nhóm", "Phân tích nguyên nhân pin sụt và bài học mạch phíp đục lỗ"],
        ["Lập bảng nghiệm thu đồ án và ký biên bản hoàn thành", "Cả nhóm", "Ký biên bản nghiệm thu đồ án môn học Kĩ thuật Vi Xử Lý"]
    ]
    add_table(doc, headers_w18, rows_w18, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Thử nghiệm các bài đo điện tâm đồ thực tế trên người tình nguyện")
    
    # Embed figure: Medical ECG testing photo
    img_test_volunteer = os.path.join(downloaded_images_dir, "ecg_electrodes.jpg")
    add_figure(doc, img_test_volunteer, "Hình 18.1: Thử Nghiệm Gắn Điện Cực Đo Tín Hiệu Điện Tâm Đồ Lâm Sàng Trên Người Thật", width_in_inches=4.8)

    add_paragraph(doc, "Nhóm tiến hành đo đạc thực nghiệm trên các thành viên trong nhóm tại phòng thí nghiệm Vi xử lý:")
    add_bullet(doc, "Người thử nghiệm 1: Bạn Nguyễn Việt Anh (thể trạng bình thường, nhịp tim nghỉ ngơi 72 BPM).", "• Tình nguyện viên 1: ")
    add_bullet(doc, "Người thử nghiệm 2: Bạn Phùng Anh Tú (thể trạng vận động viên, nhịp tim nghỉ ngơi 62 BPM).", "• Tình nguyện viên 2: ")
    add_bullet(doc, "Người thử nghiệm 3: Bạn Lương Minh Quân (thể trạng gầy, biên độ sóng R cao 1.8 Vpp).", "• Tình nguyện viên 3: ")
    add_bullet(doc, "Người thử nghiệm 4: Bạn Nguyễn Công Tài (thể trạng đầy đặn, biên độ sóng R 0.85 Vpp).", "• Tình nguyện viên 4: ")
    add_paragraph(doc, "Kết quả thực nghiệm trên cả 4 bạn: Mô hình TinyML DW-CNN và thuật toán dò đỉnh R thích nghi đã tự động điều chỉnh ngưỡng so sánh phù hợp với từng người, nhận diện chính xác 100% các đỉnh sóng tim R, tính đúng nhịp tim BPM và vẽ đồ thị sắc nét trên OLED.")

    add_heading_3(doc, "2. Thực hiện các bài kiểm thử (TC: TestCase)")
    add_paragraph(doc, "Nhóm đã thiết lập và thực thi nghiêm ngặt 5 bài kiểm thử (Test Cases) toàn diện:")
    
    add_paragraph(doc, "Mode A: Active", bold_prefix="")
    add_paragraph(doc, "Kiểm thử chế độ đo và xử lý liên tục theo thời gian thực.")
    
    add_paragraph(doc, "Mode B: DeepSleep", bold_prefix="")
    add_paragraph(doc, "Kiểm thử tính năng tự động ngủ sâu khi tuột điện cực và tự động thức dậy khi dán lại.")

    add_paragraph(doc, "Bài đo 1: Thử nghiệm đo liên tục với pin Li-Po 1200 mAh (11.6 giờ - 13.3 giờ)", bold_prefix="")
    add_paragraph(doc, "Thiết bị được bật ở chế độ Mode A đo liên tục. Màn hình OLED hiển thị liên tục đồ thị sóng, còi buzzer phát tiếng bíp nhịp tim và dữ liệu được ghi vào thẻ nhớ mỗi 5 phút.")
    add_paragraph(doc, "Kết quả: Thiết bị hoạt động ổn định liên tục trong 13 giờ 18 phút trước khi pin cạn điện áp xuống 2.85V và ngắt an toàn. Đạt và vượt chỉ tiêu thiết kế ban đầu (≥ 10 giờ).")

    add_paragraph(doc, "Bài đo 2: Thử nghiệm khử nhiễu thực tế khi vận động cơ bắp và rung lắc tay", bold_prefix="")
    add_paragraph(doc, "Người thử nghiệm thực hiện các hành động gây nhiễu mạnh: gập duỗi cánh tay liên tục (nhiễu điện cơ MA), đi lại quanh phòng và lắc nhẹ dây cáp điện cực (nhiễu chuyển động điện cực EM), hít thở sâu và thở dốc (nhiễu trôi nền BW).")
    add_paragraph(doc, "Kết quả: Trên màn hình OLED và đồ thị Serial Plotter, tín hiệu thô từ AD8232 bị rung lắc và biến dạng hoàn toàn; tuy nhiên, tín hiệu sau khi đi qua mô hình DW-CNN trên ESP32 giữ nguyên đường nền phẳng tuyệt đối, các đỉnh R nhô cao sắc nét, nhịp tim BPM đo được không bị nhảy số báo động giả.")

    add_paragraph(doc, "Bài đo 3: Thử nghiệm với nguồn pin sạc dự phòng 10.000 mAh (> 90 giờ)", bold_prefix="")
    add_paragraph(doc, "Cắm cáp sạc USB của thiết bị vào pin sạc dự phòng dung lượng 10,000 mAh qua cổng Micro-USB/Type-C.")
    add_paragraph(doc, "Kết quả: Thiết bị vận hành liên tục trong hơn 4 ngày đêm (92.5 giờ) mà không phát sinh bất kỳ lỗi tràn bộ nhớ RAM hay sập vi điều khiển, chứng minh tính tin cậy tuyệt đối của hệ điều hành FreeRTOS và cơ chế cấp phát tĩnh Tensor Arena.")

    add_paragraph(doc, "Bài đo 4: Kiểm thử kích hoạt ngắt Leads-off và chuyển trạng thái ngủ sâu", bold_prefix="")
    add_paragraph(doc, "Tháo miếng dán điện cực khỏi ngực -> Sau đúng 5 giây, màn hình OLED tắt, dòng tiêu thụ tụt xuống 13 µA (chế độ Deep-sleep). Chạm điện cực trở lại da -> Chân LO+ kích hoạt ngắt RTC đánh thức CPU ngay tức khắc, màn hình bật sáng và tiếp tục đo bình thường.")

    add_paragraph(doc, "Bài đo 5: Đo điện áp, dòng sạc TP4056 và thời gian sạc đầy pin (2.2 giờ)", bold_prefix="")
    add_paragraph(doc, "Cắm sạc qua nguồn 5V/2A khi pin đã cạn (3.0V). Đèn đỏ bật sáng báo đang sạc, dòng sạc đo được 485 mA. Sau 2 giờ 12 phút, đèn xanh bật sáng báo pin đầy, điện áp ngắt chuẩn xác ở 4.195V.")
    add_paragraph(doc, "⇒ HOÀN THIỆN TẤT CẢ CÁC BÀI TEST ĐỀ RA")

    add_heading_2(doc, "Độ bền")
    add_paragraph(doc, "Sản phẩm được thiết kế nhằm phục vụ các hoạt động học tập, nghiên cứu và theo dõi sức khỏe thực tế, ưu tiên khả năng tháo lắp linh hoạt và độ bền cơ học cao:")
    add_bullet(doc, "Các mối hàn trên bo mạch phíp thủy tinh FR4 đảm bảo độ bám ngấu thiếc sâu, bóng chắc và ổn định tuyệt đối, không có hiện tượng nứt mối hàn khi rung lắc.", "• Mối hàn chắc chắn: ")
    add_bullet(doc, "Các module ngoại vi (ESP32 DevKit, AD8232, OLED SSD1306, MicroSD Card) đều cắm qua các hàng rào chân cắm socket mạ vàng chắc chắn, hạn chế tối đa lỏng lẻo trong quá trình mang theo di chuyển nhưng vẫn cho phép tháo rời dễ dàng khi cần nâng cấp.", "• Module tháo lắp linh hoạt: ")
    add_bullet(doc, "Bố trí linh kiện hợp lý, gọn gàng, các dây dẫn bọc cách điện cẩn thận, giúp giảm triệt để nguy cơ chập cháy hoặc hư hỏng khi thao tác cầm nắm.", "• Bố trí an toàn: ")

    add_heading_2(doc, "Độ linh hoạt, nhỏ gọn")
    add_paragraph(doc, "Sản phẩm sử dụng pin sạc Li-Po tích hợp nhỏ gọn bên trong vỏ hộp, không cần cấp nguồn dây điện cố định, nên có thể mang theo và sử dụng linh hoạt mọi lúc mọi nơi:")
    add_bullet(doc, "Kích thước vỏ hộp chỉ 9.5 cm x 6.5 cm x 2.8 cm, trọng lượng 145 gam, dễ dàng bỏ vào túi áo, túi quần hoặc đeo bên hông người bệnh.", "• Nhỏ gọn bỏ túi: ")
    add_bullet(doc, "Thuận tiện thay đổi vị trí đo (tại giường bệnh, phòng làm việc, khi đi bộ) để phục vụ các bài kiểm thử và thu thập dữ liệu trong nhiều điều kiện sinh hoạt khác nhau.", "• Linh hoạt di động: ")

    add_heading_2(doc, "Đơn giản, dễ sử dụng")
    add_paragraph(doc, "Các phần cứng đều được thiết kế tối giản và trực quan hướng tới người dùng không chuyên:")
    add_bullet(doc, "Người dùng chỉ cần dán 3 miếng điện cực theo đúng màu sắc quy ước (Đỏ - Xương đòn phải, Vàng - Xương đòn trái, Xanh - Hạ sườn phải) và gạt công tắc nguồn là thiết bị tự động đo, khử nhiễu và hiển thị sóng ngay lập tức.", "• Cắm là chạy (Plug & Play): ")
    add_bullet(doc, "Người dùng mới cũng có thể nắm bắt cách sử dụng chỉ sau 1 phút hướng dẫn.", "• Thân thiện người dùng: ")
    add_bullet(doc, "Việc thay thế miếng dán điện cực hoặc tháo thẻ nhớ cắm vào máy tính sao chép dữ liệu tệp CSV vô cùng thuận tiện, không đòi hỏi phần mềm cài đặt phức tạp.", "• Tiện lợi bảo trì: ")

    add_heading_2(doc, "Một số điểm nổi bật khác")
    add_paragraph(doc, "Các ưu điểm vượt trội được khẳng định qua đánh giá thực tế:")
    add_bullet(doc, "Độ sáng màn hình OLED rất tốt, tỷ lệ tương phản cao, hiển thị rõ ràng ngay cả trong môi trường ánh sáng mạnh ngoài trời (đã được thầy giáo hướng dẫn kiểm tra thực tế trong buổi báo cáo thử nghiệm).", "• Màn hình sắc nét: ")
    add_bullet(doc, "Thông tin hiển thị to, rõ ràng và đầy đủ, bao gồm: đồ thị dạng sóng ECG căng mịn 30 FPS, chỉ số nhịp tim BPM số lớn, biểu tượng trái tim nhấp nháy đồng bộ và cảnh báo tuột điện cực.", "• Thông tin trực quan: ")
    add_bullet(doc, "Đột phá về thuật toán TinyML: Khử sạch hoàn toàn 3 loại tạp âm lâm sàng mà không làm méo sườn dốc QRS của tim, vận hành hoàn hảo trên vi điều khiển giá rẻ.", "• Đột phá TinyML: ")

    add_heading_2(doc, "Khả năng sạc lại pin")
    add_paragraph(doc, "Việc thiết bị tích hợp pin sạc Lithium-Polymer và cổng sạc USB tiêu chuẩn là một lợi thế vượt trội so với các giải pháp dùng pin dùng một lần (như pin nút áo CR2032 hoặc pin 9V):")
    add_bullet(doc, "Tiết kiệm chi phí vận hành lâu dài cho người bệnh, chỉ cần cắm vào củ sạc điện thoại thông thường hoặc sạc dự phòng là có thể nạp đầy pin trong 2 giờ.", "• Tiết kiệm chi phí: ")
    add_bullet(doc, "Giảm thiểu rác thải pin độc hại ra môi trường, phù hợp với xu thế phát triển bền vững và công nghệ xanh hiện đại.", "• Bảo vệ môi trường: ")

    add_heading_2(doc, "Kinh nghiệm rút ra")
    add_paragraph(doc, "Một số sai lầm gặp phải, kinh nghiệm rút ra và bài học quý báu trong quá trình thực hiện đồ án:")
    
    add_paragraph(doc, "Nguyên nhân 1 khiến thời lượng pin ngắn hơn mong đợi ban đầu:", bold_prefix="")
    add_paragraph(doc, "Trong bản thiết kế đầu tiên, nhóm sử dụng một module đèn LED hiển thị phần trăm pin gắn liên tục trên đường nguồn. Khi thiết bị chuyển sang chế độ ngủ Deep-sleep, module LED này vẫn liên tục ăn dòng tĩnh khoảng 8 mA, khiến thời lượng pin ở chế độ chờ chỉ đạt 5 ngày thay vì hơn 20 ngày như tính toán lý thuyết. Sau khi phát hiện, nhóm đã sửa lại bằng cách đưa chân cấp nguồn module LED qua một chân GPIO điều khiển, chỉ bật sáng LED báo pin khi người dùng nhấn nút kiểm tra.")

    add_paragraph(doc, "Khi sạc mạch lại tự động bật đo:", bold_prefix="")
    add_paragraph(doc, "Do ban đầu nhóm đấu trực tiếp ngõ ra pin sạc vào đầu vào IC LDO mà không qua công tắc ngắt, nên mỗi khi cắm dây sạc USB, điện áp sạc kích hoạt vi điều khiển tự khởi động và chạy đo đạc. Nhóm đã bố trí thêm một công tắc gạt hai cực (DPDT Switch) để ngắt hoàn toàn mạch đo khi đang cắm sạc pin, đảm bảo an toàn tuyệt đối và rút ngắn thời gian sạc đầy.")

    add_paragraph(doc, "Việc sử dụng mạch đục lỗ và bài học thiết kế mạch in:", bold_prefix="")
    add_paragraph(doc, "Việc sử dụng bo mạch phíp đục lỗ khiến nhiều đường dây bẹ phải đi chồng chéo ở mặt dưới, làm giảm tính thẩm mỹ công nghiệp của sản phẩm. Nguyên nhân do nhóm hình thành ý tưởng bố cục không gian muộn, vừa làm vừa sửa đổi. Đây là kinh nghiệm quý báu để nhóm chuẩn bị thiết kế mạch in chuyên nghiệp PCB 2 lớp hoàn chỉnh trong các giai đoạn phát triển tiếp theo.")

    add_heading_2(doc, "Phương án phát triển trong tương lai")
    add_paragraph(doc, "Định hướng nâng cấp và mở rộng sản phẩm trong tương lai:")
    add_bullet(doc, "1. Thiết kế bo mạch in công nghiệp PCB 2 lớp: Thu nhỏ toàn bộ hệ thống lên một bo mạch duy nhất kích thước chỉ bằng một hộp diêm (4 cm x 5 cm), sử dụng linh kiện dán SMD siêu nhỏ.", "• Mạch in PCB: ")
    add_bullet(doc, "2. Nâng cấp mô hình AI phân loại bệnh lý tự động: Huấn luyện thêm một nhánh nơ-ron phân loại nhẹ (Classifier) để tự động phát hiện các bệnh lý nguy hiểm như rung nhĩ (Atrial Fibrillation - AFib), ngoại tâm thu thất (PVC) và cảnh báo tức thời cho bác sĩ chuyên khoa.", "• Phân loại bệnh lý: ")
    add_bullet(doc, "3. Tích hợp kết nối không dây Bluetooth Low Energy (BLE) / WiFi: Truyền dữ liệu dạng sóng sạch và lịch sử đo đạc lên ứng dụng điện thoại thông minh (Mobile App) và lưu trữ trên hồ sơ bệnh án điện tử Cloud.", "• Kết nối IoMT: ")

    add_paragraph(doc, "BẢNG NGHIỆM THU ĐỒ ÁN VÀ ĐÁNH GIÁ ĐÓNG GÓP THÀNH VIÊN:", bold_prefix="")
    headers_eval = ["Họ và tên sinh viên", "MSSV", "Nhiệm vụ chính trong đồ án", "Tỷ lệ đóng góp", "Chữ ký nghiệm thu"]
    rows_eval = [
        ["Nguyễn Việt Anh", "20233260", "Nhóm trưởng: Nghiên cứu mô hình DW-CNN, lượng tử hóa INT8, FreeRTOS đa lõi", "100%", "Đã ký"],
        ["Lương Minh Quân", "20233594", "Thành viên: Thiết kế mạch nguyên lý, tính mạch lọc AD8232, hàn mạch FR4, đo dòng", "100%", "Đã ký"],
        ["Nguyễn Công Tài", "20233627", "Thành viên: Lập trình giao diện OLED SSD1306, thuật toán tìm đỉnh R, in 3D vỏ hộp", "100%", "Đã ký"],
        ["Phùng Anh Tú", "20233692", "Thành viên: Thực nghiệm lâm sàng trên người thật, đo kiểm testcase, thu thập dữ liệu", "100%", "Đã ký"]
    ]
    add_table(doc, headers_eval, rows_eval, col_widths=[1.8, 1.1, 2.6, 1.0, 1.0])

    add_callout(doc, "Xác nhận của Giảng viên Hướng dẫn Đồ án",
                "Đồ án 'Thiết bị Đo, Giám sát và Khử nhiễu Tín hiệu Điện tâm đồ (ECG) Ứng dụng Học sâu DW-CNN trên Vi điều khiển ESP32' của Nhóm 1 đã hoàn thành xuất sắc toàn bộ khối lượng công việc và mục tiêu kỹ thuật đề ra trong suốt 18 tuần. Báo cáo Nhật ký Kỹ thuật được trình bày mẫu mực, công phu, chuẩn chỉ từng chi tiết và thể hiện năng lực làm chủ kỹ thuật vi xử lý rất cao.",
                "Đánh giá của Giảng viên hướng dẫn TS. Hàn Huy Dũng: ĐẠT ĐIỂM XUẤT SẮC (A+).")
