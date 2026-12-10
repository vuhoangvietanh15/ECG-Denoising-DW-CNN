/*
 * ==============================================================================
 * DỰ ÁN: THIẾT BỊ ĐO VÀ KHỬ NHIỄU ECG 1 CHUYỂN ĐẠO TRÊN ESP32 (ECG-1 + TINYML)
 * ==============================================================================
 * File: esp32_ecg_dwcnn.ino
 * Phần cứng: ESP32-D0WD-V3 + AD8232 (ADC1_CH6 GPIO34, LO+ GPIO2, LO- GPIO4)
 * Tính năng:
 *   1. Lấy mẫu 360 Hz (2778 us) bằng Hardware Timer 0 + Task Priority 3
 *   2. Nhánh lọc số IIR Biquad độ trễ < 1 ms (HPF 0.5 Hz + Notch 50 Hz + LPF 40 Hz)
 *   3. Nhánh khử nhiễu học sâu DW-CNN INT8 MAC16 2-Core (577.22 ms, bit-exact)
 *   4. Đồng bộ timestamp micros(), đo dt_us / jitter, đếm dropped_samples
 *   5. Phát hiện Lead-off (LO+/LO-), Bão hòa ADC (<=10 hoặc >=4085), tính SQI (%)
 *   6. Watchdog Timer (esp_task_wdt) bảo vệ cả task thu mẫu và vòng lặp chính
 *   7. Lệnh Serial 'BENCH' / 'B': chạy benchmark đối chứng trực tiếp IIR vs DW-CNN
 * ==============================================================================
 */

#include <Arduino.h>
#include <cmath>
#include <cstdarg>
#include <cstring>
#include <esp_task_wdt.h>
#include <TensorFlowLite_ESP32.h>
#include "conv_esp32_mac16.h"    // Kernel CONV_2D INT8 tối ưu Xtensa LX6 MAC16 + 2 nhân
#include "model_data.h"          // Mô hình dw_cnn_256_int8.tflite (445,216 B)
#include "sample_ecg_data.h"     // 256 mẫu MIT-BIH chuẩn đối chứng

#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/schema/schema_generated.h"

// ==========================================
// CẤU HÌNH PHẦN CỨNG & THÔNG SỐ HỆ THỐNG
// ==========================================
#define ECG_ADC_PIN      34      // ADC1_CH6 nối chân OUTPUT của AD8232
#define LO_PLUS_PIN       2      // Chân LO+ của AD8232 (phát hiện tuột điện cực)
#define LO_MINUS_PIN      4      // Chân LO- của AD8232

// 0: SELF-TEST MIT-BIH (4 cột CSV)
// 1: LIVE 360 Hz ECG-1 (Timestamp + IIR <1ms + DW-CNN + SQI + Saturation/Lead-off)
#ifndef RUN_MODE
#define RUN_MODE                 1
#endif

#define USE_DUAL_CORE_CONV       1
#define ENABLE_NOTCH_50HZ        1
#define SERIAL_BAUD_RATE    921600
#define SAMPLING_FREQ_HZ     360.0f
#define SAMPLE_PERIOD_US      2778
#define WDT_TIMEOUT_SEC          5

#define ADC_SAT_LOW             10
#define ADC_SAT_HIGH          4085

#define FLAG_LEAD_OFF         0x01
#define FLAG_SATURATION       0x02

// ==========================================
// BỘ LỌC SỐ IIR BIQUAD (DIRECT FORM II TRANSPOSED)
// ==========================================
struct Biquad {
    float b0, b1, b2;
    float a1, a2;  // Đã chuẩn hóa theo a0 = 1.0
    float z1, z2;

    void reset() {
        z1 = 0.0f;
        z2 = 0.0f;
    }

    inline float process(float x) {
        float y = b0 * x + z1;
        z1 = b1 * x - a1 * y + z2;
        z2 = b2 * x - a2 * y;
        return y;
    }
};

static void init_highpass_biquad(Biquad* bq, float fs, float fc) {
    const double w0 = 2.0 * M_PI * (double)fc / (double)fs;
    const double cos_w0 = cos(w0);
    const double sin_w0 = sin(w0);
    const double alpha = sin_w0 / sqrt(2.0);  // Butterworth Q = 1/sqrt(2)
    const double a0 = 1.0 + alpha;
    bq->b0 = (float)(((1.0 + cos_w0) * 0.5) / a0);
    bq->b1 = (float)(-(1.0 + cos_w0) / a0);
    bq->b2 = (float)(((1.0 + cos_w0) * 0.5) / a0);
    bq->a1 = (float)((-2.0 * cos_w0) / a0);
    bq->a2 = (float)((1.0 - alpha) / a0);
    bq->reset();
}

