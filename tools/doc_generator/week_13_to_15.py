# /home/vietanh/Downloads/ECG/doc_generator/week_13_to_15.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_13_to_15(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "downloaded_images"))

    # =========================================================================
    # TUẦN 13
    # =========================================================================
    add_heading_1(doc, "Tuần 13: 29/12/2025 - 04/01/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Cấu hình Timer 0 ngắt định thời chính xác tần số lấy mẫu 360 Hz (Ts = 2778 µs)")
    add_paragraph(doc, "Kỹ thuật ISR gọn nhẹ trong IRAM đánh thức tác vụ ecg_sampler_task trên Core 1")
    add_paragraph(doc, "Thiết kế bộ đệm kép Double Ping-Pong Buffer 256 mẫu adc_buffers[2][256]")
    add_paragraph(doc, "Kiểm chứng đồng bộ critical section giữa tác vụ thu mẫu và vòng lặp suy luận")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 13", bold_prefix="")
    headers_w13 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w13 = [
        ["Cấu hình thanh ghi Timer 0 trong Timer Group 0 với Prescaler chia 80", "Việt Anh", "Tần số đếm 1 MHz, mỗi tick tương đương 1 µs"],
        ["Viết ISR on_ecg_sample_timer() đánh thức tác vụ FreeRTOS qua Notify", "Việt Anh, Minh Quân", "Gắn IRAM_ATTR, tách đọc ADC/LO ra khỏi ngữ cảnh ngắt"],
        ["Cài đặt bộ đệm kép adc_buffers[2][256] với portMUX_TYPE buf_mux", "Minh Quân", "Bảo vệ chỉ số ready_buf_idx không mất mẫu khi suy luận chạy"],
        ["Tích hợp đọc GPIO34 (ADC1_CH6) và kiểm tra LO+/LO- trong tác vụ", "Công Tài, Anh Tú", "Gửi cảnh báo LEAD_OFF khi phát hiện hở điện cực"],
        ["Kiểm tra tính ổn định Watchdog và tổng kết tuần 13", "Cả nhóm", "Xác nhận bộ thu mẫu chạy ổn định ở chu kỳ 711.11 ms / cửa sổ"]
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

    add_heading_3(doc, "2. Kỹ thuật ISR tối giản kết hợp Task Notification và đọc ADC1_CH6 (GPIO34)")
    add_paragraph(doc, "Thay vì gọi thẳng analogRead() và tính toán dấu phẩy động bên trong hàm phục vụ ngắt phần cứng — vốn dễ vướng tranh chấp mutex với trình điều khiển ADC và kéo dài vùng găng ngắt — firmware thật (esp32_ecg_dwcnn.ino) tách quy trình làm hai tầng:")
    add_bullet(doc, "Tầng ISR (on_ecg_sample_timer): gắn thuộc tính IRAM_ATTR để nạp thẳng mã máy vào SRAM lệnh, chỉ làm đúng một việc là gọi vTaskNotifyGiveFromISR(sampler_task_handle, &hp_woken) kèm portYIELD_FROM_ISR() nhằm đánh thức tác vụ thu mẫu ngay lập tức rồi thoát ngắt.")
    add_bullet(doc, "Tầng Tác vụ (ecg_sampler_task): ghim cố định ở Core 1 với mức ưu tiên 3 (cao hơn mức ưu tiên 1 của vòng loop() suy luận trên cùng Core 1), kiểm tra hai chân LO_PLUS_PIN (GPIO2) và LO_MINUS_PIN (GPIO4), đọc analogRead(ECG_ADC_PIN), rồi chuyển đổi về biên độ theo chuẩn giữa thang 2048.")

    add_heading_3(doc, "3. Thiết kế cơ chế bộ đệm kép Double Ping-Pong Buffer 256 mẫu")
    add_paragraph(doc, "Mỗi cửa sổ 256 mẫu ở 360 Hz tương ứng khoảng thời gian thu thập 711.11 ms. Để bộ suy luận đọc trọn vẹn 256 mẫu ổn định trong khi bộ định thời vẫn tiếp tục lấy mẫu kế tiếp không đứt quãng, firmware dùng mảng kép adc_buffers[2][SAMPLE_LENGTH] (2 x 256 phần tử float) và đảo chỉ số đọc/ghi ready_buf_idx thông qua khối bảo vệ portENTER_CRITICAL(&buf_mux).")

    code_isr = """// Trích từ firmware thực tế: esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino
#define ECG_ADC_PIN   34
#define LO_PLUS_PIN    2
#define LO_MINUS_PIN   4

float adc_buffers[2][SAMPLE_LENGTH];   // SAMPLE_LENGTH = 256
volatile int ready_buf_idx = -1;
volatile bool lead_off_active = false;
portMUX_TYPE buf_mux = portMUX_INITIALIZER_UNLOCKED;

void IRAM_ATTR on_ecg_sample_timer() {
    BaseType_t hp_woken = pdFALSE;
    if (sampler_task_handle != nullptr) {
        vTaskNotifyGiveFromISR(sampler_task_handle, &hp_woken);
    }
    if (hp_woken) portYIELD_FROM_ISR();
}

void ecg_sampler_task(void* /*arg*/) {
    int write_idx = 0, write_pos = 0;
    while (true) {
        ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
        if (digitalRead(LO_PLUS_PIN) == HIGH || digitalRead(LO_MINUS_PIN) == HIGH) {
            write_pos = 0;
            portENTER_CRITICAL(&buf_mux);
            lead_off_active = true;
            portEXIT_CRITICAL(&buf_mux);
            continue;
        }
        int adc = analogRead(ECG_ADC_PIN);
        adc_buffers[write_idx][write_pos++] = ((float)adc - 2048.0f) * (3.3f / 4095.0f);
        if (write_pos >= SAMPLE_LENGTH) {
            portENTER_CRITICAL(&buf_mux);
            lead_off_active = false;
            if (ready_buf_idx == -1) {
                ready_buf_idx = write_idx;
                write_idx ^= 1;
            }
            portEXIT_CRITICAL(&buf_mux);
            write_pos = 0;
        }
    }
}
"""
    add_code_block(doc, code_isr, "Hardware Timer 360 Hz, Task Notification và Double Ping-Pong Buffer 256 mẫu")

    add_heading_3(doc, "4. Phân tích ưu điểm của cơ chế chuyển giao ISR -> Task Notification")
    add_paragraph(doc, "Vì ecg_sampler_task được gán ưu tiên 3 trên Core 1 (cao hơn tác vụ loop() ưu tiên 1), mỗi lần Timer 0 phát ngắt 2,778 µs, tác vụ thu mẫu giật quyền CPU trong vài micro-giây để chốt đủ 256 điểm đúng nhịp trước khi trả quyền lại cho bộ suy luận. Hàm ngắt đặt trong IRAM giúp tránh đứng hệ thống khi flash cache bận, còn portMUX_TYPE buf_mux đảm bảo ready_buf_idx chỉ hoán đổi con trỏ an toàn mà không bao giờ gây rách khung dữ liệu (tearing).")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 13", bold_prefix="")
    headers_eval_w13 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w13 = [
        ["Cấu hình thanh ghi Timer 0 trong Timer Group 0 với Prescaler chia 80", "Việt Anh", "100%"],
        ["Viết ISR on_ecg_sample_timer() đánh thức tác vụ FreeRTOS qua Notify", "Việt Anh, Minh Quân", "100%"],
        ["Cài đặt bộ đệm kép adc_buffers[2][256] với portMUX_TYPE buf_mux", "Minh Quân", "100%"],
        ["Tích hợp đọc GPIO34 (ADC1_CH6) và kiểm tra LO+/LO- trong tác vụ", "Công Tài, Anh Tú", "100%"],
        ["Kiểm tra tính ổn định Watchdog và tổng kết tuần 13", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w13, rows_eval_w13, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 14
    # =========================================================================
    add_heading_1(doc, "Tuần 14: 05/01/2026 - 11/01/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Trình bày về việc áp dụng của 1 thiết bị ngoại vi: ADC, DAC, timer, UART, SPI, ngắt, DMA trong bài tập lớn vi xử lý")
    add_paragraph(doc, "Phân tích nguyên lý và các thanh ghi ngoại vi I2C trên vi xử lý ESP32")
    add_paragraph(doc, "Phân tích tập thanh ghi chức năng trên chip điều khiển SSD1306 và AFE")
    add_paragraph(doc, "")

    add_paragraph(doc, "Ở nhánh Cấu hình Mở rộng Tham chiếu (tương ứng phần trình bày giao tiếp ngoại vi I2C cho bài tập lớn vi xử lý), kết nối OLED SSD1306 dùng bus I2C phần cứng của ESP32. Trong khi đó, nhánh Demo Thực nghiệm Lõi giao tiếp máy tính qua UART0 với bộ đệm TX mở rộng.")
    add_paragraph(doc, "Bảng tổng hợp đánh giá ngoại vi mở rộng I2C và luồng truyền UART/AI:")
    headers_w14 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w14 = [
        ["Phân tích nguyên lý và tập thanh ghi I2C trên ESP32 (nhánh mở rộng)", "Việt Anh", "Đối chiếu ESP-IDF Programming Guide v5.5.2 & TRM"],
        ["Chuẩn hóa trình tự quản lý tệp và thanh ghi SSD1306/SD (nhánh mở rộng)", "Minh Quân", "Thiết lập bộ đệm 5 bước đóng mở tệp an toàn"],
        ["Cài đặt hàm write_model_input() / read_model_output() & UART TX 4608 B", "Công Tài", "Nạp trực tiếp Float32 cho cửa sổ 256 mẫu qua Serial"],
        ["Đo đạc độ trễ suy luận thực tế bản Reference C tại 240 MHz", "Anh Tú, Cả nhóm", "Xác nhận Ref C mất 33,741.70 ms, chưa đạt budget 711.11 ms"]
    ]
    add_table(doc, headers_w14, rows_w14, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Ngoại vi I2C (ứng dụng trong nhánh mở rộng OLED SSD1306)")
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

    add_heading_3(doc, "2. Giao tiếp Tensor Float32 và mở rộng bộ đệm UART0 TX 4,608 bytes")
    add_paragraph(doc, "Vì tệp dw_cnn_256_int8.tflite đặt 1 nút QUANTIZE ở đầu vào và 1 nút DEQUANTIZE ở đầu ra bao quanh 31 tầng CONV_2D INT8, firmware dùng cặp hàm write_model_input() và read_model_output() truy cập thẳng mảng tensor Float32 (hoặc tự động chuyển đổi nếu gặp model INT8 I/O). Sau khi suy luận xong 256 mẫu, vòng lặp cần gửi toàn bộ 256 dòng tọa độ qua cổng USB-Serial ở tốc độ 115200 baud.")
    add_paragraph(doc, "Với cấu hình TX buffer mặc định nhỏ của Arduino Serial (~256 bytes), hàm Serial.printf() bị nghẽn chờ phần cứng UART truyền xong từng ký tự mới nhả CPU cho vòng lặp tiếp theo. Đặt Serial.setTxBufferSize(4608) ngay đầu setup() cấp đủ khoảng trống chứa trọn một đợt 256 dòng live ECG (~16 bytes/dòng, tổng ~4 KB) vào hàng đợi RAM để ISR UART tự đẩy ngầm ở nền.")

    add_heading_3(doc, "3. Đo đạc độ trễ bản Reference C (256 mẫu) và giới hạn thời gian thực 711.11 ms")
    add_paragraph(doc, "Ở bước kiểm chứng trước khi tối ưu hóa, nhóm đo trực tiếp thời gian hàm interpreter->Invoke() khi chạy với kernel TFLite Reference C thuần tại xung nhịp CPU 240 MHz:")
    headers_latency = ["Cấu hình đo kiểm", "Số mẫu / cửa sổ", "Ngân sách thời gian thực (360 Hz)", "Độ trễ thực đo (ms)", "Tốc độ (mẫu/giây)"]
    rows_latency = [
        ["TFLM Reference C mặc định", "256 mẫu", "711.11 ms", "33,741.70 ms", "7.6 mẫu/giây (CHƯA ĐẠT)"]
    ]
    add_table(doc, headers_latency, rows_latency, col_widths=[1.8, 1.1, 1.5, 1.3, 1.5])
    add_paragraph(doc, "Quỹ thời gian thu thập một cửa sổ 256 mẫu ở 360 Hz chỉ có 256 / 360 = 711.11 ms. Thời gian thực thi 33,741.70 ms của kernel mặc định chậm hơn ngưỡng thực tế tới 47.4 lần. Điều này chứng minh chỉ lượng tử hóa INT8 trên FlatBuffer là chưa đủ: nút thắt nằm ở cách TFLM Reference C truy cập bộ nhớ từ Flash và không khai thác tập lệnh nhân tích lũy DSP của lõi Xtensa LX6. Toàn bộ phương án đột phá bằng hợp ngữ MAC16 và đa nhân (kéo từ 33,741.70 ms xuống còn 577.22 ms) sẽ được trình bày đầy đủ ở Tuần 19.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 14", bold_prefix="")
    headers_eval_w14 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w14 = [
        ["Phân tích nguyên lý và tập thanh ghi I2C trên ESP32 (nhánh mở rộng)", "Việt Anh", "100%"],
        ["Chuẩn hóa trình tự quản lý tệp và thanh ghi SSD1306/SD (nhánh mở rộng)", "Minh Quân", "100%"],
        ["Cài đặt hàm write_model_input() / read_model_output() & UART TX 4608 B", "Công Tài", "100%"],
        ["Đo đạc độ trễ suy luận thực tế bản Reference C tại 240 MHz", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w14, rows_eval_w14, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 15
    # =========================================================================
    add_heading_1(doc, "Tuần 15: 12/01/2026 - 18/01/2026")
    
    # Opening task summary matching template
    add_paragraph(doc, "Xây dựng phần mềm hiển thị sóng ECG thời gian thực trên PC (plot_ecg_serial.py) cho Cấu hình Demo Lõi")
    add_paragraph(doc, "Thiết kế giao diện đồ họa OLED SSD1306 (Bresenham) và thuật toán dò đỉnh R thích nghi cho Cấu hình Mở rộng")
    add_paragraph(doc, "Kiểm soát reset CH340/CP2102 (DTR/RTS=False) và lọc chống tràn log LEAD_OFF")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 15", bold_prefix="")
    headers_w15 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w15 = [
        ["Lập trình plot_ecg_serial.py đa luồng đọc UART và vẽ Matplotlib live", "Việt Anh, Công Tài", "Hỗ trợ 2 chế độ CSV (2 cột Live & 4 cột Self-test), timer 40 ms"],
        ["Khử reset tự động từ cổng Serial (dtr=False, rts=False) & throttle 2s", "Việt Anh", "Tránh kẹt chân EN khi mở cổng, giãn cách thông báo LEAD_OFF"],
        ["Thiết kế layout OLED 128x64 & giải thuật vẽ Bresenham (nhánh mở rộng)", "Công Tài, Minh Quân", "Phương án hiển thị trực tiếp khi không dùng máy tính"],
        ["Thiết kế thuật toán dò đỉnh R ngưỡng động & moving average (nhánh mở rộng)", "Anh Tú, Cả nhóm", "Cửa sổ trơ sinh học 200 ms & trung bình trượt 5 nhịp"]
    ]
    add_table(doc, headers_w15, rows_w15, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Hiển thị thời gian thực trên PC (Demo Lõi) và thiết kế giao diện OLED mở rộng")

    add_heading_3(doc, "1. Giao diện OLED 128x64 vẽ đường Bresenham (Cấu hình Mở rộng Tham chiếu)")
    add_paragraph(doc, "Ở nhánh mở rộng chạy pin không cần máy tính, màn hình OLED 128x64 dùng thuật toán nối điểm Bresenham (display.drawLine) trên vùng 128x48 pixel bên dưới thanh trạng thái 16 pixel để đường sóng R-S dốc đứng không bị đứt đoạn như khi gọi drawPixel() đơn lẻ.")

    add_heading_3(doc, "2. Thuật toán dò đỉnh R thích nghi & đếm BPM (Cấu hình Mở rộng Tham chiếu)")
    # Embed figure: R-peak detection pipeline
    img_rpeak = os.path.join(diagrams_dir, "r_peak_detection_pipeline.png")
    add_figure(doc, img_rpeak, "Hình 15.1: Lưu đồ thuật toán dò đỉnh sóng R thích nghi, cửa sổ trơ 200 ms và tính BPM (nhánh mở rộng)", width_in_inches=5.8)

    add_paragraph(doc, "Đối với mạch mở rộng tích hợp đo nhịp tim tại chỗ, thuật toán tìm cực đại địa phương trên tín hiệu sau khi lọc, đối chiếu với ngưỡng động tỷ lệ theo biên độ đỉnh gần nhất và khóa cửa sổ trơ sinh học 200 ms nhằm loại trừ trường hợp sóng T cao bị đếm nhầm thành một nhịp kép. Khoảng RR nối tiếp nhau được qua bộ lọc trung bình trượt 5 nhịp giúp số BPM hiển thị ổn định.")

    add_heading_3(doc, "3. Mạch báo động âm thanh (Cấu hình Mở rộng Tham chiếu)")
    add_paragraph(doc, "Trong thiết kế mở rộng có còi piezo qua transistor SS8050, chân kích PWM (quy hoạch trên GPIO18 khi không dùng MicroSD hoặc dời sang GPIO27) phát nhịp bíp ngắn theo đỉnh R hoặc cảnh báo khi nhịp vượt ngưỡng.")

    add_heading_3(doc, "4. Phần mềm hiển thị sóng thời gian thực plot_ecg_serial.py (Cấu hình Demo Lõi)")
    add_paragraph(doc, "Trên cấu hình Demo Lõi đang vận hành, toàn bộ dạng sóng thô, sóng sau khử nhiễu TinyML và đường chuẩn MIT-BIH (khi chạy Self-test) được truyền thẳng qua USB UART ở tốc độ 115200 baud lên máy tính và vẽ trực tiếp bằng script firmware/plot_ecg_serial.py với 4 cơ chế kỹ thuật chính:")
    add_bullet(doc, "Chống reset cứng ESP32 khi mở cổng Serial: Phần lớn bo DevKit dùng IC cầu USB-UART CP2102 hoặc CH340 mắc hai đường DTR/RTS vào mạch tự reset chân EN và GPIO0. Ngay trước khi gọi connection.open(), script ép connection.dtr = False và connection.rts = False, giúp người dùng mở đồ thị xem live mà không làm gián đoạn hoặc reset chip đang chạy.")
    add_bullet(doc, "Tách luồng đọc Serial và vẽ đồ thị bằng Queue không nghẽn: Luồng nền read_serial() đọc liên tục từng dòng qua connection.readline(), phân tách bằng hàm parse_row() (tự bỏ qua dòng log hoặc tiêu đề CSV) rồi đẩy vào queue.Queue(maxsize=4096). Nếu giao diện vẽ chậm khiến queue đầy, luồng tự xả mẫu cũ nhất để độ trễ hiển thị luôn bám sát thời gian thực.")
    add_bullet(doc, "Tự động phân biệt 2 định dạng CSV giữa RUN_MODE 1 và RUN_MODE 0: Với dữ liệu 2 cột (raw_value, denoised_value) ở chế độ Live Sensor, script tạo trục thời gian tăng đơn điệu theo chỉ số live_index / 360.0. Với dữ liệu 4 cột (sample_index, raw, denoised, ground_truth) ở chế độ Self-test, script phát hiện thời điểm sample_index quay về 0 (256 mẫu/chu kỳ) để cộng dồn trục X liên tục qua nhiều chu kỳ thử nghiệm.")
    add_bullet(doc, "Làm dịu log 'LEAD_OFF' và vẽ bằng GUI Timer 40 ms: Khi cảm biến hở điện cực gửi chuỗi 'LEAD_OFF', luồng đọc giữ bộ đếm time.monotonic() chỉ in thông báo lên terminal tối đa 2.0 giây/lần tránh làm ngập console, đồng thời timer đồ họa (interval = 40 ms ~ 25 FPS) rút dữ liệu từ queue và gọi figure.canvas.draw_idle() không khóa CPU.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 15", bold_prefix="")
    headers_eval_w15 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w15 = [
        ["Lập trình plot_ecg_serial.py đa luồng đọc UART và vẽ Matplotlib live", "Việt Anh, Công Tài", "100%"],
        ["Khử reset tự động từ cổng Serial (dtr=False, rts=False) & throttle 2s", "Việt Anh", "100%"],
        ["Thiết kế layout OLED 128x64 & giải thuật vẽ Bresenham (nhánh mở rộng)", "Công Tài, Minh Quân", "100%"],
        ["Thiết kế thuật toán dò đỉnh R ngưỡng động & moving average (nhánh mở rộng)", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w15, rows_eval_w15, col_widths=[3.0, 2.0, 1.8])
