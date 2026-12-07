# /home/vietanh/Downloads/ECG/doc_generator/week_01_to_03.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_01_to_03(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = "/home/vietanh/Downloads/ECG/downloaded_images"

    # =========================================================================
    # TUẦN 1
    # =========================================================================
    add_heading_1(doc, "Tuần 1: 06/10/2025 → 12/10/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thống nhất cách viết nhật kí, cách làm việc nhóm")
    add_paragraph(doc, "Xác định quy trình thiết kế kĩ thuật")
    add_paragraph(doc, "Tìm hiểu thông tin đề tài và yêu cầu chung")
    add_paragraph(doc, "Tham khảo các tài liệu báo cáo của các khoá trước")
    add_paragraph(doc, "")
    
    add_paragraph(doc, "Bảng phân công công việc tuần 1", bold_prefix="")
    headers_w1 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w1 = [
        ["Thống nhất cách viết nhật kí, cách làm việc nhóm", "Cả nhóm", "Việt Anh đưa ra, cả nhóm góp ý, bổ sung và thống nhất"],
        ["Xác định quy trình thiết kế kĩ thuật 7 bước", "Công Tài, Anh Tú", "Biên soạn chi tiết từ khâu đặt vấn đề đến kiểm thử nhúng"],
        ["Tìm hiểu thông tin đề tài và yêu cầu chung", "Việt Anh, Minh Quân", "Khảo sát tài liệu y sinh và ràng buộc phần cứng vi xử lý"],
        ["Tham khảo các tài liệu báo cáo của các khoá trước", "Cả nhóm", "Phân tích ưu nhược điểm các đề tài khóa trước để kế thừa"]
    ]
    add_table(doc, headers_w1, rows_w1, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Thống nhất cách viết nhật kí, cách làm việc nhóm")
    
    add_heading_3(doc, "1. Cách viết nhật kí")
    add_paragraph(doc, "Nhật ký kỹ thuật (Engineering Notebook) là tài liệu pháp lý và học thuật quan trọng nhất của người kỹ sư trong suốt vòng đời dự án. Nhóm thống nhất quy chuẩn ghi chép nhật ký kỹ thuật như sau:")
    add_bullet(doc, "Tính trung thực và tức thời: Mọi số liệu đo đạc, hiện tượng lỗi phát sinh, nguyên nhân gốc rễ và giải pháp kỹ thuật phải được ghi nhận ngay tại thời điểm thực hiện trong phòng thí nghiệm, không viết hồi cứu hoặc ngụy tạo số liệu lý thuyết.", "• Nguyên tắc 1: ")
    add_bullet(doc, "Tính cấu trúc và chi tiết: Mỗi tuần thực hiện phải phản ánh đầy đủ: Bảng phân công công việc tuần với người phụ trách cụ thể; Nội dung triển khai kỹ thuật chuyên sâu (có cơ sở toán học, phân tích thanh ghi vi xử lý, sơ đồ phần cứng, mã nguồn firmware có chú thích rõ ràng); Nhật ký gỡ lỗi (Debugging Log); và Bảng nghiệm thu đánh giá chất lượng công việc.", "• Nguyên tắc 2: ")
    add_bullet(doc, "Tính trực quan và minh chứng: Bắt buộc đính kèm các hình ảnh chụp thực tế bo mạch, dạng sóng đo từ dao động ký Oscilloscope, đồ thị xuất từ Serial Plotter và các ảnh đối sánh mô phỏng định lượng.", "• Nguyên tắc 3: ")
    add_bullet(doc, "Văn phong sư phạm chuẩn mực: Trình bày với tư duy kỹ thuật mạch lạc, giải thích cặn kẽ từ bản chất vật lý đến cơ chế vận hành cấp thấp của thanh ghi vi xử lý, sao cho một người mới bắt đầu (Beginner) cũng có thể đọc hiểu và tái lập lại thí nghiệm.", "• Nguyên tắc 4: ")

    add_heading_3(doc, "2. Cách làm việc nhóm")
    add_paragraph(doc, "Để đảm bảo một dự án kỹ thuật liên ngành phức tạp (kết hợp mạch tương tự y sinh, kiến trúc vi điều khiển 32-bit, hệ điều hành thời gian thực FreeRTOS và mô hình nơ-ron học sâu TinyML) hoàn thành đúng tiến độ trong 18 tuần, nhóm thiết lập các nguyên tắc vận hành:")
    add_bullet(doc, "Quản lý mã nguồn tập trung (Version Control): Khởi tạo Git Repository trên GitHub. Mọi dòng mã nguồn (Python huấn luyện, C++ firmware, tệp thiết kế CAD 3D) đều được lưu trữ phiên bản. Tuyệt đối không đẩy mã chưa qua biên dịch lên nhánh chính 'main'; mỗi tính năng mới được phát triển trên nhánh riêng biệt và chỉ gộp sau khi kiểm thử đạt yêu cầu.", "• Quản trị mã nguồn: ")
    add_bullet(doc, "Cơ chế họp và báo cáo: Họp trực tiếp (Offline) tại phòng thực hành Vi xử lý vào chiều Thứ 7 hàng tuần để tích hợp phần cứng và đo kiểm tín hiệu thật; họp trực tuyến (Online qua Google Meet) vào tối Thứ 4 để rà soát tiến độ viết code; trao đổi xử lý sự cố tức thời qua nhóm chat kỹ thuật.", "• Chu kỳ tương tác: ")
    add_bullet(doc, "Phân định trách nhiệm rõ ràng kết hợp hỗ trợ chéo: Mỗi thành viên chịu trách nhiệm chính một mảng chuyên sâu nhưng phải nắm được nguyên lý toàn hệ thống để có thể thay thế và hỗ trợ khi xảy ra sự cố đột xuất.", "• Tinh thần làm việc: ")

    add_heading_3(doc, "3. Quy trình thiết kế kỹ thuật")
    add_paragraph(doc, "Nhóm áp dụng triệt để Quy trình thiết kế kỹ thuật chuẩn 7 bước (Engineering Design Process) của các kỹ sư chuyên nghiệp:")

    add_heading_3(doc, "Bước 1: Xác định vấn đề")
    add_paragraph(doc, "Vấn đề: Trong thực tế lâm sàng và theo dõi sức khỏe tại nhà, tín hiệu điện tâm đồ (ECG) thu nhận từ cơ thể người có biên độ vô cùng nhỏ (khoảng 0.5 mV - 2.0 mV). Tín hiệu này luôn bị vùi lấp bởi ba loại tạp âm y sinh nghiêm trọng do người bệnh sinh hoạt, đi lại: nhiễu trôi đường đẳng điện (Baseline Wander - BW) do hô hấp, nhiễu điện cơ (Muscle Artifact - MA) do co thắt cơ vân, và đặc biệt là nhiễu chuyển động điện cực (Electrode Motion - EM) do sự trượt cơ học giữa miếng dán và da. Nhiễu EM có phổ tần số trùng khớp hoàn toàn với phức hợp sóng tim QRS, khiến các bộ lọc số tuyến tính truyền thống (IIR, FIR) hoàn toàn bất lực hoặc làm méo mó nghiêm trọng hình thái sóng, dẫn tới chẩn đoán sai lầm hoặc báo động giả nhịp tim lên tới 40%.")
    add_paragraph(doc, "Mục tiêu: Thiết kế, chế tạo và thử nghiệm thành công một thiết bị đo, giám sát và khử sạch tạp âm tín hiệu điện tâm đồ theo thời gian thực dạng cầm tay nhỏ gọn, ứng dụng mô hình học sâu Deep Wavelet CNN (DW-CNN) được tối ưu hóa lượng tử hóa số nguyên INT8 và nhúng trực tiếp xuống vi điều khiển giá rẻ ESP32 (TinyML), hiển thị đồ thị sóng mịn và cảnh báo nhịp tim bất thường.")
    add_paragraph(doc, "Câu hỏi kỹ thuật:")
    add_bullet(doc, "Vi điều khiển cần tốc độ lấy mẫu bao nhiêu để không vi phạm định lý lấy mẫu Nyquist-Shannon mà vẫn bảo toàn chi tiết dốc đứng của phức hợp QRS?", "1. Tần số lấy mẫu: ")
    add_bullet(doc, "Kiến trúc mạng nơ-ron nào có thể khử được nhiễu EM mà không làm suy giảm biên độ đỉnh R và có thể chạy được trên tài nguyên hạn hẹp của vi điều khiển?", "2. Kiến trúc AI nhúng: ")
    add_bullet(doc, "Làm thế nào để nén mô hình học sâu hàng triệu tham số xuống dưới 500 KB Flash và chạy vừa trong 180 KB RAM mà không làm mất độ chính xác?", "3. Kỹ thuật TinyML: ")
    add_bullet(doc, "Tổ chức kiến trúc phần mềm vi xử lý ra sao để việc suy luận AI kéo dài hàng trăm mili-giây không làm gián đoạn việc lấy mẫu phần cứng liên tục?", "4. Kiến trúc đa nhiệm: ")
    add_paragraph(doc, "→ Kết quả của bước này: Xác định được nhu cầu thực tế cấp thiết và mục tiêu kỹ thuật rõ ràng, khả thi cho đồ án môn học Kĩ thuật Vi Xử Lý.")

    add_heading_3(doc, "Bước 2: Nghiên cứu nền tảng")
    add_paragraph(doc, "Tìm hiểu các thiết bị có sẵn trên thị trường:")
    add_bullet(doc, "Máy Holter điện tâm đồ bệnh viện 24h: Đo chính xác nhưng rất cồng kềnh, đắt tiền (vài chục triệu đồng), bệnh nhân phải mang nhiều dây dợ vướng víu và dữ liệu chỉ được bác sĩ đọc ngoại tuyến sau 24h, không có tính năng xử lý thời gian thực.", "• Máy Holter: ")
    add_bullet(doc, "Đồng hồ thông minh thương mại (Apple Watch, Samsung Galaxy Watch): Tích hợp cảm biến ECG 1 đạo trình ở núm xoay, nhưng chỉ đo được khi người dùng đứng yên và áp ngón tay giữ yên trong 30 giây; không thể theo dõi liên tục khi đang vận động và thuật toán xử lý là hộp đen độc quyền không công bố.", "• Smartwatch: ")
    add_bullet(doc, "Thiết bị đo cá nhân AliveCor KardiaMobile: Nhỏ gọn nhưng đòi hỏi kết nối Bluetooth liên tục với điện thoại thông minh đắt tiền để truyền dữ liệu lên máy chủ đám mây (Cloud) xử lý, độ trễ lớn và không hoạt động độc lập.", "• AliveCor: ")
    add_paragraph(doc, "Khảo sát nguyên lý hoạt động phần cứng và phần mềm:")
    add_bullet(doc, "Khối cảm biến tương tự Analog Front-End (AFE): Chip chuyên dụng AD8232 tích hợp bộ khuếch đại đo lường độ lợi cao (Gain = 1100), hệ số triệt tiêu tín hiệu đồng pha CMRR > 80 dB, mạch lọc tích cực dải thông 0.5 - 40 Hz, mạch khử nhiễu chân phải RLD và mạch so sánh phát hiện tuột điện cực Leads-off (LO+/LO-).", "• Tầng Analog: ")
    add_bullet(doc, "Khối vi xử lý và chuyển đổi ADC: ESP32 tích hợp SAR ADC 12-bit, xung nhịp 240 MHz hai lõi, hỗ trợ ngắt định thời Hardware Timer chính xác đến micro-giây.", "• Tầng Vi xử lý: ")
    add_bullet(doc, "Cơ sở toán học Wavelet và mạng nơ-ron: Biến đổi Wavelet rời rạc Haar (DWT) phân rã tín hiệu thành hệ số xấp xỉ tần số thấp và hệ số chi tiết tần số cao, tuân thủ định lý bảo toàn năng lượng Parseval; kết hợp kiến trúc CNN Encoder-Decoder với kết nối tắt Skip Connections.", "• Tầng Thuật toán: ")
    add_paragraph(doc, "Tham khảo các công trình khoa học và tiêu chuẩn kỹ thuật:")
    add_bullet(doc, "Bài báo gốc trên tạp chí quốc tế Biomedical Signal Processing and Control (BSPC 2024): Đề xuất kiến trúc DW-CNN cho bài toán khử nhiễu điện tâm đồ.", "• Bài báo BSPC 2024: ")
    add_bullet(doc, "Cơ sở dữ liệu y khoa chuẩn MIT-BIH Arrhythmia Database và Noise Stress Test Database (NSTDB) từ PhysioNet.", "• Dữ liệu PhysioNet: ")
    add_bullet(doc, "Tài liệu kỹ thuật của hãng Espressif: ESP32 Technical Reference Manual và ESP-IDF Programming Guide về ngoại vi I2C, ADC, Hardware Timers và FreeRTOS.", "• Datasheet ESP32: ")
    add_paragraph(doc, "Mục tiêu: Tìm ra giải pháp tối ưu về độ chính xác - chi phí - tính khả thi triển khai nhúng trên vi điều khiển.")
    add_paragraph(doc, "→ Kết quả: Có được cơ sở lý thuyết toán học vững chắc và dữ liệu tham khảo chuẩn mực để định hướng thiết kế.")

    add_heading_3(doc, "Bước 3: Xác định yêu cầu thiết kế")
    add_paragraph(doc, "Bảng chỉ tiêu kỹ thuật và ràng buộc của hệ thống vi xử lý đo và khử nhiễu ECG:")
    headers_req = ["Tiêu chí kỹ thuật", "Giới hạn / Ràng buộc phần cứng & phần mềm"]
    rows_req = [
        ["Tần số lấy mẫu analog ADC", "fs = 360 Hz chuẩn y sinh (chu kỳ Ts = 2777.78 µs), jitter < 0.5%"],
        ["Độ phân giải chuyển đổi ADC", "12-bit (0 - 4095), dải điện áp đo 0.2V - 3.0V với suy hao 11 dB"],
        ["Kích thước mô hình AI lưu trên Flash", "Nhỏ hơn 500 KB (dung lượng Flash khả dụng sau nạp firmware)"],
        ["Bộ nhớ RAM cho AI (Tensor Arena)", "Nhỏ hơn 200 KB trong tổng số 328 KB SRAM nội vi khả dụng"],
        ["Độ trễ suy luận AI trên vi điều khiển", "Nhỏ hơn 500 ms cho một cửa sổ trượt 512 mẫu (~1.42 giây tín hiệu)"],
        ["Khả năng khử nhiễu lâm sàng", "Khử sạch 3 loại tạp âm BW, EM, MA; bảo toàn 100% hình thái sóng QRS"],
        ["Giao diện hiển thị trực quan", "Màn hình OLED 0.96 inch I2C hiển thị sóng mịn 30 FPS và chỉ số BPM"],
        ["Hệ thống cảnh báo an toàn", "Còi Buzzer phát âm thanh nhịp tim và báo động khi nhịp tim bất thường"],
        ["Nguồn điện và tính di động", "Pin sạc Li-Po 3.7V, tích hợp mạch sạc TP4056, hoạt động liên tục ≥ 10 giờ"],
        ["Tổng kinh phí chế tạo linh kiện", "Dưới 1,000,000 VNĐ, linh kiện sẵn có trên thị trường Việt Nam"]
    ]
    add_table(doc, headers_req, rows_req, col_widths=[2.8, 4.2])
    add_paragraph(doc, "→ Kết quả: Bảng yêu cầu kỹ thuật đầy đủ làm chuẩn mực xuyên suốt quá trình thiết kế và nghiệm thu.")

    add_heading_3(doc, "Bước 4: Phát triển ý tưởng")
    add_paragraph(doc, "Nhóm phác thảo 3 phương án kiến trúc hệ thống vi xử lý:")
    add_bullet(doc, "Vi điều khiển 8-bit ATmega328P (Arduino Uno) kết hợp mạch lọc tương tự Op-Amp chủ động và màn hình LCD 1602. Đánh giá sơ bộ: Arduino có xung nhịp chỉ 16 MHz, bộ nhớ SRAM vỏn vẹn 2 KB và bộ nhớ Flash 32 KB. Cấu hình này hoàn toàn bất khả thi để chạy bất kỳ mạng nơ-ron nào; việc lọc chỉ có thể dựa vào lọc analog bậc thấp với chất lượng tín hiệu rất kém.", "• Phương án 1 (Arduino Uno): ")
    add_bullet(doc, "Vi điều khiển 32-bit ARM Cortex-M4 STM32F401RE kết hợp module AFE y tế ADS1292 và module truyền thông nRF24L01. Đánh giá sơ bộ: STM32F401 có xung nhịp 84 MHz, 96 KB SRAM, 512 KB Flash, hỗ trợ tập lệnh DSP và FPU đơn chính xác. Tuy nhiên, dung lượng SRAM 96 KB vẫn quá chật hẹp cho bộ đệm Tensor Arena (180 KB), và việc triển khai TensorFlow Lite for Microcontrollers trên STM32 đòi hỏi cấu hình công cụ rất phức tạp, chi phí mạch cao.", "• Phương án 2 (STM32F4): ")
    add_bullet(doc, "Vi điều khiển hai nhân 32-bit Xtensa LX6 ESP32-WROOM-32 kết hợp chip Analog Front-End AD8232, màn hình OLED SSD1306 0.96 inch I2C và thẻ nhớ MicroSD. Đánh giá sơ bộ: ESP32 sở hữu xung nhịp cực cao 240 MHz hai lõi đối xứng, 520 KB SRAM nội vi, 4 MB Flash ngoài, tích hợp sẵn hỗ trợ hoàn hảo cho framework TensorFlow Lite for Microcontrollers (TFLite Micro) và Hệ điều hành thời gian thực FreeRTOS đa nhiệm. Giá thành mạch cực kỳ rẻ (khoảng 115,000 VNĐ) và linh kiện rất phổ biến.", "• Phương án 3 (ESP32 - Đề xuất): ")
    add_paragraph(doc, "→ Kết quả: 3 phương án thiết kế sơ bộ hoàn chỉnh, sẵn sàng cho bước đánh giá ma trận quyết định.")

    add_heading_3(doc, "Bước 5: Lựa chọn giải pháp tối ưu")
    add_paragraph(doc, "Nhóm tiến hành lập Ma trận chấm điểm có trọng số (Pugh Decision Matrix) để lựa chọn giải pháp khoa học nhất:")
    headers_pugh = ["Tiêu chí đánh giá kỹ thuật", "Trọng số (%)", "Phương án 1 (Arduino)", "Phương án 2 (STM32F4)", "Phương án 3 (ESP32 - Chọn)"]
    rows_pugh = [
        ["Chi phí chế tạo phần cứng", "15%", "9 / 10 (1.35)", "6 / 10 (0.90)", "9 / 10 (1.35)"],
        ["Năng lực tính toán (CPU, FPU)", "25%", "2 / 10 (0.50)", "7 / 10 (1.75)", "10 / 10 (2.50)"],
        ["Dung lượng bộ nhớ RAM (Tensor Arena)", "25%", "1 / 10 (0.25)", "4 / 10 (1.00)", "10 / 10 (2.50)"],
        ["Hỗ trợ hệ sinh thái TinyML (TFLM)", "20%", "1 / 10 (0.20)", "6 / 10 (1.20)", "9 / 10 (1.80)"],
        ["Khả năng đa nhiệm thời gian thực", "15%", "2 / 10 (0.30)", "7 / 10 (1.05)", "9 / 10 (1.35)"],
        ["TỔNG ĐIỂM CÓ TRỌNG SỐ", "100%", "2.60 / 10", "5.90 / 10", "8.90 / 10"]
    ]
    add_table(doc, headers_pugh, rows_pugh, col_widths=[2.4, 1.1, 1.3, 1.3, 1.4])
    add_paragraph(doc, "Công thức tính điểm trọng số: Điểm = Tổng(Điểm tiêu chí x Trọng số).")
    add_paragraph(doc, "Kết quả chấm điểm:")
    add_bullet(doc, "Phương án 3 (ESP32) đạt điểm tuyệt đối 8.90 / 10, vượt trội hoàn toàn so với STM32F4 (5.90) và Arduino Uno (2.60).", "• Tổng kết: ")
    add_paragraph(doc, "→ Giải pháp chọn: Vi điều khiển hai lõi ESP32 + Cảm biến AFE AD8232 + Màn hình OLED SSD1306 0.96 inch I2C + Module thẻ nhớ MicroSD SPI + Khối nguồn sạc pin Li-Po TP4056.")

    add_heading_3(doc, "Bước 6: Xây dựng nguyên mẫu")
    add_paragraph(doc, "Cấu hình phần cứng và công cụ phần mềm của nguyên mẫu thiết bị:")
    add_bullet(doc, "Khối xử lý trung tâm: Bo mạch ESP32 DevKit V1 (30 chân, chip nạp CP2102, bộ nhớ 4 MB Flash ngoài).", "• Vi điều khiển: ")
    add_bullet(doc, "Khối cảm biến y sinh: Module AD8232 Analog Front-End kèm cáp đo 3 cực 3.5mm và 50 miếng dán điện cực Ag/AgCl Medico chuyên dụng.", "• Cảm biến AFE: ")
    add_bullet(doc, "Khối hiển thị: Màn hình OLED 0.96 inch đơn sắc trắng xanh, độ phân giải 128x64 điểm ảnh, chip điều khiển SSD1306.", "• Màn hình: ")
    add_bullet(doc, "Khối lưu trữ ngoại vi: Module MicroSD Card Adapter giao tiếp chuẩn bus SPI tốc độ cao.", "• Lưu trữ: ")
    add_bullet(doc, "Khối cảnh báo: Mạch kích còi chip Piezo Buzzer 5V sử dụng Transistor NPN SS8050.", "• Cảnh báo: ")
    add_bullet(doc, "Khối nguồn: Pin sạc Lithium-Polymer 3.7V dung lượng 1200 mAh, module sạc bảo vệ TP4056 + DW01A, IC ổn áp LDO AMS1117-3.3V.", "• Khối nguồn: ")
    add_bullet(doc, "Môi trường phát triển firmware: Visual Studio Code tích hợp PlatformIO / Arduino IDE với ESP32 Board Package phiên bản 2.0.14.", "• Công cụ nạp: ")
    add_bullet(doc, "Các giao thức truyền thông nhúng sử dụng: Bus I2C chế độ Fast Mode (400 kHz) cho màn hình OLED; Bus SPI cho thẻ nhớ MicroSD; Bộ chuyển đổi SAR ADC 12-bit (kênh ADC1_CH6 chân GPIO34) kết hợp ngắt định thời Hardware Timer 0 lấy mẫu 360 Hz; Ngắt ngoài GPIO (External Interrupts) cho tín hiệu tuột điện cực LO+/LO-.", "• Giao thức ngoại vi: ")
    add_paragraph(doc, "→ Kết quả: Thiết bị nguyên mẫu hoạt động hoàn chỉnh, có thể thu nhận tín hiệu tương tự từ cơ thể người, chuyển đổi số hóa, nạp vào mô hình AI khử sạch nhiễu và hiển thị dạng sóng thời gian thực.")

    add_heading_3(doc, "Bước 7: Kiểm thử và cải tiến")
    add_paragraph(doc, "Quy trình kiểm định chất lượng và tối ưu hóa hệ thống:")
    add_bullet(doc, "Kiểm thử ban đầu: Kiểm tra tín hiệu điện áp tĩnh tại các chân VDD, GND; nạp code mẫu đọc giá trị thô từ AD8232 qua cổng Serial Plotter; so sánh tín hiệu đo được với dạng sóng chuẩn của máy phát xung y sinh trong phòng thí nghiệm.", "• Kiểm thử ban đầu: ")
    add_bullet(doc, "Ghi nhận sai số và sự cố kỹ thuật:", "• Ghi nhận sai số: ")
    add_bullet(doc, "Tín hiệu bị méo đường đẳng điện nghiêm trọng khi người thử nghiệm hít thở sâu (Nhiễu trôi nền BW).", "- Hiện tượng 1: ")
    add_bullet(doc, "Xuất hiện xung gai nhọn dày đặc khi người thử nghiệm gồng cơ bắp tay hoặc siết cơ ngực (Nhiễu điện cơ MA).", "- Hiện tượng 2: ")
    add_bullet(doc, "Xuất hiện các bước nhảy điện áp biên độ lớn làm tràn ngưỡng ADC khi cử động tay chân (Nhiễu chuyển động điện cực EM).", "- Hiện tượng 3: ")
    add_bullet(doc, "Hiện tượng sụt áp tức thời trên đường nguồn 3.3V của ESP32 khi màn hình OLED bật sáng nhiều điểm ảnh hoặc khi ghi thẻ nhớ MicroSD.", "- Hiện tượng 4: ")
    add_bullet(doc, "Cải tiến kỹ thuật triển khai:", "• Biện pháp cải tiến: ")
    add_bullet(doc, "Ứng dụng mô hình học sâu Deep Wavelet CNN (DW-CNN) tích hợp biến đổi Haar DWT/IDWT để phân tách dải tần số và bảo toàn năng lượng, triệt tiêu hoàn toàn cả 3 loại tạp âm.", "- Cải tiến 1: ")
    add_bullet(doc, "Bổ sung tụ hóa Tantalum 220 µF mắc song song với tụ gốm 100 nF sát chân VDD của ESP32 và AD8232 để dập tắt triệt để gợn sóng cao tần và chống sụt áp nguồn.", "- Cải tiến 2: ")
    add_bullet(doc, "Áp dụng thuật toán nối điểm Bresenham và kỹ thuật giới hạn tốc độ khung hình 30 FPS trên màn hình OLED để loại bỏ hiện tượng nhấp nháy màn hình.", "- Cải tiến 3: ")
    add_bullet(doc, "Thiết kế vỏ hộp in 3D nhựa PLA bọc lót lớp giấy bạc dập mass tạo lồng Faraday chống nhiễu trường điện từ môi trường.", "- Cải tiến 4: ")
    add_bullet(doc, "Lặp lại thử nghiệm: Thực hiện đo đạc lặp lại trên 5 tình nguyện viên với các kịch bản vận động khác nhau; đo đạc chỉ số suy luận và thời lượng pin.", "• Lặp lại thử nghiệm: ")
    add_paragraph(doc, "→ Kết quả cuối cùng: Thiết bị đạt độ chính xác, độ nhạy và tính ổn định cao, bảo tồn 100% hình thái phức hợp sóng tim QRS, sẵn sàng vận hành độc lập như một thiết bị y tế cá nhân chuyên nghiệp.")

    add_heading_3(doc, "4. Thông tin đề tài")
    add_paragraph(doc, "Tên đề tài: THIẾT BỊ ĐO, GIÁM SÁT VÀ KHỬ NHIỄU TÍN HIỆU ĐIỆN TÂM ĐỒ (ECG) ỨNG DỤNG MẠNG NƠ-RON DEEP WAVELET CNN (DW-CNN) TRÊN VI ĐIỀU KHIỂN ESP32 (TINYML)")
    add_paragraph(doc, "Môn học: Kĩ thuật Vi Xử Lý (Microprocessor Engineering) - Học kỳ 2025.1")
    add_paragraph(doc, "Mã lớp học phần: 161534 | Mã học phần: ET3220")
    add_paragraph(doc, "Giảng viên hướng dẫn: TS. Hàn Huy Dũng - Trường Điện - Điện tử, Đại học Bách khoa Hà Nội")
    add_paragraph(doc, "Đơn vị đào tạo: Khoa Điện tử - Viễn thông, Trường Điện - Điện tử, Đại học Bách khoa Hà Nội")
    add_paragraph(doc, "Danh sách sinh viên thực hiện:")
    add_bullet(doc, "Nguyễn Việt Anh - MSSV: 20233260 - Lớp: K68 Tài năng Điện tử Viễn thông (Nhóm trưởng)", "1. ")
    add_bullet(doc, "Lương Minh Quân - MSSV: 20233594 - Lớp: K68 Kỹ thuật Điện tử Viễn thông (Thành viên)", "2. ")
    add_bullet(doc, "Nguyễn Công Tài - MSSV: 20233627 - Lớp: K68 Kỹ thuật Điện tử Viễn thông (Thành viên)", "3. ")
    add_bullet(doc, "Phùng Anh Tú - MSSV: 20233692 - Lớp: K68 Kỹ thuật Điện tử Viễn thông (Thành viên)", "4. ")

    add_heading_3(doc, "5. Yêu cầu chung")
    add_paragraph(doc, "Theo đề cương chi tiết môn học Kĩ thuật Vi Xử Lý của TS. Hàn Huy Dũng, sinh viên thực hiện đề tài Bài tập lớn phải đáp ứng các tiêu chuẩn khắt khe:")
    add_bullet(doc, "Làm chủ kiến trúc phần cứng vi xử lý: Nắm vững tập thanh ghi nội vi, cấu trúc bộ nhớ, hoạt động của ngăn xếp Stack, cơ chế chuyển đổi tương tự - số ADC, và cơ chế định thời phần cứng ngắt ISR.", "• Yêu cầu 1: ")
    add_bullet(doc, "Lập trình mức thanh ghi và vi điều khiển: Trực tiếp cấu hình và lập trình điều khiển ít nhất 3 khối ngoại vi quan trọng (ADC, Hardware Timer, I2C / SPI).", "• Yêu cầu 2: ")
    add_bullet(doc, "Sản phẩm thực nghiệm hoạt động độc lập: Thiết bị phải có bo mạch phần cứng thực tế, có nguồn pin độc lập, hiển thị kết quả đo tại chỗ và có khả năng tương tác với người dùng.", "• Yêu cầu 3: ")
    add_bullet(doc, "Nhật ký kỹ thuật đầy đủ: Báo cáo ghi nhận từng tuần theo đúng tiến độ thực tế, phản ánh trung thực quá trình học tập, nghiên cứu và gỡ lỗi kỹ thuật.", "• Yêu cầu 4: ")

    add_callout(doc, "Phân định Ranh giới Học thuật: Môn Kĩ thuật Vi Xử Lý vs Môn Xử Lý Tín Hiệu Số (DSP) tại HUST",
                "Đề tài này là một dự án nghiên cứu liên môn, được nhóm phát triển để giải quyết trọn vẹn cả hai mặt của bài toán Kỹ thuật Y sinh (Biomedical Engineering):",
                "1. Trọng tâm của Nhật ký Kỹ thuật này (Môn Kĩ thuật Vi Xử Lý - ET3220): Tập trung 100% vào việc hiện thực hóa phần cứng và hệ thống nhúng (Embedded Implementation). Bao gồm: Vi kiến trúc Xtensa LX6, cấu hình thanh ghi ngoại vi (Hardware Timers, I2C Controller, ADC1 SAR), cơ chế ngắt thời gian thực Non-blocking ISR trong IRAM, phân bổ bộ nhớ Flash Partition (Huge APP 3MB) & SRAM Tensor Arena (180 KB), kỹ thuật lượng tử hóa INT8 TinyML để ép vừa mô hình xuống vi điều khiển, quản lý đa nhiệm FreeRTOS đối xứng 2 lõi (SMP), thiết kế mạch điện tử Schematic/PCB và tối ưu hóa năng lượng pin.\n"
                "2. Định hướng của Báo cáo Môn Xử Lý Tín Hiệu Số (DSP - ET3160): Sẽ tập trung sâu vào lý thuyết toán học tín hiệu, phân tích phổ tần số (PSD, Spectrogram), thiết kế các bộ lọc số cổ điển (FIR Windowing, IIR Butterworth, Notch 50Hz) để làm mốc đối chuẩn, lý thuyết toán học đa phân giải Wavelet Mallat, huấn luyện mô hình học sâu Deep Wavelet CNN trên GPU (hàm loss, Adam optimizer) và mô phỏng thực nghiệm trên môi trường MATLAB / Python.\n"
                "Sự phân định rõ ràng này đảm bảo báo cáo Vi Xử Lý thể hiện xuất sắc tư duy của một kỹ sư nhúng phần cứng thực thụ, không bị sa đà vào các chứng minh toán học thuần túy của môn xử lý tín hiệu.")

    add_heading_3(doc, "6. Tham khảo các tài liệu báo cáo của các khoá trước")
    add_paragraph(doc, "Nhóm đã chủ động tìm kiếm, phân tích và học hỏi từ các báo cáo đồ án vi xử lý xuất sắc của các khóa K65, K66, K67 trên kho lưu trữ học liệu số:")
    add_paragraph(doc, "https://drive.google.com/drive/folders/1Kw8zpJ3SLFPoEr7QmjPKjMC-ttjE3mWC")
    add_paragraph(doc, "https://drive.google.com/drive/folders/1hGRQ7oba3Y8kzI-LaiM-plMMAXAR5Cx8")
    add_paragraph(doc, "https://husteduvn-my.sharepoint.com/:w:/g/personal/huy_nq224004_sis_hust_edu_vn/EbKaUl47zexJrhmtwLoe_qIBeto14dORrwruq5DziyGpGA?e=ECSfOy")
    add_paragraph(doc, "Bài học kinh nghiệm rút ra từ các khóa trước:")
    add_bullet(doc, "Khóa trước thường gặp lỗi treo chip do sụt áp nguồn khi ESP32 khởi động hoặc tải nặng -> Nhóm đã rút kinh nghiệm thiết kế tầng nguồn với mạch lọc LC và tụ Tantalum chất lượng cao.", "• Bài học nguồn: ")
    add_bullet(doc, "Nhiều nhóm viết mã xử lý nặng trực tiếp trong hàm ngắt ISR làm kích hoạt Watchdog Timer Reset -> Nhóm quán triệt nguyên tắc Non-blocking ISR, chỉ đọc ADC và nạp bộ đệm trong ngắt, đưa toàn bộ xử lý nặng sang luồng FreeRTOS độc lập.", "• Bài học ngắt: ")
    add_bullet(doc, "Giao diện màn hình dễ bị đơ nếu bus I2C bị kẹt tín hiệu -> Nhóm cấu hình I2C Timeout và kiểm tra trạng thái ACK sau mỗi khung truyền.", "• Bài học I2C: ")

    # Table of completion matching template Table 4
    add_paragraph(doc, "Bảng phân công công việc tuần 1", bold_prefix="")
    headers_eval_w1 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w1 = [
        ["Thống nhất cách viết nhật kí, cách làm việc nhóm", "Cả nhóm", "100%"],
        ["Xác định quy trình thiết kế kĩ thuật 7 bước", "Công Tài, Anh Tú", "100%"],
        ["Tìm hiểu thông tin đề tài và yêu cầu chung", "Việt Anh, Minh Quân", "100%"],
        ["Tham khảo các tài liệu báo cáo của các khoá trước", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w1, rows_eval_w1, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 2
    # =========================================================================
    add_heading_1(doc, "Tuần 2: 13/10/2025 → 19/10/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Tổng quan thực trạng bệnh lý tim mạch và nhu cầu đo ECG cá nhân tại Việt Nam.")
    add_paragraph(doc, "Các giải pháp đã có, các nghiên cứu")
    add_paragraph(doc, "Viết giới thiệu về đề tài, mục đích của đề tài.")
    add_paragraph(doc, "Xác định công dụng, chức năng của sản phẩm đạt được.")
    add_paragraph(doc, "")
    
    add_paragraph(doc, "Bảng phân công công việc tuần 2", bold_prefix="")
    headers_w2 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w2 = [
        ["Xác định vấn đề bằng phương pháp 5W1H", "Việt Anh", "Làm rõ bối cảnh ứng dụng lâm sàng và ranh giới kỹ thuật"],
        ["Tổng quan thực trạng bệnh lý tim mạch tại Việt Nam", "Minh Quân", "Thu thập số liệu dịch tễ học từ Hội Tim mạch học Việt Nam"],
        ["Phân tích các giải pháp đã có và các nghiên cứu khoa học", "Công Tài", "Lập bảng đối sánh tài liệu nghiên cứu BSPC 2024 vs Baseline"],
        ["Khảo sát các sản phẩm công nghệ (Holter, Apple Watch, AliveCor)", "Anh Tú", "Phân tích ưu nhược điểm kỹ thuật và giá thành thị trường"],
        ["Viết giới thiệu về đề tài và hoàn thiện quy trình kỹ thuật", "Cả nhóm", "Chốt mục đích đồ án và lập sơ đồ Gantt tiến độ 18 tuần"]
    ]
    add_table(doc, headers_w2, rows_w2, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Đặt vấn đề: Xác định vấn đề bằng phương pháp 5W1H")
    add_paragraph(doc, "Phương pháp tư duy 5W1H (Who, What, Where, When, Why, How) giúp nhóm làm rõ ràng bức tranh tổng thể và ranh giới kỹ thuật của đề tài:")
    add_bullet(doc, "Đối tượng thụ hưởng trực tiếp là bệnh nhân có tiền sử bệnh tim mạch (rối loạn nhịp tim, nhồi máu cơ tim, thiếu máu cơ tim cục bộ), người cao tuổi cần theo dõi điện tim tại nhà, và các bác sĩ lâm sàng cần dữ liệu sóng tim sạch 24/7 để chẩn đoán chính xác. Ngoài ra, đối tượng sử dụng còn bao gồm các kỹ sư, sinh viên y sinh nghiên cứu về Trí tuệ nhân tạo biên (Edge AI / TinyML).", "• WHO (Ai sử dụng và hưởng lợi?): ")
    add_bullet(doc, "Một thiết bị nhúng y sinh cầm tay thông minh, tích hợp vi mạch cảm biến AFE AD8232 đo tín hiệu điện tim vi sai 3 cực, số hóa bằng SAR ADC 12-bit của vi xử lý ESP32, ứng dụng mô hình học sâu Deep Wavelet CNN (DW-CNN) lượng tử hóa INT8 chạy trực tiếp trên vi điều khiển để khử sạch 3 loại tạp âm lâm sàng (BW, EM, MA), hiển thị dạng sóng mịn và nhịp tim BPM trên OLED, đồng thời phát âm thanh cảnh báo biến cố nguy hiểm.", "• WHAT (Sản phẩm là gì?): ")
    add_bullet(doc, "Thiết bị được thiết kế để vận hành linh hoạt tại gia đình, viện dưỡng lão, trạm y tế cơ sở, hoặc di động khi người bệnh đang đi bộ, làm việc nhẹ hàng ngày mà không cần gắn dây dợ cố định vào máy tính.", "• WHERE (Thiết bị hoạt động ở đâu?): ")
    add_bullet(doc, "Sử dụng liên tục trong sinh hoạt hàng ngày hoặc kích hoạt đo định kỳ, đặc biệt là vào những thời điểm người bệnh cảm thấy mệt mỏi, khó thở, hồi hộp đánh trống ngực hoặc tức ngực cấp tính.", "• WHEN (Sử dụng khi nào?): ")
    add_bullet(doc, "Bệnh tim mạch là nguyên nhân gây tử vong hàng đầu thế giới (17.9 triệu ca/năm theo WHO) và tại Việt Nam (chiếm tới 31% tổng số ca tử vong, tương đương hơn 200,000 ca/năm). Tín hiệu ECG thu thập trong môi trường di động luôn bị vùi lấp bởi tạp âm chuyển động điện cực EM có tần số trùng khớp với sóng tim. Các bộ lọc số kinh điển (IIR/FIR) làm méo sườn xung QRS và trôi pha đoạn ST, gây chẩn đoán nhầm hoặc báo động giả nhịp tim. Cần một giải pháp AI thông minh chạy trực tiếp tại biên (On-device AI) giá rẻ để bảo vệ người bệnh kịp thời.", "• WHY (Tại sao phải thực hiện đề tài?): ")
    add_bullet(doc, "Kết hợp vi mạch khuếch đại tương tự AD8232 (độ lợi 1100), vi điều khiển hai lõi 32-bit ESP32 lấy mẫu định thời 360 Hz bằng Hardware Timer ngắt không chặn, kiến trúc mạng nơ-ron tích chập sâu kết hợp biến đổi Wavelet Haar trực giao (DW-CNN), nén lượng tử INT8 (445 KB) vận hành trong 180 KB RAM TFLite Micro, điều phối đa nhiệm bằng FreeRTOS trên Core 0 và Core 1.", "• HOW (Thực hiện bằng cách nào?): ")

    add_heading_2(doc, "1. Tổng quan thực trạng bệnh lý tim mạch và theo dõi ECG tại Việt Nam")
    add_paragraph(doc, "Tìm kiếm trên internet, đọc các bài báo cáo dịch tễ học y tế về tình hình bệnh lý tim mạch tại Việt Nam từ Viện Tim mạch Quốc gia, Hội Tim mạch học Việt Nam và Tổ chức Y tế Thế giới (WHO): Bệnh tim mạch (CVD - Cardiovascular Disease) hiện là nguyên nhân gây tử vong số 1 tại Việt Nam, vượt xa tai nạn giao thông và ung thư. Trung bình cứ 3 người trưởng thành tử vong thì có 1 người do bệnh tim mạch.")
    
    # Embed figure 1: Vietnam Cardiovascular Stats
    img_vn_stats = os.path.join(diagrams_dir, "vietnam_cardiovascular_stats.png")
    add_figure(doc, img_vn_stats, "Hình 2.1: Thống kê Dịch tễ học Bệnh lý Tim mạch và Rào cản Theo dõi ECG tại Việt Nam (WHO / Bộ Y tế)", width_in_inches=5.8)

    # Embed figure 2: Real ECG Paper Strip
    img_ecg_paper = os.path.join(downloaded_images_dir, "ecg_paper_strip.jpg")
    add_figure(doc, img_ecg_paper, "Hình 2.2: Dải Giấy Ghi Điện Tâm Đồ Lâm Sàng Chuẩn Y Tế với Phức Hợp Sóng P-QRS-T", width_in_inches=5.5)

    add_paragraph(doc, "Đánh giá tổng quan về thực trạng theo dõi điện tâm đồ cá nhân tại Việt Nam:")
    add_paragraph(doc, "Đa số các ca đột tử tim xảy ra ngoài bệnh viện do người bệnh không nhận biết được các cơn thiếu máu cơ tim thoáng qua hoặc cơn loạn nhịp kịch phát. Các thiết bị y tế hiện hành tại trạm y tế xã phường còn thiếu thốn, trong khi máy Holter điện tâm đồ 24h chỉ có tại bệnh viện tuyến tỉnh, tuyến trung ương với chi phí xét nghiệm cao. Người dân nông thôn và người thu nhập thấp hầu như không có cơ hội tiếp cận với thiết bị theo dõi tim mạch liên tục.")

    add_heading_2(doc, "2. Các giải pháp đã có")
    add_paragraph(doc, "Tổng hợp các giải pháp theo dõi và lọc nhiễu điện tâm đồ hiện hành trên thế giới:")
    add_bullet(doc, "Mạch lọc tương tự phần cứng (Active Analog Filters): Sử dụng mạch lọc dải thông Sallen-Key bậc 2 hoặc bậc 4 bằng Op-Amp. Ưu điểm: Đơn giản, chi phí rẻ. Nhược điểm: Sai số linh kiện trở tụ (dung sai 5%) làm trôi tần số cắt, độ dốc lọc thoai thoải (-20dB/decade), và hoàn toàn bất lực trước nhiễu chuyển động điện cực EM do phổ tần số trùng với sóng tim.", "1. Lọc tương tự: ")
    add_bullet(doc, "Bộ lọc số kinh điển (Digital IIR / FIR Filters): Lập trình lọc số trên vi điều khiển (như lọc Butterworth, Chebyshev, Notch 50Hz). Ưu điểm: Lọc sạch nhiễu tần số cao > 40 Hz và nhiễu điện lưới 50 Hz. Nhược điểm: Gây méo pha phi tuyến (đối với IIR) làm biến dạng đoạn ST rất nguy hiểm trong chẩn đoán nhồi máu cơ tim, và làm suy giảm biên độ đỉnh R dốc đứng tới 15 - 25%.", "2. Lọc số tuyến tính: ")
    add_bullet(doc, "Lọc thích nghi kinh điển (Adaptive LMS / RLS Filters): Cần một kênh tín hiệu tham chiếu phụ (Reference Channel). Khó khả thi trên thiết bị cầm tay nhỏ gọn do phải dán thêm điện cực phụ.", "3. Lọc LMS: ")
    add_bullet(doc, "Mô hình Trí tuệ nhân tạo biên (Edge AI / TinyML): Sử dụng mạng nơ-ron học sâu để học đặc trưng phi tuyến của phức hợp QRS và tự động bóc tách tạp âm ra khỏi tín hiệu gốc. Đây là xu hướng công nghệ tiên tiến nhất hiện nay.", "4. TinyML: ")

    add_heading_2(doc, "3. Các nghiên cứu")
    add_paragraph(doc, "Bảng so sánh chi tiết giữa các công trình nghiên cứu khoa học tiêu biểu trong lĩnh vực lọc nhiễu tín hiệu điện tâm đồ:")
    headers_research = ["Tiêu chí so sánh", "Tài liệu 1: Deep Wavelet CNN (BSPC 2024)", "Tài liệu 2: Deep Autoencoder (DNN_DAN)", "Bộ lọc số truyền thống (IIR / FIR)"]
    rows_research = [
        ["Kiến trúc thuật toán", "CNN 1D kết hợp biến đổi Wavelet Haar trực giao (DWT/IDWT)", "Mạng Autoencoder sâu hoàn toàn kết nối đầy đủ (Fully Connected)", "Mạch lọc số đệ quy IIR hoặc phi đệ quy FIR"],
        ["Cơ chế giảm/tăng chiều", "Haar DWT Pooling & IDWT UpSampling (Bảo toàn năng lượng Parseval)", "Max-Pooling & Tuyến tính thông thường", "Không nén đặc trưng, tích chập tín hiệu trực tiếp"],
        ["Bảo toàn chi tiết sóng", "Rất xuất sắc: Giữ nguyên biên độ đỉnh R và sườn dốc QRS nhờ Skip Conn.", "Trung bình: Đỉnh R bị làm cùn 10-15%, mất chi tiết sóng P, T", "Kém: Gây trôi pha đoạn ST và rung chuông (Ringing Effect)"],
        ["Khử nhiễu chuyển động EM", "Vượt trội: Triệt tiêu hoàn toàn bước nhảy điện áp và dao động EM", "Khá: Vẫn còn vết trôi điện áp khi biên độ EM lớn", "Bất lực: Phổ tần số EM trùng khớp với sóng tim"],
        ["Độ phức tạp tính toán", "Trung bình: Tối ưu hoàn hảo cho lượng tử hóa INT8 trên vi điều khiển", "Cao: Nhiều phép nhân ma trận dày đặc tốn RAM", "Thấp: Phép tính số học đơn giản nhưng chất lượng kém"],
        ["Khả năng nhúng TinyML", "Rất khả thi: Nén INT8 chỉ 445 KB, chạy mượt trên ESP32", "Khó khăn: Dung lượng trọng số lớn, tràn SRAM vi xử lý", "Dễ dàng: Chạy được cả trên vi điều khiển 8-bit"]
    ]
    add_table(doc, headers_research, rows_research, col_widths=[1.5, 2.2, 2.0, 1.5])
    add_paragraph(doc, "Kết luận từ nghiên cứu: Mô hình Deep Wavelet CNN (Tài liệu 1) là giải pháp đột phá nhất hiện nay, vừa đảm bảo chất lượng khôi phục dạng sóng lâm sàng vượt trội, vừa có khả năng nén lượng tử hóa để nhúng xuống vi điều khiển ESP32.")

    add_heading_2(doc, "4. Các sản phẩm công nghệ, kĩ thuật")
    
    add_heading_3(doc, "Máy Holter điện tâm đồ 24h")
    # Embed figure: Holter monitor
    img_holter = os.path.join(downloaded_images_dir, "heart_monitor_holter.jpg")
    add_figure(doc, img_holter, "Hình 2.3: Máy Ghi Điện Tâm Đồ Holter 24 Giờ Y Tế Ngoại Viện", width_in_inches=4.8)
    add_paragraph(doc, "Máy Holter là tiêu chuẩn vàng trong chẩn đoán tim mạch ngoại viện hiện nay. Thiết bị gồm một bộ ghi tín hiệu gắn vào thắt lưng bệnh nhân và 5 đến 7 dây điện cực dán lên thành ngực. Máy ghi liên tục tín hiệu điện tim trong 24 đến 48 giờ vào thẻ nhớ SD.")
    add_paragraph(doc, "Ưu điểm: Tín hiệu đo đa đạo trình, độ chính xác y khoa cao.")
    add_paragraph(doc, "Nhược điểm: Thiết bị cồng kềnh, dây dợ phức tạp gây khó chịu khi ngủ và tắm rửa; giá thành rất cao (từ 30 đến 70 triệu VNĐ/máy); và đặc biệt là không có tính năng xử lý thời gian thực - sau 24h bệnh nhân phải quay lại bệnh viện để bác sĩ tháo thẻ nhớ nạp vào máy tính phân tích.")

    add_heading_3(doc, "Đồng hồ thông minh Apple Watch ECG")
    # Embed figure: Smartwatch
    img_watch = os.path.join(downloaded_images_dir, "wearable_smartwatch_ecg.jpg")
    add_figure(doc, img_watch, "Hình 2.4: Thiết Bị Đeo Cổ Tay Đo Nhịp Tim và Điện Tâm Đồ Thương Mại", width_in_inches=4.8)
    add_paragraph(doc, "Apple Watch (từ Series 4 trở lên) tích hợp điện cực titan ở mặt lưng và núm xoay Digital Crown, cho phép ghi nhận điện tâm đồ Đạo trình I tương đương.")
    add_paragraph(doc, "Ưu điểm: Thiết kế thời trang, cực kỳ nhỏ gọn, giao diện người dùng đẹp mắt, đã được Cục Quản lý Thực phẩm và Dược phẩm Hoa Kỳ (FDA) cấp phép phát hiện rung nhĩ.")
    add_paragraph(doc, "Nhược điểm: Giá thành rất đắt đỏ (trên 10 triệu VNĐ); không thể theo dõi liên tục 24/7 (người dùng phải chủ động ngồi yên và áp ngón tay giữ núm xoay trong suốt 30 giây); thuật toán xử lý đóng kín không thể tùy biến; và phụ thuộc hoàn toàn vào hệ sinh thái điện thoại iPhone.")

    add_heading_3(doc, "Thiết bị đo điện tim cá nhân AliveCor KardiaMobile")
    add_paragraph(doc, "KardiaMobile là thiết bị y tế cá nhân dạng thẻ bỏ túi gồm 2 điện cực kim loại bằng thép không gỉ. Người dùng đặt hai ngón tay cái lên điện cực để đo điện tim.")
    add_paragraph(doc, "Ưu điểm: Rất nhỏ gọn (kích thước như một thanh kẹo cao su), được chứng nhận y tế, đo nhanh trong 30 giây.")
    add_paragraph(doc, "Nhược điểm: Thiết bị không có màn hình hiển thị tại chỗ; không có bộ xử lý AI độc lập mà bắt buộc phải truyền tín hiệu âm thanh siêu âm hoặc Bluetooth sang điện thoại thông minh để gửi dữ liệu lên máy chủ Cloud; phải trả phí thuê bao dịch vụ hàng tháng để xem đầy đủ báo cáo phân tích nâng cao.")

    add_heading_2(doc, "5. Viết giới thiệu về đề tài, mục đích của đề tài.")
    add_paragraph(doc, "Xuất phát từ thực trạng bệnh lý tim mạch cấp bách tại Việt Nam và khoảng trống công nghệ giữa các máy Holter đắt tiền và các thiết bị thương mại phụ thuộc Cloud, đề tài 'Thiết bị Đo, Giám sát và Khử nhiễu Tín hiệu Điện tâm đồ (ECG) Ứng dụng Học sâu DW-CNN trên Vi điều khiển ESP32' được nhóm xây dựng như một đồ án Bài tập lớn kiểu mẫu cho môn học Kĩ thuật Vi Xử Lý.")
    add_paragraph(doc, "Mục đích của đề tài:")
    add_bullet(doc, "Về mặt học thuật: Chứng minh tính khả thi của việc ứng dụng Trí tuệ nhân tạo biên (Edge AI / TinyML) trên các dòng vi điều khiển giá rẻ; làm chủ quy trình tối ưu hóa mô hình học sâu (lượng tử hóa số nguyên INT8) và điều phối hệ điều hành thời gian thực FreeRTOS đa lõi.", "• Mục đích học thuật: ")
    add_bullet(doc, "Về mặt kỹ thuật: Thiết kế và chế tạo hoàn chỉnh một sản phẩm thiết bị y tế cá nhân độc lập: thu thập tín hiệu vi sai từ da người, số hóa thời gian thực bằng ADC vi xử lý, khử sạch 3 loại tạp âm bằng mạng DW-CNN, vẽ đồ thị sóng mượt mà trên OLED, tính nhịp tim BPM chính xác và cảnh báo nguy hiểm bằng còi chip.", "• Mục đích kỹ thuật: ")
    add_bullet(doc, "Về mặt ứng dụng: Đưa ra một giải pháp thiết bị y tế cá nhân có chi phí dưới 1 triệu VNĐ, vận hành bền bỉ bằng pin sạc di động, dễ sử dụng, phù hợp với điều kiện chăm sóc sức khỏe ban đầu tại Việt Nam.", "• Mục đích xã hội: ")

    add_heading_2(doc, "6. Hoàn thiện quy trình thiết kế kĩ thuật của dự án")
    
    # Embed figure: Einthoven Triangle
    img_einthoven = os.path.join(diagrams_dir, "einthoven_triangle.png")
    add_figure(doc, img_einthoven, "Hình 2.5: Tam Giác Einthoven và Cấu Hình Đạo Trình II (Lead II) Đo Điện Tâm Đồ", width_in_inches=5.2)

    # Embed figure: ECG anatomy
    img_anatomy = os.path.join(diagrams_dir, "ecg_waveform_anatomy.png")
    add_figure(doc, img_anatomy, "Hình 2.6: Hình Thái Học và Các Thông Số Thời Gian - Biên Độ Sóng Tim Chuẩn P-QRS-T", width_in_inches=5.8)

    # Embed figure: Noise types
    img_noise = os.path.join(diagrams_dir, "ecg_noise_types.png")
    add_figure(doc, img_noise, "Hình 2.7: Ba Loại Tạp Âm Sinh Học Thực Tế Gây Nhiễu ECG (BW, EM, MA)", width_in_inches=5.8)

    add_paragraph(doc, "Nhóm đã hoàn thiện sơ đồ tiến độ và ma trận phân kỳ 18 tuần nghiên cứu:")
    add_bullet(doc, "Giai đoạn 1 (Tuần 1 - Tuần 5): Nghiên cứu tổng quan, khảo sát kiến trúc vi xử lý ESP32, lựa chọn và đo kiểm từng linh kiện phần cứng BOM.", "• Giai đoạn 1: ")
    add_bullet(doc, "Giai đoạn 2 (Tuần 6 - Tuần 9): Nghiên cứu toán học Wavelet, thiết kế mạng DW-CNN, huấn luyện GPU trên dữ liệu MIT-BIH, lượng tử hóa INT8 nén mô hình TinyML.", "• Giai đoạn 2: ")
    add_bullet(doc, "Giai đoạn 3 (Tuần 10 - Tuần 13): Thiết kế mạch nguyên lý Schematic, lắp ráp breadboard, cấu hình Huge APP, lập trình ngắt Timer lấy mẫu 360 Hz.", "• Giai đoạn 3: ")
    add_bullet(doc, "Giai đoạn 4 (Tuần 14 - Tuần 16): Triển khai luồng suy luận TFLite Micro, lập trình I2C OLED, thuật toán tìm đỉnh R, tích hợp FreeRTOS đa lõi và máy trạng thái FSM.", "• Giai đoạn 4: ")
    add_bullet(doc, "Giai đoạn 5 (Tuần 17 - Tuần 18): Gia công hàn mạch FR4, in 3D vỏ hộp PLA, tính toán năng lượng pin, thực hiện 5 bài kiểm thử TestCase trên người và nghiệm thu toàn diện đồ án.", "• Giai đoạn 5: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 2", bold_prefix="")
    headers_eval_w2 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w2 = [
        ["Xác định vấn đề bằng phương pháp 5W1H", "Việt Anh", "100%"],
        ["Tổng quan thực trạng bệnh lý tim mạch tại Việt Nam", "Minh Quân", "100%"],
        ["Phân tích các giải pháp đã có và các nghiên cứu khoa học", "Công Tài", "100%"],
        ["Khảo sát các sản phẩm công nghệ (Holter, Apple Watch, AliveCor)", "Anh Tú", "100%"],
        ["Viết giới thiệu về đề tài và hoàn thiện quy trình kỹ thuật", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w2, rows_eval_w2, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 3
    # =========================================================================
    add_heading_1(doc, "Tuần 3: 20/10/2025 → 26/10/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Tìm kiếm datasheet các linh kiện cần sử dụng, so sánh các linh kiện, tìm ra nơi bán hợp lí, đặt mua linh kiện")
    add_paragraph(doc, "Tìm hiểu cách giao tiếp giữa các linh kiện với nhau")
    add_paragraph(doc, "")
    
    add_paragraph(doc, "Bảng phân công công việc tuần 3", bold_prefix="")
    headers_w3 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w3 = [
        ["Khảo sát và lập bảng so sánh các chip AFE điện tim", "Việt Anh, Minh Quân", "Lập ma trận 14 tiêu chí kỹ thuật so sánh 5 dòng chip IC"],
        ["Khảo sát các loại điện cực đo sinh học và gel dẫn", "Anh Tú", "So sánh điện cực Ag/AgCl, điện cực khô và điện cực vải dệt"],
        ["Đánh giá các công nghệ màn hình hiển thị OLED/LCD", "Công Tài", "So sánh SSD1306 0.96\" I2C, LCD1602 và TFT ST7789"],
        ["So sánh và lựa chọn vi xử lý trung tâm cho TinyML", "Việt Anh", "Đánh giá ESP32 vs STM32F4 vs ATmega328P vs RP2040"],
        ["Khảo sát module đọc thẻ MicroSD và tính toán khối nguồn", "Minh Quân, Anh Tú", "Tính toán pin Li-Po 1200mAh, sạc TP4056 và ổn áp 3.3V"],
        ["Họp thống nhất cấu hình và vẽ sơ đồ khối toàn hệ thống", "Cả nhóm", "Vẽ sơ đồ khối 6 module và luồng truyền dữ liệu nhúng"]
    ]
    add_table(doc, headers_w3, rows_w3, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "1. Cảm biến điện tim (Analog Front-End)")
    add_paragraph(doc, "Khối cảm biến Analog Front-End (AFE) đóng vai trò quyết định đến chất lượng tín hiệu đầu vào. Nhóm lập bảng so sánh 14 tiêu chí kỹ thuật giữa 5 dòng vi mạch AFE y sinh phổ biến nhất hiện nay:")
    headers_afe = ["Tiêu chí kỹ thuật", "AD8232 (Analog Dev)", "MAX30003 (Maxim)", "ADS1292 (TI)", "INA128 (TI)", "BMD101 (NeuroSky)"]
    rows_afe = [
        ["Kiến trúc mạch", "Khuếch đại đo lường IA tích hợp lọc tích cực", "AFE sinh học tích hợp bộ ADC nội 16-bit", "AFE y sinh tích hợp Delta-Sigma ADC 24-bit", "Op-Amp đo lường rời rạc thuần túy", "Chip SoC xử lý ECG tích hợp thuật toán đóng"],
        ["Độ lợi khuếch đại (Gain)", "Gain = 1100 cố định (100x IA, 11x LPF)", "Lập trình số (x1, x2, x4, x8)", "Lập trình số (x1 đến x12)", "Cần lắp trở ngoài Rg để định gain", "Tự động điều chỉnh độ lợi (AGC)"],
        ["Hệ số CMRR tại 50Hz", "> 80 dB (Triệt nhiễu điện lưới cực tốt)", "> 80 dB", "> 105 dB (Rất cao)", "> 120 dB (Rất cao)", "> 70 dB"],
        ["Trở kháng đầu vào", "10 Giga-Ohm (Không suy hao tín hiệu da)", "10 Giga-Ohm", "1 Giga-Ohm", "10 Giga-Ohm", "1 Giga-Ohm"],
        ["Mạch chân phải RLD", "Tích hợp sẵn RLD Amplifier nội vi", "Tích hợp sẵn nội vi", "Tích hợp sẵn nội vi", "Phải lắp thêm mạch Op-Amp ngoài", "Không hỗ trợ cực chân phải"],
        ["Phát hiện tuột cực Leads-off", "Có (LO+, LO- ngõ ra số riêng biệt)", "Có (Đọc qua cờ thanh ghi SPI)", "Có (Đọc qua thanh ghi SPI)", "Không (Phải tự thiết kế mạch so sánh)", "Có (Thông báo qua gói UART)"],
        ["Mạch lọc tích cực", "Tích hợp sẵn HPF 2 cực và LPF 2 cực", "Bộ lọc số tích hợp nội", "Bộ lọc số tích hợp nội", "Không (Phải lắp mạch RC rời rạc)", "Bộ lọc nội cố định không can thiệp được"],
        ["Giao diện ngõ ra", "Điện áp tương tự Analog (0 - 3.3V)", "Bus số nối tiếp SPI", "Bus số nối tiếp SPI", "Điện áp tương tự Analog", "Bus nối tiếp UART"],
        ["Điện áp hoạt động", "2.0 V đến 3.5 V (Dùng chuẩn 3.3V)", "1.1 V đến 1.8 V (Cần bộ đổi mức logic)", "1.8 V đến 3.3 V", "±2.25 V đến ±18 V (Cần nguồn đôi)", "3.3 V"],
        ["Dòng tiêu thụ", "170 micro-Ampere (Rất tiết kiệm điện)", "150 micro-Ampere", "335 micro-Ampere", "700 micro-Ampere", "1.5 mA"],
        ["Tính tương thích ADC vi xử lý", "Hoàn hảo: Nối thẳng vào kênh ADC ESP32", "Đòi hỏi thư viện SPI phức tạp", "Đòi hỏi cấu hình thanh ghi SPI 24-bit", "Đòi hỏi căn chỉnh điểm 0 DC", "Gói tin UART đóng gói sẵn"],
        ["Tính sẵn có tại Việt Nam", "Rất phổ biến, module làm sẵn giá rẻ", "Hiếm, khó mua chip rời", "Khá hiếm, bo mạch đắt tiền", "Phổ biến dạng IC cắm", "Cực hiếm trên thị trường"],
        ["Giá thành module", "~ 95,000 VNĐ / module", "~ 280,000 VNĐ / module", "~ 450,000 VNĐ / module", "~ 85,000 VNĐ (chỉ IC)", "~ 350,000 VNĐ"],
        ["ĐÁNH GIÁ LỰA CHỌN", "CHỌN: Tối ưu tuyệt đối cho đề tài Vi xử lý", "Loại do phức tạp và giá cao", "Loại do giá quá đắt", "Loại do thiếu RLD và lọc tích hợp", "Loại do thuật toán đóng kín"]
    ]
    add_table(doc, headers_afe, rows_afe, col_widths=[1.5, 1.4, 1.3, 1.3, 1.3, 1.3])
    
    # Embed figure: AD8232 module photo
    img_ad8232_photo = os.path.join(downloaded_images_dir, "ecg_afe_module.jpg")
    add_figure(doc, img_ad8232_photo, "Hình 3.1: Bo Mạch Cảm Biến Điện Tâm Đồ Analog Front-End AD8232", width_in_inches=4.8)

    # Embed figure: AD8232 architecture diagram
    img_ad8232_arch = os.path.join(diagrams_dir, "ad8232_architecture.png")
    add_figure(doc, img_ad8232_arch, "Hình 3.2: Sơ đồ Khối Chức năng Nội vi của IC Cảm biến AD8232 (INA, RLD, Mạch Lọc Tích cực)", width_in_inches=5.8)

    add_paragraph(doc, "Quyết định: Chip AD8232 là sự lựa chọn hoàn hảo nhất cho đồ án môn học Kĩ thuật Vi Xử Lý. Tín hiệu đầu ra là điện áp tương tự Analog giúp sinh viên rèn luyện kỹ năng cấu hình bộ chuyển đổi ADC phần cứng và thanh ghi định thời Timer trên ESP32.")

    add_heading_2(doc, "2. Cảm biến / Điện cực đo sinh học")
    # Embed figure: ECG electrodes photo
    img_electrodes = os.path.join(downloaded_images_dir, "ecg_electrodes.jpg")
    add_figure(doc, img_electrodes, "Hình 3.3: Miếng Dán Điện Cực Y Sinh Ag/AgCl Dẫn Gel Ướt Medico Dán Trên Da Ngực", width_in_inches=4.8)
    
    add_paragraph(doc, "Điện cực là cầu nối chuyển đổi dòng ion trong cơ thể sống thành dòng điện tử trong mạch kim loại. Nhóm khảo sát 3 loại điện cực:")
    add_bullet(doc, "Điện cực bọt xốp Ag/AgCl có sẵn gel dẫn điện (Disposable Ag/AgCl Foam Electrodes): Đây là chuẩn vàng trong y tế lâm sàng. Lớp bạc/bạc clorua kết hợp lớp gel điện giải ướt giúp giảm điện trở tiếp xúc da từ > 100 kΩ xuống dưới 3 kΩ, triệt tiêu điện thế phân cực nửa pin (Half-cell potential) và dính chặt vào da chống trượt cơ học. Giá thành rẻ (65,000 VNĐ/túi 50 cái). -> ĐƯỢC CHỌN CHO DỰ ÁN.", "• Điện cực Ag/AgCl Gel: ")
    add_bullet(doc, "Điện cực khô bằng kim loại không gỉ (Stainless Steel Dry Electrodes): Không cần gel, dùng nhiều lần nhưng điện trở tiếp xúc rất cao (> 500 kΩ), rất nhạy với mồ hôi và cử động, gây nhiễu EM cực lớn nếu không cố định chặt.", "• Điện cực khô: ")
    add_bullet(doc, "Điện cực vải dệt dẫn điện (Textile Conductive Electrodes): May liền vào áo quần, thẩm mỹ cao nhưng tín hiệu rất yếu, dễ bị oxy hóa khi giặt và giá thành rất đắt.", "• Điện cực vải: ")

    add_heading_2(doc, "3. Màn OLED")
    # Embed figure: OLED display photo
    img_oled = os.path.join(downloaded_images_dir, "oled_display.jpg")
    add_figure(doc, img_oled, "Hình 3.4: Module Màn Hình OLED 0.96 Inch SSD1306 128x64 Điểm Ảnh Giao Tiếp I2C", width_in_inches=4.8)

    add_paragraph(doc, "Khảo sát và đối sánh các công nghệ màn hình hiển thị:")
    add_bullet(doc, "Màn hình OLED 0.96 inch SSD1306 (I2C): Độ phân giải 128x64 điểm ảnh, công nghệ tự phát quang (không cần đèn nền), độ tương phản cao, góc nhìn rộng > 160 độ, kích thước nhỏ gọn (27x27 mm), giao tiếp I2C chỉ tốn đúng 2 chân GPIO (SDA, SCL). Tiêu thụ điện cực thấp (~20 mA). -> ĐƯỢC CHỌN CHO DỰ ÁN.", "• OLED 0.96\" SSD1306: ")
    add_bullet(doc, "Màn hình tinh thể lỏng ký tự LCD1602 (I2C): Chỉ hiển thị được 2 dòng chữ ký tự cố định, không thể vẽ được đồ thị sóng liên tục, kích thước cồng kềnh, đèn nền tiêu tốn nhiều điện năng. -> Không phù hợp cho thiết bị hiển thị sóng ECG.", "• LCD1602: ")
    add_bullet(doc, "Màn hình màu TFT LCD 1.3 inch ST7789 (SPI): Màu sắc đẹp nhưng giao tiếp SPI chiếm dụng nhiều chân GPIO (5 chân), tốn nhiều bộ nhớ RAM cho Framebuffer (128x128x2 bytes = 32 KB RAM), gây nghẽn bus và tốn pin gấp 4 lần OLED. -> Loại.", "• TFT ST7789: ")

    add_heading_2(doc, "4. Vi xử lý")
    # Embed figure: ESP32 board photo
    img_esp32_board = os.path.join(downloaded_images_dir, "esp32_board.jpg")
    add_figure(doc, img_esp32_board, "Hình 3.5: Bo Mạch Vi Điều Khiển ESP32 DevKit V1 Vi Kiến Trúc Xtensa LX6 Hai Lõi", width_in_inches=5.0)

    add_paragraph(doc, "Đối sánh 4 dòng vi điều khiển phổ biến:")
    add_bullet(doc, "ESP32-WROOM-32: Hai nhân Xtensa 32-bit 240 MHz, 520 KB SRAM, 4 MB Flash, FPU phần cứng, bộ khung TFLite Micro được tối ưu hóa tập lệnh, tích hợp FreeRTOS. Giá ~ 115,000 VNĐ. -> LỰA CHỌN HOÀN HẢO.", "• ESP32: ")
    add_bullet(doc, "STM32F401RE: Một nhân ARM Cortex-M4 84 MHz, 96 KB SRAM, 512 KB Flash. Hạn chế dung lượng SRAM không đủ chứa Tensor Arena 180 KB. -> Loại.", "• STM32F401: ")
    add_bullet(doc, "ATmega328P (Arduino Uno): Vi điều khiển 8-bit 16 MHz, 2 KB SRAM, 32 KB Flash. Không thể chạy AI. -> Loại.", "• ATmega328P: ")
    add_bullet(doc, "RP2040 (Raspberry Pi Pico): Hai nhân ARM Cortex-M0+ 133 MHz, 264 KB SRAM, 2 MB Flash. Không có FPU phần cứng, hỗ trợ TFLM còn sơ khai, bộ ADC nội có độ ồn cao (DNL lớn). -> Loại.", "• RP2040: ")

    add_heading_2(doc, "5. Module đọc thẻ và thẻ sd card")
    # Embed figure: MicroSD card photo
    img_microsd = os.path.join(downloaded_images_dir, "microsd_card.jpg")
    add_figure(doc, img_microsd, "Hình 3.6: Thẻ Nhớ MicroSD Card và Adapter Giao Tiếp Bus SPI Chuẩn FAT32", width_in_inches=4.8)

    add_paragraph(doc, "Để phục vụ lưu trữ dữ liệu điện tâm đồ dài ngày phục vụ chẩn đoán bệnh án của bác sĩ:")
    add_bullet(doc, "Module MicroSD Card Adapter giao tiếp SPI: Hỗ trợ thẻ nhớ MicroSD dung lượng từ 1GB đến 32GB định dạng chuẩn FAT32, giao tiếp qua bus SPI (4 chân: CS, MOSI, MISO, SCK), tốc độ truyền nhận lên tới 10 MB/s, cho phép ghi dữ liệu dạng tệp tin CSV chuẩn hóa (dòng thời gian, giá trị ADC thô, giá trị điện áp sạch sau AI, chỉ số BPM). Giá thành rất rẻ (khoảng 15,000 VNĐ). -> ĐƯỢC CHỌN CHO DỰ ÁN.", "• Module MicroSD SPI: ")
    add_bullet(doc, "Chip nhớ SPI Flash nội vi (W25Q32): Dung lượng giới hạn chỉ 4MB (bị chia sẻ với chương trình firmware), việc đọc ghi dữ liệu đòi hỏi viết hàm truy xuất khối nhớ phức tạp và người dùng không thể tháo rời cắm vào máy tính như thẻ nhớ. -> Không tiện dụng.", "• Flash W25Q32: ")

    add_heading_2(doc, "6. Hộp đựng mô phỏng")
    add_paragraph(doc, "Thiết kế vỏ hộp đựng thiết bị cầm tay:")
    add_bullet(doc, "Phần mềm thiết kế: Autodesk Fusion 360, thiết kế dạng khối 3D chính xác từng milimet khớp với kích thước mạch in và các linh kiện.", "• Thiết kế CAD: ")
    add_bullet(doc, "Kích thước tổng thể: 95 mm (Dài) x 65 mm (Rộng) x 28 mm (Cao), bo tròn 4 góc tạo cảm giác cầm nắm thoải mái trong lòng bàn tay.", "• Kích thước: ")
    add_bullet(doc, "Vật liệu gia công: Nhựa sinh học PLA (Polylactic Acid) in 3D công nghệ FDM, mật độ infill 40%, bề dày thành vỏ 2.0 mm đảm bảo chịu lực va đập.", "• Vật liệu: ")
    add_bullet(doc, "Bố trí cổng cắm: Khe hở mặt trước khoét đúng kích thước màn hình OLED 0.96 inch; cạnh bên trái khoét lỗ giắc âm thanh 3.5mm cho cáp điện cực; cạnh bên phải khoét khe cắm thẻ MicroSD và công tắc nguồn gạt; cạnh đáy khoét cổng sạc Type-C/Micro-USB; mặt trên có các lỗ thoát âm cho còi còi chip Buzzer.", "• Bố trí ngoại vi: ")

    add_heading_2(doc, "7. Tìm hiểu về phần nguồn")
    # Embed figure: Battery and TP4056 photo
    img_battery = os.path.join(downloaded_images_dir, "18650_battery.jpg")
    add_figure(doc, img_battery, "Hình 3.7: Cell Pin Lithium Tái Sạc Dung Lượng Cao 3.7V Cấp Nguồn Hệ Thống", width_in_inches=4.8)

    img_tp4056 = os.path.join(downloaded_images_dir, "tp4056_module.jpg")
    add_figure(doc, img_tp4056, "Hình 3.8: Bo Mạch Sạc Pin Tích Hợp Bảo Vệ Quá Xả Quá Dòng TP4056 + DW01A", width_in_inches=4.8)

    add_paragraph(doc, "Khối nguồn đóng vai trò huyết mạch đảm bảo sự sống của hệ thống nhúng:")
    add_bullet(doc, "Nguồn lưu trữ: Pin sạc Lithium-Polymer (Li-Po) 1-cell điện áp danh định 3.7V (đầy 4.2V, cạn 3.0V), dung lượng 1200 mAh. Pin Li-Po có mật độ năng lượng cao, mỏng nhẹ, nội trở nhỏ, không có hiệu ứng nhớ dung lượng.", "• Cell Pin: ")
    add_bullet(doc, "Module quản lý sạc pin TP4056: Tích hợp bảo vệ xả cạn DW01A (tự ngắt khi áp dưới 2.8V) và bảo vệ quá dòng chập tải FS8205A (ngắt khi dòng > 3A), sạc qua cổng Type-C/Micro-USB tiêu chuẩn dòng 500 mA.", "• Quản lý sạc: ")
    add_bullet(doc, "IC hạ áp tuyến tính LDO AMS1117-3.3V: Ổn định điện áp đầu ra chính xác 3.30V nuôi toàn bộ vi xử lý ESP32, màn hình OLED và cảm biến AD8232 với độ gợn sóng cực nhỏ (< 5 mV).", "• Ổn áp 3.3V: ")

    add_heading_2(doc, "8. Họp và thống nhất")
    add_paragraph(doc, "Biên bản họp kỹ thuật ngày 24/10/2025 tại phòng thực hành Vi xử lý - Thư viện Tạ Quang Bửu:")
    add_bullet(doc, "Thời gian: 14h00 - 17h00 ngày 24/10/2025. Thành phần: 4 thành viên nhóm.", "• Thông tin buổi họp: ")
    add_bullet(doc, "Nội dung thảo luận: Đánh giá lần cuối ma trận linh kiện, thống nhất đặt mua linh kiện qua các cửa hàng linh kiện điện tử uy tín tại Hà Nội (Linh kiện Cầu Giấy, Nshop, Shopee Mall).", "• Thảo luận: ")
    add_paragraph(doc, "Bảng danh mục vật tư linh kiện (Bill of Materials - BOM) và kinh phí mua sắm:")
    headers_bom = ["STT", "Tên linh kiện / Module", "Số lượng", "Đơn giá (VNĐ)", "Thành tiền (VNĐ)", "Nơi cung cấp"]
    rows_bom = [
        ["1", "Bo mạch ESP32 DevKit V1 (CP2102)", "02 bo", "115,000", "230,000", "Linh Kiện Cầu Giấy"],
        ["2", "Module cảm biến điện tim AD8232 kèm cáp 3 cực", "02 bộ", "95,000", "190,000", "Nshop Hà Nội"],
        ["3", "Miếng dán điện cực Ag/AgCl Medico (Túi 50 cái)", "01 túi", "65,000", "65,000", "Thiết Bị Y Tế Phương Mai"],
        ["4", "Màn hình OLED 0.96 inch SSD1306 I2C (Xanh-Trắng)", "02 cái", "42,000", "84,000", "Linh Kiện Cầu Giấy"],
        ["5", "Module đọc thẻ MicroSD Card SPI", "02 cái", "15,000", "30,000", "Nshop Hà Nội"],
        ["6", "Thẻ nhớ MicroSD Kingston 16GB Class 10", "01 cái", "75,000", "75,000", "Phúc Anh Smart World"],
        ["7", "Pin sạc Li-Po 3.7V 1200 mAh 103040", "01 quả", "68,000", "68,000", "Shopee Mall"],
        ["8", "Module sạc pin TP4056 Type-C có bảo vệ", "02 cái", "10,000", "20,000", "Linh Kiện Cầu Giấy"],
        ["9", "IC ổn áp AMS1117-3.3V, Transistor SS8050, còi buzzer", "01 gói", "35,000", "35,000", "Linh Kiện Cầu Giấy"],
        ["10", "Tụ Tantalum 220µF, tụ gốm 100nF, trở 1kΩ, bo test", "01 gói", "45,000", "45,000", "Linh Kiện Cầu Giấy"],
        ["11", "Cuộn nhựa in 3D PLA Sunlu (chi phí in mẫu)", "01 lần", "50,000", "50,000", "Lab Chế Tạo Bách Khoa"],
        ["TỔNG", "TỔNG KINH PHÍ ĐẦU TƯ TOÀN BỘ PHẦN CỨNG", "", "", "892,000 VNĐ", "Nằm trong ngân sách < 1 triệu"]
    ]
    add_table(doc, headers_bom, rows_bom, col_widths=[0.6, 2.8, 0.8, 1.1, 1.2, 1.6])

    add_heading_2(doc, "9. Sơ đồ khối")
    
    # Embed figure: Hardware Wiring & Block Diagram
    img_wiring = os.path.join(diagrams_dir, "hardware_wiring.png")
    add_figure(doc, img_wiring, "Hình 3.9: Sơ đồ Khối Phần cứng và Luồng Kết nối Tín hiệu Toàn Hệ thống", width_in_inches=5.8)

    add_paragraph(doc, "Phân tích luồng tín hiệu trong sơ đồ khối hệ thống:")
    add_bullet(doc, "Luồng tín hiệu sinh học tương tự (Analog Path): Tín hiệu vi sai từ 3 điện cực dán trên ngực (RA, LA, RL) đi vào module AD8232 qua giắc 3.5mm -> Khuếch đại vi sai Gain=1100 -> Lọc thông dải 0.5 - 40 Hz -> Xuất điện áp analog OUT (0.5V - 2.8V) vào kênh ADC1_CH6 (GPIO34) của ESP32.", "1. Tầng Analog: ")
    add_bullet(doc, "Luồng số hóa và điều phối (Digital Processing Path): Hardware Timer 0 ngắt lấy mẫu 360 Hz đọc ADC1_CH6 -> Đẩy dữ liệu vào Double Ping-Pong Buffer 512 mẫu trên Core 0 -> Kích hoạt FreeRTOS Semaphore chuyển dữ liệu sang Core 1 -> Core 1 thực thi mô hình Deep Wavelet CNN INT8 trên Tensor Arena 180 KB khử sạch tạp âm -> Tái tạo dạng sóng sạch.", "2. Tầng Vi xử lý AI: ")
    add_bullet(doc, "Luồng điều khiển hiển thị và cảnh báo (User Interface Path): Dạng sóng sạch được vẽ cuộn mượt trên màn hình OLED SSD1306 qua bus I2C 400 kHz (GPIO21-SDA, GPIO22-SCL) bằng thuật toán Bresenham; chỉ số BPM được tính qua thuật toán dò đỉnh R thích nghi; còi Buzzer phát âm thanh nhịp tim qua PWM (GPIO2); thẻ nhớ MicroSD lưu trữ nhật ký qua bus SPI.", "3. Tầng Giao tiếp Ngoại vi: ")
    add_bullet(doc, "Luồng nguồn điện (Power Flow): Pin Li-Po 3.7V cấp cho IC ổn áp AMS1117-3.3V -> Cấp đường nguồn 3.3V siêu sạch lọc bởi tụ Tantalum 220 µF nuôi ESP32, OLED và AD8232; module TP4056 quản lý sạc và bảo vệ pin.", "4. Tầng Nguồn: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 3", bold_prefix="")
    headers_eval_w3 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w3 = [
        ["Khảo sát và lập bảng so sánh các chip AFE điện tim", "Việt Anh, Minh Quân", "100%"],
        ["Khảo sát các loại điện cực đo sinh học và gel dẫn", "Anh Tú", "100%"],
        ["Đánh giá các công nghệ màn hình hiển thị OLED/LCD", "Công Tài", "100%"],
        ["So sánh và lựa chọn vi xử lý trung tâm cho TinyML", "Việt Anh", "100%"],
        ["Khảo sát module đọc thẻ MicroSD và tính toán khối nguồn", "Minh Quân, Anh Tú", "100%"],
        ["Họp thống nhất cấu hình và vẽ sơ đồ khối toàn hệ thống", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w3, rows_eval_w3, col_widths=[3.0, 2.0, 1.8])
