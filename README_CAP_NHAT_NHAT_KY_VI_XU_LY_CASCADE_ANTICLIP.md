# Tài liệu Đính kèm & Hướng dẫn Cập nhật Nhật ký Kỹ thuật — Môn Kĩ thuật Vi xử lý (ET3220)

> **Phạm vi:** Tài liệu đính kèm này bổ sung và chỉ rõ các vị trí cần chỉnh sửa trong file [Nhat_ki_Ki_thuat_Thiet_bi_Do_va_Khu_nhieu_ECG_ESP32_TinyML.docx](Nhat_ki_Ki_thuat_Thiet_bi_Do_va_Khu_nhieu_ECG_ESP32_TinyML.docx) (**KHÔNG sửa trực tiếp file `.docx` gốc** do nhiều thành viên đang cùng chỉnh sửa).
>
> **Ranh giới môn học:** File này chỉ bao phủ phần **phần cứng, ngoại vi, kiến trúc nhúng, tối ưu bộ nhớ/độ trễ, giao thức UART và kiểm thử trên chip ESP32-D0WD-V3 + AD8232** của môn *Kĩ thuật Vi xử lý*. Phần phân tích phổ FFT, hàm truyền cực-không, sweep 60 cửa sổ MIT-BIH và toán học nội suy Hermite được trình bày chi tiết ở [Nhat_ki_Ki_thuat_Mon_Xu_Ly_Tin_Hieu_So_DSP.docx](Nhat_ki_Ki_thuat_Mon_Xu_Ly_Tin_Hieu_So_DSP.docx) (*Tuần 19 & Phụ lục D–E*).
>
> **Ngày cập nhật:** `20/12/2026` · **Phần cứng kiểm chứng:** ESP32 DevKit V1 (`ESP32-D0WD-V3`, CH340 `/dev/ttyUSB0`) + AD8232, nguồn USB laptop (không pin/linh kiện phụ), chân `LO+` hở khi nạp/test bàn.

---

## 1. Tóm tắt thay đổi kiến trúc nhúng (Cũ vs Mới)

```mermaid
flowchart LR
    subgraph OLD["Luồng cũ (chạy song song để so sánh)"]
        direction LR
        A1["ADC1_CH6\n(adc-2048)*3.3/4095"] --> B1["IIR 3 tầng\nHPF 0.5 + N50(Q=30) + LPF 40"]
        A1 --> C1["DW-CNN INT8\n(đưa raw trực tiếp)"]
    end
    subgraph NEW["Luồng mới (Cascade + Anti-Clip trên ESP32)"]
        direction LR
        A2["ADC1_CH6 + esp_adc_cal\n(eFuse Vref=1128 mV)"] --> G2["Anti-Clip Guard\nHermite ≤10 | Freeze >10"]
        G2 --> B2["Pre-IIR 2 tầng\nHPF 0.30 + N50(Q=6)"]
        B2 --> C2["DW-CNN INT8 MAC16\n2-Core (577.2 ms)"]
    end
```

