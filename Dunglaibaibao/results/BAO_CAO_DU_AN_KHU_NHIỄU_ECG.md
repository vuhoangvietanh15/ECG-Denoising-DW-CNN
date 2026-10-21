# Báo cáo kỹ thuật: Khử nhiễu ECG bằng DW-CNN

> **Mục đích tài liệu:** Giải thích dự án từ bài toán đến dữ liệu, mô hình, chỉ tiêu và kết quả; có thể dùng để học trước và trình bày. Nội dung được đối chiếu với mã nguồn và CSV hiện có trong repository, không lấy bảng số liệu cũ trong README làm số liệu đại diện.

## 1. Tóm tắt dự án

Dự án xây dựng và đánh giá các mạng học sâu để khôi phục tín hiệu điện tâm đồ (ECG) sạch từ ECG bị cộng nhiễu. Mô hình chính là **DW-CNN**, một mạng tích chập 1D encoder–decoder dùng biến đổi wavelet Haar rời rạc (DWT) ở đường mã hóa và IDWT ở đường giải mã. Hai kết nối tắt truyền đặc trưng mức nông sang decoder. Dự án cũng có **ModelNet1** cho thí nghiệm loại trừ, cùng **DNN_DAN** và **FCN** làm mô hình so sánh.

Pipeline hiện thực: đọc ECG từ MIT-BIH Arrhythmia Database, đọc ba dạng nhiễu từ MIT-BIH Noise Stress Test Database, chia tín hiệu thành các đoạn dài 4096 điểm, cộng nhiễu ở ba mức SNR danh định, huấn luyện mạng hồi quy đầu ra ECG sạch, rồi đánh giá trên tập test.

**Kết luận ngắn theo các kết quả đang lưu:** DW-CNN cải thiện rõ rệt so với ModelNet1 khi lấy trung bình trên bảng đánh giá cuối, nhưng DNN_DAN có RMSE thấp nhất trong cả 9 tổ hợp loại nhiễu × mức SNR được lưu trong `final_evaluation_results.csv`. Do đó, kết quả hiện tại chưa chứng minh DW-CNN là mô hình có điểm số tốt nhất tổng thể. Đây vẫn là một nghiên cứu kiến trúc có ích: nó kiểm tra liệu DWT/IDWT có đóng góp so với downsampling/upsampling tích chập thông thường hay không.

## 2. Bài toán và ý tưởng

### 2.1 Bài toán

Gọi ECG sạch là \(s[n]\), nhiễu là \(v[n]\), tín hiệu đầu vào là:

\[
x[n] = s[n] + a v[n]
\]

Trong đó \(a\) là hệ số khuếch đại để đặt mức nhiễu. Mô hình nhận \(x\) và dự đoán \(\hat{s}\), sao cho \(\hat{s}\) gần với ECG sạch tham chiếu \(s\) nhất có thể.

Ba loại nhiễu được đặt tên trong dữ liệu:

| Mã | Tên | Ý nghĩa trực quan | Khó khăn chính |
|---|---|---|---|
| BW | Baseline Wander | Đường nền ECG trôi chậm, thường liên quan hô hấp/chuyển động | Có thể làm lệch đường đẳng điện và biên độ ST |
| EM | Electrode Motion | Nhiễu do chuyển động/tiếp xúc điện cực | Có thể chồng lấn phổ với thành phần ECG hữu ích |
| MA | Muscle Artifact | Nhiễu điện cơ, thường có thành phần nhanh | Có thể lẫn với các chi tiết ECG tần số cao |

### 2.2 Giả thuyết kỹ thuật

Pooling thông thường rút ngắn trục thời gian, có thể bỏ thông tin vị trí/biên độ trong quá trình lấy mẫu thưa. DWT Haar phân tách mỗi cặp điểm thành hai thành phần: xấp xỉ (low-pass) và chi tiết (high-pass). DW-CNN giữ cả hai thành phần ở dạng kênh đặc trưng, xử lý chúng bằng Conv1D rồi dùng IDWT để tăng độ dài tín hiệu. Kết nối tắt bổ sung đặc trưng encoder vào decoder ở cùng độ phân giải.

**Cách giải thích cho beginner:** DWT giống như tách một đoạn tín hiệu thành “xu hướng chung” và “phần thay đổi nhanh”. Mạng học cách làm sạch từng loại đặc trưng; IDWT ghép chúng lại thành tín hiệu có độ dài ban đầu. Đây là lý do thiết kế có thể phù hợp với ECG, nhưng tính đúng đắn và ưu thế phải được xác nhận bằng đánh giá thực nghiệm, không thể suy ra chỉ từ tên wavelet.