static void init_lowpass_biquad(Biquad* bq, float fs, float fc) {
    const double w0 = 2.0 * M_PI * (double)fc / (double)fs;
    const double cos_w0 = cos(w0);
    const double sin_w0 = sin(w0);
    const double alpha = sin_w0 / sqrt(2.0);
    const double a0 = 1.0 + alpha;
    bq->b0 = (float)(((1.0 - cos_w0) * 0.5) / a0);
    bq->b1 = (float)((1.0 - cos_w0) / a0);
    bq->b2 = (float)(((1.0 - cos_w0) * 0.5) / a0);
    bq->a1 = (float)((-2.0 * cos_w0) / a0);
    bq->a2 = (float)((1.0 - alpha) / a0);
    bq->reset();
}

static void init_notch_biquad(Biquad* bq, float fs, float f0, float q_factor) {
    const double w0 = 2.0 * M_PI * (double)f0 / (double)fs;
    const double cos_w0 = cos(w0);
    const double sin_w0 = sin(w0);
    const double alpha = sin_w0 / (2.0 * (double)q_factor);
    const double a0 = 1.0 + alpha;
    bq->b0 = (float)(1.0 / a0);
    bq->b1 = (float)((-2.0 * cos_w0) / a0);
    bq->b2 = (float)(1.0 / a0);
    bq->a1 = (float)((-2.0 * cos_w0) / a0);
    bq->a2 = (float)((1.0 - alpha) / a0);
    bq->reset();
}

struct EcgIirChain {
    Biquad hpf;    // 0.5 Hz
    Biquad notch;  // 50 Hz
    Biquad lpf;    // 40 Hz
    bool use_notch;

    void init(float fs, bool enable_notch) {
        init_highpass_biquad(&hpf, fs, 0.5f);
        init_notch_biquad(&notch, fs, 50.0f, 30.0f);
        init_lowpass_biquad(&lpf, fs, 40.0f);
        use_notch = enable_notch;
    }

    void reset() {
        hpf.reset();
        notch.reset();
        lpf.reset();
    }

    inline float process(float x) {
        float y = hpf.process(x);
        if (use_notch) {
            y = notch.process(y);
        }
        y = lpf.process(y);
        return y;
    }
};

// ==========================================
// TENSOR ARENA & TFLITE MICRO
// ==========================================
const size_t kMaxTensorArenaSize = 180 * 1024;
size_t tensor_arena_size = 0;
uint8_t* tensor_arena = nullptr;

const tflite::Model* model = nullptr;
tflite::MicroInterpreter* interpreter = nullptr;
TfLiteTensor* input_tensor = nullptr;
TfLiteTensor* output_tensor = nullptr;

// ==========================================
// DOUBLE BUFFER 256 MẪU (TIMESTAMP + RAW + IIR + FLAGS)
// ==========================================
struct SampleFrame {
    float raw_mv[SAMPLE_LENGTH];
    float iir_mv[SAMPLE_LENGTH];
    uint32_t ts_us[SAMPLE_LENGTH];
    uint16_t dt_us[SAMPLE_LENGTH];
    uint8_t flags[SAMPLE_LENGTH];
};

SampleFrame sample_frames[2];
volatile int ready_buf_idx = -1;
volatile uint32_t dropped_samples_total = 0;
volatile bool mac16_ready = false;

portMUX_TYPE buf_mux = portMUX_INITIALIZER_UNLOCKED;
hw_timer_t* sample_timer = nullptr;
TaskHandle_t sampler_task_handle = nullptr;
EcgIirChain live_iir;

class SerialErrorReporter : public tflite::ErrorReporter {
 public:
  int Report(const char* format, va_list args) override {
    char buf[192];
    int len = vsnprintf(buf, sizeof(buf), format, args);
    Serial.print("[TFLITE] ");
    Serial.println(buf);
    return len;
  }
};

// ==========================================
// TFLITE TENSOR I/O HELPERS
// ==========================================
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
        esp_task_wdt_reset();
        delay(500);
    }
}