| Hạng mục | Phiên bản cũ (trong `.docx` hiện tại) | Phiên bản mới (đã nạp & đo thật) |
| :--- | :--- | :--- |
| Kiến trúc xử lý | Song song `Raw` / `IIR 3 tầng` / `DW-CNN(raw)` | **Nối tiếp (Cascade):** `ADC Cal → Anti-Clip → Pre-IIR 2 tầng → DW-CNN` |
| Đọc & quy đổi ADC | `analogRead()` + `((adc-2048)*3.3/4095)` | **`analogRead()` 1 lần + `esp_adc_cal_raw_to_voltage()`** (hiệu chuẩn eFuse 1 lần khi boot, đo `dc_base` nghỉ) |
| Bộ lọc tiền xử lý C++ | `EcgIirChain` 3 tầng (`88 B` RAM, `0.66 µs/mẫu`) gồm `HPF 0.5 + Notch 50 Q=30 + LPF 40` | **`EcgPreIirChain` 2 tầng (`64 B` RAM, `0.49 µs/mẫu`)**: `HPF 0.30 Hz + Notch 50 Hz Q=6.0` (bỏ `LPF 40`, có macro `ENABLE_PRE_HPF`) |
| Chống bão hòa (Clipping) | Chỉ gắn bit cờ `0x02` (`adc<=10 \|\| adc>=4085`) | **2 tầng:** `FLAG_CLIP_REPAIRED (0x04)` nội suy Hermite cho run `≤10` mẫu; `FLAG_CLIP_LONG (0x08)` đóng băng trạng thái IIR + `SQI=0` cho run `>10` mẫu |
| Vị trí chạy IIR | Bên trong `ecg_sampler_task` (360 Hz) | **`apply_anticlip_guard()` + `live_iir`** chạy liền mạch trong `loop()` trước `DW-CNN` để có đủ ngữ cảnh trái/phải |
| Bộ đệm Serial & `flags` | UART TX 4,608 B (tài liệu cũ) / 16,384 B (code); `flags` 2 bit (`0x01`, `0x02`) | TX **`16,384 B` @ `921600` baud**; giữ 9 cột Serial, mở rộng **`flags` 4 bit (`0x01`–`0x08`)** |
| Lệnh Serial điều khiển | `B`/`BENCH`, `R`/`RESET_STATS` | Bổ sung **`C`/`CAL_DC`** (hiệu chuẩn lại `adc_dc_base_mv`), nâng cấp **`BENCH`** đo thẳng Cascade + Hermite |
| Bộ nhớ biên dịch (`huge_app`) | Ghi `804–813 KB` Flash / `22–24 KB` static RAM | **`834,193 B` Flash (26%)** / **`37,532 B` RAM tĩnh (11%)** / Arena **`92,068 B`** / Heap còn **`164 KB`** |

---

## 2. Bản đồ chỉnh sửa chi tiết theo từng Tuần trong file `.docx` Vi xử lý

> Dùng bảng này khi các thành viên mở [Nhat_ki_Ki_thuat_Thiet_bi_Do_va_Khu_nhieu_ECG_ESP32_TinyML.docx](Nhat_ki_Ki_thuat_Thiet_bi_Do_va_Khu_nhieu_ECG_ESP32_TinyML.docx) để cập nhật đúng vị trí mà không làm hỏng phần của nhau.

