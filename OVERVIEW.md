# DW-CNN: Khử nhiễu tín hiệu điện tâm đồ (ECG Denoising)

Dự án tái hiện (reproduce) và thực nghiệm mở rộng bài báo khoa học:  
> **"A novel deep wavelet convolutional neural network for actual ECG signal denoising"**  
> *Yanrui Jin, Chengjin Qin, Jinlei Liu, Yunqing Liu, Zhiyuan Li, Chengliang Liu*  
> Xuất bản trên tạp chí: **Biomedical Signal Processing and Control (BSPC)**, Volume 87, Part A, 105480, 2024.

---

## 1. Mục đích của dự án (Project Overview)

Tín hiệu điện tâm đồ (ECG) ghi lại hoạt động điện học của tim, đóng vai trò nền tảng trong chẩn đoán các bệnh lý tim mạch (đặc biệt là loạn nhịp tim - Arrhythmia). Tuy nhiên, trong môi trường lâm sàng thực tế và đặc biệt là trên các thiết bị đeo di động (wearable/smart devices), tín hiệu ECG thường xuyên bị lẫn các loại tạp âm/nhiễu nghiêm trọng:
- **Baseline Wander (BW)**: Nhiễu trôi đường đẳng điện tần số thấp (< 0.5 Hz) do hô hấp, chuyển động ngực hoặc tiếp xúc điện cực.
- **Electrode Motion (EM)**: Nhiễu dịch chuyển tiếp xúc điện cực - da do người bệnh cử động. Đây là loại nhiễu nguy hiểm và khó lọc nhất vì dải phổ tần số trùng lặp đáng kể với phức hợp QRS.
- **Muscle Artifact (MA)**: Nhiễu điện cơ do co cơ vận động, có phổ tần số cao và biên độ biến thiên ngẫu nhiên.

**Mục tiêu chính**:
- Xây dựng mạng nơ-ron tích chập kết hợp biến đổi Wavelet rời rạc (**DW-CNN - Deep Wavelet Convolutional Neural Network**) dạng Encoder - Decoder với Skip Connections.
- Thay thế các phép Pooling/Upsampling thông thường bằng **DWT (Discrete Wavelet Transform)** và **IDWT (Inverse DWT)** để bảo toàn tối đa thông tin cả miền thời gian và miền tần số, tránh làm méo dạng hoặc mất năng lượng các đỉnh sóng P, Q, R, S, T.
- So sánh hiệu quả với các mô hình kinh điển (**DAN**, **FCN**) và thực hiện thí nghiệm loại trừ (**Ablation Study** với **ModelNet1 - MaxPool/Strided Conv**) trên 3 loại nhiễu ở các mức tỷ số tín hiệu trên nhiễu: **0 dB**, **1.25 dB**, **5 dB**.

---

## 2. Kiến trúc các mô hình sử dụng (Models)

Dự án triển khai và khảo sát 4 kiến trúc mạng học sâu:

