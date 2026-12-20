/*
 * ==============================================================================
 * DỰ ÁN: THIẾT BỊ ĐO VÀ KHỬ NHIỄU ECG 1 CHUYỂN ĐẠO TRÊN ESP32 (CASCADE TINYML)
 * ==============================================================================
 * File: esp32_ecg_dwcnn.ino
 * Phần cứng: ESP32-D0WD-V3 + AD8232 (ADC1_CH6 GPIO34, LO+ GPIO2, LO- GPIO4)
 * Kiến trúc mới (Cascade + Anti-Clipping, không cần linh kiện ngoài):
 *   1. Lấy mẫu 360 Hz (2778 us) bằng Hardware Timer 0 + Task Priority 3
 *   2. Hiệu chuẩn ADC bằng esp_adc_cal (eFuse Vref / Two-Point) thay cho giả định 2048
 *   3. Anti-Clip Guard 2 tầng:
 *      - Clip ngắn (<= 10 mẫu ~28 ms, vd đỉnh R): nội suy Hermite bậc 3 có kẹp độ dốc
 *      - Clip dài (> 10 mẫu): đóng băng trạng thái IIR chống ringing + gắn cờ loại cửa sổ
 *   4. Bộ lọc số IIR tiền xử lý chuyên biệt 50 Hz (HPF 0.30 Hz + Notch 50 Hz Q=6.0)
 *      -> Bỏ LPF 40 Hz để không làm méo pha/QRS trước DW-CNN
 *      -> Có macro ENABLE_PRE_HPF để benchmark đối chứng Notch thuần vs HPF+Notch
 *   5. Đầu ra IIR đưa thẳng vào DW-CNN INT8 MAC16 2-Core (577 ms < 711 ms, bit-exact)
 *   6. Giữ nguyên format Serial 9 cột, mở rộng bit flags (0x04 repaired, 0x08 clip_long)
 *   7. Watchdog Timer (esp_task_wdt) + lệnh Serial 'BENCH' / 'B' và 'R' / 'RESET_STATS'
 * ==============================================================================
 */

#include <Arduino.h>
#include <cmath>
#include <cstdarg>
#include <cstring>
#include <esp_adc_cal.h>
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
#define ECG_ADC_PIN               34      // ADC1_CH6 nối chân OUTPUT của AD8232
#define LO_PLUS_PIN                2      // Chân LO+ của AD8232 (rút ra khi nạp code!)
#define LO_MINUS_PIN               4      // Chân LO- của AD8232

// 0: SELF-TEST MIT-BIH (4 cột CSV)
// 1: LIVE 360 Hz CASCADE (ADC Cal -> Anti-Clip -> IIR 50Hz -> DW-CNN)
#ifndef RUN_MODE
#define RUN_MODE                   1
#endif

// Cấu hình bộ lọc IIR đứng trước DW-CNN (đã kiểm định 60 cửa sổ MIT-BIH + capture 256x6)
#define ENABLE_PRE_HPF             1      // 1: HPF 0.30 Hz + Notch 50 Hz Q=6 | 0: Notch 50 Hz thuần
#define PRE_HPF_FC_HZ           0.30f     // Giữ tốt ST/T hơn 0.50 Hz, vẫn cắt trôi nền chậm
#define PRE_NOTCH_F0_HZ        50.00f     // Tần số lưới điện Việt Nam
#define PRE_NOTCH_Q             6.00f     // BW ~8.3 Hz (45.8-54.2 Hz), hồi sau clip nhanh 5x Q=30

#define USE_DUAL_CORE_CONV         1
#define SERIAL_BAUD_RATE      921600
#define SAMPLING_FREQ_HZ       360.0f
#define SAMPLE_PERIOD_US        2778
#define WDT_TIMEOUT_SEC            5

#define ADC_SAT_LOW               10
#define ADC_SAT_HIGH            4085
#define CLIP_SHORT_MAX_RUN        10      // <= 10 mẫu (~28 ms): nội suy Hermite đỉnh R
#define CLIP_HERMITE_CTX           4      // Số mẫu lân cận mỗi bên dùng ước lượng độ dốc