### 2.3 Đóng góp/điểm cần trình bày đúng mức

- Dự án **thực hiện** một pipeline denoising 1D và thí nghiệm so sánh DWT/IDWT với các cấu hình CNN baseline.
- Đây là **tái hiện/thực nghiệm theo định hướng** bài báo được nêu trong README; chỉ từ repository này chưa đủ căn cứ kết luận tái hiện khớp hoàn toàn với bài báo gốc.
- Không nên gọi DWT là “đột phá” hay khẳng định đã “bảo toàn trọn vẹn QRS” nếu chưa có phân tích sai số hình thái, kiểm định thống kê và đối chiếu đúng thiết lập paper.

## 3. Dữ liệu và tiền xử lý

### 3.1 Nguồn và cấu hình được khai báo trong code

| Thành phần | Giá trị trong mã nguồn |
|---|---|
| ECG sạch | 10 bản ghi MITDB: 103, 105, 111, 116, 122, 205, 213, 219, 223, 230 |
| Kênh ECG | MLII nếu tên kênh này có trong bản ghi |
| Tần số lấy mẫu | 360 Hz (khai báo trong config; loader không resample) |
| Độ dài đoạn | 4096 điểm, khoảng 11,38 giây ở 360 Hz |
| Nhiễu | `bw`, `em`, `ma`; đọc kênh đầu tiên của mỗi record NSTDB |
| Mức SNR | 0, 1.25, 5 dB (mặc định; có thể thay qua `SNR_LEVELS`) |
| Nhãn mục tiêu | Đoạn ECG sạch tương ứng |

Các đoạn được cắt tuần tự, không chồng lấn; phần dư cuối record ngắn hơn 4096 điểm bị bỏ. Loader ghép các đoạn sạch với từng loại nhiễu, sau đó ghép ba nhóm nhiễu thành một tập dữ liệu cho từng mức SNR. Với mỗi mức SNR, mỗi đoạn sạch xuất hiện ba lần (một lần cho mỗi loại nhiễu), nếu cả ba nhiễu đọc được.

### 3.2 Công thức đặt SNR

Trong loader, gain được tính từ tổng năng lượng trên các mảng đã làm phẳng:

\[
a = \sqrt{\frac{\sum s^2}{\sum v^2\;10^{\mathrm{SNR}_{dB}/10}}}
\]

Sau đó \(x=s+a v\). Theo quy ước này, SNR đầu vào thấp hơn nghĩa là nhiễu mạnh hơn. Cần diễn đạt chính xác là **gain được tính trên toàn bộ các đoạn được ghép cho một loại nhiễu**, không phải tính riêng từng đoạn. Vì vậy SNR danh định không đảm bảo từng đoạn có SNR thực tế đúng bằng con số đó.

### 3.3 Chia tập và định dạng tensor

- `train_test_split` chia ngẫu nhiên theo **đoạn** với `random_state=42`: 80% train, 10% validation, 10% test.
- File `.npy` lưu dạng `(số_mẫu, 1, 4096)`; trước khi đưa vào Conv1D được chuyển thành `(số_mẫu, 4096, 1)`.
- Với 10 bản ghi, chia theo đoạn có nguy cơ để các đoạn lân cận/từ cùng bệnh nhân xuất hiện ở cả train và test. Đây là giới hạn quan trọng về khả năng khái quát hóa; test hiện tại không tương đương một kiểm thử trên bệnh nhân chưa từng thấy.
- Các loại nhiễu được nối chung trước khi chia. Trong `evaluation.py`, dữ liệu được tái tạo và chia lại với cùng seed rồi lọc theo nhãn nhiễu; cách này dựa vào thứ tự và quy trình tạo dữ liệu giống hệt. Nên lưu manifest/nhãn test cố định thay vì tái tạo ngầm để tăng khả năng truy xuất.

## 4. Sơ đồ khối hệ thống

```mermaid
flowchart TD
    A[MITDB: 10 ECG sạch, kênh MLII] --> C[Cắt đoạn 4096 điểm]
    B[NSTDB: BW, EM, MA] --> D[Cắt đoạn nhiễu 4096 điểm]
    C --> E[Ghép ECG sạch với từng loại nhiễu]
    D --> E
    E --> F[Đặt gain theo SNR 0, 1.25, 5 dB]
    F --> G[Tạo noisy x = clean + gain × noise]
    G --> H[Chia ngẫu nhiên theo đoạn: 80/10/10]
    H --> I[Huấn luyện: đầu vào noisy, nhãn clean]
    I --> J[Chọn checkpoint có val_loss nhỏ nhất]
    J --> K[Dự đoán trên test]
    K --> L[RMSE, SNR; MAE, MSE, cosine, PRD, PSNR]
```

