# /home/vietanh/Downloads/ECG/doc_generator/appendix.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def _read_repo_source(rel_path):
    base_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    full_path = os.path.join(base_dir, rel_path)
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read().rstrip() + "\n"

def build_appendices(doc, diagrams_dir, results_dir):
    # =========================================================================
    # PHỤ LỤC A
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC A - TOÀN VĂN MÃ NGUỒN FIRMWARE C++ VÀ KERNEL ASM TRÊN ESP32")
    add_paragraph(doc, "Phụ lục này trích nguyên văn toàn bộ mã nguồn đang biên dịch và nạp chạy thực tế trên bo ESP32-D0WD-V3 (gồm 3 tệp nguồn trong thư mục esp32_deployment/esp32_ecg_dwcnn/): giao diện header conv_esp32_mac16.h, bộ nhân tích chập hợp ngữ Xtensa LX6 + song song 2 nhân conv_esp32_mac16.cpp, và chương trình chính esp32_ecg_dwcnn.ino hợp nhất hai chế độ RUN_MODE 0/1.")

    add_heading_3(doc, "A.1. Giao diện khai báo kernel (conv_esp32_mac16.h)")
    add_code_block(doc, _read_repo_source("esp32_deployment/esp32_ecg_dwcnn/conv_esp32_mac16.h"),
                   "Toàn văn tệp conv_esp32_mac16.h")

    add_heading_3(doc, "A.2. Bộ nhân hợp ngữ Xtensa LX6 MAC16 và điều phối đa nhân (conv_esp32_mac16.cpp)")
    add_code_block(doc, _read_repo_source("esp32_deployment/esp32_ecg_dwcnn/conv_esp32_mac16.cpp"),
                   "Toàn văn tệp conv_esp32_mac16.cpp (427 dòng)")

    add_heading_3(doc, "A.3. Chương trình điều khiển chính và kiểm chứng trên chip (esp32_ecg_dwcnn.ino)")
    add_code_block(doc, _read_repo_source("esp32_deployment/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino"),
                   "Toàn văn tệp esp32_ecg_dwcnn.ino (507 dòng; lưu ý dòng comment đầu tệp ghi 512 là bản nháp ban đầu, giá trị chạy thật là SAMPLE_LENGTH = 256 từ sample_ecg_data.h)")

    # =========================================================================
    # PHỤ LỤC B
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC B - MÃ NGUỒN PYTHON XUẤT MÔ HÌNH INT8 VÀ ĐỒ THỊ SERIAL PC")
    add_paragraph(doc, "Phụ lục B ghi nguyên văn hai kịch bản Python chạy trên máy tính: export_model_for_esp32.py (chuyển đổi đồ thị tĩnh 256 mẫu, lượng tử hóa INT8, xuất model_data.h và sample_ecg_data.h) cùng plot_ecg_serial.py (trình vẽ dạng sóng thời gian thực qua USB UART chống reset DTR/RTS).")

    add_heading_3(doc, "B.1. Kịch bản xuất mô hình tĩnh và lượng tử hóa INT8 (export_model_for_esp32.py)")
    add_code_block(doc, _read_repo_source("esp32_deployment/export_model_for_esp32.py"),
                   "Toàn văn tệp esp32_deployment/export_model_for_esp32.py (294 dòng)")

    add_heading_3(doc, "B.2. Ứng dụng vẽ đồ thị ECG trực tiếp từ cổng nối tiếp (plot_ecg_serial.py)")
    add_code_block(doc, _read_repo_source("esp32_deployment/plot_ecg_serial.py"),
                   "Toàn văn tệp esp32_deployment/plot_ecg_serial.py (205 dòng)")

    # =========================================================================
    # PHỤ LỤC C
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC C - BẢNG TRA CỨU THANH GHI NGOẠI VI VÀ TẬP LỆNH XTENSA MAC16")
    add_paragraph(doc, "Bảng dưới đây tổng hợp các thanh ghi ngoại vi ESP32 được sử dụng trực tiếp trong cấu hình Demo Lõi (ADC1, Timer Group 0, GPIO Matrix) và cấu hình Mở rộng Tham chiếu (I2C OLED), cùng nhóm thanh ghi kiến trúc nội lõi của bộ đồng xử lý MAC16 phục vụ Tuần 19.")

    headers_reg = ["Tên Thanh Ghi / Khối", "Địa chỉ / Phạm vi", "Phân hệ", "Vai trò điều khiển thực tế trong hệ thống"]
    rows_reg = [
        ["SENS_SAR_READ_STATUS1_REG", "0x3FF48844", "SAR ADC1 (Demo)", "Lưu kết quả chuyển đổi 12-bit kênh GPIO34 (ADC1_CH6) cho analogRead()"],
        ["SENS_SAR_ATTEN1_REG", "0x3FF4883C", "SAR ADC1 (Demo)", "Cấu hình suy hao 11 dB (ADC_11db) mở rộng dải đo áp AD8232 từ 0-3.3V"],
        ["TIMG_T0CONFIG_REG", "0x3FF5F000", "Timer Group 0 (Demo)", "Cấu hình Prescaler = 80 (1 MHz) và tự nạp lại Auto-reload tạo ngắt 360 Hz"],
        ["TIMG_T0ALARMLO_REG", "0x3FF5F010", "Timer Group 0 (Demo)", "Giá trị so sánh ngưỡng ngắt 2778 ticks tương ứng Ts = 2778 µs"],
        ["GPIO_IN_REG / GPIO_IN1_REG", "0x3FF4403C / 0x3FF44040", "GPIO Matrix (Demo)", "Đọc mức logic chân LO+ (GPIO2), LO- (GPIO4) và tín hiệu GPIO34"],
        ["GPIO_ENABLE_REG", "0x3FF44020", "GPIO Matrix", "Cấu hình hướng chân Output cho mạch điều khiển mở rộng (còi, SDN)"],
        ["I2C_CTR_REG / I2C_FIFO_CONF_REG", "0x3FF53000 / 0x3FF53018", "I2C0 (Mở rộng)", "Điều khiển truyền bus I2C 400 kHz tới màn hình OLED SSD1306 (0x3C)"],
        ["ACCLO / ACCHI", "Thanh ghi tích lũy 40-bit", "Xtensa LX6 MAC16", "Thanh ghi cộng dồn 40-bit nạp/đọc qua WSR.ACCLO/ACCHI và RSR.ACCLO"],
        ["M0, M1, M2, M3", "4 thanh ghi 32-bit MAC16", "Xtensa LX6 MAC16", "Chứa cặp hệ số/dữ liệu 16-bit nạp sẵn từ RAM qua LDINC trước và trong vòng lặp"]
    ]
    add_table(doc, headers_reg, rows_reg, col_widths=[2.1, 1.3, 1.3, 2.5])

    # =========================================================================
    # PHỤ LỤC D
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC D - SỔ TAY CHẨN ĐOÁN VÀ GỠ LỖI THỰC CHIẾN")
    add_paragraph(doc, "Tổng hợp toàn bộ các lỗi phần cứng, bộ nhớ, biên dịch và hiệu năng gặp phải trong quá trình đưa DW-CNN chạy thật trên ESP32-D0WD-V3 kèm cách khắc phục đã kiểm chứng:")

    headers_trouble = ["Triệu chứng lỗi (Symptom)", "Nguyên nhân gốc rễ (Root Cause)", "Giải pháp khắc phục đã kiểm chứng"]
    rows_trouble = [
        ["1. AllocateTensors() thất bại với mô hình 512 mẫu",
         "Đồ thị 512 mẫu yêu cầu 114,688 B liên tục nhưng heap khả dụng sau boot chỉ còn 85,712 B (max_alloc 114,676 B).",
         "Giảm cửa sổ xuống 256 mẫu (chỉ dùng 92,076 B), xin Arena trước ở đầu setup() được khối 107 KB."],
        ["2. Không nạp được code qua esptool khi đang cắm AD8232",
         "Khi chưa dán điện cực, AD8232 kéo chân LO+ lên 3.3V vào thẳng chân boot strapping GPIO2 của ESP32.",
         "Rút tạm dây nối LO+ -> GPIO2 khi nhấn Upload, hoặc chuyển LO+ sang GPIO khác khi làm PCB."],
        ["3. Mở plot_ecg_serial.py làm ESP32 bị reset hoặc treo boot",
         "Pyserial mặc định kéo mức điều khiển DTR/RTS kích mạch tự reset trên chip cầu CH340/CP2102.",
         "Ép connection.dtr = False và connection.rts = False trước connection.open() trong Python."],
        ["4. Truyền 256 điểm live CSV gây khựng vòng lặp suy luận",
         "Bộ đệm Serial TX mặc định nhỏ khiến Serial.printf() bị chặn chờ phần cứng UART phát xong byte.",
         "Gọi Serial.setTxBufferSize(4608) ở đầu setup() để chứa trọn gói 256 dòng (~4 KB) trong nền."],
        ["5. TFLite Converter báo lỗi khi xuất IDWT1D_UpSampling gốc",
         "Lớp IDWT cũ dùng tf.shape() và tf.stack() tạo toán tử dynamic shape không hợp với TFLite INT8.",
         "Thay bằng static_idwt_upsampling(): Conv1D 1x1 ma trận Haar không huấn luyện + tf.reshape tĩnh."],
        ["6. Thời gian suy luận bản 256 mẫu mất 33.74 giây (Ref C)",
         "TFLM Reference C đọc Flash chậm qua cache 32 KB và lặp lại phép nhân offset/nhân vô hướng 32-bit.",
         "Cài conv_esp32_mac16.cpp: hiệu chỉnh bias tĩnh, đệm trước đầu vào, ASM MAC16 trên IRAM + chạy 2 nhân (577.22 ms)."],
        ["7. Brownout reset hoặc mất ổn định nguồn (khi gắn thêm OLED/SD)",
         "Xung dòng tức thời từ tải ngoại vi hoặc RF kéo sụt đường 3.3V dưới ngưỡng Brownout.",
         "Bổ sung tụ Tantalum 220 µF Low-ESR // MLCC 100 nF sát chân 3V3 và ưu tiên nguồn pin cách ly ở nhánh mở rộng."],
        ["8. Lỗi 'Sketch too big' trên phân vùng app mặc định",
         "Mảng trọng số INT8 (~435 KB) + runtime vượt phân vùng app0 1.25 MB tiêu chuẩn.",
         "Chọn Tools -> Partition Scheme -> 'Huge APP (3MB No OTA/1MB SPIFFS)' (firmware thực chiếm ~804-813 KB)."]
    ]
    add_table(doc, headers_trouble, rows_trouble, col_widths=[2.0, 2.3, 2.9])

    # =========================================================================
    # PHỤ LỤC E
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC E - BẢNG ĐỐI CHIẾU CẬP NHẬT NỘI DUNG TỪNG TUẦN PHỤC VỤ CHỈNH SLIDE")
    add_paragraph(doc, "Bảng tổng hợp dưới đây liệt kê toàn bộ các điểm đã được rà soát, đính chính số liệu, thay ảnh minh họa và bổ sung mới so với bản nhật ký cũ, giúp thành viên phụ trách thuyết trình đối chiếu sửa slide nhanh chóng và thống nhất:")

    headers_slide = ["Tuần / Phần", "Trạng thái", "Điểm cũ sai hoặc chưa rõ", "Nội dung mới đã cập nhật (cần đồng bộ sang Slide)"]
    rows_slide = [
        ["Tuần 1 - 3", "Sửa & chuẩn hóa", "Ghi 512 mẫu, ~180 KB Arena, ~456 KB TFLite, 412 ms; gộp chung ngoại vi chưa gắn; 4 ảnh stock sai (ECG7491, G-Shock, hộp xám, 12 cực)", "Chốt 256 mẫu (~0.71s), 92,076 B / 107 KB Arena, 445,216 B TFLite, 577.22 ms; tách rõ Demo Lõi (USB + AD8232) và Mở rộng Tham chiếu; thay 6 ảnh studio sạch + hardware_wiring.png mới"],
        ["Tuần 4 - 6", "Sửa & chuẩn hóa", "Sơ đồ chân cũ (LO+ 4, LO- 15, Buzzer 2), ảnh breadboard/oscilloscope/đo nguội sai", "Đúng chân Demo Lõi (GPIO34 OUTPUT, GPIO2 LO+, GPIO4 LO- kèm lưu ý boot GPIO2); ảnh esp32_board.jpg, esp32_ad8232_wiring_main.png, adc_decoupling_and_ecg_bench.png"],
        ["Tuần 7", "Sửa & bổ sung", "Mô tả tĩnh 512 mẫu, IDWT động, mô tả sai DNN_DAN là '7 tầng Dense', FCN là '8 tầng không Pooling'", "Cập nhật đồ thị tĩnh 256 mẫu (31 CONV_2D, 52.0M MACs), giải thích static_idwt_upsampling; sửa mô tả đúng Conv1D của DNN_DAN & FCN; cập nhật dw_cnn_architecture.png"],
        ["Tuần 8", "Sửa (xóa lỗi mẫu)", "Còn tiêu đề lạc '2. Nhận và code lại BME280'; bảng số liệu có câu chưa kiểm chứng ('cùn 12%')", "Xóa lỗi BME280; phân rõ nhánh MicroSD mở rộng vs UART Demo Lõi; đưa đủ số liệu verified từ final_evaluation_results.csv & ablation_results_20260919.csv"],
        ["Tuần 9", "Sửa toàn bộ số liệu", "Ghi 1.82 MB -> 456 KB (4x), INT8 I/O, g_model_data[], Arena 174 KB / 180 KB", "Đúng chuẩn thực đo: Float32 tĩnh 1,487,068 B (1.42 MB) -> 445,216 B (3.34x), Float32 I/O qua QUANTIZE/DEQUANTIZE, dw_cnn_ecg_tflite[], Arena 92,076 B (512 thiếu 28,976 B); chèn tflite_verification.png"],
        ["Tuần 10 - 12", "Sửa pinout, ảnh & kết quả", "Nhầm lỗi irom0_0_seg (ESP8266), AllOpsResolver, ảnh IBM card giả làm tụ Tantalum, ghi nhầm 412.23 ms", "Chính xác Huge APP, MicroMutableOpResolver<6>, ảnh breadboard & tụ lọc mới; ghi nhận chân thực Ref C đo trên chip mất 33,741.70 ms và lỗi AllocateTensors 512"],
        ["Tuần 13 - 15", "Sửa kiến trúc & bổ sung PC Plotter", "Ghi 512 Ping-Pong, ADC trong ISR, 412.23 ms 'đạt < 500 ms'; thiếu phần plot_ecg_serial.py", "Chốt 256 mẫu adc_buffers[2][256], ISR notify ecg_sampler_task Core 1 Pri 3, TX buffer 4608 B, tách OLED/BPM sang Mở rộng và bổ sung Mục 4 chi tiết về plot_ecg_serial.py (dtr/rts=False, throttle 2s)"],
        ["Tuần 16 - 18", "Viết lại theo kiểm thử thật", "Ghi link GitHub Mode_A/B không có thật, tiêu đề H1 lạc 'Ta chốt lại...', ảnh người đo giả, claim đo 4 người & pin 92h & xếp loại A+", "Hợp nhất RUN_MODE 0/1, cập nhật FreeRTOS 2 nhân, thay ảnh vỏ PLA thiết kế mở rộng & Flash/RAM đo thật (804-813 KB Flash, 22-24 KB static RAM), thay TC01-TC05 bằng kết quả test thật qua USB"],
        ["Tuần 19 (MỚI)", "Bổ sung mới (~20-30 trang)", "Chưa có trong bản nhật ký cũ", "Trình bày đầy đủ hành trình tối ưu Ref C (33,741.70 ms) -> MAC16 ASM 1-Core (628.53 ms, x53.68) -> MAC16 ASM 2-Core (577.22 ms, x58.46, < 711.11 ms) kèm 5 biểu đồ mới, phân tích bus Flash/IRAM, log kiểm thử bit-exact & nội dung dựng Slide"]
    ]
    add_table(doc, headers_slide, rows_slide, col_widths=[1.0, 1.1, 2.2, 2.9])