| Tuần / Mục trong `.docx` | Hành động | Nội dung cần cập nhật / bổ sung | File & dòng code đối chiếu |
| :--- | :--- | :--- | :--- |
| **Tuần 5 — Mục 4** (*Kiểm tra ngõ vào ADC1_CH6*) | **Bổ sung** | Thêm số đo thực tế **`esp_adc_cal` (`eFuse Vref = 1128 mV`)**, `dc_base = 1666–1675 mV` khi boot, và mức ADC nghỉ thực tế (~`1855` khi `LO+` hở) thay cho giả định lý tưởng `2048` (`1.65 V`). | `esp32_ecg_dwcnn.ino` (`adc_chars`, `read_calibrated_base_mv()`) |
| **Tuần 11 — Mục 2** (*Dải làm việc ADC1_CH6*) | **Bổ sung** | Nêu rõ hiện tượng `ADC_11db` chạm rail `0/4095` (thực đo `16.86%` trên `ecg_capture_256x6`: 98 mẫu ở `0`, 159 mẫu ở `4095`), giới hạn vật lý khi không thêm linh kiện, và ghi chú giải pháp phần cứng mở rộng sau này (**cầu chia áp `10 kΩ / 47 kΩ`** kéo `0..3.3 V → 0..2.72 V`). | `ecg_capture_256x6/ecg_recording.csv` |
| **Tuần 13 — Mục 2 & 3** (*Task thu mẫu & Double Buffer*) | **Chỉnh sửa** | Cập nhật luồng: `ecg_sampler_task` (Core 1, Pri 3) chỉ đọc `analogRead()` **1 lần**, kiểm tra rail `<=10 \|\| >=4085` và đổi mV qua `esp_adc_cal_raw_to_voltage()`; khâu Anti-Clip & Pre-IIR chuyển sang `loop()` khi đủ frame 256 mẫu để đủ ngữ cảnh nội suy `ctx=4` và tiết kiệm tải ISR/task thu. | `esp32_ecg_dwcnn.ino` (`ecg_sampler_task()`, `loop()`) |
| **Tuần 14 — Mục 2 & 3** (*UART TX buffer & độ trễ*) | **Chỉnh sửa** | Sửa giá trị UART TX buffer từ `4,608 B` lên **`16,384 B`** (tốc độ `921600` baud). Cập nhật độ trễ mới: `Pre-IIR` **`0.127 ms / 256 mẫu` (`0.49 µs/mẫu`)** + `DW-CNN MAC16` **`577.22 ms`** (vẫn `< 711.11 ms`). | `esp32_ecg_dwcnn.ino` (`setup()`, `run_cascade_benchmark_onchip()`) |
| **Tuần 15 — Mục 4** (*Phần mềm `plot_ecg_serial.py`*) | **Chỉnh sửa** | Giữ 9 cột Serial nhưng cập nhật nhãn 3 đường sóng (`Raw ECG (ADC Cal)`, `IIR (HPF 0.3Hz + Notch 50Hz Q=6)`, `Cascade IIR -> DW-CNN INT8`), hỗ trợ giải mã bit `0x04`/`0x08`, bổ sung thống kê `peak_50hz` + mức suy giảm dB và tỷ lệ cửa sổ bị loại vào `ecg_report.json`/`txt`. | `esp32_deployment/plot_ecg_serial.py` |
| **Tuần 16 — Mục 2** (*`RUN_MODE 0/1` & lệnh Serial*) | **Bổ sung** | Cả `RUN_MODE 0` và `RUN_MODE 1` đều chạy qua chuỗi `Pre-IIR → DW-CNN`. Bổ sung lệnh **`CAL_DC` / `C`** để hiệu chuẩn lại `dc_base` mà không cần reset. Thêm cảnh báo **không gửi `BENCH` giữa lúc đang stream** (~2.3 s block `loop()` gây rơi `1,024` mẫu). | `esp32_ecg_dwcnn.ino` (`handle_serial_commands()`) |
| **Tuần 17 — Mục 3** (*Tài nguyên bộ nhớ đo thật*) | **Chỉnh sửa** | Cập nhật bảng đo thực tế từ `arduino-cli` (`esp32:esp32 2.0.17`, `huge_app`): Flash **`834,193 B` (26%)**, RAM tĩnh **`37,532 B` (11%)**, `EcgPreIirChain` **`64 B`**, Arena **`92,068 B`**, Heap còn lại **`164 KB`**. | Build log `arduino-cli compile` + Serial boot log |
| **Tuần 18 — Mục 1 & 2** (*Kiểm thử bàn thí nghiệm & TC*) | **Bổ sung** | Thêm 3 kịch bản kiểm thử mới **`TC06`–`TC08`** (xem Mục 4 bên dưới), ghi nhận thực chứng `dropped = 0 (0.00000%)`, `359.9714 Hz`, `jitter p95 = 0.0032 ms` trên `/dev/ttyUSB0`, và nhắc lại **cảnh báo an toàn điện** (USB laptop không có cách ly y tế). | `ecg_capture_cascade/ecg_report.txt` |
| **Tuần 19 — Mục 5** (*Đường ống thời gian thực & Kiểm chứng*) | **Bổ sung** | Chèn bảng kết quả **`BENCH` Cascade** đo trực tiếp trên silicon ESP32 (Mục 3 bên dưới), đối chứng trực tiếp `DW-CNN(raw)` vs `Cascade(IIR → DW-CNN)`. | Serial boot log `/dev/ttyUSB0` |
| **Phụ lục A.3** (`esp32_ecg_dwcnn.ino`) | **Thay thế** | Thay toàn văn bằng bản mã nguồn Cascade + Anti-Clip mới. | `esp32_deployment/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino` |
| **Phụ lục B.2** (`plot_ecg_serial.py`) | **Thay thế** | Thay toàn văn bằng bản mới có thống kê 50 Hz dB và clip 2 tầng. | `esp32_deployment/plot_ecg_serial.py` |
| **Phụ lục D** (*Sổ tay gỡ lỗi thực chiến*) | **Bổ sung** | Thêm 3 lỗi mới (Mục 5 bên dưới): CH340 `error -71`, `BENCH` giữa stream gây rớt 1,024 mẫu, và bão hòa `ADC_11db`. | `journalctl -k` & log `task-112` / `task-116` |
| **Phụ lục E** (*Bảng đối chiếu chỉnh sửa Slide*) | **Bổ sung** | Thêm 1 dòng tổng hợp: *"Cập nhật kiến trúc Cascade `ADC Cal → Anti-Clip → IIR 50Hz → DW-CNN`, thay số Flash/RAM/BENCH và số đo live 0% loss"*. | Tài liệu này |