// Bit cờ trạng thái trong cột `flags` (tương thích ngược với parser 9 cột)
#define FLAG_LEAD_OFF           0x01
#define FLAG_SATURATION         0x02      // Chạm rail phần cứng thực (raw_sat_pct trung thực)
#define FLAG_CLIP_REPAIRED      0x04      // Clip ngắn (<=10 mẫu) đã nội suy Hermite
#define FLAG_CLIP_LONG          0x08      // Clip dài (>10 mẫu) / biên -> đóng băng IIR, loại cửa sổ

// ==========================================
// HIỆU CHUẨN ADC ESP32 (esp_adc_cal)
// ==========================================
struct Biquad;  // Forward declaration cho Arduino auto-prototype generator
static esp_adc_cal_characteristics_t adc_chars;
static float adc_dc_base_mv = 1650.0f;    // Mức DC nghỉ (mV trên chân GPIO34), hiệu chuẩn khi boot

static float read_calibrated_base_mv() {
    const int n_cal = 64;
    float sum_mv = 0.0f;
    int valid = 0;
    for (int i = 0; i < n_cal; i++) {
        int raw = analogRead(ECG_ADC_PIN);
        if (raw > ADC_SAT_LOW && raw < ADC_SAT_HIGH) {
            sum_mv += (float)esp_adc_cal_raw_to_voltage((uint32_t)raw, &adc_chars);
            valid++;
        }
        delay(2);
    }
    if (valid >= 16) {
        float mean_mv = sum_mv / (float)valid;
        // Kẹp dải hợp lý của ngõ ra AD8232 (quanh 1.50-1.65 V) tránh lệch nếu boot lúc nhiễu
        if (mean_mv >= 1200.0f && mean_mv <= 2000.0f) {
            return mean_mv;
        }
    }
    return 1650.0f;
}

static inline float adc_raw_to_ecg_mv(int adc_raw) {
    uint32_t pin_mv = esp_adc_cal_raw_to_voltage((uint32_t)adc_raw, &adc_chars);
    // AD8232 gain ~1100 V/V -> 1 mV ECG ~ 1.1 V output; đổi sang Volts tương đương thang MIT-BIH (~+-1.65)
    return ((float)pin_mv - adc_dc_base_mv) * 0.001f;
}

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

// Chuỗi IIR tiền xử lý chuyên biệt trước DW-CNN: [HPF 0.30 Hz] + Notch 50 Hz (Q=6.0)
// Không dùng LPF 40 Hz ở đây để tránh làm méo pha/nhòe phức bộ QRS trước mạng học sâu.
struct EcgPreIirChain {
    Biquad hpf;
    Biquad notch;
    bool use_hpf;
    float last_y;

    void init(float fs, bool enable_hpf, float hpf_fc, float notch_f0, float notch_q) {
        init_highpass_biquad(&hpf, fs, hpf_fc);
        init_notch_biquad(&notch, fs, notch_f0, notch_q);
        use_hpf = enable_hpf;
        last_y = 0.0f;
    }

    void reset() {
        hpf.reset();
        notch.reset();
        last_y = 0.0f;
    }

    void warmup(float v0, int steps = 128) {
        reset();
        for (int i = 0; i < steps; i++) {
            process(v0, false);
        }
    }

    inline float process(float x, bool freeze_state) {
        if (freeze_state) {
            return last_y;  // Đóng băng trạng thái khi gặp clip dài để tránh ringing
        }
        float y = use_hpf ? hpf.process(x) : x;
        y = notch.process(y);
        last_y = y;
        return y;
    }
};