## 5. Sơ đồ kiến trúc DW-CNN

Code hiện thực nhận đầu vào `(4096, 1)`. Mỗi `Conv block` thường có 5 lớp Conv1D kernel 3, padding `same`, mỗi lớp theo sau bởi ReLU; các độ dài trong ngoặc là độ dài thời gian.

```mermaid
flowchart TD
    X[Noisy ECG: 4096 × 1] --> B1[Conv block 1: 5 × Conv1D, 64 kênh]
    B1 --> S1[Skip 1: 4096 × 64]
    B1 --> W1[DWT Haar: 4096 → 2048, kênh 64 → 128]
    W1 --> B2[Conv block 2: 5 × Conv1D, 64 kênh]
    B2 --> S2[Skip 2: 2048 × 64]
    B2 --> W2[DWT Haar: 2048 → 1024, kênh 64 → 128]
    W2 --> BOT[Bottleneck: 5 × Conv1D 64 + 1 × Conv1D 128]
    BOT --> IW1[IDWT: 1024 → 2048, 128 → 64]
    IW1 --> ADD2[Cộng Skip 2]
    S2 --> ADD2
    ADD2 --> B4[Decoder block: 5 × Conv1D 64 + 1 × Conv1D 128]
    B4 --> IW2[IDWT: 2048 → 4096, 128 → 64]
    IW2 --> ADD1[Cộng Skip 1]
    S1 --> ADD1
    ADD1 --> OUT[2 × Conv1D 64 + Conv1D 1 tuyến tính]
    OUT --> Y[ECG khử nhiễu: 4096 × 1]
```

### 5.1 Chi tiết DWT/IDWT

Trong `dwt_layer.py`, bộ lọc Haar cố định (không huấn luyện) là:

\[
h_L=[1/\sqrt{2},1/\sqrt{2}],\qquad h_H=[1/\sqrt{2},-1/\sqrt{2}]
\]

DWT áp dụng tích chập stride 2 với padding `VALID` riêng cho hai bộ lọc rồi nối low-pass và high-pass theo chiều kênh. Đầu vào có độ dài chẵn nên đầu ra giảm còn một nửa. IDWT tách hai nửa kênh, chèn số 0 giữa các mẫu và lọc tổng hợp, sau đó cộng hai nhánh. Các phép lọc Haar trong code là không học được; các Conv1D xung quanh chúng mới có trọng số học được.

### 5.2 Các mô hình đối chiếu theo code thật

| Mô hình | Thiết kế trong code | Vai trò |
|---|---|---|
| DW_CNN | Hai mức DWT/IDWT, encoder–decoder, hai skip connection; Conv1D kernel 3 | Mô hình nghiên cứu chính |
| ModelNet1 | Bố cục gần DW-CNN; downsample bằng Conv1D stride 2; upsample bằng zero insertion + Conv1D; có skip | Ablation đối chiếu toán tử lấy mẫu |
| DNN_DAN | Autoencoder không skip; Conv1D kernel 16, downsample stride 4 hai lần; zero insertion + Conv giải mã | Baseline autoencoder |
| FCN | Conv1D kernel 16, hai lần downsample stride 2; decoder zero insertion + Conv; không skip | Baseline fully convolutional |

**Lưu ý quan trọng:** tên và comment trong `model_net1.py` nói MaxPool, nhưng phần thực thi hiện tại dùng **Conv1D stride 2**, không dùng MaxPool1D (các dòng MaxPool đã bị comment). Nên gọi là “ModelNet1 dùng strided convolution” khi thuyết trình. Tương tự, mô tả README về DAN/FCN cần ưu tiên code hiện hành nếu có khác biệt.

## 6. Huấn luyện và lưu mô hình

