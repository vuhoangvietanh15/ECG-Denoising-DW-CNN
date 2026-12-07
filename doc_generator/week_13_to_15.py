# /home/vietanh/Downloads/ECG/doc_generator/week_13_to_15.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_13_to_15(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = "/home/vietanh/Downloads/ECG/downloaded_images"

    # =========================================================================
    # TUẦN 13
    # =========================================================================
    add_heading_1(doc, "Tuần 13: 29/12/2025 → 04/01/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Cấu hình Timer 0 ngắt định thời chính xác tần số lấy mẫu 360 Hz (Ts = 2778 µs)")
    add_paragraph(doc, "Kỹ thuật Non-blocking ISR và đọc kênh ADC1_CH6 (GPIO34)")
    add_paragraph(doc, "Thiết kế cơ chế bộ đệm kép Double Ping-Pong Buffer 512 mẫu")
    add_paragraph(doc, "Đo đạc Jitter định thời và tối ưu hóa thời gian phục vụ ngắt")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 13", bold_prefix="")
    headers_w13 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w13 = [
        ["Cấu hình thanh ghi Timer 0 trong Timer Group 0 với Prescaler chia 80", "Việt Anh", "Tần số đếm 1 MHz, mỗi tick đếm tương đương chính xác 1 µs"],
        ["Tính toán giá trị nạp ngắt 2778 ticks và viết hàm phục vụ ngắt onTimer()", "Việt Anh, Minh Quân", "Gắn thuộc tính IRAM_ATTR nạp mã máy vào bộ nhớ nhanh"],
        ["Hiện thực hóa cấu trúc dữ liệu Double Ping-Pong Buffer 512 mẫu", "Minh Quân", "Tự động đảo con trỏ buffer A và B khi thu thập đủ 512 mẫu"],
        ["Đo kiểm sai số chu kỳ lấy mẫu và jitter trên chân GPIO đo test", "Công Tài, Anh Tú", "Xác nhận chu kỳ T = 2778 µs, độ biến thiên jitter < 0.2%"],
        ["Tích hợp đọc kênh ADC1_CH6 trong ISR và tổng kết tuần 13", "Cả nhóm", "Kiểm tra hệ thống không bị kích hoạt Watchdog Timer Reset"]
    ]
    add_table(doc, headers_w13, rows_w13, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Lập trình bộ thu thập tín hiệu phần cứng thời gian thực bằng Hardware Timer")

    add_heading_3(doc, "1. Cấu hình Timer 0 ngắt định thời chính xác tần số lấy mẫu 360 Hz (Ts = 2778 µs)")
    add_paragraph(doc, "Trong xử lý tín hiệu y sinh, tính đều đặn về mặt thời gian giữa các điểm lấy mẫu là điều kiện tiên quyết. Nếu chu kỳ lấy mẫu bị dao động (Sampling Jitter), phổ tần số của tín hiệu sẽ bị méo mó (hiện tượng Phase Noise), làm sai lệch hoàn toàn dạng sóng phức hợp QRS. Việc lấy mẫu bằng hàm trễ delay() hoặc hàm kiểm tra thời gian millis() trong vòng lặp loop() là sai lầm sơ đẳng của người mới học vi xử lý, vì bất kỳ lệnh in Serial hay vẽ màn hình nào cũng sẽ làm trễ chu kỳ lấy mẫu!")
    
    # Embed figure: Timer interrupt jitter diagram
    img_jitter = os.path.join(diagrams_dir, "timer_interrupt_jitter.png")
    add_figure(doc, img_jitter, "Hình 13.1: Giản Đồ Xung Ngắt Hardware Timer 0 Chu Kỳ 2777.8 µs và Phân Bố Jitter Cực Tiểu", width_in_inches=5.8)

    add_paragraph(doc, "Vi điều khiển ESP32 tích hợp 4 bộ Hardware Timer 64-bit đa năng chia thành hai nhóm:")
    add_bullet(doc, "Timer Group 0: Gồm Timer 0 và Timer 1.", "• Timer Group 0: ")
    add_bullet(doc, "Timer Group 1: Gồm Timer 0 và Timer 1.", "• Timer Group 1: ")
    add_paragraph(doc, "Mỗi bộ định thời nhận nguồn xung nhịp từ bus ngoại vi hệ thống APB Clock với tần số cố định 80 MHz. Bộ định thời có bộ chia trước 16-bit (Prescaler) cho phép chia tần số từ 2 đến 65536 lần.")
    add_paragraph(doc, "Tính toán cấu hình định thời lấy mẫu 360 Hz chuẩn y tế quốc tế:")
    add_paragraph(doc, "Bước 1: Thiết lập hệ số chia trước Prescaler = 80.")
    add_paragraph(doc, "Tần số xung đếm của bộ đếm Timer:")
    add_paragraph(doc, "f_timer = f_APB / Prescaler = 80 MHz / 80 = 1 MHz")
    add_paragraph(doc, "Ý nghĩa kỹ thuật: Với tần số 1 MHz, mỗi tick đếm của thanh ghi Timer tương ứng chính xác tuyệt đối với: T_tick = 1 / 1 MHz = 1 µs.")
    add_paragraph(doc, "Bước 2: Xác định giá trị nạp ngắt (Alarm Value).")
    add_paragraph(doc, "Chu kỳ lấy mẫu lý thuyết của tần số 360 Hz:")
    add_paragraph(doc, "T_s = 1 / 360 Hz = 0.00277778 giây = 2777.78 µs")
    add_paragraph(doc, "Do thanh ghi đếm là số nguyên, nhóm chọn giá trị nạp ngắt Alarm Value = 2778 ticks (tương ứng chu kỳ thực tế là 2778 µs, tần số lấy mẫu thực đạt 359.97 Hz, sai số danh định chỉ là 0.008% - hoàn toàn không đáng kể đối với xử lý tín hiệu y tế!).")

    add_heading_3(doc, "2. Kỹ thuật Non-blocking ISR và đọc kênh ADC1_CH6 (GPIO34)")
    add_paragraph(doc, "Dưới góc độ lập trình vi xử lý cấp hệ thống, Hàm phục vụ ngắt (ISR) là đoạn mã được thực thi khi phần cứng kích hoạt tín hiệu báo động. Nhóm quán triệt tuyệt đối 4 nguyên tắc sống còn của ISR:")
    add_bullet(doc, "Khai báo thuộc tính IRAM_ATTR: Bắt buộc gắn IRAM_ATTR trước tên hàm ISR để trình biên dịch nạp mã máy của hàm vào bộ nhớ IRAM tốc độ cao, ngăn chặn lỗi đơ vi xử lý khi Flash cache bị bận.", "1. IRAM_ATTR: ")
    add_bullet(doc, "Thời gian thực thi siêu ngắn: Tuyệt đối không gọi các hàm có độ trễ như delay(), không dùng các vòng lặp for/while dài, và tuyệt đối không gọi Serial.print() (hàm giao tiếp UART có cơ chế chờ bộ đệm phần cứng, có thể gây sập Watchdog Timer!).", "2. Siêu ngắn: ")
    add_bullet(doc, "Không cấp phát bộ nhớ: Tuyệt đối không dùng malloc(), new, hoặc tạo các đối tượng String trong ISR.", "3. Không malloc: ")
    add_bullet(doc, "Sử dụng cờ hiệu biến động (volatile flag): Các biến chia sẻ giữa hàm ngắt và luồng chính bắt buộc phải khai báo từ khóa volatile để trình biên dịch không tối ưu hóa ghi đè thanh ghi.", "4. Volatile: ")

    add_heading_3(doc, "3. Thiết kế cơ chế bộ đệm kép Double Ping-Pong Buffer 512 mẫu")
    add_paragraph(doc, "Nếu chỉ sử dụng một bộ đệm đơn lẻ, khi bộ đệm nạp đầy và được chuyển giao cho tác vụ AI xử lý (kéo dài khoảng 412 ms), các mẫu mới liên tục sinh ra từ ngắt Hardware Timer sẽ không có chỗ lưu trữ hoặc phải ghi đè lên các mẫu cũ, gây mất mát dữ liệu nghiêm trọng.")
    add_paragraph(doc, "Cơ chế Bộ đệm kép Ping-Pong (Double Buffering) giải quyết triệt để xung đột này:")
    add_bullet(doc, "Buffer A (512 phần tử float) và Buffer B (512 phần tử float).", "• Cấu trúc đệm: ")
    add_bullet(doc, "Giai đoạn 1: Ngắt Timer ghi mẫu vào Buffer A. Trong khi đó, Buffer B hoàn toàn rảnh rỗi.", "• Giai đoạn 1: ")
    add_bullet(doc, "Giai đoạn 2: Khi Buffer A đầy đúng 512 mẫu, hàm ISR lập tức đảo con trỏ sang Buffer B (ngắt Timer tiếp tục ghi mẫu mới vào Buffer B không gián đoạn dù chỉ 1 micro-giây), đồng thời kích hoạt Semaphore báo cho luồng AI thực thi trên Buffer A.", "• Đảo Ping-Pong: ")
    add_bullet(doc, "Giai đoạn 3: Khi Buffer B đầy, con trỏ lại đảo ngược về Buffer A. Chu trình lặp vô tận, đảm bảo luồng thu thập không bao giờ bị nghẽn.", "• Tính tuần hoàn: ")

    code_isr = """// Đoạn mã C++ cấu hình Hardware Timer và Ping-Pong Buffer trong ESP32
#include <Arduino.h>

#define ECG_ADC_PIN 34
#define BUFFER_SIZE 512

// Khai báo bộ đệm kép Ping-Pong
float buffer_A[BUFFER_SIZE];
float buffer_B[BUFFER_SIZE];

volatile int sample_index = 0;
volatile bool active_buffer_is_A = true;
volatile bool buffer_ready_flag = false;
volatile float* processing_buffer = nullptr;

hw_timer_t* ecg_timer = nullptr;
portMUX_TYPE timerMux = portMUX_INITIALIZER_UNLOCKED;

// Hàm phục vụ ngắt Hardware Timer nạp trong IRAM
void IRAM_ATTR onEcgTimer() {
    portENTER_CRITICAL_ISR(&timerMux);
    
    // 1. Đọc ADC1_CH6 (thời gian chuyển đổi SAR ADC ~2 us)
    int raw_adc = analogRead(ECG_ADC_PIN);
    
    // 2. Chuyển đổi sang điện áp Float32
    float voltage = (raw_adc / 4095.0f) * 3.3f;
    
    // 3. Ghi vào nửa buffer đang hoạt động
    if (active_buffer_is_A) {
        buffer_A[sample_index] = voltage;
    } else {
        buffer_B[sample_index] = voltage;
    }
    sample_index++;
    
    // 4. Khi đầy 512 mẫu -> Đảo Ping-Pong Buffer
    if (sample_index >= BUFFER_SIZE) {
        sample_index = 0;
        if (active_buffer_is_A) {
            processing_buffer = buffer_A;
            active_buffer_is_A = false;
        } else {
            processing_buffer = buffer_B;
            active_buffer_is_A = true;
        }
        buffer_ready_flag = true;
    }
    
    portEXIT_CRITICAL_ISR(&timerMux);
}

void setup_ecg_timer() {
    // Prescaler 80 -> Xung đếm 1 MHz (1 us/tick)
    ecg_timer = timerBegin(0, 80, true);
    timerAttachInterrupt(ecg_timer, &onEcgTimer, true);
    // Nạp ngắt 2778 ticks -> Chu kỳ 2778 us (fs = 359.97 Hz)
    timerAlarmWrite(ecg_timer, 2778, true);
    timerAlarmEnable(ecg_timer);
}
"""
    add_code_block(doc, code_isr, "Cấu hình Hardware Timer 0 ngắt định thời 360 Hz và Ping-Pong Buffer")

    add_heading_3(doc, "4. Đo đạc Jitter định thời và tối ưu hóa thời gian phục vụ ngắt")
    add_paragraph(doc, "Để kiểm tra độ ổn định thời gian thực, nhóm lập trình bật/tắt một chân GPIO phụ (GPIO27) ngay tại lối vào và lối ra của hàm ISR, kết nối chân này vào dao động ký Oscilloscope để đo kiểm:")
    add_bullet(doc, "Thời gian thực thi hàm ngắt (Execution Time): Đo được là 3.82 micro-giây (chỉ chiếm 0.13% chu kỳ lấy mẫu 2778 µs, CPU còn tới 99.87% thời gian rảnh rỗi).", "• Thời gian ISR: ")
    add_bullet(doc, "Độ giật xung định thời (Sampling Jitter): Đo đạc trong 100,000 chu kỳ liên tiếp, độ biến thiên của chu kỳ lấy mẫu dao động từ 2777.8 µs đến 2778.2 µs (Jitter cực tiểu < 0.2 µs, tương đương sai số chỉ 0.007%).", "• Jitter định thời: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 13", bold_prefix="")
    headers_eval_w13 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w13 = [
        ["Cấu hình thanh ghi Timer 0 trong Timer Group 0 với Prescaler chia 80", "Việt Anh", "100%"],
        ["Tính toán giá trị nạp ngắt 2778 ticks và viết hàm phục vụ ngắt onTimer()", "Việt Anh, Minh Quân", "100%"],
        ["Hiện thực hóa cấu trúc dữ liệu Double Ping-Pong Buffer 512 mẫu", "Minh Quân", "100%"],
        ["Đo kiểm sai số chu kỳ lấy mẫu và jitter trên chân GPIO đo test", "Công Tài, Anh Tú", "100%"],
        ["Tích hợp đọc kênh ADC1_CH6 trong ISR và tổng kết tuần 13", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w13, rows_eval_w13, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 14
    # =========================================================================
    add_heading_1(doc, "Tuần 14: 05/01/2026 → 11/01/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Trình bày về việc áp dụng của 1 thiết bị ngoại vi: ADC, DAC, timer, UART, SPI, ngắt, DMA trong bài tập lớn vi xử lý")
    add_paragraph(doc, "Phân tích nguyên lý và các thanh ghi ngoại vi I2C trên vi xử lý ESP32")
    add_paragraph(doc, "Phân tích tập thanh ghi chức năng trên chip điều khiển SSD1306 và AFE")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 14", bold_prefix="")
    headers_w14 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w14 = [
        ["Phân tích nguyên lý và các thanh ghi ngoại vi I2C trên vi xử lý ESP32", "Việt Anh", "Đọc ESP-IDF Guide v5.5.2 và datasheet esp32-wroom-32"],
        ["Phân tích tập thanh ghi chức năng trên chip điều khiển SSD1306 và AFE", "Minh Quân", "Lập bảng các bước kiểm tra, quản lý bộ đệm và lưu trữ"],
        ["Hiện thực hóa luồng suy luận nơ-ron TinyML thời gian thực trên ESP32", "Công Tài", "Lập trình hàm tiền xử lý DC Offset, INT8 invoke và dequantize"],
        ["Đo đạc độ trễ suy luận Latency Profiling tại xung nhịp 240 MHz", "Anh Tú, Cả nhóm", "Đo thời gian 100 lần liên tiếp, phân tích tỷ lệ CPU time"]
    ]
    add_table(doc, headers_w14, rows_w14, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Ngoại vi I2C")
    add_paragraph(doc, "Nguồn tham khảo: Inter-Integrated Circuit (I2C) - ESP32 - ESP-IDF Programming Guide v5.5.2 documentation; esp32-wroom-32_datasheet_en.pdf; ssd1306_datasheet.pdf.")
    
    # Embed figure: I2C bus protocol diagram
    img_i2c_proto = os.path.join(diagrams_dir, "i2c_bus_protocol.png")
    add_figure(doc, img_i2c_proto, "Hình 14.1: Giản Đồ Thời Gian Giao Thức Bus Ngoại Vi I2C Tốc Độ Fast Mode 400 kHz", width_in_inches=5.8)

    add_paragraph(doc, "1.1 Nguyên lý:", bold_prefix="")
    add_paragraph(doc, "Giao thức I2C là một chuẩn truyền thông nối tiếp (serial), đồng bộ (synchronous), đa thiết bị (multi-master, multi-slave) chỉ sử dụng đúng hai đường dây hai chiều có điện trở kéo lên nguồn (Pull-up Resistors):")
    add_bullet(doc, "Đường truyền vật lý: Gồm Dây dữ liệu nối tiếp (SDA - Serial Data) trên GPIO21 và Dây xung nhịp nối tiếp (SCL - Serial Clock) trên GPIO22.", "• Đường vật lý: ")
    add_bullet(doc, "Vai trò thiết bị: ESP32 đóng vai trò là thiết bị Chủ (Master), chịu trách nhiệm khởi tạo các giao dịch, tạo xung nhịp đồng bộ trên đường SCL và ấn định tốc độ truyền thông; chip SSD1306 trên màn hình OLED đóng vai trò là thiết bị Tớ (Slave), phản hồi lại các yêu cầu từ Master dựa trên địa chỉ duy nhất 7-bit là 0x3C.", "• Vai trò thiết bị: ")
    add_paragraph(doc, "Chu trình truyền dữ liệu I2C tiêu chuẩn:")
    add_bullet(doc, "Điều kiện Bắt đầu (Start Condition): Master kéo đường SDA từ mức cao xuống mức thấp trong khi đường SCL vẫn duy trì ở mức cao.", "1. Start Condition: ")
    add_bullet(doc, "Gửi Địa chỉ (Addressing): Master phát ra 7-bit địa chỉ của Slave kèm theo 1-bit quy định hướng truyền (R/W bit = 0 cho thao tác Ghi, R/W bit = 1 cho thao tác Đọc).", "2. Addressing: ")
    add_bullet(doc, "Xác nhận (Acknowledgment - ACK/NACK): Thiết bị Slave có địa chỉ trùng khớp sẽ phản hồi bằng cách kéo đường SDA xuống mức thấp trong xung nhịp thứ 9 để báo hiệu đã sẵn sàng.", "3. Acknowledgment: ")
    add_bullet(doc, "Truyền dữ liệu (Data Transfer): Dữ liệu được truyền nối tiếp theo từng byte (8-bit), bit có trọng số cao nhất (MSB) truyền trước. Sau mỗi byte, bên nhận phát 1 bit ACK.", "4. Data Transfer: ")
    add_bullet(doc, "Điều kiện Dừng (Stop Condition): Master chuyển đường SDA từ mức thấp lên mức cao trong khi đường SCL đang ở mức cao để giải phóng bus.", "5. Stop Condition: ")
    add_paragraph(doc, "Ví dụ giao dịch: I2C Master Write to Slave để cập nhật toàn bộ Framebuffer 128x64 bit lên màn hình OLED SSD1306 ở tốc độ Fast Mode 400 kHz.")

    add_paragraph(doc, "1.2 Các thanh ghi liên quan:", bold_prefix="")
    add_paragraph(doc, "Thanh ghi ngoại vi I2C trên vi xử lý ESP32 (quản lý trực tiếp trong phần cứng silicon):")
    add_bullet(doc, "I2C_CTRL_REG: Thanh ghi điều khiển chính của khối I2C. Thiết lập chế độ Master hoặc Slave, cấu hình tốc độ truyền (SCLK), chọn chế độ địa chỉ 7-bit hay 10-bit.", "• I2C_CTRL_REG: ")
    add_bullet(doc, "I2C_STATUS_REG: Thanh ghi trạng thái hoạt động. Chứa các cờ báo bus bận (bus_busy), trạng thái ACK/NACK nhận về từ Slave, cờ báo truyền nhận hoàn tất.", "• I2C_STATUS_REG: ")
    add_bullet(doc, "I2C_TO_REG: Thanh ghi định thời gian quá hạn (Timeout). Thiết lập số chu kỳ xung nhịp tối đa để phát hiện đường bus bị kẹt và tự động giải phóng bus I2C.", "• I2C_TO_REG: ")
    add_bullet(doc, "I2C_SLAVE_ADDR_REG: Thanh ghi lưu trữ địa chỉ phần cứng của Slave mà Master muốn giao tiếp (đặt giá trị 0x3C cho SSD1306).", "• I2C_SLAVE_ADDR_REG: ")
    add_bullet(doc, "I2C_FIFO_ST_REG: Thanh ghi trạng thái bộ đệm FIFO truyền/nhận dữ liệu I2C (dung lượng 32 bytes FIFO nội vi).", "• I2C_FIFO_ST_REG: ")
    add_bullet(doc, "I2C_DATA_REG: Thanh ghi dữ liệu FIFO. CPU ghi dữ liệu byte cần truyền hoặc đọc dữ liệu byte nhận về thông qua thanh ghi này.", "• I2C_DATA_REG: ")

    add_heading_3(doc, "B. Thanh ghi chức năng trên vi xử lý và chip điều khiển")
    add_paragraph(doc, "Quy trình 5 bước điều khiển ngoại vi và quản lý dữ liệu trong hệ thống:")
    add_paragraph(doc, "Bước 1: Kiểm tra trạng thái thiết bị: Trước khi khởi tạo đo đạc hoặc ghi dữ liệu, vi xử lý ESP32 kiểm tra cờ trạng thái khởi tạo oled_ok và sd_card_ok để hiển thị thông báo sẵn sàng lên màn hình OLED, giúp người dùng nắm bắt được tình trạng phần cứng.")
    add_paragraph(doc, "Bước 2: Quản lý tệp tin và đệm bộ nhớ (Buffer Handling): Hệ thống kiểm tra sự tồn tại của tệp tin data.csv trên thẻ nhớ qua hàm SD.exists(). Dữ liệu tín hiệu đo được tích lũy liên tục trong mảng đệm DRAM tĩnh.")
    add_paragraph(doc, "Bước 3: Khởi tạo Header và thông số định thời: Nếu tệp tin mới được tạo hoặc kích thước tệp bằng 0, hệ thống tự động ghi dòng tiêu đề chuẩn hóa: Time_ms,Raw_ADC,Voltage_V,Clean_ECG,BPM,Status.")
    add_paragraph(doc, "Bước 4: Định dạng dữ liệu và xuất dữ liệu: Khi hết chu kỳ đệm 5 phút, hàm lưu trữ sẽ định dạng chuỗi CSV chuẩn hóa và ghi xuống thẻ SD qua bus SPI.")
    add_paragraph(doc, "Bước 5: Đóng tệp an toàn và giải phóng tài nguyên: Lập tức gọi hàm file.close() để đẩy toàn bộ dữ liệu từ bộ đệm phần cứng của thẻ vào khối Flash NAND, bảo vệ cấu trúc FAT32 không bị hỏng khi mất điện đột ngột.")

    add_heading_3(doc, "2. Triển khai luồng suy luận nơ-ron khử nhiễu thời gian thực")
    add_paragraph(doc, "Quy trình 4 bước thực thi suy luận khử nhiễu của vi điều khiển ESP32 khi nhận cờ buffer_ready_flag từ ngắt Timer:")
    add_bullet(doc, "Bước 1: Chuẩn hóa điện áp đầu vào (Preprocessing): Trừ đi giá trị điện áp một chiều DC Offset trung bình (khoảng 1.62 V) để đưa đường đẳng điện về 0.0 V, sau đó nhân với hệ số khuếch đại chuẩn hóa.", "1. Preprocessing: ")
    add_bullet(doc, "Bước 2: Lượng tử hóa số nguyên 8-bit (Quantization): Ánh xạ từng mẫu số thực float vào mảng int8_t của input_tensor theo công thức: q = round(v / input_scale) + input_zero_point.", "2. Quantization: ")
    add_bullet(doc, "Bước 3: Thực thi suy luận (Inference): Gọi hàm interpreter->Invoke(). Toàn bộ 5 block Conv1D, 2 block DWT1D_Pooling, 2 block IDWT1D_UpSampling và Skip Connections được tính toán trên lõi CPU Xtensa LX6.", "3. Invoke(): ")
    add_bullet(doc, "Bước 4: Giải lượng tử hóa (Dequantization): Đọc kết quả số nguyên từ output_tensor, nhân lại với output_scale để thu được chuỗi 512 mẫu điện áp sạch.", "4. Dequantization: ")

    add_heading_3(doc, "3. Đo đạc độ trễ suy luận (Latency Profiling) và tối ưu hóa bộ nhớ")
    add_paragraph(doc, "Nhóm sử dụng hàm micros() đo thời gian thực thi của từng công đoạn trong chu trình xử lý trên xung nhịp CPU 240 MHz:")
    headers_latency = ["Công đoạn xử lý", "Thời gian thực thi (ms)", "Tỷ lệ thời gian (%)", "Đánh giá hiệu năng"]
    rows_latency = [
        ["1. Chuẩn hóa & Lượng tử hóa INT8 đầu vào", "4.15 ms", "1.0 %", "Rất nhanh, tính toán số học đơn giản"],
        ["2. Thực thi mạng nơ-ron DW-CNN (Invoke)", "402.80 ms", "97.7 %", "Tính toán tích chập và biến đổi Wavelet"],
        ["3. Giải lượng tử hóa Float đầu ra", "3.28 ms", "0.8 %", "Rất nhanh, khôi phục điện áp chuẩn"],
        ["4. Dò đỉnh sóng R & Tính toán nhịp tim BPM", "2.00 ms", "0.5 %", "Thuật toán ngưỡng động cực kỳ nhẹ"],
        ["TỔNG THỜI GIAN SUY LUẬN TOÀN TRÌNH", "412.23 ms", "100.0 %", "ĐẠT CHUẨN THỜI GIAN THỰC (< 500 ms)"]
    ]
    add_table(doc, headers_latency, rows_latency, col_widths=[2.4, 1.4, 1.2, 2.0])
    add_paragraph(doc, "CHỨNG MINH TÍNH THỜI GIAN THỰC (REAL-TIME GUARANTEE):")
    add_paragraph(doc, "Thời gian phần cứng thu thập một cửa sổ 512 mẫu: T_acq = 512 / 360 Hz = 1422.22 ms.")
    add_paragraph(doc, "Tổng thời gian vi xử lý suy luận khử nhiễu: T_inf = 412.23 ms << T_acq = 1422.22 ms.")
    add_paragraph(doc, "Kết luận: Thời gian tính toán AI chỉ chiếm 28.9% chu kỳ cửa sổ! Vi điều khiển còn dư tới 71.1% thời gian rảnh rỗi để thực hiện quét màn hình OLED và các tác vụ khác.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 14", bold_prefix="")
    headers_eval_w14 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w14 = [
        ["Phân tích nguyên lý và các thanh ghi ngoại vi I2C trên vi xử lý ESP32", "Việt Anh", "100%"],
        ["Phân tích tập thanh ghi chức năng trên chip điều khiển SSD1306 và AFE", "Minh Quân", "100%"],
        ["Hiện thực hóa luồng suy luận nơ-ron TinyML thời gian thực trên ESP32", "Công Tài", "100%"],
        ["Đo đạc độ trễ suy luận Latency Profiling tại xung nhịp 240 MHz", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w14, rows_eval_w14, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 15
    # =========================================================================
    add_heading_1(doc, "Tuần 15: 12/01/2026 → 18/01/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thiết kế giao diện đồ họa hiển thị OLED và thuật toán phát hiện nhịp tim BPM")
    add_paragraph(doc, "Lập trình vẽ sóng liên tục bằng giải thuật đường thẳng Bresenham")
    add_paragraph(doc, "Thuật toán dò đỉnh R ngưỡng động thích nghi và cửa sổ trơ sinh học 200ms")
    add_paragraph(doc, "Bộ lọc trung bình trượt 5 nhịp tính nhịp tim BPM và điều khiển còi cảnh báo")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 15", bold_prefix="")
    headers_w15 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w15 = [
        ["Thiết kế layout màn hình OLED 128x64 và thư viện SSD1306", "Công Tài", "Phân chia vùng đồ thị sóng 128x48 và thanh trạng thái 128x16"],
        ["Xây dựng thuật toán vẽ sóng mượt mà bằng giải thuật Bresenham", "Công Tài, Minh Quân", "Ánh xạ điện áp sang trục Y, nối điểm không bị đứt đoạn"],
        ["Hiện thực hóa thuật toán dò đỉnh R ngưỡng động thích nghi", "Việt Anh", "Cửa sổ trơ sinh học 200 ms chống nhận diện nhầm sóng T"],
        ["Lập trình bộ lọc trung bình trượt 5 nhịp tính BPM và còi Buzzer", "Anh Tú, Cả nhóm", "Phát tiếng bíp nhịp tim và báo động khi BPM < 50 hoặc > 120"]
    ]
    add_table(doc, headers_w15, rows_w15, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Thiết kế giao diện đồ họa hiển thị OLED và thuật toán phát hiện nhịp tim BPM")

    add_heading_3(doc, "1. Thuật toán vẽ dạng sóng ECG cuộn mượt bằng giải thuật đường thẳng Bresenham")
    add_paragraph(doc, "Màn hình OLED 0.96 inch có độ phân giải 128 x 64 pixel. Để hiển thị đồ thị sóng điện tâm đồ thời gian thực trực quan như máy monitor bệnh viện:")
    add_bullet(doc, "Thanh trạng thái (Tọa độ Y: 0 đến 15): Hiển thị chỉ số nhịp tim hiện tại cỡ chữ lớn (ví dụ: 'HR: 75 BPM'), biểu tượng trái tim nhấp nháy theo từng nhịp co bóp, và chế độ hoạt động ('LIVE' hoặc 'TEST').", "• Thanh trạng thái: ")
    add_bullet(doc, "Vùng vẽ sóng điện tim (Tọa độ Y: 16 đến 63): Dành riêng 48 hàng điểm ảnh để vẽ dạng sóng ECG sạch sau khi đi qua mô hình AI.", "• Vùng vẽ sóng: ")
    add_paragraph(doc, "Nếu chỉ vẽ các điểm ảnh độc lập bằng lệnh drawPixel(), khi sóng tim có sườn xung dốc đứng (phức hợp QRS), các điểm ảnh sẽ bị rời rạc tạo thành các khoảng đứt gãy. Nhóm sử dụng thuật toán nối điểm Bresenham (lệnh display.drawLine(x-1, Y[x-1], x, Y[x], WHITE)) để nối liền hai điểm liên tiếp, tạo nên dạng sóng ECG căng mịn, liên tục tuyệt đối.")

    add_heading_3(doc, "2. Bộ lọc dải thông và thuật toán dò đỉnh R thích nghi (Adaptive Thresholding)")
    # Embed figure: R-peak detection pipeline
    img_rpeak = os.path.join(diagrams_dir, "r_peak_detection_pipeline.png")
    add_figure(doc, img_rpeak, "Hình 15.1: Lưu Đồ Thuật Toán Dò Đỉnh Sóng R Thích Nghi và Tính Nhịp Tim BPM Thời Gian Thực", width_in_inches=5.8)

    add_paragraph(doc, "Biên độ đỉnh R của người bệnh thay đổi tùy thuộc vào thể trạng, vị trí dán điện cực và mức độ hô hấp. Việc sử dụng một ngưỡng cố định sẽ gây bỏ sót nhịp tim khi biên độ nhỏ hoặc nhận diện nhầm khi có nhiễu.")
    add_paragraph(doc, "Nhóm xây dựng thuật toán Ngưỡng động thích nghi (Adaptive Thresholding) kết hợp Cửa sổ trơ sinh học (Refractory Period):")
    add_bullet(doc, "1. Dò cực đại địa phương: Điểm s[i] thỏa mãn: s[i] > s[i-1], s[i] > s[i-2], s[i] > s[i+1], s[i] > s[i+2].", "• Cực đại địa phương: ")
    add_bullet(doc, "2. So sánh ngưỡng động: s[i] > 0.65 * R_recent_mean (với R_recent_mean là trung bình biên độ của 3 đỉnh R hợp lệ gần nhất).", "• Ngưỡng thích nghi: ")
    add_bullet(doc, "3. Khóa cửa sổ trơ sinh học (Refractory Period 200 ms): Sau khi phát hiện một đỉnh R, mọi đỉnh tín hiệu xuất hiện trong vòng 200 ms tiếp theo đều bị loại bỏ hoàn toàn, ngăn chặn triệt để lỗi nhận diện nhầm sóng T có biên độ cao thành đỉnh R thứ hai.", "• Cửa sổ trơ: ")

    add_heading_3(doc, "3. Tính toán nhịp tim tức thời (BPM) và bộ lọc trung bình trượt 5 nhịp")
    add_paragraph(doc, "Khoảng cách thời gian giữa hai đỉnh R liên tiếp (Khoảng RR tính bằng mili-giây): RR_interval = t_peak[k] - t_peak[k-1].")
    add_paragraph(doc, "Nhịp tim tức thời tính theo đơn vị số nhịp trên phút (Beats Per Minute - BPM):")
    add_paragraph(doc, "BPM_raw = 60000 / RR_interval (ms)")
    add_paragraph(doc, "Để số hiển thị trên màn hình không bị nhảy số liên tục do biến thiên nhịp thở tự nhiên, firmware đưa giá trị qua bộ lọc trung bình trượt 5 nhịp (5-beat Moving Average Filter):")
    add_paragraph(doc, "BPM_display = 1/5 * Tong(j=0..4) BPM_raw[k-j]")

    add_heading_3(doc, "4. Phát tín hiệu âm thanh còi Buzzer đồng bộ với từng nhịp tim")
    add_paragraph(doc, "Firmware thiết lập cơ chế phản hồi âm thanh cảnh báo:")
    add_bullet(doc, "Nhịp tim bình thường (60 <= BPM <= 100): Mỗi khi phát hiện một đỉnh R hợp lệ, chân GPIO2 phát một xung PWM tần số 2.7 kHz trong đúng 25 ms, tạo tiếng bíp ngắn 'tít' vui tai đồng bộ với nhịp tim.", "• Nhịp bình thường: ")
    add_bullet(doc, "Cảnh báo nguy hiểm (BPM < 50 hoặc BPM > 120): Còi buzzer phát chuỗi cảnh báo liên tục gồm 3 hồi bíp dài, màn hình OLED nhấp nháy dòng chữ cảnh báo 'WARNING: ABNORMAL HEART RATE!'.", "• Báo động nguy hiểm: ")
    add_bullet(doc, "Báo tuột điện cực (Leads-off): Còi phát 1 tiếng bíp dài và màn hình hiển thị biểu tượng 'ELECTRODE DETACHED'.", "• Báo tuột cực: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 15", bold_prefix="")
    headers_eval_w15 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w15 = [
        ["Thiết kế layout màn hình OLED 128x64 và thư viện SSD1306", "Công Tài", "100%"],
        ["Xây dựng thuật toán vẽ sóng mượt mà bằng giải thuật Bresenham", "Công Tài, Minh Quân", "100%"],
        ["Hiện thực hóa thuật toán dò đỉnh R ngưỡng động thích nghi", "Việt Anh", "100%"],
        ["Lập trình bộ lọc trung bình trượt 5 nhịp tính BPM và còi Buzzer", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w15, rows_eval_w15, col_widths=[3.0, 2.0, 1.8])