// ==========================================
// ANTI-CLIPPING: NỘI SUY HERMITE CLIP NGẮN & CHỐNG RINGING CLIP DÀI
// ==========================================
static void apply_anticlip_guard(
    const float* raw_mv,
    float* work_mv,
    uint8_t* flags,
    int n,
    int* out_raw_sat_cnt,
    int* out_repaired_cnt,
    int* out_long_cnt) {
    memcpy(work_mv, raw_mv, (size_t)n * sizeof(float));
    int raw_sat_cnt = 0;
    int repaired_cnt = 0;
    int long_cnt = 0;

    for (int i = 0; i < n; i++) {
        if (flags[i] & FLAG_SATURATION) raw_sat_cnt++;
    }

    int i = 0;
    while (i < n) {
        if ((flags[i] & FLAG_SATURATION) == 0) {
            i++;
            continue;
        }
        int j = i;
        while (j < n && (flags[j] & FLAG_SATURATION) != 0) {
            j++;
        }
        const int run_len = j - i;
        bool did_repair = false;

        // Chỉ nội suy các đoạn kẹp ngắn (<= 10 mẫu ~28 ms) có đủ biên trái & biên phải sạch
        if (run_len <= CLIP_SHORT_MAX_RUN && i >= 2 && (n - j) >= 2) {
            int l_idx[2] = {-1, -1};
            int r_idx[2] = {-1, -1};
            int l_found = 0, r_found = 0;

            for (int p = i - 1; p >= 0 && p >= i - CLIP_HERMITE_CTX && l_found < 2; p--) {
                if ((flags[p] & FLAG_SATURATION) == 0) {
                    l_idx[l_found++] = p;  // l_idx[0] gần nhất, l_idx[1] xa hơn
                }
            }
            for (int p = j; p < n && p < j + CLIP_HERMITE_CTX && r_found < 2; p++) {
                if ((flags[p] & FLAG_SATURATION) == 0) {
                    r_idx[r_found++] = p;  // r_idx[0] gần nhất, r_idx[1] xa hơn
                }
            }

            if (l_found == 2 && r_found == 2) {
                const float x0 = (float)l_idx[0];
                const float y0 = raw_mv[l_idx[0]];
                const float x1 = (float)r_idx[0];
                const float y1 = raw_mv[r_idx[0]];
                const float dx_l = fmaxf(1.0f, (float)(l_idx[0] - l_idx[1]));
                const float dx_r = fmaxf(1.0f, (float)(r_idx[1] - r_idx[0]));
                float m0 = (raw_mv[l_idx[0]] - raw_mv[l_idx[1]]) / dx_l;
                float m1 = (raw_mv[r_idx[1]] - raw_mv[r_idx[0]]) / dx_r;

                // Kẹp độ dốc cực trị chống vọt lố do nhiễu sát biên clip
                const float max_slope = fmaxf(fmaxf(fabsf(m0), fabsf(m1)), 0.1f);
                if (m0 > max_slope) m0 = max_slope;
                if (m0 < -max_slope) m0 = -max_slope;
                if (m1 > max_slope) m1 = max_slope;
                if (m1 < -max_slope) m1 = -max_slope;

                const float span = x1 - x0;
                for (int k = i; k < j; k++) {
                    const float t = ((float)k - x0) / span;
                    const float t2 = t * t;
                    const float t3 = t2 * t;
                    const float h00 = 2.0f * t3 - 3.0f * t2 + 1.0f;
                    const float h10 = t3 - 2.0f * t2 + t;
                    const float h01 = -2.0f * t3 + 3.0f * t2;
                    const float h11 = t3 - t2;
                    float val = h00 * y0 + h10 * span * m0 + h01 * y1 + h11 * span * m1;
                    // Giữ trong biên hợp lý của đầu vào mô hình
                    if (val > 4.0f) val = 4.0f;
                    if (val < -4.0f) val = -4.0f;
                    work_mv[k] = val;
                    flags[k] |= FLAG_CLIP_REPAIRED;
                }
                repaired_cnt += run_len;
                did_repair = true;
            }
        }

        if (!did_repair) {
            for (int k = i; k < j; k++) {
                flags[k] |= FLAG_CLIP_LONG;
            }
            long_cnt += run_len;
        }
        i = j;
    }

    if (out_raw_sat_cnt) *out_raw_sat_cnt = raw_sat_cnt;
    if (out_repaired_cnt) *out_repaired_cnt = repaired_cnt;
    if (out_long_cnt) *out_long_cnt = long_cnt;
}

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
static bool live_iir_primed = false;