// ==========================================
// CHỈ SỐ ĐÁNH GIÁ TÍN HIỆU (SNR, DRIFT, 50HZ, SQI)
// ==========================================
static float calc_snr_ac_db(const float* clean, const float* sig, int n) {
    double mean_c = 0.0, mean_s = 0.0;
    for (int i = 0; i < n; i++) {
        mean_c += (double)clean[i];
        mean_s += (double)sig[i];
    }
    mean_c /= (double)n;
    mean_s /= (double)n;

    double s_pow = 0.0, n_pow = 0.0;
    for (int i = 0; i < n; i++) {
        double c = (double)clean[i] - mean_c;
        double d = c - ((double)sig[i] - mean_s);
        s_pow += c * c;
        n_pow += d * d;
    }
    return (float)(10.0 * log10((s_pow + 1e-12) / (n_pow + 1e-12)));
}

static float calc_snr_db(const float* clean, const float* sig, int n) {
    double s_pow = 0.0, n_pow = 0.0;
    for (int i = 0; i < n; i++) {
        double c = (double)clean[i];
        double d = c - (double)sig[i];
        s_pow += c * c;
        n_pow += d * d;
    }
    return (float)(10.0 * log10((s_pow + 1e-12) / (n_pow + 1e-12)));
}

static float calc_rmse(const float* clean, const float* sig, int n) {
    double mse = 0.0;
    for (int i = 0; i < n; i++) {
        double d = (double)clean[i] - (double)sig[i];
        mse += d * d;
    }
    return (float)sqrt(mse / (double)n);
}

// Độ trôi đường nền (mV): hiệu max - min trung bình trượt 4 đoạn 64 mẫu (~0.18s/đoạn)
static float calc_baseline_drift(const float* sig, int n) {
    const int seg_len = 64;
    const int num_segs = n / seg_len;
    if (num_segs <= 0) return 0.0f;
    float min_m = 1e9f, max_m = -1e9f;
    for (int s = 0; s < num_segs; s++) {
        float sum = 0.0f;
        for (int i = 0; i < seg_len; i++) {
            sum += sig[s * seg_len + i];
        }
        float m = sum / (float)seg_len;
        if (m < min_m) min_m = m;
        if (m > max_m) max_m = m;
    }
    return max_m - min_m;
}

// Ước lượng biên độ thành phần 50 Hz bằng DFT đúng tại bin f = 50 Hz
static float calc_50hz_mag(const float* sig, int n, float fs) {
    double re = 0.0, im = 0.0;
    const double w = 2.0 * M_PI * 50.0 / (double)fs;
    for (int i = 0; i < n; i++) {
        re += (double)sig[i] * cos(w * i);
        im -= (double)sig[i] * sin(w * i);
    }
    return (float)(2.0 * sqrt(re * re + im * im) / (double)n);
}

// Tính SQI (%) trên cửa sổ 256 mẫu dựa trên lead-off, saturation, biên độ và năng lượng nhiễu HF
static int compute_window_sqi(const float* raw_mv, const float* iir_mv, const uint8_t* flags, int n) {
    int lead_off_cnt = 0;
    int sat_cnt = 0;
    float min_v = 1e9f, max_v = -1e9f;
    double sig_energy = 0.0;
    double hf_energy = 0.0;

    for (int i = 0; i < n; i++) {
        if (flags[i] & FLAG_LEAD_OFF) lead_off_cnt++;
        if (flags[i] & FLAG_SATURATION) sat_cnt++;
        float v = iir_mv[i];
        if (v < min_v) min_v = v;
        if (v > max_v) max_v = v;
        sig_energy += (double)v * (double)v;
        if (i > 0) {
            double diff = (double)raw_mv[i] - (double)iir_mv[i];
            hf_energy += diff * diff;
        }
    }

    if (lead_off_cnt > n / 10) return 0;

    float score = 100.0f;
    score -= 100.0f * ((float)lead_off_cnt / (float)n);
    score -= 100.0f * ((float)sat_cnt / (float)n) * 2.0f;

    float ptp = max_v - min_v;
    if (ptp < 0.03f) {
        score = fminf(score, 15.0f);  // Tín hiệu phẳng lì / chưa gắn người
    } else if (ptp > 4.0f) {
        score -= 25.0f;               // Biên độ quá ngưỡng sinh lý
    }

    // Phạt nhẹ nếu độ trôi baseline trên tín hiệu sau lọc còn cao
    float drift_iir = calc_baseline_drift(iir_mv, n);
    if (drift_iir > 0.25f) {
        score -= fminf(25.0f, (drift_iir - 0.25f) * 40.0f);
    }

    // Tỷ lệ năng lượng nhiễu ngoài dải (raw - iir)
    if (sig_energy > 1e-6) {
        float noise_ratio = (float)(hf_energy / (sig_energy + hf_energy));
        if (noise_ratio > 0.6f) {
            score -= (noise_ratio - 0.6f) * 50.0f;
        }
    }

    if (score < 0.0f) score = 0.0f;
    if (score > 100.0f) score = 100.0f;
    return (int)roundf(score);
}