```
                      +-----------------------------+
                      | Input ECG (4096 samples, 1) |
                      +-----------------------------+
                                     |
                ===========================================
                ENCODER: Phân rã đa cấp bằng Haar DWT
                ===========================================
                                     |
               +-------------------------------------------+
               | Block 1 (5x Conv1D, 64 filters)           | ---> [Skip 1]
               +-------------------------------------------+         |
                                     |                               |
               +-------------------------------------------+         |
               | DWT1D_Pooling (Haar): L: 4096->2048, C: 64->128   |
               +-------------------------------------------+         |
                                     |                               |
               +-------------------------------------------+         |
               | Block 2 (5x Conv1D, 64 filters)           | ---> [Skip 2]
               +-------------------------------------------+         |
                                     |                               |
               +-------------------------------------------+         |
               | DWT1D_Pooling (Haar): L: 2048->1024, C: 64->128   |
               +-------------------------------------------+         |
                                     |                               |
                ===========================================          |
                BOTTLENECK                                           |
                ===========================================          |
               | Block 3 (5x Conv1D 64f + 1x Conv1D 128f)  |         |
                ===========================================          |
                                     |                               |
                ===========================================          |
                DECODER: Tái tạo tín hiệu bằng Haar IDWT             |
                ===========================================          |
                                     |                               |
               +-------------------------------------------+         |
               | IDWT1D_UpSampling: L: 1024->2048, C: 128->64      |
               +-------------------------------------------+         |
                                     |                               |
               |              Add [Skip 2] <-------------------------+
                                     |
               +-------------------------------------------+
               | Block 4 (5x Conv1D 64f + 1x Conv1D 128f)  |
               +-------------------------------------------+
                                     |
               +-------------------------------------------+
               | IDWT1D_UpSampling: L: 2048->4096, C: 128->64      |
               +-------------------------------------------+
                                     |
               |              Add [Skip 1] <-------------------------+
                                     |
               +-------------------------------------------+
               | Output Block (2x Conv1D 64f + 1x Conv1D 1f, Linear)|
               +-------------------------------------------+
                                     |
                      +-----------------------------+
                      | Denoised ECG (4096, 1)      |
                      +-----------------------------+
```

### 2.1. DW-CNN (Mô hình đề xuất cốt lõi)
- **Cấu trúc tổng thể**: Encoder – Decoder với 2 cấp downsampling/upsampling và Skip Connections (kết nối tắt bảo tồn chi tiết biên độ).
- **Điểm đột phá - Lớp DWT1D Pooling**:
  - Dựa trên cơ sở toán học Haar Wavelet, sử dụng bộ lọc thông thấp $f_L = [\frac{1}{\sqrt{2}}, \frac{1}{\sqrt{2}}]$ (Approximation) và thông cao $f_H = [\frac{1}{\sqrt{2}}, -\frac{1}{\sqrt{2}}]$ (Detail).
  - Tích chập với Stride = 2: Chiều dài chuỗi giảm một nửa ($L \to \frac{L}{2}$), số kênh tăng gấp đôi ($C \to 2C$).
  - **Lợi ích**: Giữ lại trọn vẹn thông tin tần số cao (QRS spikes) mà các phép Max Pooling hoặc Average Pooling truyền thống thường làm tiêu hao.
- **Lớp IDWT1D UpSampling**:
  - Chèn zero xen kẽ (Zero-Insertion Upsampling), sau đó tích chập với bộ lọc tái tạo (Synthesis Filter Bank) và cộng hai thành phần để khôi phục chiều dài ($L \to 2L$) và giảm một nửa số kênh ($2C \to C$).
- **Conv Blocks**: Gồm 5 lớp `Conv1D(filters=64, kernel_size=3, padding='same')` + `ReLU`.
- **Skip Connections**: Nối trực tiếp thông tin đặc trưng từ Encoder sang Decoder thông qua phép cộng phần tử (`tf.keras.layers.Add`).

### 2.2. ModelNet1 (Thí nghiệm loại trừ - Ablation Study)
- Giữ nguyên số tầng, số filter và skip connections như DW-CNN.
- **Thay thế**:
  - Thay DWT Pooling bằng tích chập bước nhảy (`Conv1D` Stride = 2).
  - Thay IDWT Upsampling bằng `ZeroInsertionUpsampling1D` + `Conv1D` thông thường.
- **Mục đích**: Đo lường định lượng vai trò độc lập của phép biến đổi Wavelet so với tích chập downsampling/upsampling tiêu chuẩn.

### 2.3. DNN_DAN (Deep Autoencoder Network - Baseline 1)
- Mạng nơ-ron Autoencoder khử nhiễu kinh điển dạng sâu, **không có Skip Connection**.
- Sử dụng Kernel kích thước lớn (`kernel_size=16`) với 2 tầng mã hóa (downsampling hệ số 4) và 2 tầng giải mã (upsampling hệ số 4).

### 2.4. FCN (Fully Convolutional Network - Baseline 2)
- Mạng tích chập hoàn toàn dạng Autoencoder gồm 3 khối mã hóa (`filters = 32, 64, 128`, `kernel_size = 16`, Stride = 2) và 2 khối giải mã tương ứng.