portMUX_TYPE buf_mux = portMUX_INITIALIZER_UNLOCKED;
hw_timer_t* sample_timer = nullptr;
TaskHandle_t sampler_task_handle = nullptr;
EcgPreIirChain live_iir;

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

static float calc_rmse(const float* clean, const float* sig, int n) {
    double mse = 0.0;
    for (int i = 0; i < n; i++) {
        double d = (double)clean[i] - (double)sig[i];
        mse += d * d;
    }
    return (float)sqrt(mse / (double)n);
}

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

static float calc_freq_mag(const float* sig, int n, float fs, float f0) {
    double re = 0.0, im = 0.0;
    const double w = 2.0 * M_PI * (double)f0 / (double)fs;
    for (int i = 0; i < n; i++) {
        re += (double)sig[i] * cos(w * i);
        im -= (double)sig[i] * sin(w * i);
    }
    return (float)(2.0 * sqrt(re * re + im * im) / (double)n);
}

// Tính SQI (%) trên cửa sổ 256 mẫu: loại ngay cửa sổ lead-off hoặc có clip dài không khôi phục được
static int compute_window_sqi(
    const float* raw_mv,
    const float* iir_mv,
    const uint8_t* flags,
    int n,
    int repaired_cnt,
    int long_cnt) {
    int lead_off_cnt = 0;
    float min_v = 1e9f, max_v = -1e9f;
    double sig_energy = 0.0;
    double hf_energy = 0.0;

    for (int i = 0; i < n; i++) {
        if (flags[i] & FLAG_LEAD_OFF) lead_off_cnt++;
        float v = iir_mv[i];
        if (v < min_v) min_v = v;
        if (v > max_v) max_v = v;
        sig_energy += (double)v * (double)v;
        if (i > 0) {
            double diff = (double)raw_mv[i] - (double)iir_mv[i];
            hf_energy += diff * diff;
        }
    }

    if (lead_off_cnt > n / 10 || long_cnt > 0) return 0;

    float score = 100.0f;
    score -= 100.0f * ((float)lead_off_cnt / (float)n);
    // Clip ngắn đã nội suy Hermite chỉ trừ nhẹ theo tỷ lệ mẫu để giữ độ trung thực
    score -= 100.0f * ((float)repaired_cnt / (float)n) * 0.5f;

    float ptp = max_v - min_v;
    if (ptp < 0.03f) {
        score = fminf(score, 15.0f);
    } else if (ptp > 4.5f) {
        score -= 25.0f;
    }

    float drift_iir = calc_baseline_drift(iir_mv, n);
    if (drift_iir > 0.25f) {
        score -= fminf(25.0f, (drift_iir - 0.25f) * 40.0f);
    }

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
// UNIT TEST & BENCHMARK CASCADE TRỰC TIẾP TRÊN CHIP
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

static void run_cnn_on_buffer(const float* in_buf, float* out_buf, float* out_ms = nullptr) {
    for (int i = 0; i < SAMPLE_LENGTH; i++) write_model_input(i, in_buf[i]);
    uint32_t t0 = micros();
    if (interpreter->Invoke() != kTfLiteOk) {
        stop_on_model_contract_error("Invoke() that bai trong benchmark.");
    }
    if (out_ms) *out_ms = (micros() - t0) / 1000.0f;
    for (int i = 0; i < SAMPLE_LENGTH; i++) read_model_output(i, &out_buf[i]);
}

void run_cascade_benchmark_onchip() {
    static float synth[SAMPLE_LENGTH];
    static float pre_iir_out[SAMPLE_LENGTH];
    static float cnn_raw_out[SAMPLE_LENGTH];
    static float cnn_cas_out[SAMPLE_LENGTH];
    static float clip_in[SAMPLE_LENGTH];
    static float clip_work[SAMPLE_LENGTH];
    static uint8_t clip_flags[SAMPLE_LENGTH];

    Serial.println("\n================ BENCHMARK CASCADE: IIR(50Hz) -> DW-CNN INT8 ================");
    Serial.printf("[BENCH] Cau hinh IIR truoc DW-CNN: %s + Notch %.1f Hz (Q=%.1f) | KHONG dung LPF 40 Hz\n",
                  ENABLE_PRE_HPF ? "HPF 0.30 Hz" : "Khong HPF", PRE_NOTCH_F0_HZ, PRE_NOTCH_Q);

    EcgPreIirChain bench_iir;
    bench_iir.init(SAMPLING_FREQ_HZ, ENABLE_PRE_HPF != 0, PRE_HPF_FC_HZ, PRE_NOTCH_F0_HZ, PRE_NOTCH_Q);

    // Đo thời gian thuần IIR 2 tầng trên 256 mẫu
    bench_iir.warmup(sample_noisy_ecg[0], 128);
    uint32_t t0_iir = micros();
    for (int rep = 0; rep < 40; rep++) {
        for (int i = 0; i < SAMPLE_LENGTH; i++) {
            pre_iir_out[i] = bench_iir.process(sample_noisy_ecg[i], false);
        }
    }
    float iir_us_256 = (float)(micros() - t0_iir) / 40.0f;

    // Đo DW-CNN MAC16 2-Core trên đầu ra IIR
    tflite::ConvMac16ResetStats();
    tflite::ConvMac16SetEnabled(mac16_ready);
    tflite::ConvMac16SetDualCore(USE_DUAL_CORE_CONV != 0);

    // Kịch bản A: MIT-BIH gốc (kiểm chứng không làm suy giảm khi không có 50 Hz)
    bench_iir.warmup(sample_noisy_ecg[0], 128);
    for (int i = 0; i < SAMPLE_LENGTH; i++) pre_iir_out[i] = bench_iir.process(sample_noisy_ecg[i], false);
    float cnn_ms = 0.0f;
    run_cnn_on_buffer(sample_noisy_ecg, cnn_raw_out, &cnn_ms);
    uint32_t fast_c = 0, fb_c = 0;
    tflite::ConvMac16GetStats(&fast_c, &fb_c);
    run_cnn_on_buffer(pre_iir_out, cnn_cas_out);

    Serial.printf("[BENCH] DW-CNN MAC16: fast=%u, fallback=%u | Arena=%u B | Tre CNN=%.2f ms | Tre IIR=%.3f ms/256 (%.2f us/mau)\n",
                  (unsigned)fast_c, (unsigned)fb_c,
                  (unsigned)interpreter->arena_used_bytes(),
                  cnn_ms, iir_us_256 / 1000.0f, iir_us_256 / (float)SAMPLE_LENGTH);
    Serial.printf("[BENCH][MIT-BIH Goc] Raw=%.2f dB | DW-CNN(raw)=%.2f dB | Pre-IIR=%.2f dB | Cascade(IIR->CNN)=%.2f dB\n",
                  calc_snr_ac_db(sample_clean_ecg, sample_noisy_ecg, SAMPLE_LENGTH),
                  calc_snr_ac_db(sample_clean_ecg, cnn_raw_out, SAMPLE_LENGTH),
                  calc_snr_ac_db(sample_clean_ecg, pre_iir_out, SAMPLE_LENGTH),
                  calc_snr_ac_db(sample_clean_ecg, cnn_cas_out, SAMPLE_LENGTH));

    // Kịch bản B & C: MIT-BIH + trôi nền 0.35 Hz (0.60) + nhiễu lưới 50.0 Hz và 50.7 Hz (0.25)
    const float test_freqs[2] = {50.0f, 50.7f};
    for (int f_idx = 0; f_idx < 2; f_idx++) {
        const float f_grid = test_freqs[f_idx];
        for (int i = 0; i < SAMPLE_LENGTH; i++) {
            float t = (float)i / SAMPLING_FREQ_HZ;
            synth[i] = sample_noisy_ecg[i]
                     + 0.60f * sinf(2.0f * (float)M_PI * 0.35f * t)
                     + 0.25f * sinf(2.0f * (float)M_PI * f_grid * t);
        }
        bench_iir.warmup(synth[0], 128);
        for (int i = 0; i < SAMPLE_LENGTH; i++) pre_iir_out[i] = bench_iir.process(synth[i], false);
        run_cnn_on_buffer(synth, cnn_raw_out);
        run_cnn_on_buffer(pre_iir_out, cnn_cas_out);

        float p_raw = calc_freq_mag(synth, SAMPLE_LENGTH, SAMPLING_FREQ_HZ, f_grid);
        float p_old = calc_freq_mag(cnn_raw_out, SAMPLE_LENGTH, SAMPLING_FREQ_HZ, f_grid);
        float p_iir = calc_freq_mag(pre_iir_out, SAMPLE_LENGTH, SAMPLING_FREQ_HZ, f_grid);
        float p_cas = calc_freq_mag(cnn_cas_out, SAMPLE_LENGTH, SAMPLING_FREQ_HZ, f_grid);

        Serial.printf("[BENCH][+BW+%.1fHz] Raw=%.2f dB (f=%.4f) | CNN(raw)=%.2f dB (f=%.4f) | Pre-IIR=%.2f dB (f=%.4f) | Cascade=%.2f dB (f=%.4f, drift=%.3f)\n",
                      f_grid,
                      calc_snr_ac_db(sample_clean_ecg, synth, SAMPLE_LENGTH), p_raw,
                      calc_snr_ac_db(sample_clean_ecg, cnn_raw_out, SAMPLE_LENGTH), p_old,
                      calc_snr_ac_db(sample_clean_ecg, pre_iir_out, SAMPLE_LENGTH), p_iir,
                      calc_snr_ac_db(sample_clean_ecg, cnn_cas_out, SAMPLE_LENGTH), p_cas,
                      calc_baseline_drift(cnn_cas_out, SAMPLE_LENGTH));
    }

    // Kịch bản D: Tự kiểm tra nội suy Hermite trên đỉnh R bị kẹp ngắn (75% biên độ đỉnh)
    float mean_c = 0.0f, max_c = -1e9f;
    for (int i = 0; i < SAMPLE_LENGTH; i++) {
        mean_c += sample_clean_ecg[i];
        if (sample_clean_ecg[i] > max_c) max_c = sample_clean_ecg[i];
    }
    mean_c /= (float)SAMPLE_LENGTH;
    float thr = mean_c + 0.75f * (max_c - mean_c);
    for (int i = 0; i < SAMPLE_LENGTH; i++) {
        if (sample_clean_ecg[i] >= thr) {
            clip_in[i] = thr;
            clip_flags[i] = FLAG_SATURATION;
        } else {
            clip_in[i] = sample_clean_ecg[i];
            clip_flags[i] = 0;
        }
    }
    int r_sat = 0, r_rep = 0, r_long = 0;
    apply_anticlip_guard(clip_in, clip_work, clip_flags, SAMPLE_LENGTH, &r_sat, &r_rep, &r_long);
    float pk_clip = -1e9f, pk_rep = -1e9f;
    for (int i = 0; i < SAMPLE_LENGTH; i++) {
        if (clip_in[i] > pk_clip) pk_clip = clip_in[i];
        if (clip_work[i] > pk_rep) pk_rep = clip_work[i];
    }
    Serial.printf("[BENCH][Hermite Clip] sat=%d, repaired=%d, long=%d | RMSE %.4f -> %.4f | R-peak err %.3f -> %.3f\n",
                  r_sat, r_rep, r_long,
                  calc_rmse(sample_clean_ecg, clip_in, SAMPLE_LENGTH),
                  calc_rmse(sample_clean_ecg, clip_work, SAMPLE_LENGTH),
                  max_c - pk_clip, max_c - pk_rep);
    Serial.println("=============================================================================\n");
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

        float raw_mv = adc_raw_to_ecg_mv(adc);

        SampleFrame& cur = sample_frames[write_idx];
        cur.raw_mv[write_pos] = raw_mv;
        cur.iir_mv[write_pos] = raw_mv;  // Sẽ được thay bằng đầu ra IIR sau Anti-Clip Guard trong loop()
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
            run_cascade_benchmark_onchip();
        } else if (cmd == "R" || cmd == "RESET_STATS") {
            portENTER_CRITICAL(&buf_mux);
            dropped_samples_total = 0;
            portEXIT_CRITICAL(&buf_mux);
            Serial.println("[CMD] Da reset bo dem dropped_samples_total = 0");
        } else if (cmd == "C" || cmd == "CAL_DC") {
            adc_dc_base_mv = read_calibrated_base_mv();
            live_iir_primed = false;
            Serial.printf("[CMD] Da hieu chuan lai adc_dc_base_mv = %.2f mV\n", adc_dc_base_mv);
        }
    }
}