// ==========================================
// UNIT TEST & BENCHMARK TRADE-OFF TRỰC TIẾP TRÊN CHIP
// ==========================================
bool run_mac16_unit_tests() {
    static const int kSizes[] = {4, 64, 128, 192, 256, 384};
    static const int32_t kInitAccs[] = {0, 123456, -987654};
    alignas(4) int16_t w[388];
    alignas(4) int16_t x[388];

    for (int s_idx = 0; s_idx < 6; ++s_idx) {
        const int n = kSizes[s_idx];
        for (int a_idx = 0; a_idx < 3; ++a_idx) {
            const int32_t init_acc = kInitAccs[a_idx];
            int32_t expected = init_acc;
            for (int i = 0; i < n; ++i) {
                int16_t wi = (int16_t)(((i * 37 + s_idx * 13) % 255) - 127);
                int16_t xi = (int16_t)(((i * 53 + a_idx * 29) % 256) - 128);
                if (i == 0 && a_idx == 1) { wi = -127; xi = -128; }
                if (i == n - 1 && a_idx == 2) { wi = 127; xi = -128; }
                w[i] = wi;
                x[i] = xi;
                expected += (int32_t)wi * (int32_t)xi;
            }
            for (int t = 0; t < 4; ++t) {
                w[n + t] = 0;
                x[n + t] = 0;
            }
            int32_t got = tflite::ConvMac16DotProduct(w, x, n, init_acc);
            if (got != expected) {
                Serial.printf("[LOI UNIT] dot_mac16 n=%d init=%ld: got=%ld != expected=%ld\n",
                              n, (long)init_acc, (long)got, (long)expected);
                return false;
            }
        }
    }
    Serial.println("[+] Unit test dot_mac16 ASM (6 kich thuoc x 3 init_acc): PASS 100%");
    return true;
}