---

## 3. Số liệu đo trực tiếp trên chip ESP32 (dán vào Tuần 17 & Tuần 19)

### 3.1. Tài nguyên & hiệu chuẩn phần cứng (`ESP32-D0WD-V3`, `240 MHz`, `Huge APP`)
```text
Flash sử dụng:       834,193 B / 3,145,728 B (26%)
RAM tĩnh (global):    37,532 B /   327,680 B (11%)
Tensor Arena dùng:    92,068 B (90 KB)
Heap tự do sau init:     164 KB (Max alloc trước Arena: 110,580 B)
Hiệu chuẩn ADC:      eFuse Vref (vref = 1128 mV), dc_base = 1666.23 – 1675.69 mV
Cấu trúc Pre-IIR:    64 B RAM | 0.127 ms / 256 mẫu (0.49 us/mẫu)
DW-CNN MAC16 2-Core: fast = 31, fallback = 0 | 577.22 ms / 256 mẫu (< 711.11 ms)
Unit test MAC16 ASM: 6 kích thước × 3 init_acc → PASS 100%
```

### 3.2. Kết quả `BENCH` trực tiếp trên ESP32 (bằng chứng Tuần 19)

| Kịch bản on-chip (256 mẫu) | Raw | `DW-CNN(raw)` (cũ) | `Pre-IIR` (`HPF 0.3 + N6`) | **`Cascade (IIR → CNN)` (mới)** |
| :--- | :---: | :---: | :---: | :---: |
| MIT-BIH gốc (`SNR_AC`) | `10.32 dB` | `7.93 dB` | `15.08 dB` | **`16.05 dB`** |
| MIT-BIH + BW + `50.0 Hz` (`0.25`) | `2.84 dB` (`f=0.2373`) | `8.38 dB` (`f=0.0032`) | `8.76 dB` (`f=0.0153`) | **`13.37 dB` (`f=0.0024`)** |
| MIT-BIH + BW + `50.7 Hz` (`0.25`) | `2.88 dB` (`f=0.2474`) | `7.76 dB` (`f=0.0049`) | `8.45 dB` (`f=0.0430`) | **`11.22 dB` (`f=0.0045`)** |
| Clip ngắn đỉnh R (`sat=5`, Hermite) | RMSE `0.0474` / err `0.461` | — | — | **RMSE `0.0041` (−91.4%) / err `0.036` (−92.2%)** |

---

## 4. Kịch bản kiểm thử mới bổ sung cho Tuần 18 (`TC06–TC08`)

| Mã TC | Mục tiêu kiểm thử | Điều kiện / Lệnh | Kết quả thực đo | Trạng thái |
| :--- | :--- | :--- | :--- | :---: |
| **TC06** | Hiệu chuẩn eFuse ADC & Cascade `BENCH` trên silicon | Reset board `/dev/ttyUSB0`, đọc log boot (`921600` baud) | `eFuse Vref = 1128 mV`, `dc_base = 1666.23 mV`, `fast=31`, `fallback=0`, `Pre-IIR 0.127 ms`, `CNN 577.22 ms` | **PASS** |
| **TC07** | Kiểm chứng truyền stream 15s sạch (không ngắt `BENCH`) | `plot_ecg_serial.py --port /dev/ttyUSB0 --baud 921600 --headless --duration 15 --save-dir esp32_deployment/ecg_capture_cascade` | **`3,072` mẫu nhận / `0` mất (`0.00000%`)**, `359.9714 Hz`, jitter `p50/p95/p99 = 0.0002 / 0.0032 / 0.0269 ms` (`max = 0.0592 ms`), 50 Hz giảm **`+26.5 dB` (IIR)** / **`+31.8 dB` (Cascade)** | **PASS** |
| **TC08** | Xác định ảnh hưởng của lệnh `BENCH` gửi giữa luồng | Chạy cùng lệnh TC07 nhưng thêm `--run-bench` | Phát hiện `dropped = 1,024` mẫu (`~2.3 s` block `loop()`) → rút kinh nghiệm vận hành chuẩn: chỉ dùng `BENCH` khi khởi động hoặc đo tĩnh | **ĐÃ GHI NHẬN** |