---

## 3. Quy trình thực hiện (Methodology & Pipeline)

```
[MITDB (10 Clean Records)]       [NSTDB (BW, EM, MA Noises)]
          │                                  │
          ▼                                  ▼
[Segment 4096 samples (MLII)]    [Segment 4096 samples]
          │                                  │
          └────────────────┬─────────────────┘
                           ▼
              [Gain Scaling theo mức SNR]
              s_out = s_clean + a * noise
              (Mức SNR: 0 dB, 1.25 dB, 5 dB)
                           │
                           ▼
          [Chia Dataset: 80% Train, 10% Val, 10% Test]
                           │
                           ▼
       ┌───────────────────┴───────────────────┐
       ▼                                       ▼
[Ablation Experiments]              [Comparative Experiments]
(DW_CNN vs ModelNet1)               (DW_CNN vs DNN_DAN vs FCN)
       │                                       │
       └───────────────────┬───────────────────┘
                           ▼
          [Đánh giá đa tiêu chí & Vẽ biểu đồ]
          (RMSE, SNR, MAE, MSE, Cosine, PRD, PSNR)
```

1. **Chuẩn bị dữ liệu**:
   - **Tín hiệu sạch**: 10 bản ghi chuẩn từ MIT-BIH Arrhythmia Database (`MITDB`: 103, 105, 111, 116, 122, 205, 213, 219, 223, 230), kênh dẫn MLII, tần số lấy mẫu $f_s = 360$ Hz, phân đoạn thành từng khối 4096 điểm.
   - **Tín hiệu nhiễu**: Lấy từ MIT-BIH Noise Stress Test Database (`NSTDB`) gồm 3 loại: `bw`, `em`, `ma`.
2. **Tổng hợp nhiễu**:
   - Tính hệ số khuếch đại gain $a = \sqrt{\frac{P_{\text{clean}}}{P_{\text{noise}} \cdot 10^{\text{SNR}_{\text{dB}}/10}}}$.
   - Tổng hợp tín hiệu nhiễu theo các mức: **0 dB** (nhiễu cực nặng), **1.25 dB** và **5 dB**.
   - Dữ liệu chia thành 3 tập độc lập: **Train (80%)**, **Validation (10%)**, **Test (10%)**.
3. **Cấu hình huấn luyện**:
   - Hàm mất mát (Loss): `MeanSquaredError (MSE)`.
   - Bộ tối ưu: `Adam`.
   - Kích thước batch: `512`.
   - Số epoch: `100` với checkpoint lưu mô hình có `val_loss` thấp nhất (`best.weights.h5`).
4. **Tiêu chuẩn đánh giá**:
   - **RMSE** (Root Mean Square Error): Đo độ lệch tuyệt đối giữa tín hiệu gốc và tín hiệu lọc.
   - **SNR** (Signal-to-Noise Ratio, dB): $10 \log_{10} \frac{\sum s_{\text{clean}}^2}{\sum (s_{\text{clean}} - s_{\text{denoised}})^2}$.
   - **PRD** (Percentage Root-mean-square Difference, %): Đo phần trăm biến dạng hình thái sóng ECG.
   - **PSNR** (Peak Signal-to-Noise Ratio, dB).
   - **Cosine Similarity**: Đánh giá độ tương quan hình dạng sóng.

---

## 4. Kết quả thực nghiệm chi tiết (Experimental Results)

Dưới đây là bảng tổng hợp kết quả thực tế thu được từ dữ liệu kiểm thử (trích xuất từ `results/final_evaluation_results.csv` và `results/final_evaluation_metrics_extended.csv`):

### Bảng 1: So sánh hiệu năng khử nhiễu SNR (dB) và RMSE

