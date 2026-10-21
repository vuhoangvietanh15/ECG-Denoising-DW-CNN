# ECG Denoising using Deep Wavelet CNN (DW-CNN) & ESP32 TinyML Deployment

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.15-orange.svg)](https://tensorflow.org/)
[![Hardware](https://img.shields.io/badge/Hardware-ESP32-red.svg)](https://www.espressif.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Dự án nghiên cứu, tái hiện (reproduce) và triển khai thực nghiệm mô hình học sâu khử nhiễu tín hiệu điện tâm đồ (**ECG Signal Denoising**) dựa trên kiến trúc **DW-CNN (Deep Wavelet Convolutional Neural Network)**, kết hợp tối ưu hóa lượng tử hóa INT8 và triển khai nhúng thực tế lên vi điều khiển **ESP32 (TinyML)**.

---

## 📌 1. Giới thiệu tổng quan (Overview)

Tín hiệu điện tâm đồ (ECG) là công cụ nền tảng trong chẩn đoán các bệnh lý tim mạch. Tuy nhiên, trong môi trường lâm sàng thực tế và đặc biệt trên các thiết bị đeo di động (wearables/smart devices), tín hiệu thường bị suy giảm chất lượng nghiêm trọng bởi 3 loại nhiễu chính:
1. **Baseline Wander (BW)**: Nhiễu trôi đường đẳng điện tần số thấp do hô hấp và cử động ngực.
2. **Electrode Motion (EM)**: Nhiễu dịch chuyển tiếp xúc giữa điện cực và da, có phổ tần số trùng lặp đáng kể với phức hợp sóng QRS.
3. **Muscle Artifact (MA)**: Nhiễu điện cơ do co cơ vận động, có tần số cao và biên độ biến thiên ngẫu nhiên.

### Điểm nổi bật của dự án
- **Kiến trúc DW-CNN**: Thay thế các lớp Max-Pooling và Upsampling truyền thống bằng các phép biến đổi Wavelet rời rạc Haar (**DWT1D_Pooling** và **IDWT1D_UpSampling**) kết hợp Skip Connections để bảo toàn năng lượng và chi tiết cả miền thời gian lẫn tần số (bảo toàn đỉnh sóng P, Q, R, S, T).
- **Thực nghiệm toàn diện**:
  - **Ablation Study**: So sánh đối chứng với **ModelNet1** (dùng Conv Stride=2 / ZeroInsertion thay vì DWT/IDWT).
  - **Comparative Study**: So sánh hiệu năng với các mạng kinh điển gồm **DNN_DAN** (Deep Autoencoder) và **FCN** (Fully Convolutional Network).
  - Khảo sát trên 3 mức tỷ số tín hiệu trên nhiễu (**0 dB**, **1.25 dB**, **5 dB**).
- **Triển khai TinyML trên ESP32**:
  - Lượng tử hóa Post-Training Quantization (PTQ) mô hình DW-CNN về định dạng **INT8 TFLite** với kích thước chỉ **~445 KB** (vừa khít 4MB Flash).
  - Tensor Arena RAM chỉ chiếm **180 KB** (tương thích hoàn hảo với 320 KB SRAM của ESP32).
  - Cung cấp mã nguồn Arduino C++ hoàn chỉnh (`.ino`) và mảng C header (`model_data.h`) để nạp trực tiếp lên ESP32.

---

## 📁 2. Cấu trúc thư mục (Project Structure)

```
ECG/
├── Dunglaibaibao/                      # Mã nguồn huấn luyện & nghiên cứu mô hình
│   ├── src/
│   │   ├── config.py                   # Cấu hình siêu tham số, đường dẫn dữ liệu
│   │   ├── main.py                     # Pipeline huấn luyện và đánh giá chính
│   │   ├── evaluation.py               # Đánh giá chỉ số RMSE, SNR
│   │   ├── evaluation2.py              # Đánh giá mở rộng: MAE, MSE, Cosine, PRD, PSNR
│   │   ├── models/                     # Các kiến trúc mạng học sâu
│   │   │   ├── dw_cnn.py               # Mô hình DW-CNN đề xuất
│   │   │   ├── model_net1.py           # Mô hình ModelNet1 (Ablation study)
│   │   │   ├── dnn_dan.py              # Mạng baseline DNN_DAN
│   │   │   ├── fcn.py                  # Mạng baseline FCN
│   │   │   └── layers/                 # Các custom layer DWT, IDWT, Upsampling
│   │   └── preprocessing/
│   │       └── data_loader.py          # Pipeline tiền xử lý và phối trộn nhiễu
│   ├── download_data.py                # Script tự động tải MITDB & NSTDB từ PhysioNet
│   ├── debug_models.py                 # Script kiểm tra kiến trúc các mạng
│   ├── GPU_SETUP.md                    # Hướng dẫn thiết lập GPU CUDA/cuDNN
│   ├── results/                        # Kết quả thực nghiệm (CSV & biểu đồ đối chứng)
│   │   ├── BAO_CAO_DU_AN_KHU_NHIỄU_ECG.md  # Báo cáo chi tiết kỹ thuật
│   │   ├── final_evaluation_results.csv    # Bảng số liệu đối sánh SNR, RMSE
│   │   ├── final_evaluation_metrics_extended.csv # Chỉ số PRD, PSNR, Cosine, MAE
│   │   └── plots_final/                # Hình vẽ so sánh sóng ECG trước và sau lọc
│   └── requirements.txt                # Thư viện phụ thuộc cho phần huấn luyện
│
├── esp32_deployment/                   # Triển khai phần cứng nhúng TinyML (ESP32)
│   ├── esp32_ecg_dwcnn/
│   │   └── esp32_ecg_dwcnn.ino         # Arduino Sketch nạp lên board ESP32
│   ├── dw_cnn_512_int8.tflite          # Mô hình DW-CNN đã lượng tử hóa INT8 (445 KB)
│   ├── export_model_for_esp32.py       # Script nén, lượng tử hóa và xuất mảng C
│   ├── model_data.h                    # Trọng số mô hình định dạng C header
│   ├── sample_ecg_data.h               # Mẫu tín hiệu 512 điểm thử nghiệm
│   ├── tflite_verification.png         # Biểu đồ kiểm chứng chất lượng INT8 vs Float32
│   └── README.md                       # Hướng dẫn chi tiết nạp board ESP32
│
├── OVERVIEW.md                         # Tài liệu thuyết minh chi tiết phương pháp
├── run.md                              # Hướng dẫn thực thi từng bước (Run Guide)
├── requirements.txt                    # Thư viện dùng chung
└── README.md                           # Tài liệu tổng quan dự án
```

---

## 🚀 3. Hướng dẫn cài đặt & Thực thi (Quickstart)

### 3.1. Cài đặt môi trường
Khuyến nghị sử dụng Python 3.11 trong môi trường Conda:

```bash
conda create -n ecg_env python=3.11 -y
conda activate ecg_env

# Cài đặt các thư viện cần thiết
pip install -r requirements.txt
```

### 3.2. Chuẩn bị dữ liệu (MITDB & NSTDB)
Không cần tải thủ công toàn bộ PhysioNet, dự án cung cấp script tải tự động chỉ 10 bản ghi ECG sạch và 3 file nhiễu (~35 MB):

```bash
cd Dunglaibaibao
python download_data.py
```

### 3.3. Tiền xử lý dữ liệu
Phân đoạn tín hiệu 4096 mẫu, phối trộn các mức SNR (0 dB, 1.25 dB, 5 dB) và chia 80% Train, 10% Val, 10% Test:

```bash
python -m src.preprocessing.data_loader
```

### 3.4. Huấn luyện và Đánh giá mô hình
Chạy toàn bộ pipeline huấn luyện (Ablation và Comparative):

```bash
python -m src.main
```

---

## 📊 4. Kết quả thực nghiệm (Benchmarking)

### 4.1. So sánh hiệu năng khử nhiễu (Dunglaibaibao)

Trích xuất từ kết quả thực nghiệm kiểm thử thực tế trên 3 loại nhiễu và các mức SNR:

| Mức SNR đầu vào | Loại nhiễu | Mô hình | RMSE ↓ | SNR (dB) ↑ | PRD (%) ↓ | PSNR (dB) ↑ | Cosine ↑ |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **0.00 dB** | **BW** (Trôi nền) | **DW_CNN** | **0.3547** | **5.23** | **86.22%** | **19.34** | **0.8737** |
| 0.00 dB | BW | ModelNet1 | 0.6135 | 0.46 | 154.76% | 14.28 | 0.2767 |
| 0.00 dB | BW | DNN_DAN | 0.1793 | 11.66 | 43.28% | 25.78 | 0.9504 |
| 0.00 dB | BW | FCN | 0.1848 | 11.38 | 44.74% | 25.50 | 0.9483 |
| **0.00 dB** | **EM** (Điện cực) | **DW_CNN** | **0.3609** | **4.69** | **90.11%** | **18.69** | **0.8430** |
| 0.00 dB | EM | DNN_DAN | 0.2310 | 8.59 | 57.73% | 22.59 | 0.9168 |
| **0.00 dB** | **MA** (Điện cơ) | **DW_CNN** | **0.3437** | **5.07** | **88.02%** | **19.20** | **0.8599** |
| 0.00 dB | MA | DNN_DAN | 0.2055 | 9.45 | 53.99% | 23.58 | 0.9291 |
| **1.25 dB** | **BW** (Trôi nền) | **DW_CNN** | **0.2256** | **9.09** | **57.15%** | **23.20** | **0.9315** |
| **5.00 dB** | **BW** (Trôi nền) | **DW_CNN** | **0.1853** | **10.96** | **46.76%** | **25.08** | **0.9499** |

*Chi tiết toàn bộ bảng kết quả và phân tích chuyên sâu có trong [BAO_CAO_DU_AN_KHU_NHIỄU_ECG.md](Dunglaibaibao/results/BAO_CAO_DU_AN_KHU_NHIỄU_ECG.md) và [OVERVIEW.md](OVERVIEW.md).*

### 4.2. Triển khai TinyML trên ESP32

- **Số lượng tham số**: 399,361 parameters.
- **Kích thước mô hình INT8**: **445.66 KB** (Flash footprint).
- **RAM tính toán (Tensor Arena)**: **180 KB** (hoạt động tốt trong 320 KB SRAM của ESP32 thông dụng).
- **Mức cải thiện chất lượng tín hiệu thực nghiệm**: **+10.17 dB SNR** (từ -4.10 dB lên +6.07 dB trên cửa sổ 512 mẫu).

---

## 🛠️ 5. Triển khai trên phần cứng ESP32

1. Cài đặt **Arduino IDE** và thêm ESP32 Board Support:
   `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
2. Cài đặt thư viện `EloquentTinyML` hoặc `TensorFlowLite_ESP32`.
3. Mở file `esp32_deployment/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino`.
4. Kết nối board ESP32 qua USB, chọn đúng cổng COM và upload code.

Xem hướng dẫn chi tiết tại [esp32_deployment/README.md](esp32_deployment/README.md).

---

## 📜 6. Tham khảo (References)

- **Bài báo gốc**: *"A novel deep wavelet convolutional neural network for actual ECG signal denoising"*, Yanrui Jin et al., **Biomedical Signal Processing and Control (BSPC)**, Vol. 87, Part A, 105480, 2024.
- **Dữ liệu**: PhysioNet MIT-BIH Arrhythmia Database & MIT-BIH Noise Stress Test Database.