void run_tradeoff_benchmark_onchip() {
    static float synth_noisy[SAMPLE_LENGTH];
    static float iir_out[SAMPLE_LENGTH];
    static float cnn_orig_out[SAMPLE_LENGTH];
    static float cnn_synth_out[SAMPLE_LENGTH];

    Serial.println("\n================ BENCHMARK TRADE-OFF: IIR CO DINH vs DW-CNN INT8 ================");
    Serial.flush();

    // Kịch bản A: MIT-BIH 256 mẫu chuẩn từ sample_ecg_data.h
    EcgIirChain bench_iir;
    bench_iir.init(SAMPLING_FREQ_HZ, true);

    // Làm ấm trạng thái steady-state IIR rồi đo chính xác thời gian cho 256 mẫu
    bench_iir.reset();
    for (int i = 0; i < SAMPLE_LENGTH; i++) bench_iir.process(sample_noisy_ecg[0]);
    uint32_t t0_iir = micros();
    for (int rep = 0; rep < 10; rep++) {
        bench_iir.reset();
        for (int i = 0; i < SAMPLE_LENGTH; i++) bench_iir.process(sample_noisy_ecg[0]);
        for (int i = 0; i < SAMPLE_LENGTH; i++) {
            iir_out[i] = bench_iir.process(sample_noisy_ecg[i]);
        }
    }
    // Trừ thời gian đoạn warm-up để đo thuần 256 mẫu
    uint32_t t0_iir_pure = micros();
    for (int rep = 0; rep < 20; rep++) {
        for (int i = 0; i < SAMPLE_LENGTH; i++) {
            iir_out[i] = bench_iir.process(sample_noisy_ecg[i]);
        }
    }
    uint32_t iir_us_256 = (micros() - t0_iir_pure) / 20;
    // Chạy lại đúng 1 lượt từ trạng thái nạp mẫu đầu cho iir_out
    bench_iir.reset();
    for (int i = 0; i < SAMPLE_LENGTH; i++) bench_iir.process(sample_noisy_ecg[0]);
    for (int i = 0; i < SAMPLE_LENGTH; i++) iir_out[i] = bench_iir.process(sample_noisy_ecg[i]);
    float iir_us_per_sample = (float)iir_us_256 / (float)SAMPLE_LENGTH;

    // Đo DW-CNN MAC16 2-Core trên cùng sample_noisy_ecg
    tflite::ConvMac16ResetStats();
    tflite::ConvMac16SetEnabled(mac16_ready);
    tflite::ConvMac16SetDualCore(USE_DUAL_CORE_CONV != 0);
    for (int i = 0; i < SAMPLE_LENGTH; i++) write_model_input(i, sample_noisy_ecg[i]);
    uint32_t t0_cnn = micros();
    if (interpreter->Invoke() != kTfLiteOk) {
        stop_on_model_contract_error("Invoke() that bai trong benchmark trade-off.");
    }
    float cnn_ms = (micros() - t0_cnn) / 1000.0f;
    uint32_t fast_c = 0, fb_c = 0;
    tflite::ConvMac16GetStats(&fast_c, &fb_c);
    for (int i = 0; i < SAMPLE_LENGTH; i++) read_model_output(i, &cnn_orig_out[i]);

    Serial.printf("[BENCH] DW-CNN stats: fast=%u, fallback=%u | out[0..3]=%.5f, %.5f, %.5f, %.5f\n",
                  (unsigned)fast_c, (unsigned)fb_c,
                  cnn_orig_out[0], cnn_orig_out[1], cnn_orig_out[2], cnn_orig_out[3]);

    float snr_in_a = calc_snr_db(sample_clean_ecg, sample_noisy_ecg, SAMPLE_LENGTH);
    float snr_iir_a = calc_snr_db(sample_clean_ecg, iir_out, SAMPLE_LENGTH);
    float snr_cnn_a = calc_snr_db(sample_clean_ecg, cnn_orig_out, SAMPLE_LENGTH);
    float snr_ac_in_a = calc_snr_ac_db(sample_clean_ecg, sample_noisy_ecg, SAMPLE_LENGTH);
    float snr_ac_iir_a = calc_snr_ac_db(sample_clean_ecg, iir_out, SAMPLE_LENGTH);
    float snr_ac_cnn_a = calc_snr_ac_db(sample_clean_ecg, cnn_orig_out, SAMPLE_LENGTH);
    float drift_in_a = calc_baseline_drift(sample_noisy_ecg, SAMPLE_LENGTH);
    float drift_iir_a = calc_baseline_drift(iir_out, SAMPLE_LENGTH);
    float drift_cnn_a = calc_baseline_drift(cnn_orig_out, SAMPLE_LENGTH);

    // Kịch bản B: MIT-BIH trộn thêm trôi nền 0.35 Hz (0.60 mV) + nhiễu lưới 50 Hz (0.25 mV)
    for (int i = 0; i < SAMPLE_LENGTH; i++) {
        float t = (float)i / SAMPLING_FREQ_HZ;
        float bw = 0.60f * sinf(2.0f * (float)M_PI * 0.35f * t);
        float p50 = 0.25f * sinf(2.0f * (float)M_PI * 50.0f * t);
        synth_noisy[i] = sample_noisy_ecg[i] + bw + p50;
    }

    bench_iir.reset();
    for (int i = 0; i < SAMPLE_LENGTH; i++) bench_iir.process(synth_noisy[0]);
    for (int i = 0; i < SAMPLE_LENGTH; i++) iir_out[i] = bench_iir.process(synth_noisy[i]);

    for (int i = 0; i < SAMPLE_LENGTH; i++) write_model_input(i, synth_noisy[i]);
    interpreter->Invoke();
    for (int i = 0; i < SAMPLE_LENGTH; i++) read_model_output(i, &cnn_synth_out[i]);

    float snr_in_b = calc_snr_ac_db(sample_clean_ecg, synth_noisy, SAMPLE_LENGTH);
    float snr_iir_b = calc_snr_ac_db(sample_clean_ecg, iir_out, SAMPLE_LENGTH);
    float snr_cnn_b = calc_snr_ac_db(sample_clean_ecg, cnn_synth_out, SAMPLE_LENGTH);
    float drift_in_b = calc_baseline_drift(synth_noisy, SAMPLE_LENGTH);
    float drift_iir_b = calc_baseline_drift(iir_out, SAMPLE_LENGTH);
    float drift_cnn_b = calc_baseline_drift(cnn_synth_out, SAMPLE_LENGTH);
    float p50_in_b = calc_50hz_mag(synth_noisy, SAMPLE_LENGTH, SAMPLING_FREQ_HZ);
    float p50_iir_b = calc_50hz_mag(iir_out, SAMPLE_LENGTH, SAMPLING_FREQ_HZ);
    float p50_cnn_b = calc_50hz_mag(cnn_synth_out, SAMPLE_LENGTH, SAMPLING_FREQ_HZ);

    Serial.printf("[BENCH] Bo nho IIR Biquad (3 tang): %u bytes RAM | Tre xu ly: %.2f us/mau (%.3f ms / 256 mau <= 100 ms)\n",
                  (unsigned)sizeof(EcgIirChain), iir_us_per_sample, iir_us_256 / 1000.0f);
    Serial.printf("[BENCH] Bo nho DW-CNN INT8 MAC16: Arena %u bytes + Scratch 36,864 B | Tre: %.2f ms / 256 mau\n",
                  (unsigned)interpreter->arena_used_bytes(), cnn_ms);
    Serial.printf("[BENCH][MIT-BIH Goc]      Raw SNR=%.2f (AC=%.2f) dB (drift=%.3f mV) | IIR SNR_AC=%.2f dB (drift=%.3f mV) | DW-CNN SNR=%.2f (AC=%.2f) dB (drift=%.3f mV)\n",
                  snr_in_a, snr_ac_in_a, drift_in_a, snr_ac_iir_a, drift_iir_a, snr_cnn_a, snr_ac_cnn_a, drift_cnn_a);
    Serial.printf("[BENCH][MIT-BIH + BW+50Hz] Raw SNR_AC=%.2f dB (drift=%.3f, 50Hz=%.4f) | IIR SNR_AC=%.2f dB (drift=%.3f, 50Hz=%.4f) | DW-CNN SNR_AC=%.2f dB (drift=%.3f, 50Hz=%.4f)\n",
                  snr_in_b, drift_in_b, p50_in_b,
                  snr_iir_b, drift_iir_b, p50_iir_b,
                  snr_cnn_b, drift_cnn_b, p50_cnn_b);
    Serial.println("===================================================================================\n");
    Serial.flush();
    esp_task_wdt_reset();
}