| Tham số | Thiết lập trong code hiện tại |
|---|---|
| Bài toán học | Hồi quy chuỗi: noisy ECG → clean ECG |
| Loss | Mean Squared Error (MSE) |
| Optimizer | Adam mặc định của TensorFlow/Keras; không khai báo learning rate riêng |
| Batch size | Mặc định 32, có thể đặt qua biến môi trường `BATCH_SIZE` |
| Epoch tối đa | Mặc định 100, có thể đặt qua `EPOCHS` |
| Early stopping | Mặc định patience 10 trên `val_loss`; có thể đặt qua `PATIENCE` |
| Checkpoint | `best.weights.h5`, lưu khi `val_loss` thấp hơn tốt nhất |
| Số seed | Không thấy vòng lặp nhiều seed trong pipeline chính |

`src/main.py` chạy ablation trước (DW_CNN, ModelNet1), sau đó comparative (DW_CNN, DAN, FCN). Comparative DW_CNN tái sử dụng checkpoint ablation; không huấn luyện DW_CNN lần thứ hai trong nhánh comparative. Nếu tìm thấy file `TRAINING_COMPLETE`, pipeline bỏ huấn luyện và chỉ nạp checkpoint để đánh giá. Cấu hình vì vậy khác một số câu trong `run.md`/README: **batch mặc định không phải 512**.

## 7. Chỉ tiêu kỹ thuật và cách đọc

`↓` nghĩa thấp hơn thường tốt hơn; `↑` nghĩa cao hơn thường tốt hơn. Các chỉ số được tính theo từng mẫu rồi lấy trung bình mẫu trong nhóm đánh giá.

| Chỉ tiêu | Công thức/ý nghĩa | Hướng tốt | Cảnh báo khi diễn giải |
|---|---|---:|---|
| MSE | \(\frac{1}{N}\sum(s-\hat{s})^2\) | ↓ | Phạt sai số lớn mạnh hơn; đơn vị bình phương biên độ |
| RMSE | \(\sqrt{MSE}\) | ↓ | Cùng đơn vị biên độ ECG; dễ diễn giải hơn MSE |
| MAE | \(\frac{1}{N}\sum|s-\hat{s}|\) | ↓ | Ít nhạy với outlier hơn MSE |
| SNR đầu ra (code) | \(10\log_{10}(\sum s^2/\sum(s-\hat{s})^2)\) | ↑ | So với sai số tái tạo; không phải SNR đầu vào. Code lấy trung bình các SNR theo mẫu |
| Cosine similarity | \(s\cdot\hat{s}/(\|s\|\|\hat{s}\|)\) | ↑ về 1 | Đo hướng/tương đồng vector; không phản ánh đầy đủ độ lệch biên độ hay độ trễ |
| PRD | \(100\sqrt{\sum(s-\hat{s})^2/\sum(s-\bar{s})^2}\) trong evaluation2 | ↓ | Mẫu số dùng sai lệch quanh trung bình. PRD thay đổi theo quy ước chuẩn hóa; phải nêu rõ công thức |
| PSNR | \(20\log_{10}((\max s-\min s)/RMSE)\) | ↑ | Dùng peak-to-peak từng mẫu; phụ thuộc biên độ và cách chọn peak |

`final_evaluation_results.csv` có RMSE/SNR, còn `final_evaluation_metrics_extended.csv` có MAE/MSE/cosine/PRD/PSNR. Không gộp chéo hai bảng như thể cùng một lần tính toán: các giá trị RMSE không bình phương khớp với MSE của bảng extended ở một số hàng (ví dụ DW_CNN/BW/0 dB: RMSE² xấp xỉ 0,0424, nhưng MSE extended là 0,0618). Nguyên nhân chưa được xác định chỉ từ CSV; có thể do checkpoint/dữ liệu/thời điểm chạy khác nhau. Hãy xác minh lại bằng một lần evaluation thống nhất trước khi báo cáo các metric như cùng một bộ.

## 8. Kết quả hiện có trong repository

### 8.1 Bảng đánh giá cuối RMSE/SNR

Nguồn: `results/final_evaluation_results.csv` (36 dòng kết quả: 4 mô hình × 3 loại nhiễu × 3 mức SNR). Bảng dưới là trung bình số học trên 9 tổ hợp cho mỗi mô hình, tính từ file này.

| Mô hình | RMSE trung bình ↓ | SNR đầu ra trung bình (dB) ↑ | Số tổ hợp có RMSE thấp nhất |
|---|---:|---:|---:|
| DNN_DAN | **0.1716** | **11.5117** | **9/9** |
| FCN | 0.1866 | 10.7591 | 0/9 |
| DW_CNN | 0.2180 | 9.1853 | 0/9 |
| ModelNet1 | 0.2250 | 8.8209 | 0/9 |

