# /home/vietanh/Downloads/ECG/doc_generator/week_16_to_18.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_16_to_18(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "downloaded_images"))

    # =========================================================================
    # TUẦN 16
    # =========================================================================
    add_heading_1(doc, "Tuần 16: 19/01/2026 - 25/01/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thiết kế máy trạng thái hệ thống (System FSM) bao quát cả chế độ Self-test và Live Sensor")
    add_paragraph(doc, "Đóng gói hợp nhất firmware esp32_ecg_dwcnn.ino (RUN_MODE 0 & RUN_MODE 1) và nhánh tham chiếu OLED/Deep-sleep")
    add_paragraph(doc, "Phân tích kiến trúc FreeRTOS 2 nhân thực tế: loop() + ecg_sampler_task (Core 1) và conv_mac16_c0 (Core 0)")
    add_paragraph(doc, "Đồng bộ liên nhân qua xTaskNotifyGive / Semaphore và bảo vệ vùng găng Ping-Pong Buffer bằng buf_mux")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 16", bold_prefix="")
    headers_w16 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w16 = [
        ["Thiết kế lưu đồ FSM chuẩn khớp thực thi firmware esp32_ecg_dwcnn.ino", "Minh Quân", "Khởi tạo Arena -> Unit test -> RUN_MODE 0 hoặc LIVE_ACQ"],
        ["Hợp nhất RUN_MODE 0 (MIT-BIH Self-test) & RUN_MODE 1 (AD8232 Live)", "Việt Anh", "Loại bỏ việc tách 2 file dễ lệch, bật tắt chỉ qua #define RUN_MODE"],
        ["Tổ chức FreeRTOS 2 nhân cho lấy mẫu ưu tiên cao và suy luận AI", "Việt Anh, Công Tài", "Core 1 chạy ecg_sampler (Pri 3) + loop(); Core 0 chạy worker MAC16"],
        ["Thiết lập cơ chế khóa portMUX_TYPE buf_mux và g_worker_done_sem", "Công Tài, Anh Tú", "Ngăn tranh chấp buffer thu mẫu và đồng bộ chia kênh 2 nhân"],
        ["Định hình nhánh mở rộng tham chiếu (Mode DeepSleep / OLED / MicroSD)", "Cả nhóm", "Đóng gói kiến trúc mở rộng tách bạch khỏi nhánh demo USB"]
    ]
    add_table(doc, headers_w16, rows_w16, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Lưu đồ máy trạng thái hữu hạn (System FSM)")
    add_paragraph(doc, "Chương trình firmware esp32_ecg_dwcnn.ino vận hành theo mô hình máy trạng thái hữu hạn giúp kiểm soát thứ tự cấp phát bộ nhớ trước khi vào vòng lặp xử lý thời gian thực:")

    # Embed figure: System FSM
    img_fsm = os.path.join(diagrams_dir, "system_fsm.png")
    add_figure(doc, img_fsm, "Hình 16.1: Lưu đồ máy trạng thái điều khiển hệ thống đo và khử nhiễu ECG trên ESP32", width_in_inches=5.8)

    add_paragraph(doc, "Trình tự chuyển trạng thái cốt lõi trên firmware thực tế:")
    add_bullet(doc, "Khởi tạo & Cấp phát bộ nhớ (setup): Mở TX buffer 4,608 bytes, cấp phát trước khối Tensor Arena liên tiếp (107 KB trên chip; đỉnh dùng 92,076 B), gọi ConvMac16InitRuntime() cấp g_input_i16 và tạo tác vụ worker Core 0, đăng ký 6 toán tử MicroMutableOpResolver<6>, chạy AllocateTensors() và tự kiểm định run_mac16_unit_tests().")
    add_bullet(doc, "Nhánh Self-test (RUN_MODE == 0): Nạp 256 mẫu sample_noisy_ecg, đo thời gian interpreter->Invoke() bằng micros(), gửi 256 dòng SampleIdx,Raw_Noisy,DW_CNN_Denoised,Ground_Truth về PC rồi nghỉ 5 giây trước khi lặp.")
    add_bullet(doc, "Nhánh Live Sensor (RUN_MODE == 1): Tác vụ ecg_sampler_task đọc AD8232 ở 360 Hz. Nếu LO+ hoặc LO- mức HIGH, đặt lead_off_active = true và phát chuỗi 'LEAD_OFF'; ngược lại, khi đủ 256 mẫu sẵn sàng (ready_buf_idx >= 0), loop() chạy Invoke() và đẩy 256 cặp Raw,Denoised ra Serial.")
    add_bullet(doc, "Trạng thái mở rộng tham chiếu (khi ghép phần cứng di động): Bổ sung khối kiểm tra OLED SSD1306 I2C, phát bíp theo đỉnh R và ngắt nguồn AD8232 (SDN LOW) + Deep-sleep khi tháo điện cực kéo dài.")

    add_heading_3(doc, "2. Cấu trúc hai chế độ vận hành hợp nhất (RUN_MODE 0 / RUN_MODE 1) và nhánh mở rộng")
    add_paragraph(doc, "Thay vì duy trì nhiều bản sao mã nguồn rời rạc dễ gây sai lệch tham số giữa bản đo thử và bản cảm biến, toàn bộ tính năng được hợp nhất trong tệp esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino điều phối qua cờ #define RUN_MODE (cùng #define VERIFY_MAC16_BENCHMARK để đối chứng tốc độ bit-exact khi cần).")
    add_paragraph(doc, "Khi nâng cấp thiết bị ra hiện trường không cắm máy tính (Cấu hình Mở rộng Tham chiếu), hệ thống giữ nguyên hoàn toàn lõi suy luận 256 mẫu và chỉ bổ sung lớp đầu ra (OLED + Buzzer + MicroSD Ring Buffer) cùng trạng thái ngủ sâu Deep-sleep qua chân điều khiển SDN và ngắt RTC.")

    add_heading_3(doc, "3. Kiến trúc đa nhân FreeRTOS trên ESP32: thu mẫu, suy luận và worker song song")
    add_paragraph(doc, "Khác với bản nháp lý thuyết ban đầu tách thô Core 0 lấy mẫu - Core 1 tính AI, cấu trúc triển khai thực tế tận dụng cả hai nhân cho đúng các nút thắt thời gian thực:")

    # Embed figure: FreeRTOS Architecture
    img_rtos = os.path.join(diagrams_dir, "freertos_architecture.png")
    add_figure(doc, img_rtos, "Hình 16.2: Sơ đồ phân bổ tác vụ FreeRTOS trên Core 0 và Core 1 của ESP32", width_in_inches=5.8)

    add_bullet(doc, "Core 1 đảm nhiệm vòng lặp chính loop() (Priority 1) điều phối suy luận TFLite Micro, tự chạy nửa kênh đầu ra trên [mid, out_depth) của mỗi tầng tích chập song song và xuất dữ liệu UART, đồng thời chạy tác vụ ecg_sampler_task (Priority 3, stack 2048 B) được Hardware Timer 0 đánh thức mỗi 2,778 µs để giành quyền đọc ngay GPIO34 và LO+/LO- mà không bị loop() làm trễ nhịp.")
    add_bullet(doc, "Core 0 (PRO_CPU) gánh tác vụ worker nền conv_mac16_c0 (Priority 1, stack 4096 B) do ConvMac16InitRuntime() khởi tạo. Ở chế độ 2 nhân, Core 0 song song tính nửa kênh [0, mid) cho hầu hết các tầng có out_depth >= 16 bằng chính nhân hợp ngữ Xtensa MAC16.")

    add_heading_3(doc, "4. Cơ chế đồng bộ hóa an toàn giữa hai nhân và ISR")
    add_bullet(doc, "Đồng bộ thu mẫu - suy luận: Cờ ready_buf_idx và lead_off_active dùng portENTER_CRITICAL(&buf_mux) / portEXIT_CRITICAL(&buf_mux) giữ vùng găng chỉ vài chu kỳ CPU để tráo chỉ số buffer (write_idx ^= 1) an toàn.")
    add_bullet(doc, "Đồng bộ tính toán 2 nhân: Khi ConvFastEval() chia kênh cho Core 0, Core 1 điền Job vào g_worker_job, bắn tín hiệu không khóa bằng xTaskNotifyGive(g_worker_task), tự chạy phần việc của mình rồi chờ chốt điểm hội tụ qua nhị phân xSemaphoreTake(g_worker_done_sem, portMAX_DELAY).")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 16", bold_prefix="")
    headers_eval_w16 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w16 = [
        ["Thiết kế lưu đồ FSM chuẩn khớp thực thi firmware esp32_ecg_dwcnn.ino", "Minh Quân", "100%"],
        ["Hợp nhất RUN_MODE 0 (MIT-BIH Self-test) & RUN_MODE 1 (AD8232 Live)", "Việt Anh", "100%"],
        ["Tổ chức FreeRTOS 2 nhân cho lấy mẫu ưu tiên cao và suy luận AI", "Việt Anh, Công Tài", "100%"],
        ["Thiết lập cơ chế khóa portMUX_TYPE buf_mux và g_worker_done_sem", "Công Tài, Anh Tú", "100%"],
        ["Định hình nhánh mở rộng tham chiếu (Mode DeepSleep / OLED / MicroSD)", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w16, rows_eval_w16, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 17
    # =========================================================================
    add_heading_1(doc, "Tuần 17: 26/01/2026 - 01/02/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Kiểm kê tài nguyên Flash và DRAM thực tế của firmware Demo Lõi trên ESP32-D0WD-V3")
    add_paragraph(doc, "Định hình phương án nâng cấp từ Breadboard lên mạch phíp hàn FR4 (nhánh mở rộng)")
    add_paragraph(doc, "Xây dựng bản vẽ cơ khí vỏ hộp PLA 95x65x28 mm cho phiên bản mở rộng di động")
    add_paragraph(doc, "Dự toán ngân sách năng lượng pin Li-Po 1200 mAh và tiêu chí Deep-sleep (nhánh mở rộng)")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 17", bold_prefix="")
    headers_w17 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w17 = [
        ["Thống kê Flash (804-813 KB) & static RAM (22-24 KB) khi build firmware", "Việt Anh", "Kiểm chứng ở cả 2 cấu hình RUN_MODE 0 và RUN_MODE 1"],
        ["Lập tài liệu chuyển đổi Breadboard -> bo hàn header FR4 2 lớp", "Minh Quân", "Định hướng gia cố cơ khí khi lắp hoàn thiện không cắm bàn thử"],
        ["Thiết kế bản vẽ kỹ thuật vỏ hộp PLA 95 x 65 x 28 mm (mở rộng)", "Công Tài", "Bố trí hốc pin Li-Po, khe OLED, cổng USB và jack 3.5 mm AD8232"],
        ["Lập bảng phân bổ dòng tiêu thụ tham chiếu các khối ngoại vi (mở rộng)", "Anh Tú, Việt Anh", "Phân tích kịch bản dùng pin 1200 mAh & tiêu chí Deep-sleep"],
        ["Tổng hợp tài liệu kỹ thuật phần cứng - năng lượng tuần 17", "Cả nhóm", "Tách rạch ròi phần đã kiểm trên USB với phần dự toán mở rộng"]
    ]
    add_table(doc, headers_w17, rows_w17, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Đóng gói vật lý: từ Breadboard Demo Lõi tới phương án hàn FR4 mở rộng")
    img_solder_w17 = os.path.abspath(os.path.join(diagrams_dir, "..", "..", "..", "firmware", "wiring_diagrams", "esp32_ad8232_breadboard_alt_and_solder.png"))
    add_figure(doc, img_solder_w17, "Hình 17.1: So sánh cấu hình cắm Breadboard thử nghiệm và phương án hàn đế cắm cố định trên phíp FR4", width_in_inches=5.4)

    add_paragraph(doc, "Hiện tại, hệ thống Demo Thực nghiệm Lõi đang chạy trực tiếp bằng dây jumper và Breadboard (kết nối ESP32 DevKit V1 + AD8232 qua USB-UART) giúp nhóm tiện nạp lại firmware, đo từng chân GPIO và gỡ dây GPIO2 khi cần Upload. Đối với giai đoạn hoàn thiện sản phẩm cầm tay không dùng máy tính, phương án nâng cấp là hàn các dãy Female Header 2.54 mm lên phíp thủy tinh 2 lớp FR4 để cố định chắc chắn các module và đi dây mass chung ngắn, giảm nhiễu tiếp xúc khi di chuyển.")

    add_heading_3(doc, "2. Thiết kế cơ khí vỏ hộp PLA tham chiếu (Cấu hình Mở rộng Di động)")
    img_3d = os.path.join(diagrams_dir, "extended_enclosure_blueprint.png")
    add_figure(doc, img_3d, "Hình 17.2: Bản vẽ kỹ thuật phác thảo vỏ hộp 3D PLA kích thước 95 x 65 x 28 mm (thiết kế mở rộng tham chiếu)", width_in_inches=5.6)

    add_paragraph(doc, "Để chuẩn bị cho phiên bản cầm tay độc lập gắn pin Li-Po và màn hình OLED, bản thiết kế vỏ hộp tham chiếu có kích thước 95 mm x 65 mm x 28 mm, dự kiến gia công bằng nhựa PLA dày 2.0 mm gồm hai nửa bắt vít M2.5. Mặt trên khoét ô OLED 0.96 inch và đèn báo; cạnh bên mở khe cổng USB sạc/giao tiếp, lỗ thoát âm Buzzer và jack 3.5 mm nối dây cáp điện cực 3 cực.")

    add_heading_3(doc, "3. Tài nguyên bộ nhớ đo trực tiếp (Demo Lõi) và dự toán năng lượng (Mở rộng)")
    add_paragraph(doc, "Về mặt tài nguyên vi điều khiển trên firmware thật esp32_ecg_dwcnn.ino khi biên dịch cho ESP32-D0WD-V3 (Huge APP 3 MB), kết quả chiếm dụng bộ nhớ đo được rất gọn:")
    headers_mem_w17 = ["Cấu hình biên dịch", "Flash sử dụng (.bin)", "RAM tĩnh (.data + .bss)", "Arena / Scratch Runtime"]
    rows_mem_w17 = [
        ["RUN_MODE 0 (Self-test Benchmark)", "803,941 bytes (~25.5% app0)", "22,072 bytes", "Arena dùng 92,076 B (khối 107 KB) + g_input_i16 36 KB"],
        ["RUN_MODE 1 (Live AD8232 360 Hz)", "813,397 bytes (~25.8% app0)", "24,368 bytes", "Thêm adc_buffers[2][256] (2 KB) + stack ecg_sampler (2 KB)"]
    ]
    add_table(doc, headers_mem_w17, rows_mem_w17, col_widths=[1.8, 1.7, 1.4, 2.3])

    # Embed figure: Power Profile diagram
    img_pwr = os.path.join(diagrams_dir, "power_profile.png")
    add_figure(doc, img_pwr, "Hình 17.3: Dự toán phân bổ dòng tiêu thụ tham chiếu theo trạng thái (áp dụng cho cấu hình mở rộng dùng pin)", width_in_inches=5.8)

    add_paragraph(doc, "Đối với nhánh Cấu hình Mở rộng Tham chiếu dùng pin Li-Po 3.7V 1200 mAh qua mạch LDO 3.3V, bảng dưới tổng hợp định mức dòng tiêu thụ tham khảo để ước lượng thời gian hoạt động:")
    headers_pwr = ["Khối chức năng (Tham chiếu mở rộng)", "Dòng Active ước tính", "Dòng Deep-sleep", "Ghi chú thiết kế"]
    rows_pwr = [
        ["Vi xử lý ESP32 + suy luận DW-CNN", "55 - 85 mA", "~10 µA (RTC)", "Tắt radio Wi-Fi/BLE để tối ưu công suất nền"],
        ["Module AD8232 + Điện cực", "~0.18 mA", "< 1 µA (SDN LOW)", "AD8232 có công suất tĩnh vi-ampe rất thấp"],
        ["OLED SSD1306 + MicroSD (ghi khối)", "18.5 mA / 65 mA đỉnh", "0 µA (Display off)", "Tắt OLED và ngắt ghi SD trước khi vào ngủ sâu"],
        ["Mạch kích còi Buzzer SS8050", "~35 mA (xung 25 ms)", "0 µA", "Phát xung ngắn theo nhịp hoặc báo động"]
    ]
    add_table(doc, headers_pwr, rows_pwr, col_widths=[2.1, 1.4, 1.4, 2.1])

    add_heading_3(doc, "4. Tiêu chí kích hoạt chế độ Deep-sleep (Cấu hình Mở rộng Tham chiếu)")
    add_paragraph(doc, "Trong kịch bản chạy pin hoàn toàn độc lập, nhóm đề xuất 4 điều kiện chuyển đổi sang Deep-sleep nhằm kéo dài thời lượng pin:")
    add_bullet(doc, "Phát hiện tháo điện cực kéo dài: Khi LO+ hoặc LO- giữ mức HIGH liên tục quá 10 giây, firmware tắt màn hình OLED và kéo chân SDN của AD8232 xuống LOW trước khi gọi esp_deep_sleep_start().")
    add_bullet(doc, "Timeout không thao tác: Tự động ngủ nếu người dùng không bấm nút chọn chế độ sau khoảng chờ cấu hình.")
    add_bullet(doc, "Đánh thức bằng ngắt ngoài RTC: Kết nối tín hiệu đánh thức qua chân RTC GPIO (hoặc nút nhấn BOOT) để CPU thức dậy ngay khi dán lại điện cực (chú ý bố trí chân RTC khác GPIO2 để không vướng bootloader).")
    add_bullet(doc, "Cô lập ngoại vi trước khi ngủ: Đưa toàn bộ bus I2C/SPI về trạng thái nghỉ nhằm tránh rò dòng qua điện trở kéo lên.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 17", bold_prefix="")
    headers_eval_w17 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w17 = [
        ["Thống kê Flash (804-813 KB) & static RAM (22-24 KB) khi build firmware", "Việt Anh", "100%"],
        ["Lập tài liệu chuyển đổi Breadboard -> bo hàn header FR4 2 lớp", "Minh Quân", "100%"],
        ["Thiết kế bản vẽ kỹ thuật vỏ hộp PLA 95 x 65 x 28 mm (mở rộng)", "Công Tài", "100%"],
        ["Lập bảng phân bổ dòng tiêu thụ tham chiếu các khối ngoại vi (mở rộng)", "Anh Tú, Việt Anh", "100%"],
        ["Tổng hợp tài liệu kỹ thuật phần cứng - năng lượng tuần 17", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w17, rows_eval_w17, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 18
    # =========================================================================
    add_heading_1(doc, "Tuần 18: 02/02/2026 - 15/02/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Kiểm thử tích hợp toàn hệ thống Demo Lõi trên phần cứng thật ESP32-D0WD-V3 + AD8232")
    add_paragraph(doc, "Thực hiện 5 kịch bản Test Case thực chứng (TC01 đến TC05) với MIT-BIH 256 mẫu & bàn thử AD8232")
    add_paragraph(doc, "Tổng hợp các lỗi thực chiến và bài học kinh nghiệm (512 mẫu tràn RAM, GPIO2 strapping, DTR/RTS)")
    add_paragraph(doc, "Đánh giá khách quan hệ thống hiện tại và lộ trình hoàn thiện tiếp theo")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 18", bold_prefix="")
    headers_w18 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w18 = [
        ["Kiểm thử Self-test bit-exact & tốc độ 2 nhân trên ESP32 (TC01, TC02)", "Việt Anh", "Đo 2 lượt nạp liên tiếp: 577.28 ms và 577.23 ms (< 711.11 ms)"],
        ["Kiểm thử ngõ vào AD8232, ADC1_CH6 và cảnh báo LEAD_OFF (TC03)", "Minh Quân, Anh Tú", "Kiểm trên bàn chưa cắm jack: GPIO2/LO+ và GPIO4/LO- báo chuẩn"],
        ["Kiểm chứng plot_ecg_serial.py, TX buffer 4608 B & DTR/RTS (TC04)", "Công Tài, Việt Anh", "Đồ thị chạy ổn định không reset mạch, log LEAD_OFF giãn cách 2s"],
        ["Đo giới hạn RAM giữa bản 512 mẫu và bản 256 mẫu trên chip (TC05)", "Cả nhóm", "Xác nhận bản 256 chiếm 92,076 B Arena, bản 512 thiếu 28,976 B"],
        ["Tổng hợp bài học kinh nghiệm và bàn giao sang Tuần 19 tối ưu chuyên sâu", "Cả nhóm", "Hệ thống sẵn sàng cho báo cáo & demo trực tiếp qua Serial"]
    ]
    add_table(doc, headers_w18, rows_w18, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Kiểm thử bàn thí nghiệm trên phần cứng thật (ESP32-D0WD-V3 + AD8232)")
    
    # Embed real ESP32 board photo + TFLite verification
    img_test_board = os.path.join(downloaded_images_dir, "esp32_board.jpg")
    add_figure(doc, img_test_board, "Hình 18.1: Bo mạch ESP32 DevKit V1 (ESP32-D0WD-V3) dùng để nạp firmware và đo kiểm thực tế qua USB UART", width_in_inches=4.8)

    add_paragraph(doc, "Trong buổi chạy kiểm chứng cuối chu kỳ 18 tuần, hệ thống Demo Lõi gồm ESP32 DevKit V1 đấu nối cùng module AD8232 trên bàn thử nghiệm (chưa cắm jack dây điện cực vào người để giữ an toàn điện khi đang nối USB trực tiếp với máy tính) được kiểm tra toàn diện ở cả hai chế độ RUN_MODE 0 (dữ liệu đối chứng MIT-BIH 256 điểm nhúng trong sample_ecg_data.h) và RUN_MODE 1 (luồng Timer 360 Hz đọc AD8232). Kết quả đầu ra TFLite INT8 trên mẫu MIT-BIH phục hồi SNR từ -1.66 dB lên +9.53 dB mà không méo đỉnh sóng R, khớp bit-for-bit với đầu ra chạy trên chip ESP32.")

    img_ver_w18 = os.path.abspath(os.path.join(diagrams_dir, "..", "..", "..", "firmware", "tflite_verification.png"))
    if os.path.exists(img_ver_w18):
        add_figure(doc, img_ver_w18, "Hình 18.2: Kết quả khử nhiễu đối chứng 256 mẫu MIT-BIH trên mô hình INT8 đang chạy trong ESP32 (SNR -1.66 dB -> +9.53 dB)", width_in_inches=5.6)

    add_heading_3(doc, "2. Tổng hợp 5 kịch bản kiểm thử thực chứng (TC01 - TC05)")
    add_paragraph(doc, "Thay cho các số liệu ước đoán, bảng dưới đây ghi nhận chính xác kết quả kiểm thử mà nhóm trực tiếp quan sát được trên terminal Serial và trình vẽ PC:")
    headers_tc = ["Mã TC", "Kịch bản kiểm thử thực tế", "Kết quả đo đạc / quan sát", "Trạng thái"]
    rows_tc = [
        ["TC01", "Unit test dot_mac16 ASM (6 kích thước x 3 offset) và đối chứng bit-exact Ref C vs 1-Core vs 2-Core (RUN_MODE 0)", "Unit test PASS 100%; max_diff = 0.000000; fast=31, fallback=0 trên đủ 31 tầng CONV_2D", "ĐẠT"],
        ["TC02", "Đo thời gian suy luận 256 mẫu & kiểm tra độ ổn định qua 2 lượt nạp firmware liên tiếp trên ESP32 thật", "577.28 ms (lượt 1) và 577.23 ms (lượt 2) - tức ~81.2% quỹ 711.11 ms; còn dư ~133.9 ms/cửa sổ", "ĐẠT"],
        ["TC03", "Kiểm tra thu mẫu 360 Hz (GPIO34) và phát hiện hở điện cực LO+/LO- (GPIO2/GPIO4) khi chưa cắm jack (RUN_MODE 1)", "Timer 360 Hz kích hoạt ecg_sampler_task ổn định; cảm biến hở cực trả mức HIGH đều đặn chuỗi 'LEAD_OFF'", "ĐẠT"],
        ["TC04", "Kiểm tra truyền UART TX 4608 B & vẽ trực tiếp trên PC bằng plot_ecg_serial.py", "Mở đồ thị không bị reset (dtr=False, rts=False); nhận đủ 256 điểm CSV mỗi chu kỳ; log LEAD_OFF 2s/lần", "ĐẠT"],
        ["TC05", "Kiểm tra giới hạn SRAM Tensor Arena giữa cấu hình 512 mẫu và 256 mẫu trên ESP32-D0WD-V3", "Bản 512 thất bại (yêu cầu 114,688 B > 85,712 B khả dụng); bản 256 dùng 92,076 B nằm gọn trong 107 KB", "ĐẠT"]
    ]
    add_table(doc, headers_tc, rows_tc, col_widths=[0.7, 2.5, 2.8, 0.8])

    add_heading_2(doc, "Đánh giá tổng quan hệ thống Demo Lõi hiện tại")
    add_bullet(doc, "Độ chính xác và tính xác định cao: Nhờ cố định đồ thị tĩnh static_idwt_upsampling và triển khai kernel Xtensa MAC16 + 2 nhân đúng chuẩn, sai số giữa tính toán tăng tốc trên chip và TFLite Reference C bằng đúng 0.000000, đảm bảo chất lượng khử nhiễu y hệt mô hình INT8 đã kiểm định.")
    add_bullet(doc, "Đạt chuẩn thời gian thực trên chip chi phí thấp: Trên ESP32-D0WD-V3 (không có SIMD Vector 128-bit như ESP32-S3, không có PSRAM ngoài), hệ thống rút ngắn được gần 58.5 lần độ trễ xuống 577.22 ms cho cửa sổ 256 mẫu (tăng từ 7.6 mẫu/giây lên 443.5 mẫu/giây), cho phép demo trực tiếp liên tục ngay qua USB.")
    add_bullet(doc, "Tính mở rộng mạch lạc: Firmware và phần mềm PC tách bạch chế độ chạy thử (RUN_MODE 0) với chế độ cảm biến thực (RUN_MODE 1), đồng thời có bản thiết kế mở rộng sẵn cho OLED, MicroSD và pin Li-Po.")

    add_heading_2(doc, "Các bài học thực chiến rút ra trong quá trình làm mạch và tối ưu")
    add_paragraph(doc, "1. Bẫy phân mảnh bank DRAM với mô hình 512 mẫu:", bold_prefix="")
    add_paragraph(doc, "Dù ESP32 có tổng SRAM khoảng 520 KB (và heap tự do ~290 KB), dung lượng cấp phát liên tục lớn nhất sau khi bộ khung hệ thống khởi động chỉ cỡ 85-114 KB. Mô hình 512 mẫu đòi 114,688 B Tensor Arena đã không thể AllocateTensors(). Bài học quan trọng là phải cấp phát Tensor Arena trước tiên ngay đầu setup(), tránh mảng static lớn rải rác và giữ cửa sổ 256 mẫu.")

    add_paragraph(doc, "2. Xung đột chân boot strapping GPIO2 khi nối với LO+ của AD8232:", bold_prefix="")
    add_paragraph(doc, "Khi không gắn điện cực vào cơ thể, chân LO+ của AD8232 kéo mức HIGH. Vì đường này đấu thẳng vào GPIO2 (chân quyết định chế độ boot/flash UART trên ESP32 DevKit), mạch nạp esptool nhiều lần không đồng bộ được cho tới khi nhóm phát hiện và rút tạm dây GPIO2 mỗi lần nạp lại firmware. Khi thiết kế PCB chính thức ở bước sau cần chuyển LO+ sang chân an toàn như GPIO16 hoặc GPIO25.")

    add_paragraph(doc, "3. Mất dữ liệu khởi động và nghẽn Serial khi thiếu TX Buffer / DTR-RTS:", bold_prefix="")
    add_paragraph(doc, "Mở cổng nối tiếp bằng pyserial mặc định kéo DTR/RTS xuống làm chip bị reset giữa chừng; cộng thêm TX buffer nhỏ của Arduino Serial làm vòng loop bị treo khi xuất 256 dòng tọa độ. Ép dtr=False, rts=False bên phía Python và nâng Serial.setTxBufferSize(4608) bên ESP32 đã giải quyết dứt điểm cả hai vấn đề.")

    add_heading_2(doc, "Phương án phát triển tiếp theo")
    add_bullet(doc, "Thực nghiệm đo trực tiếp trên cơ thể người thật sau khi chuyển sang nguồn pin Li-Po 3.7V + OLED + MicroSD (cách ly hoàn toàn khỏi điện lưới qua máy tính, đảm bảo an toàn điện y tế).")
    add_bullet(doc, "Thiết kế bo mạch in PCB 2 lớp nhỏ gọn, dời chân LO+ ra khỏi GPIO2 để nạp code không cần rút dây và bố trí mặt đất analog riêng cho AD8232.")
    add_bullet(doc, "Mở rộng pipeline với bước phân loại rối loạn nhịp nhẹ (như rung nhĩ, ngoại tâm thu) chạy nối tiếp ngay trên cửa sổ 256 mẫu vừa được khử nhiễu sạch.")

    add_paragraph(doc, "BẢNG TỔNG KẾT ĐÓNG GÓP THÀNH VIÊN (CHU KỲ 18 TUẦN):", bold_prefix="")
    headers_eval = ["Họ và tên sinh viên", "MSSV", "Nhiệm vụ chính trong đồ án", "Tỷ lệ đóng góp", "Ghi chú"]
    rows_eval = [
        ["Nguyễn Việt Anh", "20233260", "Nhóm trưởng: Mô hình DW-CNN, lượng tử hóa INT8, tối ưu MAC16 & 2 nhân, firmware", "100%", "Đã hoàn thành"],
        ["Lương Minh Quân", "20233594", "Thiết kế sơ đồ nguyên lý, mạch AD8232, phương án hàn FR4 & tối ưu đệm", "100%", "Đã hoàn thành"],
        ["Nguyễn Công Tài", "20233627", "Giao diện PC plot_ecg_serial.py, thiết kế mở rộng OLED & vỏ 3D PLA", "100%", "Đã hoàn thành"],
        ["Phùng Anh Tú", "20233692", "Đánh giá định lượng SNR/RMSE, đo kiểm Test Case & rà soát tài liệu", "100%", "Đã hoàn thành"]
    ]
    add_table(doc, headers_eval, rows_eval, col_widths=[1.8, 1.0, 2.7, 1.0, 1.0])

    add_callout(doc, "Ghi chú chuyển tiếp sang Tuần 19",
                "Tại thời điểm kết thúc Tuần 18, phần nền tảng thu mẫu, giao diện PC và kiến trúc đóng gói đã sẵn sàng, nhưng câu hỏi cốt lõi nhất giúp dự án chuyển từ 33.74 giây sang chạy thời gian thực 577.22 ms trên chính phần cứng ESP32 hiện tại được tách riêng thành Tuần 19 để trình bày tường minh từng bước tối ưu, cơ sở vi kiến trúc Xtensa LX6 và bảng đối chiếu số liệu phục vụ thuyết trình.",
                advice_label="Định hướng báo cáo: ",
                advice="Toàn bộ mã nguồn tối ưu hóa và phân tích kỹ thuật chi tiết được trình bày đầy đủ ở Tuần 19 ngay sau đây.",
                use_emoji=False)
