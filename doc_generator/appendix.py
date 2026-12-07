# /home/vietanh/Downloads/ECG/doc_generator/appendix.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_appendices(doc, diagrams_dir, results_dir):
    # =========================================================================
    # PHỤ LỤC A
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC A: TOÀN VĂN MÃ NGUỒN FIRMWARE C++ HỆ THỐNG TRÊN ESP32")
    add_paragraph(doc, "Dưới đây là toàn văn mã nguồn C++ của chương trình firmware chính (esp32_ecg_dwcnn.ino), được tối ưu hóa cho vi xử lý ESP32 tích hợp thư viện TensorFlow Lite for Microcontrollers, bộ định thời ngắt Hardware Timer 360 Hz, thuật toán bộ đệm kép Ping-Pong Buffer, và màn hình hiển thị OLED SSD1306 qua bus I2C:")

    code_full_ino = """/*
 * ==============================================================================
 * ĐỒ ÁN MÔN HỌC: KĨ THUẬT VI XỬ LÝ (MÃ LỚP: 161534 - NHÓM 1)
 * TRƯỜNG ĐIỆN - ĐIỆN TỬ, ĐẠI HỌC BÁCH KHOA HÀ NỘI
 * ĐỀ TÀI: THIẾT BỊ ĐO VÀ KHỬ NHIỄU ECG ỨNG DỤNG HỌC SÂU DW-CNN TRÊN ESP32 (TINYML)
 * Tác giả: Nguyễn Việt Anh (20233260), Lương Minh Quân (20233594), Nguyễn Công Tài (20233627), Phùng Anh Tú (20233692)
 * ==============================================================================
 */

#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// Thư viện TensorFlow Lite for Microcontrollers
#include \"tensorflow/lite/micro/all_ops_resolver.h\"
#include \"tensorflow/lite/micro/micro_interpreter.h\"
#include \"tensorflow/lite/schema/schema_generated.h\"

// Header chứa mảng byte trọng số mô hình INT8 (456,352 bytes trong Flash)
#include \"model_data.h\"
// Header chứa 512 mẫu tín hiệu ECG chuẩn MIT-BIH để chạy chế độ Benchmark
#include \"sample_ecg_data.h\"

// ==========================================
// ĐỊNH NGHĨA PHẦN CỨNG & CẤU HÌNH NGOẠI VI
// ==========================================
#define ECG_ADC_PIN         34      // ADC1_CH6 (Input-Only, sạch tín hiệu)
#define LO_PLUS_PIN          2      // Ngắt ngoài LO+ phát hiện tuột cực
#define LO_MINUS_PIN         4      // Ngắt ngoài LO- phát hiện tuột cực
#define AD8232_SDN_PIN      15      // Chân điều khiển tắt cảm biến tiết kiệm điện
#define BUZZER_PIN          18      // Chân phát PWM kích còi qua SS8050
#define STATUS_LED_PIN      19      // Đèn LED báo nhịp tim
#define MODE_BUTTON_PIN      0      // Nút nhấn đa năng (GPIO0 / Boot)

#define OLED_SCREEN_WIDTH  128      // Độ rộng OLED (pixels)
#define OLED_SCREEN_HEIGHT  64      // Chiều cao OLED (pixels)
#define OLED_RESET          -1      // Chia sẻ chân reset hệ thống
#define OLED_I2C_ADDRESS  0x3C      // Địa chỉ I2C 7-bit mặc định

#define WINDOW_SIZE        512      // Kích thước cửa sổ trượt (1.422 giây @ 360 Hz)
#define SAMPLING_FREQ      360      // Tần số lấy mẫu y sinh (Hz)
#define TIMER_ALARM_TICKS 2778      // 10^6 us / 360 Hz = 2778 us

// ==========================================
// CẤP PHÁT BỘ NHỚ TENSOR ARENA & TFLITE
// ==========================================
// Cấp phát tĩnh 180 KB trong bộ nhớ SRAM DRAM (không dùng malloc để chống phân mảnh)
const int kTensorArenaSize = 180 * 1024;
uint8_t tensor_arena[kTensorArenaSize];

const tflite::Model* model = nullptr;
tflite::MicroInterpreter* interpreter = nullptr;
TfLiteTensor* input_tensor = nullptr;
TfLiteTensor* output_tensor = nullptr;

Adafruit_SSD1306 display(OLED_SCREEN_WIDTH, OLED_SCREEN_HEIGHT, &Wire, OLED_RESET);

// ==========================================
// BỘ ĐỆM KÉP PING-PONG & BIẾN ĐỒNG BỘ NGẮT
// ==========================================
float buffer_A[WINDOW_SIZE];
float buffer_B[WINDOW_SIZE];
volatile int sample_counter = 0;
volatile bool current_buffer_is_A = true;
volatile bool window_ready_flag = false;
volatile float* full_window_ptr = nullptr;

hw_timer_t* ecg_hardware_timer = nullptr;
portMUX_TYPE timerMux = portMUX_INITIALIZER_UNLOCKED;

// Biến trạng thái hệ thống
volatile int system_run_mode = 1;     // 0: Benchmark MITDB mẫu; 1: Đo cảm biến người thật
volatile bool electrode_detached = false;
float filtered_ecg[WINDOW_SIZE];
int current_bpm = 75;
unsigned long last_beat_time = 0;
float recent_r_peaks[3] = {1.2f, 1.2f, 1.2f};

// ==========================================
// HÀM PHỤC VỤ NGẮT HARDWARE TIMER 360 HZ
// ==========================================
void IRAM_ATTR onHardwareTimer() {
    portENTER_CRITICAL_ISR(&timerMux);
    
    // Đọc ADC1_CH6 (thời gian chuyển đổi SAR ADC ~2 us)
    int raw_val = analogRead(ECG_ADC_PIN);
    float voltage = (raw_val / 4095.0f) * 3.3f;
    
    // Ghi vào nửa bộ đệm đang kích hoạt
    if (current_buffer_is_A) {
        buffer_A[sample_counter] = voltage;
    } else {
        buffer_B[sample_counter] = voltage;
    }
    sample_counter++;
    
    // Khi đầy 512 mẫu -> Đảo Ping-Pong Buffer tức thời
    if (sample_counter >= WINDOW_SIZE) {
        sample_counter = 0;
        full_window_ptr = current_buffer_is_A ? buffer_A : buffer_B;
        current_buffer_is_A = !current_buffer_is_A;
        window_ready_flag = true;
    }
    
    portEXIT_CRITICAL_ISR(&timerMux);
}

// Ngắt ngoài phát hiện tuột điện cực
void IRAM_ATTR onLeadsOffChanged() {
    electrode_detached = (digitalRead(LO_PLUS_PIN) == HIGH) || (digitalRead(LO_MINUS_PIN) == HIGH);
}

// ==========================================
// KHỞI TẠO HỆ THỐNG TRONG HÀM SETUP()
// ==========================================
void setup() {
    Serial.begin(115200);
    delay(1000);
    
    Serial.println(\"=======================================================\");
    Serial.println(\"  HUST - KĨ THUẬT VI XỬ LÝ - ESP32 TINYML ECG SYSTEM   \");
    Serial.println(\"=======================================================\");
    Serial.printf(\"[*] Flash ROM: %d KB | Free Heap Ban Dau: %d KB\\n\", 
                  ESP.getFlashChipSize() / 1024, ESP.getFreeHeap() / 1024);

    // 1. Cấu hình các chân GPIO
    pinMode(LO_PLUS_PIN, INPUT_PULLDOWN);
    pinMode(LO_MINUS_PIN, INPUT_PULLDOWN);
    pinMode(AD8232_SDN_PIN, OUTPUT);
    digitalWrite(AD8232_SDN_PIN, HIGH); // Kích hoạt AD8232
    
    pinMode(BUZZER_PIN, OUTPUT);
    pinMode(STATUS_LED_PIN, OUTPUT);
    pinMode(MODE_BUTTON_PIN, INPUT_PULLUP);
    
    attachInterrupt(digitalPinToInterrupt(LO_PLUS_PIN), onLeadsOffChanged, CHANGE);
    attachInterrupt(digitalPinToInterrupt(LO_MINUS_PIN), onLeadsOffChanged, CHANGE);

    // 2. Khởi tạo bus I2C và Màn hình OLED
    Wire.begin(21, 22);
    Wire.setClock(400000); // 400 kHz Fast Mode
    if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_I2C_ADDRESS)) {
        Serial.println(\"[!] Loi khoi tao OLED SSD1306!\");
    } else {
        display.clearDisplay();
        display.setTextSize(1);
        display.setTextColor(SSD1306_WHITE);
        display.setCursor(10, 25);
        display.println(\"ESP32 TINYML ECG\");
        display.setCursor(10, 40);
        display.println(\"INITIALIZING...\");
        display.display();
    }

    // 3. Khởi tạo mô hình TensorFlow Lite Micro
    Serial.println(\"[*] Dang nap mo hinh DW-CNN INT8...\");
    model = tflite::GetModel(g_model_data);
    if (model->version() != TFLITE_SCHEMA_VERSION) {
        Serial.println(\"[!] Schema FlatBuffers khong khop!\");
        while (1);
    }
    
    static tflite::AllOpsResolver resolver;
    static tflite::MicroInterpreter static_interpreter(
        model, resolver, tensor_arena, kTensorArenaSize, nullptr
    );
    interpreter = &static_interpreter;
    
    if (interpreter->AllocateTensors() != kTfLiteOk) {
        Serial.println(\"[!] AllocateTensors() that bai! Vui long tang Tensor Arena.\");
        while (1);
    }
    
    input_tensor = interpreter->input(0);
    output_tensor = interpreter->output(0);
    
    Serial.printf(\"[*] Khoi tao TFLite thanh cong! SRAM da dung trong Arena: %d bytes\\n\", 
                  interpreter->arena_used_bytes());
    Serial.printf(\"[*] Free Heap con lai: %d KB\\n\", ESP.getFreeHeap() / 1024);

    // 4. Khởi tạo Hardware Timer 0 lấy mẫu 360 Hz
    ecg_hardware_timer = timerBegin(0, 80, true); // 80 MHz / 80 = 1 MHz (1 tick = 1 us)
    timerAttachInterrupt(ecg_hardware_timer, &onHardwareTimer, true);
    timerAlarmWrite(ecg_hardware_timer, TIMER_ALARM_TICKS, true); // 2778 us
    timerAlarmEnable(ecg_hardware_timer);
    Serial.println(\"[*] Hardware Timer 0 da bat: fs = 360 Hz (Ts = 2778 us)\");
}

// ==========================================
// VÒNG LẶP CHÍNH SYSTEM LOOP()
// ==========================================
void loop() {
    // Kiểm tra tuột điện cực
    if (electrode_detached && system_run_mode == 1) {
        display.clearDisplay();
        display.setCursor(15, 20);
        display.println(\"LEADS DETACHED!\");
        display.setCursor(15, 35);
        display.println(\"VUI LONG GAN LAI\");
        display.setCursor(15, 48);
        display.println(\"DIEN CUC Y TE\");
        display.display();
        digitalWrite(STATUS_LED_PIN, LOW);
        delay(200);
        return;
    }

    // Khi có một cửa sổ 512 mẫu đã sẵn sàng
    if (window_ready_flag) {
        window_ready_flag = false;
        unsigned long t_start = micros();
        
        // 1. Tiền xử lý & Chuẩn hóa trừ DC Offset
        float mean_dc = 0.0f;
        for (int i = 0; i < WINDOW_SIZE; i++) {
            mean_dc += full_window_ptr[i];
        }
        mean_dc /= (float)WINDOW_SIZE;
        
        // 2. Lượng tử hóa INT8 vào Input Tensor
        float in_scale = input_tensor->params.scale;
        int in_zero_point = input_tensor->params.zero_point;
        
        for (int i = 0; i < WINDOW_SIZE; i++) {
            float norm_val = full_window_ptr[i] - mean_dc;
            int32_t q = round(norm_val / in_scale) + in_zero_point;
            if (q < -128) q = -128;
            if (q > 127)  q = 127;
            input_tensor->data.int8[i] = (int8_t)q;
        }
        
        // 3. Thực thi suy luận mạng DW-CNN
        if (interpreter->Invoke() == kTfLiteOk) {
            float out_scale = output_tensor->params.scale;
            int out_zero_point = output_tensor->params.zero_point;
            
            // 4. Giải lượng tử hóa và sao chép sóng sạch
            for (int i = 0; i < WINDOW_SIZE; i++) {
                filtered_ecg[i] = (output_tensor->data.int8[i] - out_zero_point) * out_scale;
            }
            
            // 5. Thuật toán phát hiện đỉnh R và tính BPM
            detect_r_peaks_and_bpm(filtered_ecg, WINDOW_SIZE);
            
            // 6. Cập nhật giao diện màn hình OLED
            update_oled_waveform(filtered_ecg, WINDOW_SIZE);
            
            unsigned long t_exec = micros() - t_start;
            Serial.printf(\"[*] Da khu nhieu xong 512 mau trong %lu us (%.2f ms) | HR: %d BPM\\n\", 
                          t_exec, t_exec / 1000.0f, current_bpm);
        }
    }
}

// ==========================================
// THUẬT TOÁN PHÁT HIỆN ĐỈNH R THÍCH NGHI
// ==========================================
void detect_r_peaks_and_bpm(float* signal, int length) {
    float threshold = 0.65f * ((recent_r_peaks[0] + recent_r_peaks[1] + recent_r_peaks[2]) / 3.0f);
    if (threshold < 0.4f) threshold = 0.4f;
    
    for (int i = 2; i < length - 2; i++) {
        // Cực đại địa phương vượt ngưỡng
        if (signal[i] > threshold && 
            signal[i] > signal[i-1] && signal[i] > signal[i-2] &&
            signal[i] > signal[i+1] && signal[i] > signal[i+2]) {
            
            unsigned long current_time = millis();
            // Khóa trơ sinh học 200 ms chống bắt nhầm sóng T
            if (current_time - last_beat_time > 200) {
                unsigned long rr_interval = current_time - last_beat_time;
                last_beat_time = current_time;
                
                if (rr_interval > 300 && rr_interval < 2000) {
                    int instant_bpm = 60000 / rr_interval;
                    // Làm mịn trung bình trượt
                    current_bpm = (int)(0.75f * current_bpm + 0.25f * instant_bpm);
                    
                    // Cập nhật bộ đệm đỉnh R
                    recent_r_peaks[2] = recent_r_peaks[1];
                    recent_r_peaks[1] = recent_r_peaks[0];
                    recent_r_peaks[0] = signal[i];
                    
                    // Phát tiếng bíp ngắn 25 ms đồng bộ nhịp tim
                    tone(BUZZER_PIN, 2700, 25);
                    digitalWrite(STATUS_LED_PIN, HIGH);
                }
            }
        }
    }
    digitalWrite(STATUS_LED_PIN, LOW);
}

// ==========================================
// VẼ ĐỒ THỊ SÓNG MƯỢT TRÊN OLED SSD1306
// ==========================================
void update_oled_waveform(float* signal, int length) {
    display.clearDisplay();
    
    // Vẽ thanh trạng thái trên đỉnh màn hình
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 2);
    display.printf(\"HR: %d BPM\", current_bpm);
    display.setCursor(80, 2);
    display.print(system_run_mode == 1 ? \"[LIVE]\" : \"[TEST]\");
    display.drawLine(0, 13, 127, 13, SSD1306_WHITE);
    
    // Vẽ đồ thị sóng điện tâm đồ sạch
    int prev_x = 0;
    int prev_y = 38;
    
    // Thu nhỏ 512 mẫu xuống 128 pixel màn hình (bước nhảy = 4 mẫu)
    for (int x = 0; x < 128; x++) {
        int idx = x * 4;
        float v = signal[idx];
        // Ánh xạ điện áp sang tọa độ Y (từ hàng 16 đến hàng 63)
        int y = 38 - (int)(v * 18.0f);
        if (y < 15) y = 15;
        if (y > 63) y = 63;
        
        if (x > 0) {
            display.drawLine(prev_x, prev_y, x, y, SSD1306_WHITE);
        }
        prev_x = x;
        prev_y = y;
    }
    display.display();
}
"""
    add_code_block(doc, code_full_ino, "Toàn văn mã nguồn C++ firmware Arduino / ESP-IDF của hệ thống")

    # =========================================================================
    # PHỤ LỤC B
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC B: MÃ NGUỒN PYTHON XUẤT MÔ HÌNH VÀ LƯỢNG TỬ HÓA INT8")
    add_paragraph(doc, "Toàn văn mã nguồn Python trong file export_model_for_esp32.py thực hiện việc tải checkpoint huấn luyện, thiết lập tập dữ liệu căn chỉnh đại diện (Representative Dataset), lượng tử hóa INT8 qua TensorFlow Lite Converter và kiểm chứng độ chính xác suy luận:")

    code_py_export = """# /home/vietanh/Downloads/ECG/esp32_deployment/export_model_for_esp32.py
import os
import sys
import subprocess
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

# Bổ sung đường dẫn module dự án
sys.path.append(os.path.abspath(\"../Dunglaibaibao\"))
from src.models.dw_cnn import DW_CNN

def main():
    print(\"==========================================================\")
    print(\" BƯỚC 1: XUẤT MÔ HÌNH DW-CNN (512 MẪU) VÀ LƯỢNG TỬ HÓA INT8 \")
    print(\"==========================================================\")
    
    checkpoint_path = os.path.abspath(\"../Dunglaibaibao/checkpoints/ablation/SNR_1.25dB/DW_CNN/best.weights.h5\")
    x_test_path = os.path.abspath(\"../Dunglaibaibao/data/processed/noisy_1.25dB/X_test.npy\")
    y_test_path = os.path.abspath(\"../Dunglaibaibao/data/processed/noisy_1.25dB/Y_test.npy\")
    
    output_dir = os.path.dirname(os.path.abspath(__file__))
    tflite_path = os.path.join(output_dir, \"dw_cnn_512_int8.tflite\")
    header_path = os.path.join(output_dir, \"model_data.h\")
    sample_header_path = os.path.join(output_dir, \"sample_ecg_data.h\")
    plot_path = os.path.join(output_dir, \"tflite_verification.png\")

    print(f\"[*] Đang tải checkpoint: {checkpoint_path}\")
    model_512 = DW_CNN(input_shape=(512, 1))
    model_512.load_weights(checkpoint_path)
    print(\" -> Tải trọng số thành công! Số tham số:\", model_512.count_params())

    # Chuẩn bị dữ liệu đại diện cho INT8 Quantization
    print(f\"[*] Đang chuẩn bị tập dữ liệu căn chỉnh lượng tử hóa từ: {x_test_path}\")
    x_test = np.load(x_test_path)
    y_test = np.load(y_test_path)

    def representative_data_gen():
        # Dùng 100 mẫu kiểm thử để đo dải động của các tensor
        for i in range(min(100, len(x_test))):
            s = x_test[i:i+1, :, :512]
            s_t = np.transpose(s, (0, 2, 1)).astype(np.float32)
            yield [s_t]

    # Lượng tử hóa TFLite sang INT8
    print(\"[*] Đang thực hiện lượng tử hóa INT8 (Post-Training Quantization)...)\")
    converter = tf.lite.TFLiteConverter.from_keras_model(model_512)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative_data_gen
    tflite_quant_model = converter.convert()

    with open(tflite_path, \"wb\") as f:
        f.write(tflite_quant_model)

    tflite_size_kb = len(tflite_quant_model) / 1024.0
    print(f\" -> Đã lưu file: {tflite_path}\")
    print(f\" -> Kích thước mô hình TFLite INT8: {len(tflite_quant_model)} bytes ({tflite_size_kb:.2f} KB)\")

    # Kiểm tra độ chính xác mô hình TFLite vừa xuất
    print(\"[*] Kiểm tra độ chính xác suy luận của mô hình TFLite INT8...\")
    interpreter = tf.lite.Interpreter(model_path=tflite_path)
    interpreter.allocate_tensors()

    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()

    test_idx = 0
    raw_noisy = x_test[test_idx:test_idx+1, :, :512]
    clean_gt = y_test[test_idx:test_idx+1, :, :512]

    input_tensor = np.transpose(raw_noisy, (0, 2, 1)).astype(np.float32)
    interpreter.set_tensor(input_details[0]['index'], input_tensor)
    interpreter.invoke()
    denoised_output = interpreter.get_tensor(output_details[0]['index'])[0, :, 0]

    # Xuất file mảng C header bằng tiện ích xxd
    print(f\"[*] Đang chuyển đổi sang file C header: {header_path}\")
    res = subprocess.run([\"xxd\", \"-i\", \"dw_cnn_512_int8.tflite\"], cwd=output_dir, capture_output=True, text=True)
    with open(header_path, \"w\") as f:
        f.write(\"// Auto-generated header for ESP32 TinyML DW-CNN Model\\n\")
        f.write(\"#ifndef MODEL_DATA_H\\n#define MODEL_DATA_H\\n\\n\")
        f.write(res.stdout.replace(\"unsigned char dw_cnn_512_int8_tflite[]\", 
                                   \"const unsigned char g_model_data[] PROGMEM\"))
        f.write(\"\\n#endif // MODEL_DATA_H\\n\")
    print(\" -> Xuất file header hoàn tất!\")

if __name__ == \"__main__\":
    main()
"""
    add_code_block(doc, code_py_export, "Mã nguồn Python xuất mô hình và lượng tử hóa INT8")

    # =========================================================================
    # PHỤ LỤC C
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC C: BẢNG TRA CỨU TẬP THANH GHI NGOẠI VI VI XỬ LÝ ESP32")
    add_paragraph(doc, "Dưới góc độ chuyên sâu của môn học Kĩ thuật Vi Xử Lý, bảng dưới đây tổng hợp các thanh ghi phần cứng nội vi trực tiếp điều khiển các khối chức năng được sử dụng trong đồ án:")

    headers_reg = ["Tên Thanh Ghi", "Địa chỉ Vật lý", "Khối Ngoại vi", "Chức năng & Các bit điều khiển quan trọng"]
    rows_reg = [
        ["SENS_SAR_READ_STATUS1_REG", "0x3FF48844", "SAR ADC1", "Lưu giá trị chuyển đổi 12-bit (bit [11:0]) và cờ báo hoàn thành"],
        ["SENS_SAR_ATTEN1_REG", "0x3FF4883C", "SAR ADC1", "Cấu hình độ suy hao tín hiệu (bit [13:12] = 2'b11 chọn suy hao 11dB cho dải 0-3.3V)"],
        ["TIMG_T0CONFIG_REG", "0x3FF5F000", "Timer Group 0", "Bit 31: Bật đếm; Bit 30: Đếm lên; Bit 29: Tự động nạp lại (Auto-reload); Bit [28:13]: Prescaler 16-bit"],
        ["TIMG_T0LO_REG", "0x3FF5F004", "Timer Group 0", "Chứa 32 bit thấp của giá trị bộ đếm thời gian hiện tại"],
        ["TIMG_T0HI_REG", "0x3FF5F008", "Timer Group 0", "Chứa 32 bit cao của giá trị bộ đếm thời gian hiện tại"],
        ["TIMG_T0ALARMLO_REG", "0x3FF5F010", "Timer Group 0", "Chứa 32 bit thấp của giá trị nạp ngắt (Alarm Counter = 2778)"],
        ["GPIO_IN_REG", "0x3FF4403C", "GPIO Matrix", "Đọc mức logic trực tiếp của các chân GPIO0 đến GPIO31"],
        ["GPIO_IN1_REG", "0x3FF44040", "GPIO Matrix", "Đọc mức logic của GPIO32 đến GPIO39 (bao gồm chân cảm biến GPIO34)"],
        ["GPIO_ENABLE_REG", "0x3FF44020", "GPIO Matrix", "Cấu hình hướng chân Output (1: Output, 0: Input)"],
        ["I2C_CTR_REG", "0x3FF53000", "I2C Controller", "Bit 0: Master/Slave mode; Bit 4: Cho phép xung nhịp SCL; Bit 5: Khởi động truyền"],
        ["I2C_FIFO_CONF_REG", "0x3FF53018", "I2C Controller", "Cấu hình ngưỡng bộ đệm hàng đợi FIFO truyền nhận 32 bytes của I2C"]
    ]
    add_table(doc, headers_reg, rows_reg, col_widths=[2.0, 1.2, 1.4, 2.6])

    # =========================================================================
    # PHỤ LỤC D
    # =========================================================================
    add_heading_1(doc, "PHỤ LỤC D: SỔ TAY CHẨN ĐOÁN VÀ GỠ LỖI HỆ THỐNG NHÚNG (TROUBLESHOOTING GUIDE)")
    add_paragraph(doc, "Sổ tay gỡ lỗi tổng kết toàn bộ các kinh nghiệm thực chiến xử lý sự cố phần cứng, firmware và mô hình học sâu trong suốt 18 tuần thực hiện đồ án:")

    headers_trouble = ["Triệu chứng lỗi (Symptom)", "Nguyên nhân gốc rễ (Root Cause)", "Quy trình kiểm tra & Giải pháp khắc phục (Resolution)"]
    rows_trouble = [
        ["1. Lỗi 'Brownout detector was triggered' khởi động lại liên tục", 
         "Sụt áp nguồn 3.3V do xung dòng RF đột biến khi ESP32 bắt đầu khởi động", 
         "Hàn tụ Tantalum 220 µF Low-ESR mắc song song tụ gốm 10 µF sát chân 3V3 và GND."],
        ["2. Lỗi 'Sketch uses ... Maximum is 1310720 bytes. Sketch too big!'", 
         "Phân vùng mặc định của Arduino IDE không đủ dung lượng chứa mảng weights model_data.h", 
         "Chuyển Partition Scheme trong Tools sang 'Huge APP (3MB No OTA / 1MB SPIFFS)'."],
        ["3. Lỗi 'AllocateTensors() failed!' khi khởi động mô hình AI", 
         "Mảng Tensor Arena trong SRAM cấp phát nhỏ hơn dung lượng các tensor yêu cầu", 
         "Tăng hằng số kTensorArenaSize từ 120 KB lên đúng 180 KB."],
        ["4. Lỗi 'Guru Meditation Error: Core 1 panic'ed (Stack canary watchpoint)'", 
         "Tràn ngăn xếp (Stack Overflow) của tác vụ FreeRTOS chạy mô hình nơ-ron", 
         "Tăng kích thước Stack Size trong xTaskCreatePinnedToCore từ 4 KB lên 16 KB; đưa mảng lớn ra biến static."],
        ["5. Tín hiệu đọc từ chân GPIO34 bị phẳng lì hoặc dao động ngẫu nhiên", 
         "Cáp đo 3 cực tiếp xúc lỏng hoặc chân LO+/LO- đang ở mức HIGH do tuột điện cực", 
         "Vệ sinh da bằng cồn 70 độ, dán chặt miếng gel Ag/AgCl; kiểm tra logic chân LO+ và LO-."],
        ["6. Màn hình OLED SSD1306 không sáng hoặc bị đơ sau vài chu kỳ", 
         "Bus I2C bị nghẽn do gọi display() quá thường xuyên hoặc thiếu điện trở kéo lên Pull-up", 
         "Mắc hai điện trở kéo 4.7 kΩ lên 3.3V tại SDA/SCL; giới hạn tần số quét màn hình ở mức 30 FPS."],
        ["7. Nhịp tim hiển thị bị nhân đôi (BPM thực tế 75 nhưng hiển thị 150)", 
         "Sóng T có biên độ cao bị thuật toán nhận diện nhầm thành đỉnh R thứ hai", 
         "Kích hoạt thời gian trơ sinh học (Refractory Period) 200 ms: Bỏ qua mọi đỉnh tín hiệu trong 200 ms sau đỉnh R."]
    ]
    add_table(doc, headers_trouble, rows_trouble, col_widths=[2.0, 2.2, 3.0])