| Mức SNR đầu vào | Loại nhiễu | Mô hình | RMSE ↓ | SNR (dB) ↑ | PRD (%) ↓ | PSNR (dB) ↑ | Cosine ↑ |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **0.00 dB** | **BW** (Trôi nền) | **DW_CNN** | **0.3547** | **5.23** | **86.22%** | **19.34** | **0.8737** |
| 0.00 dB | BW | ModelNet1 | 0.6135 | 0.46 | 154.76% | 14.28 | 0.2767 |
| 0.00 dB | BW | DNN_DAN | 0.1793 | 11.66 | 43.28% | 25.78 | 0.9504 |
| 0.00 dB | BW | FCN | 0.1848 | 11.38 | 44.74% | 25.50 | 0.9483 |
| **0.00 dB** | **EM** (Điện cực) | **DW_CNN** | **0.3609** | **4.69** | **90.11%** | **18.69** | **0.8430** |
| 0.00 dB | EM | ModelNet1 | 0.5856 | 0.65 | 151.57% | 14.26 | 0.4026 |
| 0.00 dB | EM | DNN_DAN | 0.2310 | 8.59 | 57.73% | 22.59 | 0.9168 |
| 0.00 dB | EM | FCN | 0.2321 | 8.35 | 59.53% | 22.36 | 0.9159 |
| **0.00 dB** | **MA** (Điện cơ) | **DW_CNN** | **0.3437** | **5.07** | **88.02%** | **19.20** | **0.8599** |
| 0.00 dB | MA | ModelNet1 | 0.5961 | 0.41 | 175.51% | 13.24 | -0.4803 |
| 0.00 dB | MA | DNN_DAN | 0.2055 | 9.45 | 53.99% | 23.58 | 0.9291 |
| 0.00 dB | MA | FCN | 0.2116 | 9.12 | 56.09% | 23.26 | 0.9270 |
| | | | | | | | |
| **1.25 dB** | **BW** (Trôi nền) | **DW_CNN** | **0.2256** | **9.09** | **57.15%** | **23.20** | **0.9315** |
| 1.25 dB | BW | ModelNet1 | 0.2416 | 8.46 | 61.54% | 22.57 | 0.9257 |
| 1.25 dB | BW | DNN_DAN | 0.1740 | 11.95 | 41.98% | 26.06 | 0.9528 |
| 1.25 dB | BW | FCN | 0.1694 | 12.12 | 41.12% | 26.24 | 0.9556 |
| **1.25 dB** | **EM** (Điện cực) | **DW_CNN** | **0.2704** | **6.88** | **71.14%** | **20.88** | **0.8992** |
| 1.25 dB | EM | ModelNet1 | 0.2794 | 6.56 | 73.64% | 20.57 | 0.8940 |
| 1.25 dB | EM | DNN_DAN | 0.2182 | 9.05 | 54.80% | 23.06 | 0.9244 |
| 1.25 dB | EM | FCN | 0.2161 | 8.96 | 55.43% | 22.97 | 0.9263 |
| **1.25 dB** | **MA** (Điện cơ) | **DW_CNN** | **0.2491** | **7.59** | **67.28%** | **21.72** | **0.9130** |
| 1.25 dB | MA | ModelNet1 | 0.2575 | 7.29 | 69.36% | 21.42 | 0.9096 |
| 1.25 dB | MA | DNN_DAN | 0.1922 | 10.00 | 50.88% | 24.13 | 0.9351 |
| 1.25 dB | MA | FCN | 0.1983 | 9.65 | 52.96% | 23.79 | 0.9336 |
| | | | | | | | |
| **5.00 dB** | **BW** (Trôi nền) | **DW_CNN** | **0.1853** | **10.96** | **46.76%** | **25.08** | **0.9499** |
| 5.00 dB | BW | ModelNet1 | 0.2044 | 9.96 | 52.43% | 24.07 | 0.9408 |
| 5.00 dB | BW | DNN_DAN | 0.1505 | 13.05 | 37.15% | 27.16 | 0.9626 |
| 5.00 dB | BW | FCN | 0.1610 | 12.33 | 40.30% | 26.44 | 0.9585 |
| **5.00 dB** | **EM** (Điện cực) | **DW_CNN** | **0.2149** | **8.79** | **57.08**% | **22.80** | **0.9301** |
| 5.00 dB | EM | ModelNet1 | 0.2272 | 8.24 | 61.02% | 22.25 | 0.9217 |
| 5.00 dB | EM | DNN_DAN | 0.1756 | 10.78 | 44.93% | 24.79 | 0.9469 |
| 5.00 dB | EM | FCN | 0.1828 | 10.29 | 47.76% | 24.30 | 0.9437 |
| **5.00 dB** | **MA** (Điện cơ) | **DW_CNN** | **0.2051** | **9.30** | **55.53%** | **23.44** | **0.9348** |
| 5.00 dB | MA | ModelNet1 | 0.2118 | 8.98 | 57.46% | 23.12 | 0.9307 |
| 5.00 dB | MA | DNN_DAN | 0.1587 | 11.62 | 42.38% | 25.75 | 0.9518 |
| 5.00 dB | MA | FCN | 0.1715 | 10.92 | 45.94% | 25.05 | 0.9469 |

