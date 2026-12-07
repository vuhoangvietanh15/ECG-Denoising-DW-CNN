/*
 * ==============================================================================
 * DỰ ÁN: TRIỂN KHAI MÔ HÌNH DW-CNN KHỬ NHIỄU ECG XUỐNG ESP32 (TINYML)
 * ==============================================================================
 * File: esp32_ecg_dwcnn.ino
 * Mô hình: Deep Wavelet Convolutional Neural Network (Haar DWT/IDWT)
 * Kích thước: 512 mẫu (~1.42 giây @ 360 Hz), TFLite Float32 (~445 KB)
 * Tác giả: Tự động tối ưu hóa và xuất từ checkpoint nghiên cứu
 * 
 * HƯỚNG DẪN CÀI ĐẶT TRÊN ARDUINO IDE:
 * 1. Mở Arduino IDE -> File -> Preferences -> Thêm URL ESP32:
 *    https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
 * 2. Cài đặt Board: Tools -> Board -> Boards Manager -> Tìm "esp32" (cài bản 2.0.x hoặc 3.x)
 * 3. Cài đặt Thư viện: Sketch -> Include Library -> Manage Libraries -> Tìm "EloquentTinyML"
 *    HOẶC "TensorFlowLite_ESP32" (by Tanmoy Mukherjee)
 * 4. CẤU HÌNH BỘ NHỚ QUAN TRỌNG:
 *    Tools -> Board: Chọn "ESP32 Dev Module"
 *    Tools -> Partition Scheme: Chọn "Huge APP (3MB No OTA/1MB SPIFFS)"   <--- BẮT BUỘC!
 *    Tools -> Upload Speed: 921600 (hoặc 115200)
 * ==============================================================================
 */

#include <Arduino.h>
#include <TensorFlowLite_ESP32.h>
#include "model_data.h"          // Chứa model TFLite hiện tại (Float32, ~445 KB)
#include "sample_ecg_data.h"     // Chứa dữ liệu kiểm thử 512 điểm đối chứng

// Thư viện TensorFlow Lite for Microcontrollers
#include "tensorflow/lite/micro/all_ops_resolver.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/schema/schema_generated.h"

// ==========================================
// CẤU HÌNH PHẦN CỨNG & BỘ NHỚ
// ==========================================
#define ECG_ADC_PIN      34      // ADC1_CH6 nối chân OUTPUT của AD8232
#define LO_PLUS_PIN       2      // Chân LO+ của AD8232 (phát hiện tuột điện cực)
#define LO_MINUS_PIN      4      // Chân LO- của AD8232

// CHẾ ĐỘ HOẠT ĐỘNG:
// 0: SELF-TEST BENCHMARK (Chạy dữ liệu mẫu MIT-BIH có sẵn để kiểm tra tốc độ & vẽ đồ thị)
// 1: LIVE SENSOR MODE (Đọc cảm biến AD8232 thật từ ngực người)
#define RUN_MODE          0      

// Kích thước Tensor Arena trong SRAM (180 KB vừa vặn trong 320 KB SRAM của ESP32)
const int kTensorArenaSize = 180 * 1024;
uint8_t* tensor_arena = nullptr;

// Các con trỏ điều khiển của TFLite Micro
const tflite::Model* model = nullptr;
tflite::MicroInterpreter* interpreter = nullptr;
TfLiteTensor* input_tensor = nullptr;
TfLiteTensor* output_tensor = nullptr;

// Bộ đệm thu thập dữ liệu (Ring Buffer)
float raw_buffer[512];
int sample_count = 0;

bool write_model_input(int index, float value) {
    if (input_tensor->type == kTfLiteFloat32) {
        input_tensor->data.f[index] = value;
        return true;
    }

    if (input_tensor->type == kTfLiteInt8 && input_tensor->params.scale > 0.0f) {
        float quantized = value / input_tensor->params.scale + input_tensor->params.zero_point;
        if (quantized < -128.0f) quantized = -128.0f;
        if (quantized > 127.0f) quantized = 127.0f;
        input_tensor->data.int8[index] = (int8_t)roundf(quantized);
        return true;
    }

    return false;
}

bool read_model_output(int index, float* value) {
    if (output_tensor->type == kTfLiteFloat32) {
        *value = output_tensor->data.f[index];
        return true;
    }

    if (output_tensor->type == kTfLiteInt8 && output_tensor->params.scale > 0.0f) {
        *value = (output_tensor->data.int8[index] - output_tensor->params.zero_point) *
                 output_tensor->params.scale;
        return true;
    }

    return false;
}