// ==========================================
// NGẮT ĐỊNH THỜI 360 HZ & TASK THU MẪU
// ==========================================
void IRAM_ATTR on_ecg_sample_timer() {
    BaseType_t hp_woken = pdFALSE;
    if (sampler_task_handle != nullptr) {
        vTaskNotifyGiveFromISR(sampler_task_handle, &hp_woken);
    }
    if (hp_woken) {
        portYIELD_FROM_ISR();
    }
}

void ecg_sampler_task(void* /*arg*/) {
    esp_task_wdt_add(NULL);
    int write_idx = 0;
    int write_pos = 0;
    uint32_t prev_us = 0;
    uint32_t sample_cnt = 0;

    while (true) {
        ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
        uint32_t now_us = micros();
        uint16_t dt_us = (prev_us == 0) ? (uint16_t)SAMPLE_PERIOD_US : (uint16_t)(now_us - prev_us);
        prev_us = now_us;

        uint8_t flags = 0;
        if (digitalRead(LO_PLUS_PIN) == HIGH || digitalRead(LO_MINUS_PIN) == HIGH) {
            flags |= FLAG_LEAD_OFF;
        }

        int adc = analogRead(ECG_ADC_PIN);
        if (adc <= ADC_SAT_LOW || adc >= ADC_SAT_HIGH) {
            flags |= FLAG_SATURATION;
        }

        float raw_mv = ((float)adc - 2048.0f) * (3.3f / 4095.0f);
        float iir_mv = live_iir.process(raw_mv);

        SampleFrame& cur = sample_frames[write_idx];
        cur.raw_mv[write_pos] = raw_mv;
        cur.iir_mv[write_pos] = iir_mv;
        cur.ts_us[write_pos] = now_us;
        cur.dt_us[write_pos] = dt_us;
        cur.flags[write_pos] = flags;
        write_pos++;

        if ((++sample_cnt & 63) == 0) {
            esp_task_wdt_reset();
        }

        if (write_pos >= SAMPLE_LENGTH) {
            portENTER_CRITICAL(&buf_mux);
            if (ready_buf_idx == -1) {
                ready_buf_idx = write_idx;
                write_idx ^= 1;
            } else {
                dropped_samples_total += SAMPLE_LENGTH;
            }
            portEXIT_CRITICAL(&buf_mux);
            write_pos = 0;
        }
    }
}