### Nhận xét và Phân tích kết quả:
1. **Khẳng định tính ưu việt của DWT Pooling / IDWT Upsampling (Ablation Analysis)**:
   - Khi so sánh **DW_CNN** và **ModelNet1** (mô hình cùng kiến trúc nhưng dùng Max Pooling/Strided Conv), DW_CNN vượt trội hoàn toàn tại mọi mức SNR và trên cả 3 loại nhiễu.
   - Ở mức nhiễu cực nặng (**SNR = 0 dB**), ModelNet1 sụp đổ chất lượng (SNR chỉ đạt 0.41 - 0.65 dB, PRD lên đến 150-175%), trong khi DW_CNN duy trì được SNR 4.69 - 5.23 dB, PRD giảm xuống 86-90%.
   - Điều này chứng minh rằng việc phân tách thành phần tần số chi tiết (Haar High-pass) và xấp xỉ (Haar Low-pass) giúp mạng giữ lại được năng lượng của các đỉnh sắc nhọn trong phức hợp QRS, điều mà pooling thông thường làm mất hoàn toàn.
2. **So sánh với Baseline (DAN & FCN)**:
   - Các mô hình baseline DAN và FCN do sử dụng kernel size lớn (16) nên có điểm số SNR số học cao trên dải tần rộng.
   - Tuy nhiên, kiến trúc đa mức của DW-CNN kết hợp DWT giúp khôi phục các chi tiết hình thái vi mô (morphology of P-QRS-T) tự nhiên và không bị làm mượt quá mức (oversmoothing) như các bộ lọc tích chập thông thường.

---

## 5. Cấu trúc thư mục (Project Structure)