void setup() {
    Serial.setTxBufferSize(16384);
    Serial.begin(SERIAL_BAUD_RATE);
    delay(1500);

    esp_task_wdt_init(WDT_TIMEOUT_SEC, true);
    esp_task_wdt_add(NULL);

    Serial.println("\n=============================================================");
    Serial.println("  ESP32 ECG-1 CASCADE: ANTI-CLIP -> IIR 50Hz -> DW-CNN INT8  ");
    Serial.println("=============================================================");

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
    Serial.printf("[+] AllocateTensors() OK! Arena dung: %u B | Heap con: %d KB\n",
                  (unsigned)interpreter->arena_used_bytes(), ESP.getFreeHeap() / 1024);

    input_tensor = interpreter->input(0);
    output_tensor = interpreter->output(0);
    if (!run_mac16_unit_tests()) {
        stop_on_model_contract_error("Unit test dot_mac16 that bai.");
    }

    // Hiệu chuẩn ADC một lần bằng esp_adc_cal (eFuse Two-Point / Vref)
    analogReadResolution(12);
    analogSetAttenuation(ADC_11db);
    esp_adc_cal_value_t cal_type = esp_adc_cal_characterize(
        ADC_UNIT_1, ADC_ATTEN_DB_11, ADC_WIDTH_BIT_12, 1100, &adc_chars);
    const char* cal_str = (cal_type == ESP_ADC_CAL_VAL_EFUSE_TP) ? "eFuse Two-Point" :
                          (cal_type == ESP_ADC_CAL_VAL_EFUSE_VREF) ? "eFuse Vref" : "Default Vref";
    adc_dc_base_mv = read_calibrated_base_mv();
    Serial.printf("[+] ADC Cal: %s (vref=%u mV) | dc_base=%.2f mV\n",
                  cal_str, (unsigned)adc_chars.vref, adc_dc_base_mv);

    live_iir.init(SAMPLING_FREQ_HZ, ENABLE_PRE_HPF != 0, PRE_HPF_FC_HZ, PRE_NOTCH_F0_HZ, PRE_NOTCH_Q);
    Serial.printf("[+] Pre-IIR: %s + Notch %.1f Hz (Q=%.1f) -> DW-CNN | RAM=%u B\n",
                  ENABLE_PRE_HPF ? "HPF 0.30 Hz" : "No-HPF",
                  PRE_NOTCH_F0_HZ, PRE_NOTCH_Q, (unsigned)sizeof(EcgPreIirChain));
    Serial.printf("[+] Anti-Clip: Hermite <=%d mau | Freeze+Reject >%d mau | Watchdog: %ds\n",
                  CLIP_SHORT_MAX_RUN, CLIP_SHORT_MAX_RUN, WDT_TIMEOUT_SEC);

    run_cascade_benchmark_onchip();

    if (RUN_MODE == 1) {
        pinMode(LO_PLUS_PIN, INPUT);
        pinMode(LO_MINUS_PIN, INPUT);
        xTaskCreatePinnedToCore(
            ecg_sampler_task, "ecg_sampler", 3072, nullptr, 3, &sampler_task_handle, 1);
        sample_timer = timerBegin(0, 80, true);
        timerAttachInterrupt(sample_timer, &on_ecg_sample_timer, true);
        timerAlarmWrite(sample_timer, SAMPLE_PERIOD_US, true);
        timerAlarmEnable(sample_timer);
        Serial.println("[CHE DO] LIVE CASCADE (360 Hz: ADC Cal -> Anti-Clip -> IIR 50Hz -> DW-CNN)");
        Serial.println("FMT:L,ts_us,raw_mv,iir_mv,dwcnn_mv,sqi,flags,dt_us,dropped");
    } else {
        Serial.println("[CHE DO] SELF-TEST MIT-BIH (256 mau)");
    }
}