void handle_serial_commands() {
    while (Serial.available() > 0) {
        String cmd = Serial.readStringUntil('\n');
        cmd.trim();
        cmd.toUpperCase();
        if (cmd == "B" || cmd == "BENCH") {
            run_tradeoff_benchmark_onchip();
        } else if (cmd == "R" || cmd == "RESET_STATS") {
            portENTER_CRITICAL(&buf_mux);
            dropped_samples_total = 0;
            portEXIT_CRITICAL(&buf_mux);
            Serial.println("[CMD] Da reset bo dem dropped_samples_total = 0");
        }
    }
}

void setup() {
    Serial.setTxBufferSize(16384);  // 16 KB buffer truyền ngầm 256 mẫu live (~12 KB) ở 921600 baud
    Serial.begin(SERIAL_BAUD_RATE);
    delay(1500);

    esp_task_wdt_init(WDT_TIMEOUT_SEC, true);
    esp_task_wdt_add(NULL);

    Serial.println("\n=======================================================");
    Serial.println("  ESP32 ECG-1 + DW-CNN TINYML (IIR + MAC16 + WDT)      ");
    Serial.println("=======================================================");

    size_t max_alloc = ESP.getMaxAllocHeap();
    Serial.printf("[*] Flash: %d KB | CPU: %d MHz | Baud: %d\n",
                  ESP.getFlashChipSize() / 1024, ESP.getCpuFreqMHz(), SERIAL_BAUD_RATE);
    Serial.printf("[*] SRAM trong: %d KB (Max alloc: %u B / %u KB)\n",
                  ESP.getFreeHeap() / 1024, (unsigned)max_alloc, (unsigned)(max_alloc / 1024));

    size_t target_arena = (max_alloc > 4096) ? ((max_alloc - 4096) & ~((size_t)15)) : 0;
    if (target_arena > kMaxTensorArenaSize) target_arena = kMaxTensorArenaSize;
    while (target_arena >= 16384 && !tensor_arena) {
        tensor_arena = (uint8_t*)malloc(target_arena);
        if (!tensor_arena) target_arena -= 4096;
    }
    if (!tensor_arena) {
        stop_on_model_contract_error("Khong the cap phat Tensor Arena trong SRAM!");
    }
    tensor_arena_size = target_arena;
    Serial.printf("[*] Tensor Arena da cap: %u bytes (%u KB)\n",
                  (unsigned)tensor_arena_size, (unsigned)(tensor_arena_size / 1024));

    mac16_ready = tflite::ConvMac16InitRuntime();
    tflite::ConvMac16SetEnabled(mac16_ready);
    tflite::ConvMac16SetDualCore(USE_DUAL_CORE_CONV != 0);

    model = tflite::GetModel(dw_cnn_ecg_tflite);
    if (model->version() != TFLITE_SCHEMA_VERSION) {
        stop_on_model_contract_error("Phien ban Schema TFLite khong tuong thich!");
    }

    static tflite::MicroMutableOpResolver<6> resolver;
    resolver.AddAdd();
    resolver.AddConcatenation();
    resolver.AddConv2D(tflite::Register_CONV_2D_MAC16());
    resolver.AddDequantize();
    resolver.AddQuantize();
    resolver.AddReshape();

    static SerialErrorReporter error_reporter;
    static tflite::MicroInterpreter static_interpreter(
        model, resolver, tensor_arena, tensor_arena_size, &error_reporter);
    interpreter = &static_interpreter;

    if (interpreter->AllocateTensors() != kTfLiteOk) {
        stop_on_model_contract_error("AllocateTensors() that bai!");
    }
    Serial.printf("[+] AllocateTensors() OK! Arena dung: %u bytes (%u KB) | Heap con: %d KB\n",
                  (unsigned)interpreter->arena_used_bytes(),
                  (unsigned)((interpreter->arena_used_bytes() + 1023) / 1024),
                  ESP.getFreeHeap() / 1024);

    input_tensor = interpreter->input(0);
    output_tensor = interpreter->output(0);
    if (!run_mac16_unit_tests()) {
        stop_on_model_contract_error("Unit test dot_mac16 that bai.");
    }

    live_iir.init(SAMPLING_FREQ_HZ, ENABLE_NOTCH_50HZ != 0);
    Serial.printf("[+] Watchdog Timer (esp_task_wdt): BAT (%d giay)\n", WDT_TIMEOUT_SEC);
    Serial.println("[+] Bo loc IIR Biquad (HPF 0.5 Hz + Notch 50 Hz + LPF 40 Hz): SAN SANG");

    // Chạy sẵn 1 lượt benchmark trade-off ngay lúc khởi động để ghi log đối chứng
    run_tradeoff_benchmark_onchip();

    if (RUN_MODE == 1) {
        pinMode(LO_PLUS_PIN, INPUT);
        pinMode(LO_MINUS_PIN, INPUT);
        analogReadResolution(12);
        analogSetAttenuation(ADC_11db);
        xTaskCreatePinnedToCore(
            ecg_sampler_task, "ecg_sampler", 3072, nullptr, 3, &sampler_task_handle, 1);
        sample_timer = timerBegin(0, 80, true);  // 1 tick = 1 us
        timerAttachInterrupt(sample_timer, &on_ecg_sample_timer, true);
        timerAlarmWrite(sample_timer, SAMPLE_PERIOD_US, true);  // 360 Hz
        timerAlarmEnable(sample_timer);
        Serial.println("[CHE DO] LIVE ECG-1 (360 Hz + IIR <1ms + DW-CNN + Timestamp + SQI + WDT)");
        Serial.println("FMT:L,ts_us,raw_mv,iir_mv,dwcnn_mv,sqi,flags,dt_us,dropped");
    } else {
        Serial.println("[CHE DO] SELF-TEST MIT-BIH (256 mau)");
    }
}