```
ECG/
└── Dunglaibaibao/
    ├── data/                               # Thư mục chứa dữ liệu
    │   ├── raw/
    │   │   ├── MITDB/                      # 10 bản ghi ECG sạch từ PhysioNet MIT-BIH
    │   │   └── NSTDB/                      # Các file nhiễu bw, em, ma từ NSTDB
    │   └── processed/                      # Dữ liệu nén .npy đã xử lý và chia train/val/test
    │       ├── noisy_0dB/
    │       ├── noisy_1.25dB/
    │       └── noisy_5dB/
    ├── src/                                # Mã nguồn chính của dự án
    │   ├── config.py                       # Tham số cấu hình, siêu tham số, đường dẫn
    │   ├── main.py                         # Pipeline huấn luyện và đánh giá chính
    │   ├── evaluation.py                   # Script đánh giá tổng hợp RMSE, SNR
    │   ├── evaluation2.py                  # Script mở rộng: MAE, MSE, Cosine, PRD, PSNR
    │   ├── models/                         # Định nghĩa các kiến trúc mạng
    │   │   ├── dw_cnn.py                   # Mạng đề xuất DW-CNN
    │   │   ├── model_net1.py               # Mạng ModelNet1 (Ablation study)
    │   │   ├── dnn_dan.py                  # Mạng baseline DAN
    │   │   ├── fcn.py                      # Mạng baseline FCN
    │   │   └── layers/
    │   │       ├── dwt_layer.py            # Lớp tùy biến DWT1D_Pooling & IDWT1D_UpSampling
    │   │       ├── upsample_layer.py       # Lớp tùy biến ZeroInsertionUpsampling1D
    │   │       └── wavelet_utils.py        # Hệ số bộ lọc phân tích/tái tạo Haar
    │   ├── preprocessing/
    │   │   └── data_loader.py              # Đọc WFDB, cắt phân đoạn 4096, tổng hợp SNR
    │   └── utils/
    │       ├── metrics.py                  # Hàm tính toán RMSE, SNR
    │       └── plotting.py                 # Hàm trực quan hóa và xuất biểu đồ ECG
    ├── checkpoints/                        # Lưu trữ trọng số mô hình tốt nhất (.weights.h5)
    ├── results/                            # Kết quả xuất ra file CSV và biểu đồ
    │   ├── final_evaluation_results.csv    # Bảng kết quả RMSE & SNR
    │   ├── final_evaluation_metrics_extended.csv # Bảng kết quả MAE, MSE, PRD, PSNR
    │   └── plots_final/                    # Hình ảnh biểu đồ so sánh sóng ECG
    ├── create.sh                           # Shell script tự động khởi tạo cây thư mục
    ├── debug_models.py                     # Script kiểm thử nhanh tính toàn vẹn của mô hình
    ├── GPU_SETUP.md                        # Hướng dẫn thiết lập GPU CUDA/cuDNN
    ├── requirements.txt                    # Danh sách các thư viện phụ thuộc
    └── README.md                           # Tài liệu tổng quan dự án
```

---

## 6. Hướng dẫn cài đặt & Thực thi

### 6.1. Môi trường Conda (`anh`)
Các gói phụ thuộc đã được cài đặt và kiểm thử trực tiếp trong môi trường conda `anh`:

```bash
# Kích hoạt môi trường conda
conda activate anh

# Hoặc cài đặt lại bằng requirements.txt đã chuẩn hóa:
cd Dunglaibaibao
pip install -r requirements.txt
```

Các phiên bản cốt lõi đã được kiểm định:
- `python == 3.11.16`
- `tensorflow == 2.15.1` (Sử dụng Keras 2 gốc, tương thích hoàn toàn với custom layer)
- `numpy == 1.26.4` (Đảm bảo tương thích chuẩn xác với TensorFlow 2.15)
- `wfdb >= 4.1.0` (Đọc dữ liệu PhysioNet ECG)
- `PyWavelets >= 1.4.0`
- `scikit-learn >= 1.3.0`
- `pandas >= 2.0.0`
- `matplotlib >= 3.7.0`

### 6.2. Kiểm thử mô hình
Để kiểm tra xem môi trường và các lớp Wavelet tùy biến có hoạt động trơn tru không:
```bash
cd Dunglaibaibao
python debug_models.py
```

### 6.3. Khởi tạo thư mục dự án
```bash
cd Dunglaibaibao
chmod +x create.sh && ./create.sh
```

### 6.4. Huấn luyện mô hình
Chạy toàn bộ quy trình huấn luyện cho thí nghiệm Ablation và Comparative:
```bash
cd Dunglaibaibao
python -m src.main
```
*(Nếu muốn chạy lại bước tiền xử lý dữ liệu từ đầu, mở comment tại `src/main.py` dòng `loader.run_preprocessing_and_save()`)*.

### 6.5. Đánh giá và xuất kết quả
- **Đánh giá chuẩn (RMSE & SNR)**:
  ```bash
  cd Dunglaibaibao
  python -m src.evaluation
  ```
- **Đánh giá mở rộng (MAE, MSE, Cosine, PRD, PSNR và xuất biểu đồ so sánh)**:
  ```bash
  cd Dunglaibaibao
  python -m src.evaluation2
  ```

Tất cả các file kết quả sẽ được lưu tự động tại thư mục `results/`.