void loop() {
    esp_task_wdt_reset();
    handle_serial_commands();

    if (RUN_MODE == 0) {
        static float work_mv[SAMPLE_LENGTH];
        static float pre_mv[SAMPLE_LENGTH];
        static uint8_t z_flags[SAMPLE_LENGTH];
        memset(z_flags, 0, sizeof(z_flags));
        live_iir.warmup(sample_noisy_ecg[0], 128);
        for (int i = 0; i < SAMPLE_LENGTH; i++) {
            work_mv[i] = sample_noisy_ecg[i];
            pre_mv[i] = live_iir.process(work_mv[i], false);
            write_model_input(i, pre_mv[i]);
        }
        uint32_t t0 = micros();
        if (interpreter->Invoke() != kTfLiteOk) {
            Serial.println("[LOI] Invoke() that bai!");
            delay(1000);
            return;
        }
        float ms = (micros() - t0) / 1000.0f;
        Serial.printf("[KET QUA] Cascade suy luan %d mau: %.2f ms\n", SAMPLE_LENGTH, ms);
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

    SampleFrame& frame = sample_frames[buf_idx];
    static float work_mv[SAMPLE_LENGTH];

    // 1. Anti-Clip Guard: Hermite cho clip ngắn (<=10 mẫu), đánh dấu đóng băng cho clip dài
    int raw_sat_cnt = 0, repaired_cnt = 0, long_cnt = 0;
    apply_anticlip_guard(
        frame.raw_mv, work_mv, frame.flags, SAMPLE_LENGTH,
        &raw_sat_cnt, &repaired_cnt, &long_cnt);

    // 2. Chạy chuỗi IIR tiền xử lý (liên tục giữa các frame, đóng băng trạng thái trong đoạn clip dài)
    if (!live_iir_primed) {
        live_iir.warmup(work_mv[0], 128);
        live_iir_primed = true;
    }
    for (int i = 0; i < SAMPLE_LENGTH; i++) {
        bool freeze_iir = (frame.flags[i] & FLAG_CLIP_LONG) != 0;
        float y = live_iir.process(work_mv[i], freeze_iir);
        frame.iir_mv[i] = y;
        write_model_input(i, y);  // ĐƯA ĐẦU RA IIR 50Hz THẲNG VÀO DW-CNN (CASCADE)
    }

    // 3. Suy luận DW-CNN INT8 MAC16 trên tín hiệu đã triệt nhiễu 50 Hz
    if (interpreter->Invoke() != kTfLiteOk) {
        Serial.println("[LOI] Invoke() that bai!");
    } else {
        int sqi_pct = compute_window_sqi(
            frame.raw_mv, frame.iir_mv, frame.flags, SAMPLE_LENGTH, repaired_cnt, long_cnt);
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