Ở cả 3 mức SNR, nhìn chung nhiễu EM khó hơn BW theo RMSE trong bảng này. Đây là mô tả của bộ dữ liệu/thí nghiệm cụ thể, không phải kết luận phổ quát về mọi ECG.

### 8.2 Ablation từ file chạy gần nhất có đủ sáu dòng

Nguồn: `results/ablation_results_20260919.csv`; số liệu được ghi trong quá trình `src/main.py`, trên tập test kết hợp các loại nhiễu cho từng mức SNR.

| SNR danh định | DW_CNN RMSE ↓ | ModelNet1 RMSE ↓ | DW_CNN SNR dB ↑ | ModelNet1 SNR dB ↑ |
|---:|---:|---:|---:|---:|
| 0 | **0.2363** | 0.2436 | **8.4326** | 8.0929 |
| 1.25 | **0.2303** | 0.2318 | **8.6917** | 8.5904 |
| 5 | **0.1857** | 0.1978 | **10.5508** | 9.8940 |

Trong lần chạy này, DW_CNN thấp RMSE hơn ModelNet1 ở cả ba mức. Chênh lệch nhỏ ở 0 và 1.25 dB; chưa có nhiều seed, độ lệch chuẩn, khoảng tin cậy hoặc kiểm định thống kê nên chỉ nên nói “tốt hơn trong lần chạy/bộ test này”, không nói “vượt trội có ý nghĩa thống kê”.

### 8.3 So sánh mô hình từ log huấn luyện gần nhất

`results/comparative_results_20260919.csv` ghi điểm theo tập test kết hợp. DNN_DAN đạt RMSE thấp nhất trong cả ba mức SNR; điều này nhất quán về xu hướng với bảng đánh giá cuối, dù các con số tuyệt đối khác nhau. Không thay thế các số trong CSV bằng bảng README cũ: README đang có bảng minh họa không khớp các file CSV được lưu.

## 9. Kết luận và thông điệp báo cáo

1. Bài toán là **khử nhiễu có giám sát**: dữ liệu nhiễu làm đầu vào, tín hiệu sạch tương ứng làm mục tiêu.
2. Ý tưởng DW-CNN là đưa tách tần số Haar vào hai mức encoder/decoder, đồng thời giữ skip connection cho đặc trưng ở độ phân giải cao.
3. Thí nghiệm ablation gần nhất ủng hộ DW_CNN so với ModelNet1 (strided convolution) trên cả ba SNR danh định, nhưng mức cải thiện chưa được kiểm định thống kê.
4. Trong file `final_evaluation_results.csv`, DNN_DAN có RMSE trung bình tốt nhất và thắng 9/9 tổ hợp. Vì thế phát biểu chính xác là **DWT có tín hiệu lợi ích so với baseline ablation hiện tại, nhưng chưa chứng minh DW-CNN tốt hơn các baseline DAN/FCN**.
5. Chưa nên đưa các số metric từ hai file đánh giá cuối vào cùng một bảng cho đến khi xử lý được điểm lệch RMSE²–MSE.

### Bài nói mẫu (khoảng 45–60 giây)

“Đề tài của em là khử nhiễu ECG bằng học sâu. Em dùng các bản ghi MIT-BIH làm tín hiệu sạch, ghép ba nhiễu BW, EM và MA ở ba mức SNR, rồi cắt thành đoạn 4096 điểm. Mô hình DW-CNN là encoder–decoder 1D, dùng Haar DWT để tách thành phần xấp xỉ và chi tiết khi giảm độ phân giải, dùng IDWT khi khôi phục, và có hai skip connection. Mạng được huấn luyện theo loss MSE với Adam, chọn checkpoint theo validation loss. Trong lần ablation gần nhất, DW-CNN có RMSE thấp hơn ModelNet1 ở cả ba mức SNR. Tuy nhiên, bảng đánh giá tổng hợp hiện tại cho thấy DNN_DAN tốt nhất theo RMSE ở cả chín tổ hợp. Vì vậy kết luận thận trọng là DWT có lợi so với đối chứng ablation này, nhưng chưa khẳng định kiến trúc đề xuất tốt nhất tổng thể. Hạn chế lớn là chia dữ liệu ngẫu nhiên theo đoạn thay vì theo bệnh nhân và kết quả giữa hai file metric cuối chưa nhất quán.”

## 10. Câu hỏi thường gặp khi báo cáo

**Vì sao chọn 4096 điểm?** Đây là độ dài cửa sổ cố định trong code để đưa dữ liệu về tensor cùng kích thước; tại 360 Hz tương đương khoảng 11,38 giây.