> **Lưu ý an toàn điện cho Tuần 18:** Cả mạch hiện tại cấp nguồn trực tiếp từ USB laptop (không có pin cách ly). Không gắn điện cực lên người khi mạch nối USB laptop; tham chiếu hướng dẫn AN của Analog Devices (`AD8232-EVALZ`) và [HUONG_DAN_NOI_VA_HAN_MACH_ESP32_ECG.md](HUONG_DAN_NOI_VA_HAN_MACH_ESP32_ECG.md).

---

## 5. Các mục gỡ lỗi mới bổ sung cho Phụ lục D (Vi xử lý)

1. **USB CH340 không nhận / rớt cổng (`device descriptor read/64, error -71`):** Kiểm tra trực tiếp bằng `journalctl -k` và `/dev/serial/by-id`. Do tiếp xúc cáp micro-USB lỏng hoặc cáp chất lượng kém; rút cắm lại chắc tay để Linux gắn lại `/dev/ttyUSB0` (`usb-1a86_USB_Serial-if00-port0`).
2. **Gửi `BENCH` giữa lúc đang stream gây `dropped_samples = 1024`:** Do `run_cascade_benchmark_onchip()` chiếm `loop()` khoảng `~2.3 s` (4 lượt suy luận `~577 ms`) khiến `ready_buf_idx` đầy. **Cách xử lý:** không truyền `--run-bench` khi thu dữ liệu kiểm định mất mẫu (firmware đã tự chạy `BENCH` 1 lượt trong `setup()`).
3. **Bão hòa trần `ADC_11db` ở `0/4095` khi không thêm linh kiện:** Firmware đã đo bằng `esp_adc_cal` và xử lý 2 tầng (nội suy đỉnh ngắn `≤10` mẫu, đóng băng IIR + gắn cờ `0x08` cho đoạn dài `>10` mẫu). Nếu phiên bản sau được phép thêm 2 điện trở, mắc cầu chia áp **`10 kΩ / 47 kΩ`** giữa `AD8232 OUTPUT` và `GPIO34` để hạ dải `0..3.3 V → 0..2.72 V`.
4. **Cập nhật định dạng `flags` trong CSV/UART 9 cột (`L,ts_us,raw_mv,iir_mv,dwcnn_mv,sqi,flags,dt_us,dropped`):**
   - `0x01`: `FLAG_LEAD_OFF` (`LO+` hoặc `LO-` mức `HIGH`)
   - `0x02`: `FLAG_SATURATION` (mẫu ADC chạm rail thực `<= 10` hoặc `>= 4085` — giữ trung thực để báo cáo `saturation_pct`)
   - `0x04`: `FLAG_CLIP_REPAIRED` (mẫu thuộc run kẹp ngắn `<= 10` mẫu đã nội suy Hermite)
   - `0x08`: `FLAG_CLIP_LONG` (mẫu thuộc run kẹp dài `> 10` mẫu — IIR đóng băng trạng thái, cửa sổ bị gắn `SQI = 0`)

---

## 6. Đoạn văn mẫu để dán nhanh vào báo cáo/slide Vi xử lý

> *"Trong bản cập nhật thực nghiệm ngày 20/12/2026 trên ESP32-D0WD-V3 + AD8232, hệ thống đã chuyển từ kiến trúc so sánh song song (`IIR` vs `DW-CNN` từ raw) sang đường ống nối tiếp (cascade) `ADC Cal (esp_adc_cal, eFuse Vref = 1128 mV) → Anti-Clip Guard 2 tầng → Pre-IIR 2 tầng (64 B RAM, 0.49 µs/mẫu) → DW-CNN INT8 MAC16 2-Core (577.22 ms)`. Toàn bộ bộ nhớ biên dịch với phân vùng `Huge APP` chỉ chiếm `834,193 B` Flash (26%), `37,532 B` RAM tĩnh (11%), `92,068 B` Tensor Arena và còn trống `164 KB` Heap. Kiểm thử thu thập trực tiếp 15 giây qua `/dev/ttyUSB0` ở `921600` baud đạt `3,072 / 0` mẫu mất (`0.00000%`), tần số thực `359.9714 Hz`, jitter `p95 = 0.0032 ms` và giảm nhiễu nguồn 50 Hz thực tế `+26.5 dB` sau Pre-IIR, `+31.8 dB` sau Cascade."*
