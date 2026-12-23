# ECG Denoising using Deep Wavelet CNN (DW-CNN) & ESP32 TinyML Deployment

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.15-orange.svg)](https://tensorflow.org/)
[![Hardware](https://img.shields.io/badge/Hardware-ESP32%20%2B%20AD8232-red.svg)](https://www.espressif.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Dự án nghiên cứu, tái hiện (reproduce) và triển khai thực tế hệ thống khử nhiễu tín hiệu điện tâm đồ (**ECG Signal Denoising**) dựa trên kiến trúc **DW-CNN (Deep Wavelet Convolutional Neural Network)**, kết hợp tiền xử lý **Cascade IIR 50 Hz + Anti-Clip Guard**, lượng tử hóa **INT8** và tối ưu hóa **Xtensa LX6 MAC16 đa nhân** trên vi điều khiển **ESP32-D0WD-V3 (TinyML)**.

---

## 1. Tổng quan & Điểm nổi bật

Tín hiệu ECG thực tế thường bị suy giảm mạnh bởi 3 nhóm nhiễu chính:
- **Baseline Wander (BW)**: Trôi đường đẳng điện tần số thấp do hô hấp và cử động.
- **Electrode Motion (EM)**: Nhiễu dịch chuyển tiếp xúc điện cực - da, chồng lấp phổ với phức hợp QRS.
- **Muscle Artifact (MA)**: Nhiễu điện cơ tần số cao do co cơ.

### Đóng góp chính trong repository
- **Mô hình học sâu (`training/`)**: Tái hiện DW-CNN (Haar `DWT1D_Pooling` / `IDWT1D_UpSampling` + skip connections) cùng nghiên cứu đối chứng (**ModelNet1**, **DNN_DAN**, **FCN**) trên 3 loại nhiễu (BW, EM, MA) và 3 mức SNR (`0 dB`, `1.25 dB`, `5 dB`).
- **Triển khai nhúng ESP32 (`firmware/`)**:
  - Lượng tử hóa INT8 TFLite (~445 KB Flash footprint, ~180 KB Tensor Arena RAM).
  - Tối ưu hóa kernel tích chập hợp ngữ **Xtensa LX6 MAC16** và chạy song song 2 nhân.
  - Chuỗi lọc thực tế **Anti-Clip (Hermite) → IIR (HPF 0.30 Hz + Notch 50 Hz Q=6) → DW-CNN INT8**.
  - Bộ thu thập dữ liệu, vẽ sóng trực tiếp qua USB UART (`plot_ecg_serial.py`), sơ đồ nối dây (`.drawio`/`.svg`/`.png`) và các bản ghi đo thực tế.
- **Tài liệu & Công cụ (`docs/`, `tools/`)**: Tách riêng tài liệu thuyết minh, BOM & hướng dẫn hàn mạch, nhật ký kĩ thuật các môn học (`.docx`), cùng mã nguồn sinh biểu đồ và báo cáo.

---

## 2. Cấu trúc thư mục

```text
ECG/
├── training/                           # Huấn luyện & đánh giá mô hình DW-CNN (Py/TF)
│   ├── src/
│   │   ├── config.py                   # Cấu hình siêu tham số, đường dẫn dữ liệu
│   │   ├── main.py                     # Pipeline huấn luyện và đánh giá chính
│   │   ├── evaluation.py               # Đánh giá RMSE, SNR
│   │   ├── evaluation2.py              # Đánh giá mở rộng: MAE, MSE, Cosine, PRD, PSNR
│   │   ├── models/                     # DW-CNN, ModelNet1, DNN_DAN, FCN & custom DWT/IDWT
│   │   ├── preprocessing/              # Tiền xử lý & phối trộn nhiễu MITDB/NSTDB
│   │   └── utils/                      # Hàm đo chỉ số và vẽ đồ thị
│   ├── results/                        # Bảng số liệu CSV, biểu đồ & báo cáo kỹ thuật
│   ├── download_data.py                # Tải tự động 10 bản ghi MITDB + 3 nhiễu NSTDB
│   ├── debug_models.py                 # Kiểm tra kiến trúc các mô hình
│   ├── GPU_SETUP.md                    # Hướng dẫn thiết lập CUDA/cuDNN
│   ├── run.md                          # Hướng dẫn chạy huấn luyện chi tiết
│   ├── requirements.txt
│   └── README.md
│
├── firmware/                           # Triển khai TinyML trên ESP32 & cảm biến AD8232
│   ├── esp32_ecg_dwcnn/                # Arduino sketch hoàn chỉnh
│   │   ├── esp32_ecg_dwcnn.ino         # Chương trình chính (RUN_MODE 0: Self-test, 1: Live)
│   │   ├── conv_esp32_mac16.{h,cpp}    # Kernel tích chập Xtensa LX6 MAC16 + đa nhân
│   │   ├── model_data.h                # Trọng số INT8 dạng C header
│   │   └── sample_ecg_data.h           # Mẫu tín hiệu MIT-BIH nhúng sẵn để tự kiểm tra
│   ├── models/                         # File TFLite INT8 (256 & 512 mẫu)
│   │   ├── dw_cnn_256_int8.tflite
│   │   └── dw_cnn_512_int8.tflite
│   ├── captures/                       # Dữ liệu ghi đo thực tế qua UART
│   │   ├── ecg_capture_256x6/
│   │   ├── ecg_capture_cascade/
│   │   └── ecg_run_30min/
│   ├── wiring_diagrams/                # Sơ đồ nối dây ESP32 + AD8232 (.drawio/.svg/.png)
│   ├── export_model_for_esp32.py       # Lượng tử hóa INT8 & xuất C header từ checkpoint
│   ├── verify_cascade_pipeline.py      # Kiểm định offline chuỗi Anti-Clip -> IIR -> DW-CNN
│   ├── plot_ecg_serial.py              # Vẽ sóng ECG realtime qua USB UART & xuất báo cáo
│   ├── tflite_verification.png         # Biểu đồ kiểm chứng INT8 vs Float32
│   ├── requirements-plot.txt
│   └── README.md
│
├── docs/                               # Toàn bộ tài liệu dự án
│   ├── overview/                       # Thuyết minh phương pháp & hướng dẫn chạy tổng quát
│   │   ├── OVERVIEW.md
│   │   └── run.md
│   ├── hardware/                       # Danh sách linh kiện (BOM) & hướng dẫn hàn/nối mạch
│   │   ├── DANH_SACH_LINH_KIEN_CAN_MUA.md
│   │   ├── DANH_SACH_LINH_KIEN_CAN_MUA_ESP32_ECG.md
│   │   ├── DANH_SACH_LINH_KIEN_TIEP_KIEM_DEMO_ESP32_ECG.md
│   │   ├── DANH_SACH_LINH_KIEN_TIEP_KIEM_DEMO_ESP32_ECG.docx
│   │   └── HUONG_DAN_NOI_VA_HAN_MACH_ESP32_ECG.md
│   └── reports/                        # Nhật ký kĩ thuật (.docx) & phụ lục cập nhật
│       ├── Nhat_ki_Ki_thuat_Thiet_bi_Do_va_Khu_nhieu_ECG_ESP32_TinyML.docx
│       ├── Nhat_ki_Ki_thuat_Loc_nhieu_ECG_Xu_ly_tin_hieu_so_DSP_MATLAB.docx
│       ├── Nhat_ki_Ki_thuat_Mon_Xu_Ly_Tin_Hieu_So_DSP.docx
│       └── README_CAP_NHAT_NHAT_KY_VI_XU_LY_CASCADE_ANTICLIP.md
│
├── tools/                              # Công cụ sinh báo cáo Word (.docx) & biểu đồ
│   ├── doc_generator/                  # Sinh Nhật ký môn Kĩ thuật Vi xử lý (ESP32 TinyML)
│   ├── dsp_generator/                  # Sinh Nhật ký môn Xử lý Tín hiệu Số (DSP/MATLAB)
│   ├── generate_dsp_diagrams.py        # Sinh biểu đồ phân tích DSP từ dữ liệu thực
│   └── assets/                         # Kho hình ảnh & biểu đồ phục vụ báo cáo
│       ├── downloaded_images/
│       ├── dsp_diagrams/
│       └── generated_diagrams/
│
├── requirements.txt                    # Thư viện Python dùng chung
├── LICENSE
└── README.md
```

---

## 3. Điều hướng nhanh

| Nhu cầu | Tài liệu |
| :--- | :--- |
| Hiểu sâu kiến trúc DW-CNN & phương pháp | [docs/overview/OVERVIEW.md](docs/overview/OVERVIEW.md) |
| Chạy lại toàn bộ thực nghiệm huấn luyện | [training/run.md](training/run.md) · [training/README.md](training/README.md) |
| Xem báo cáo phân tích kết quả học sâu | [training/results/BAO_CAO_DU_AN_KHU_NHIỄU_ECG.md](training/results/BAO_CAO_DU_AN_KHU_NHIỄU_ECG.md) |
| Nạp firmware & chạy ESP32 TinyML | [firmware/README.md](firmware/README.md) |
| Mua linh kiện, hàn chân & nối mạch AD8232 | [docs/hardware/HUONG_DAN_NOI_VA_HAN_MACH_ESP32_ECG.md](docs/hardware/HUONG_DAN_NOI_VA_HAN_MACH_ESP32_ECG.md) |
| Xem bản cập nhật Cascade IIR + Anti-Clip | [docs/reports/README_CAP_NHAT_NHAT_KY_VI_XU_LY_CASCADE_ANTICLIP.md](docs/reports/README_CAP_NHAT_NHAT_KY_VI_XU_LY_CASCADE_ANTICLIP.md) |

---

## 4. Hướng dẫn nhanh (Quickstart)

### 4.1. Cài đặt môi trường

```bash
conda create -n ecg_env python=3.11 -y
conda activate ecg_env
pip install -r requirements.txt
```

### 4.2. Tải dữ liệu & huấn luyện mô hình (`training/`)

```bash
cd training
python download_data.py                   # Tải 10 bản ghi MITDB + 3 file nhiễu NSTDB (~35 MB)
python -m src.preprocessing.data_loader   # Phân đoạn 4096 mẫu, trộn SNR 0 / 1.25 / 5 dB
python -m src.main                        # Huấn luyện & đánh giá DW-CNN, ModelNet1, DNN_DAN, FCN
```

### 4.3. Xuất mô hình, kiểm chứng & triển khai ESP32 (`firmware/`)

```bash
# 1. Lượng tử hóa INT8 & xuất C header (tạo file .tflite trong firmware/models/)
python firmware/export_model_for_esp32.py

# 2. Kiểm định offline chuỗi Anti-Clip -> IIR -> DW-CNN INT8
python firmware/verify_cascade_pipeline.py

# 3. Thu và vẽ sóng ECG realtime qua USB UART
pip install -r firmware/requirements-plot.txt
python firmware/plot_ecg_serial.py --baud 921600
```

> **Lưu ý Arduino IDE**: Mở `firmware/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino`, chọn **Partition Scheme: `Huge APP (3MB No OTA/1MB SPIFFS)`**, và đặt `RUN_MODE 0` (tự kiểm tra bằng dữ liệu MIT-BIH nhúng sẵn) hoặc `RUN_MODE 1` (đọc tín hiệu từ AD8232).

### 4.4. Tái tạo biểu đồ & báo cáo Word (`tools/`)

```bash
python tools/generate_dsp_diagrams.py
python tools/doc_generator/generate_all_diagrams.py
python tools/doc_generator/build_document.py
python tools/dsp_generator/build_dsp_document.py
```

---

## 5. Kết quả thực nghiệm chính

### 5.1. So sánh hiệu năng khử nhiễu (Tập kiểm thử MITDB + NSTDB)

| SNR đầu vào | Loại nhiễu | Mô hình | RMSE ↓ | SNR (dB) ↑ | PRD (%) ↓ | PSNR (dB) ↑ | Cosine ↑ |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **0.00 dB** | **BW** | **DW_CNN** | **0.3547** | **5.23** | **86.22%** | **19.34** | **0.8737** |
| 0.00 dB | BW | ModelNet1 | 0.6135 | 0.46 | 154.76% | 14.28 | 0.2767 |
| 0.00 dB | BW | DNN_DAN | 0.1793 | 11.66 | 43.28% | 25.78 | 0.9504 |
| 0.00 dB | BW | FCN | 0.1848 | 11.38 | 44.74% | 25.50 | 0.9483 |
| **0.00 dB** | **EM** | **DW_CNN** | **0.3609** | **4.69** | **90.11%** | **18.69** | **0.8430** |
| 0.00 dB | EM | DNN_DAN | 0.2310 | 8.59 | 57.73% | 22.59 | 0.9168 |
| **0.00 dB** | **MA** | **DW_CNN** | **0.3437** | **5.07** | **88.02%** | **19.20** | **0.8599** |
| 0.00 dB | MA | DNN_DAN | 0.2055 | 9.45 | 53.99% | 23.58 | 0.9291 |
| **1.25 dB** | **BW** | **DW_CNN** | **0.2256** | **9.09** | **57.15%** | **23.20** | **0.9315** |
| **5.00 dB** | **BW** | **DW_CNN** | **0.1853** | **10.96** | **46.76%** | **25.08** | **0.9499** |

Chi tiết đầy đủ xem tại [training/results/final_evaluation_results.csv](training/results/final_evaluation_results.csv) và [training/results/final_evaluation_metrics_extended.csv](training/results/final_evaluation_metrics_extended.csv).

### 5.2. Thông số triển khai TinyML trên ESP32

- **Số tham số**: 399,361 parameters.
- **Kích thước mô hình INT8**: **445.66 KB** (Flash footprint).
- **RAM tính toán (Tensor Arena)**: **180 KB** (phù hợp SRAM 320 KB của ESP32).
- **Kiểm chứng cửa sổ 512 mẫu**: SNR tăng từ `-4.10 dB` lên `+6.07 dB` (**+10.17 dB**).
- **Pipeline Cascade trên chip (TC07, 15s UART 921600 baud)**: `3,072` mẫu nhận / `0` mất, suy giảm nhiễu 50 Hz đạt **+26.5 dB (IIR)** và **+31.8 dB (Cascade IIR → DW-CNN)**.

---

## 6. Lưu ý an toàn điện

> **Cảnh báo:** Mạch thử nghiệm ESP32 + AD8232 cấp nguồn qua USB laptop và/hoặc breadboard **không phải thiết bị y tế và không có cách ly bệnh nhân**. Chỉ kiểm thử đường analog trên bàn bằng nguồn ECG giả lập; không nối điện cực trực tiếp lên người khi mạch đang cắm USB.

---

## 7. Tham khảo (References)

- **Bài báo gốc**: *"A novel deep wavelet convolutional neural network for actual ECG signal denoising"*, Yanrui Jin et al., **Biomedical Signal Processing and Control (BSPC)**, Vol. 87, Part A, 105480, 2024.
- **Cơ sở dữ liệu**: PhysioNet MIT-BIH Arrhythmia Database (`MITDB`) & MIT-BIH Noise Stress Test Database (`NSTDB`).