void stop_on_model_contract_error(const char* message) {
    Serial.print("[LOI] ");
    Serial.println(message);
    while (true) {
        delay(1000);
    }
}

void setup() {
    Serial.begin(115200);
    delay(2000); // Chờ Serial khởi động

    Serial.println("\n=======================================================");
    Serial.println("  ESP32 DW-CNN ECG DENOISING TINYML SYSTEM INITIATING  ");
    Serial.println("=======================================================");
    
    // In thông tin bộ nhớ ESP32
    Serial.printf("[*] Tong Flash: %d KB\n", ESP.getFlashChipSize() / 1024);
    Serial.printf("[*] SRAM trong ban dau: %d KB\n", ESP.getFreeHeap() / 1024);

    // Cấp phát Tensor Arena trong SRAM
    tensor_arena = (uint8_t*)malloc(kTensorArenaSize);
    if (!tensor_arena) {
        Serial.println("[LOI] Khong the cap phat Tensor Arena trong SRAM!");
        while (1) delay(1000);
    }
    Serial.printf("[*] Da cap phat Tensor Arena: %d KB\n", kTensorArenaSize / 1024);
    Serial.printf("[*] SRAM trong con lai: %d KB\n", ESP.getFreeHeap() / 1024);

    // 1. Nạp mô hình từ bộ nhớ Flash (.rodata)
    model = tflite::GetModel(dw_cnn_512_int8_tflite);
    if (model->version() != TFLITE_SCHEMA_VERSION) {
        Serial.println("[LOI] Phien ban Schema TFLite khong tuong thich!");
        while (1) delay(1000);
    }
    Serial.println("[+] Nap Mo hinh TFLite thanh cong!");

    // 2. Dang ky toan tu TFLite
    static tflite::AllOpsResolver resolver;

    // 3. Khoi tao Interpreter
    static tflite::MicroInterpreter static_interpreter(
        model, resolver, tensor_arena, kTensorArenaSize, nullptr);
    interpreter = &static_interpreter;

    // 4. Cap phat cac tensor trong Arena
    TfLiteStatus allocate_status = interpreter->AllocateTensors();
    if (allocate_status != kTfLiteOk) {
        Serial.println("[LOI] AllocateTensors() that bai! Tensor Arena can tang kich thuoc.");
        while (1) delay(1000);
    }

    input_tensor = interpreter->input(0);
    output_tensor = interpreter->output(0);

        if (input_tensor->dims->size != 3 || input_tensor->dims->data[0] != 1 ||
                input_tensor->dims->data[1] != 512 || input_tensor->dims->data[2] != 1 ||
                output_tensor->dims->size != 3 || output_tensor->dims->data[0] != 1 ||
                output_tensor->dims->data[1] != 512 || output_tensor->dims->data[2] != 1) {
                stop_on_model_contract_error("Model phai co input/output shape [1, 512, 1].");
        }

        if (!((input_tensor->type == kTfLiteFloat32) ||
                    (input_tensor->type == kTfLiteInt8 && input_tensor->params.scale > 0.0f)) ||
                !((output_tensor->type == kTfLiteFloat32) ||
                    (output_tensor->type == kTfLiteInt8 && output_tensor->params.scale > 0.0f))) {
                stop_on_model_contract_error("Model chi duoc ho tro voi tensor Float32 hoac Int8 co scale hop le.");
        }

    Serial.printf("[+] Input Tensor Type: %d, Dims: [%d, %d, %d]\n",
                  input_tensor->type, input_tensor->dims->data[0],
                  input_tensor->dims->data[1], input_tensor->dims->data[2]);
    Serial.printf("[+] Output Tensor Type: %d, Dims: [%d, %d, %d]\n",
                  output_tensor->type, output_tensor->dims->data[0],
                  output_tensor->dims->data[1], output_tensor->dims->data[2]);

    Serial.println("[+] HE THONG DA SAN SANG SUY LUAN!");
    Serial.println("=======================================================\n");

    // Cấu hình chân phần cứng nếu chạy Live Sensor
    if (RUN_MODE == 1) {
        pinMode(LO_PLUS_PIN, INPUT);
        pinMode(LO_MINUS_PIN, INPUT);
        analogReadResolution(12);
        analogSetAttenuation(ADC_11db);
        Serial.println("[CHE DO] LIVE SENSOR (Doc tu chan AD8232)...");
    } else {
        Serial.println("[CHE DO] SELF-TEST BENCHMARK (Chay du lieu mau MIT-BIH)...");
    }
}

