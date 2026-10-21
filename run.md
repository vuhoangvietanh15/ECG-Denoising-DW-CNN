# HƯỚNG DẪN THỰC THI TOÀN DIỆN (RUN GUIDE)
## DỰ ÁN KHỬ NHIỄU ECG BẰNG MẠNG DW-CNN (BSPC 2024)

Tài liệu này hướng dẫn chi tiết từng bước, chính xác và chuẩn chỉ theo đúng mã nguồn và yêu cầu của dự án gốc để bạn có thể tự chạy toàn bộ quy trình từ: **Chuẩn bị dữ liệu -> Tiền xử lý -> Huấn luyện mô hình -> Đánh giá chỉ số -> Xuất biểu đồ hình vẽ**.

---

## 1. Giải thích về Dataset: Tại sao cần dữ liệu và có phải tải toàn bộ không?

> **Trả lời câu hỏi của bạn**:
> 1. **Dự án KHÔNG bắt bạn tải toàn bộ kho dữ liệu PhysioNet khổng lồ!**  
>    - Cơ sở dữ liệu MITDB đầy đủ gồm 48 bản ghi lâm sàng lớn, nhưng theo thiết lập tại file cấu hình gốc [`src/config.py`](file:///home/vietanh/Downloads/ECG/Dunglaibaibao/src/config.py#L10-L23) và bài báo nghiên cứu, dự án **chỉ sử dụng đúng 10 bản ghi ECG sạch** (`103`, `105`, `111`, `116`, `122`, `205`, `213`, `219`, `223`, `230`) và **3 file nhiễu thực tế** của NSTDB (`bw`, `em`, `ma`). Tổng dung lượng tải về chỉ khoảng **~35 MB**.
> 2. **Tại sao README gốc yêu cầu phải thêm data trước khi chạy?**  
>    - Khi bạn clone mã nguồn từ GitHub về, tác giả **chỉ đính kèm code và kết quả có sẵn (file CSV, hình ảnh)**, **không lưu các file dữ liệu thô `.dat` và `.hea`** vào git vì dung lượng lớn.
>    - Do đó, nếu chưa có data trong `data/raw/MITDB` và `data/raw/NSTDB`, bước tiền xử lý sẽ báo lỗi `LỖI QUAN TRỌNG: Không thể đọc dữ liệu ECG sạch`.

---

## 2. Sơ đồ luồng chạy toàn bộ hệ thống (End-to-End Workflow)

```
+-------------------------------------------------------------------------+
| BƯỚC 1: KÍCH HOẠT MÔI TRƯỜNG & KHỞI TẠO THƯ MỤC                         |
|   - Kích hoạt môi trường conda 'anh'                                    |
|   - Chạy './create.sh' để tạo cấu trúc data/ và checkpoints/             |
+-------------------------------------------------------------------------+
                                    │
                                    ▼
+-------------------------------------------------------------------------+
| BƯỚC 2: CHUẨN BỊ DỮ LIỆU ĐẦU VÀO (10 MITDB + 3 NSTDB)                  |
|   - Tải tự động 35MB qua PhysioNet bằng 'python download_data.py'       |
|   - Hoặc đặt thủ công các file .dat, .hea vào data/raw/                 |
+-------------------------------------------------------------------------+
                                    │
                                    ▼
+-------------------------------------------------------------------------+
| BƯỚC 3: TIỀN XỬ LÝ DỮ LIỆU (PREPROCESSING)                              |
|   - Lệnh: 'python -m src.preprocessing.data_loader'                     |
|   - Đọc chìa khóa MLII, cắt 4096 điểm, phối trộn nhiễu 0dB, 1.25dB, 5dB|
|   - Phân chia 80% Train, 10% Val, 10% Test và lưu các file .npy         |
+-------------------------------------------------------------------------+
                                    │
                                    ▼
+-------------------------------------------------------------------------+
| BƯỚC 4: HUẤN LUYỆN MÔ HÌNH (TRAINING)                                   |
|   - Lệnh: 'python -m src.main'                                          |
|   - Chạy Thí nghiệm Ablation (DW_CNN vs ModelNet1)                      |
|   - Chạy Thí nghiệm So sánh (DW_CNN vs DNN_DAN vs FCN)                  |
|   - Tự động lưu checkpoint tối ưu tại: checkpoints/.../best.weights.h5  |
+-------------------------------------------------------------------------+
                                    │
                                    ▼
+-------------------------------------------------------------------------+
| BƯỚC 5: ĐÁNH GIÁ KẾT QUẢ & XUẤT HÌNH VẼ BIỂU ĐỒ                         |
|   - Lệnh 1: 'python -m src.evaluation'                                  |
|     -> Xuất bảng RMSE, SNR vào: results/final_evaluation_results.csv    |
|   - Lệnh 2: 'python -m src.evaluation2'                                 |
|     -> Xuất bảng mở rộng MAE, MSE, PRD, PSNR                            |
|     -> Tự động vẽ tất cả biểu đồ sóng ECG vào results/plots_final/      |
+-------------------------------------------------------------------------+
```

---

## 3. Các lệnh thực thi chi tiết từng bước

Mở Terminal trên máy tính và lần lượt chạy các lệnh sau:

### BƯỚC 1: Kích hoạt môi trường conda và chuyển vào thư mục dự án

```bash
# 1. Kích hoạt môi trường conda 'anh'
conda activate anh

# 2. Di chuyển vào thư mục dự án
cd /home/vietanh/Downloads/ECG/Dunglaibaibao
```

---

### BƯỚC 2: Khởi tạo cây thư mục chuẩn (Theo yêu cầu gốc)

Chạy file script `create.sh` để tạo tự động toàn bộ thư mục chứa data, checkpoint và kết quả:

```bash
chmod +x create.sh && ./create.sh
```
*Kết quả thông báo*: `All directories created successfully.`

---

### BƯỚC 3: Chuẩn bị dữ liệu đầu vào (MITDB và NSTDB)

Bạn có 2 cách chuẩn bị dữ liệu:

#### Cách 3.1. Tự động tải đúng 10 bản ghi sạch + 3 bản ghi nhiễu (Khuyên dùng):
Chạy script tự động tải trực tiếp từ PhysioNet qua thư viện `wfdb`:
```bash
python download_data.py
```
Script sẽ tự động tải và đặt:
- 10 bản ghi ECG sạch (`103`, `105`, `111`, `116`, `122`, `205`, `213`, `219`, `223`, `230`) vào `data/raw/MITDB/`
- 3 bản ghi nhiễu (`bw`, `em`, `ma`) vào `data/raw/NSTDB/`

#### Cách 3.2. Đặt dữ liệu thủ công (nếu bạn đã có sẵn file trên máy):
- Copy các file `103.dat`, `103.hea`, `105.dat`, `105.hea`,... vào `data/raw/MITDB/`
- Copy các file `bw.dat`, `bw.hea`, `em.dat`, `em.hea`, `ma.dat`, `ma.hea` vào `data/raw/NSTDB/`

---

### BƯỚC 4: Tiền xử lý dữ liệu (Preprocessing)

Chạy script tiền xử lý để cắt tín hiệu thành từng đoạn 4096 mẫu, tính độ lợi (gain) theo mức SNR (0 dB, 1.25 dB, 5 dB), chia tập dữ liệu và xuất ra các file numpy nén:

```bash
python -m src.preprocessing.data_loader
```

**Kết quả sau bước này**:
Trong thư mục `data/processed/` sẽ xuất hiện đầy đủ các file dữ liệu nén `.npy`:
```
data/processed/
├── noisy_0dB/     (X_train.npy, Y_train.npy, X_val.npy, Y_val.npy, X_test.npy, Y_test.npy)
├── noisy_1.25dB/  (X_train.npy, Y_train.npy, X_val.npy, Y_val.npy, X_test.npy, Y_test.npy)
└── noisy_5dB/     (X_train.npy, Y_train.npy, X_val.npy, Y_val.npy, X_test.npy, Y_test.npy)
```

---

### BƯỚC 5: Huấn luyện mô hình (Training Pipeline)

Chạy toàn bộ pipeline huấn luyện cho cả 2 thí nghiệm:
1. **Ablation Study**: Huấn luyện `DW_CNN` (DWT Pooling) và `ModelNet1` (Strided Conv / MaxPool).
2. **Comparative Study**: Huấn luyện các mô hình so sánh `DW_CNN`, `DNN_DAN`, `FCN`.

```bash
python -m src.main
```

**Đặc điểm quá trình chạy**:
- Tự động phát hiện GPU/CPU (nếu có GPU sẽ bật `memory_growth`).
- Huấn luyện qua 100 Epochs (Batch size = 512, Adam optimizer, MSE Loss).
- Mỗi khi mô hình đạt `val_loss` thấp hơn, callback sẽ tự động cập nhật lưu file trọng số:  
  `checkpoints/<run_type>/SNR_<snr>dB/<model_name>/best.weights.h5`
- Tự động kết xuất đồ thị so sánh ban đầu cho DW-CNN tại:  
  `results/comparative/SNR_<snr>dB/comparison_Combined_<snr>dB.png`
- Tự động lưu file kết quả bước đầu:  
  `results/ablation_results_YYYYMMDD.csv`  
  `results/comparative_results_YYYYMMDD.csv`

---

### BƯỚC 6: Đánh giá mô hình & Xuất kết quả toàn diện (Evaluation & Plotting)

Sau khi mô hình đã được huấn luyện (hoặc sử dụng các trọng số checkpoint đã có), bạn chạy 2 lệnh sau để trích xuất đầy đủ số liệu và biểu đồ:

#### 6.1. Đánh giá tiêu chuẩn (RMSE & SNR):
```bash
python -m src.evaluation
```
- Lệnh này sẽ nạp các checkpoint `best.weights.h5`, chạy suy luận trên tập test độc lập cho từng loại nhiễu (`BW`, `EM`, `MA`) và từng mức SNR (`0 dB`, `1.25 dB`, `5 dB`).
- **File kết quả lưu tại**: [`results/final_evaluation_results.csv`](file:///home/vietanh/Downloads/ECG/Dunglaibaibao/results/final_evaluation_results.csv)
- Đồng thời vẽ biểu đồ so sánh sóng ECG ở mức 0 dB tại `results/plots_final/SNR_0dB/`.

#### 6.2. Đánh giá mở rộng (MAE, MSE, Cosine, PRD, PSNR) và Vẽ toàn bộ đồ thị sóng ECG:
```bash
python -m src.evaluation2
```
- Tính toán toàn bộ các tiêu chí y sinh mở rộng:
  - **RMSE**: Sai số toàn phương trung bình (càng nhỏ càng tốt).
  - **SNR (dB)**: Tỷ số tín hiệu trên nhiễu (càng lớn càng tốt).
  - **PRD (%)**: Phần trăm méo dạng sóng ECG (càng nhỏ càng tốt).
  - **PSNR (dB)**: Tỷ số đỉnh tín hiệu trên nhiễu.
  - **Cosine Similarity**: Độ tương quan hình dạng sóng so với tín hiệu chuẩn.
  - **MAE, MSE**: Sai số tuyệt đối và bình phương trung bình.
- **File kết quả lưu tại**: [`results/final_evaluation_metrics_extended.csv`](file:///home/vietanh/Downloads/ECG/Dunglaibaibao/results/final_evaluation_metrics_extended.csv)
- **Tự động xuất toàn bộ hình ảnh biểu đồ dạng sóng ECG** đối chiếu:
  `(a) Tín hiệu nhiễu -> (b) Tín hiệu sạch chuẩn -> (c) Tín hiệu mô hình đã lọc`
  được lưu tại thư mục:  
  `results/plots_final/SNR_<snr>dB/<Noise_Type>/`

---

## 4. Bảng tóm tắt các file kết quả và biểu đồ hình vẽ

| Tên File / Thư mục | Mô tả nội dung |
| :--- | :--- |
| [`results/final_evaluation_results.csv`](file:///home/vietanh/Downloads/ECG/Dunglaibaibao/results/final_evaluation_results.csv) | Bảng số liệu chuẩn: RMSE và SNR (dB) của 4 model trên 3 loại nhiễu và 3 mức SNR. |
| [`results/final_evaluation_metrics_extended.csv`](file:///home/vietanh/Downloads/ECG/Dunglaibaibao/results/final_evaluation_metrics_extended.csv) | Bảng số liệu chi tiết: MAE, MSE, Cosine, PRD (%), PSNR (dB). |
| `results/plots_final/SNR_0dB/BW/` | Biểu đồ trực quan hóa khử nhiễu trôi nền (BW) ở SNR 0 dB cho từng mô hình. |
| `results/plots_final/SNR_0dB/EM/` | Biểu đồ trực quan hóa khử nhiễu dịch chuyển điện cực (EM) ở SNR 0 dB. |
| `results/plots_final/SNR_0dB/MA/` | Biểu đồ trực quan hóa khử nhiễu điện cơ (MA) ở SNR 0 dB. |
| `results/plots_final/SNR_1.25dB/` | Biểu đồ khử nhiễu ở mức SNR 1.25 dB. |
| `results/plots_final/SNR_5dB/` | Biểu đồ khử nhiễu ở mức SNR 5 dB. |
| `results/comparative/` | Biểu đồ so sánh tổng hợp (Combined Noise) của DW-CNN. |
| `checkpoints/` | Chứa trọng số tốt nhất `best.weights.h5` của các mô hình. |

---

## 5. Tóm tắt câu lệnh nhanh (Quick Cheat Sheet)

```bash
# Bật môi trường
conda activate anh
cd /home/vietanh/Downloads/ECG/Dunglaibaibao

# Bước 1: Tạo thư mục
./create.sh

# Bước 2: Tải dữ liệu cần thiết (35MB)
python download_data.py

# Bước 3: Tiền xử lý dữ liệu
python -m src.preprocessing.data_loader

# Bước 4: Huấn luyện
python -m src.main

# Bước 5: Đánh giá và xuất hình ảnh biểu đồ
python -m src.evaluation
python -m src.evaluation2
```