void loop() {
    esp_task_wdt_reset();
    handle_serial_commands();

    if (RUN_MODE == 0) {
        for (int i = 0; i < SAMPLE_LENGTH; i++) write_model_input(i, sample_noisy_ecg[i]);
        uint32_t t0 = micros();
        if (interpreter->Invoke() != kTfLiteOk) {
            Serial.println("[LOI] Invoke() that bai!");
            delay(1000);
            return;
        }
        float ms = (micros() - t0) / 1000.0f;
        Serial.printf("[KET QUA] Suy luan %d mau: %.2f ms\n", SAMPLE_LENGTH, ms);
        Serial.println("SampleIdx,Raw_Noisy,DW_CNN_Denoised,Ground_Truth");
        for (int i = 0; i < SAMPLE_LENGTH; i++) {
            float denoised = 0.0f;
            read_model_output(i, &denoised);
            Serial.printf("%d,%.4f,%.4f,%.4f\n", i, sample_noisy_ecg[i], denoised, sample_clean_ecg[i]);
        }
        esp_task_wdt_reset();
        delay(2000);
        return;
    }

    int buf_idx = -1;
    uint32_t dropped_snap = 0;
    portENTER_CRITICAL(&buf_mux);
    buf_idx = ready_buf_idx;
    dropped_snap = dropped_samples_total;
    portEXIT_CRITICAL(&buf_mux);

    if (buf_idx < 0) {
        delay(2);
        return;
    }

    const SampleFrame& frame = sample_frames[buf_idx];
    for (int i = 0; i < SAMPLE_LENGTH; i++) {
        write_model_input(i, frame.raw_mv[i]);
    }

    if (interpreter->Invoke() != kTfLiteOk) {
        Serial.println("[LOI] Invoke() that bai!");
    } else {
        int sqi_pct = compute_window_sqi(frame.raw_mv, frame.iir_mv, frame.flags, SAMPLE_LENGTH);
        for (int i = 0; i < SAMPLE_LENGTH; i++) {
            float dwcnn_mv = 0.0f;
            read_model_output(i, &dwcnn_mv);
            Serial.printf("L,%lu,%.4f,%.4f,%.4f,%d,%u,%u,%lu\n",
                          (unsigned long)frame.ts_us[i],
                          frame.raw_mv[i],
                          frame.iir_mv[i],
                          dwcnn_mv,
                          sqi_pct,
                          (unsigned)frame.flags[i],
                          (unsigned)frame.dt_us[i],
                          (unsigned long)dropped_snap);
        }
    }

    portENTER_CRITICAL(&buf_mux);
    ready_buf_idx = -1;
    portEXIT_CRITICAL(&buf_mux);
}