void loop() {
    if (RUN_MODE == 0) {
        // ==============================================================
        // CHE DO 0: SELF-TEST (Tu chay mau 512 diem doi chung de do dac)
        // ==============================================================
        Serial.println("\n--- DANG CHAY THU NGHIEM SUY LUAN TRUC TIEP TREN CHIP ---");

        // 1. Sao chép mẫu ECG nhiễu vào Input Tensor
        for (int i = 0; i < 512; i++) {
            if (!write_model_input(i, sample_noisy_ecg[i])) {
                stop_on_model_contract_error("Khong the ghi input tensor.");
            }
        }

        // 2. Đo thời gian suy luận (Inference Latency)
        uint32_t start_time = micros();
        TfLiteStatus invoke_status = interpreter->Invoke();
        uint32_t duration_us = micros() - start_time;

        if (invoke_status != kTfLiteOk) {
            Serial.println("[LOI] Invoke() that bai!");
            delay(3000);
            return;
        }

        float duration_ms = duration_us / 1000.0f;
        Serial.printf("[KET QUA] Thoi gian suy luan 512 mau: %.2f ms\n", duration_ms);
        Serial.printf("[KET QUA] Toc do xu ly: %.1f mau/giay (Vung tin hieu: 1422 ms)\n", 
                      (512.0f / (duration_ms / 1000.0f)));
        
        if (duration_ms < 1422.0f) {
            Serial.println("[+] KET LUAN: ESP32 HOAN TOAN DU KHA NANG XU LY REAL-TIME!");
        }

        // 3. In ket qua ra Serial Plotter (Dang: Raw, Denoised, Clean)
        Serial.println("\n>>> XUAT DU LIEU RA SERIAL PLOTTER (Raw, Denoised, Clean):");
        Serial.println("SampleIdx,Raw_Noisy,DW_CNN_Denoised,Ground_Truth");
        for (int i = 0; i < 512; i++) {
            float raw_val = sample_noisy_ecg[i];
            float denoised_val = 0.0f;
            if (!read_model_output(i, &denoised_val)) {
                stop_on_model_contract_error("Khong the doc output tensor.");
            }
            float clean_val = sample_clean_ecg[i];
            
            // In theo dinh dang de Serial Plotter ve 3 duong song
            Serial.printf("%d,%.4f,%.4f,%.4f\n", i, raw_val, denoised_val, clean_val);
            delay(5); // Delay nhỏ để Serial gửi kịp
        }

        Serial.println("--- KET THUC 1 CHU KY DEMO, LAP LAI SAU 5 GIAY ---");
        delay(5000);

    } else {
        // ==============================================================
        // CHE DO 1: LIVE SENSOR MODE (Doc AD8232 qua ADC)
        // ==============================================================
        if (digitalRead(LO_PLUS_PIN) == HIGH || digitalRead(LO_MINUS_PIN) == HIGH) {
            Serial.println("LEAD_OFF"); // Hở điện cực
            delay(100);
            return;
        }

        // Đọc ADC và chuyển thành điện áp mV
        int adc = analogRead(ECG_ADC_PIN);
        float mv = ((float)adc - 2048.0f) * (3.3f / 4095.0f);

        raw_buffer[sample_count++] = mv;

        // Khi gom đủ 512 mẫu (~1.42s), thực hiện suy luận khử nhiễu
        if (sample_count >= 512) {
            for (int i = 0; i < 512; i++) {
                if (!write_model_input(i, raw_buffer[i])) {
                    stop_on_model_contract_error("Khong the ghi input tensor.");
                }
            }

            interpreter->Invoke();

            // Xuất tín hiệu đã khử nhiễu ra Serial
            for (int i = 0; i < 512; i++) {
                float denoised_val = 0.0f;
                if (!read_model_output(i, &denoised_val)) {
                    stop_on_model_contract_error("Khong the doc output tensor.");
                }
                Serial.printf("%.4f,%.4f\n", raw_buffer[i], denoised_val);
            }

            sample_count = 0; // Reset buffer
        }

        delayMicroseconds(2777); // Lấy mẫu 360 Hz
    }
}