**SNR 0 dB có nghĩa gì?** Theo định nghĩa tỷ số công suất, năng lượng nhiễu bằng năng lượng tín hiệu sạch ở mức danh định; đây là điều kiện nhiễu nặng hơn 5 dB. Trong code gain tính toàn cục trên tập đoạn của mỗi nhiễu, nên từng cửa sổ có thể lệch mức danh định.

**DWT có tự học không?** Không. Bộ lọc Haar trong lớp DWT/IDWT được cố định; Conv1D học các bộ lọc đặc trưng.

**ModelNet1 có dùng MaxPool không?** Code hiện tại không: pooling được thay bằng Conv1D stride 2. Hãy gọi đúng là đối chứng strided convolution.

**Mô hình nào tốt nhất?** Theo `final_evaluation_results.csv`, DNN_DAN có RMSE thấp nhất ở 9/9 tổ hợp. Theo ablation 2026-09-19, DW_CNN tốt hơn ModelNet1 trong 3/3 mức SNR. Hai câu trả lời nói về hai phép so sánh khác nhau.

**Có thể kết luận dùng lâm sàng được không?** Không. Đây là thực nghiệm trên dữ liệu benchmark và metric tín hiệu; chưa có đánh giá lâm sàng, phân tích bảo toàn đặc trưng chẩn đoán, kiểm thử bệnh nhân độc lập hoặc triển khai thiết bị.

## 11. Hạn chế và việc nên làm trước khi chốt báo cáo

- **Chia dữ liệu theo bệnh nhân/record:** phân chia danh sách record trước khi cắt đoạn, để record test hoàn toàn không xuất hiện trong train/validation.
- **Giữ test cố định và có nhãn:** lưu index/record/noise/SNR cho từng mẫu; tránh tái tạo và chia lại test mỗi lần evaluation.
- **Tính SNR theo từng đoạn:** xác minh SNR noisy đầu vào thực tế; báo cáo phân bố (mean ± std), không chỉ mức danh định.
- **Đồng bộ đánh giá:** trong cùng một script/lần chạy, xuất RMSE và MSE từ cùng prediction; kiểm tra quan hệ RMSE² = MSE trên từng mẫu và khi tổng hợp.
- **Đánh giá lặp:** chạy nhiều seed, báo cáo trung bình ± độ lệch chuẩn/khoảng tin cậy; dùng kiểm định phù hợp nếu muốn nói khác biệt có ý nghĩa.
- **Đánh giá ECG có ý nghĩa hình thái:** ngoài sai số tổng hợp, đo sai số vùng QRS/đỉnh R, độ trễ đỉnh, biên độ, hoặc đánh giá downstream/đọc chuyên gia; dùng cùng định nghĩa PRD và nêu rõ chuẩn hóa.
- **Soát tính tái lập:** ghi phiên bản TensorFlow/WFDB, seed, phiên bản dữ liệu, checksum, cấu hình thực tế, checkpoint được dùng và thời điểm tạo CSV. Ngày trong tên file tự nó chưa đủ để xác định chính xác checkpoint và dữ liệu đã sinh ra kết quả.
- **Đối chiếu paper gốc:** README nêu bài báo mục tiêu nhưng báo cáo này chỉ xác nhận được những gì có trong code/CSV. Cần kiểm tra văn bản gốc nếu định khẳng định tái hiện chính xác kiến trúc hay protocol của bài báo.

## 12. Bản đồ mã nguồn tham khảo

| Nội dung | File |
|---|---|
| Tham số, records, SNR, batch/epoch | `src/config.py` |
| Đọc tín hiệu, cắt đoạn, tạo nhiễu, chia dữ liệu | `src/preprocessing/data_loader.py` |
| Pipeline train, checkpoint, ablation/comparative | `src/main.py` |
| Kiến trúc DW-CNN | `src/models/dw_cnn.py` |
| DWT/IDWT Haar | `src/models/layers/dwt_layer.py` |
| Đối chứng strided convolution | `src/models/model_net1.py` |
| Baseline DAN, FCN | `src/models/dnn_dan.py`, `src/models/fcn.py` |
| RMSE/SNR | `src/utils/metrics.py` |
| Đánh giá tổng hợp và extended | `src/evaluation.py`, `src/evaluation2.py` |
| Kết quả dùng trong tài liệu | `results/final_evaluation_results.csv`, `results/ablation_results_20260919.csv`, `results/comparative_results_20260919.csv` |

