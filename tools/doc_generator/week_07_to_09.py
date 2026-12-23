# /home/vietanh/Downloads/ECG/doc_generator/week_07_to_09.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_07_to_09(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "downloaded_images"))

    # =========================================================================
    # TUẦN 7
    # =========================================================================
    add_heading_1(doc, "Tuần 7: 17/11/2025 - 23/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thiết kế kiến trúc mạng nơ-ron tích chập Deep Wavelet CNN (DW-CNN) 1D (399,361 tham số học)")
    add_paragraph(doc, "Chuyển đổi lớp DWT1D_Pooling và IDWT1D_UpSampling sang đồ thị tĩnh tương thích TFLite Micro")
    add_paragraph(doc, "Cố định kích thước cửa sổ triển khai nhúng 256 mẫu (~0.71 giây @ 360 Hz) cho ESP32 SRAM")
    add_paragraph(doc, "Xây dựng các mô hình đối chuẩn ModelNet1 (Ablation), DNN_DAN và FCN")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 7", bold_prefix="")
    headers_w7 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w7 = [
        ["Cài đặt lớp DWT1D_Pooling và bản tĩnh static_idwt_upsampling", "Việt Anh", "Loại bỏ tf.shape/tf.stack động bằng Conv1D 1x1 + tf.reshape"],
        ["Cấu hình đồ thị tĩnh DW-CNN 256 mẫu gồm 31 tầng CONV_2D (52.0M MACs)", "Việt Anh, Minh Quân", "Giữ nguyên toàn bộ 399,361 tham số học từ checkpoint nghiên cứu"],
        ["Xây dựng mô hình ModelNet1 phục vụ đối chứng Ablation", "Minh Quân", "Thay DWT/IDWT bằng Conv1D stride=2 và Conv1DTranspose"],
        ["Xây dựng hai mô hình baseline DNN_DAN và FCN", "Công Tài, Anh Tú", "Kiến trúc Conv1D strided / zero-insertion theo mã nguồn dự án"],
        ["Kiểm tra sai số quy đổi đồ thị tĩnh Float32 và tổng kết tuần 7", "Cả nhóm", "Xác nhận độ lệch tối đa giữa đồ thị gốc và đồ thị tĩnh ~0"]
    ]
    add_table(doc, headers_w7, rows_w7, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Thiết kế kiến trúc mạng Deep Wavelet CNN (DW-CNN) và các mô hình đối chuẩn")

    add_heading_3(doc, "1. Kiến trúc mạng DW-CNN 1D và chuẩn hóa cửa sổ 256 mẫu cho ESP32")
    add_paragraph(doc, "Mô hình DW-CNN (Deep Wavelet Convolutional Neural Network) phát triển dựa trên kiến trúc Wavelet kết hợp Encoder - Decoder trong xử lý điện tâm đồ. Trên PC, nhánh nghiên cứu dùng chung 399,361 trọng số tích chập bất biến theo chiều dài chuỗi (có thể chạy trên cửa sổ 512 mẫu hoặc 256 mẫu). Khi đóng gói sang TFLite Micro cho chip ESP32 không có PSRAM ngoài, nhóm chốt kích thước đầu vào tĩnh là (1, 256, 1) — tương đương 0.711 giây tại tần số lấy mẫu 360 Hz — nhằm khống chế đỉnh sử dụng RAM trung gian nằm dưới ngưỡng ~114 KB DRAM liên tục của hệ thống.")

    # Embed figure: DW-CNN Architecture
    img_dwcnn = os.path.join(diagrams_dir, "dw_cnn_architecture.png")
    add_figure(doc, img_dwcnn, "Hình 7.1: Sơ đồ Kiến trúc Mạng DW-CNN 1D (Cửa sổ 256 mẫu, 31 tầng CONV_2D trong đồ thị tĩnh TFLite)", width_in_inches=5.8)

    add_paragraph(doc, "Luồng xử lý tensor qua từng tầng bên trong bản đồ thị tĩnh (1, 256, 1):")
    add_bullet(doc, "Chuỗi ECG đầu vào kích thước (1, 256, 1) đi vào Khối Encoder 1 gồm 5 tầng Conv1D nối tiếp (64 bộ lọc, kernel k=3, ReLU, padding='same') tạo thành đặc trưng (1, 256, 64) và lưu làm nhánh nối tắt Skip 1.")
    add_bullet(doc, "Tầng DWT1D_Pooling 1 dùng phép tách Haar trực giao (L = (chẵn + lẻ)/sqrt(2), H = (chẵn - lẻ)/sqrt(2)) nén chiều dài từ 256 xuống 128 mẫu và nhân đôi số kênh từ 64 lên 128. Trong đồ thị TFLite Micro, bước này biên dịch thành 2 tầng CONV_2D stride=2 kích thước kernel 2x64 (Conv#06, Conv#07).")
    add_bullet(doc, "Khối Encoder 2 gồm 5 tầng Conv1D 64 bộ lọc xử lý chuỗi (1, 128, 128) về (1, 128, 64) và lưu nhánh Skip 2, trước khi qua DWT1D_Pooling 2 thu gọn tiếp xuống (1, 64, 128).")
    add_bullet(doc, "Khối Bottleneck tại độ phân giải sâu nhất (64 mẫu thời gian) gồm 5 tầng Conv1D 64 bộ lọc và 1 tầng Conv1D 128 bộ lọc, trích xuất biểu diễn trừu tượng của phức hợp sóng.")
    add_bullet(doc, "Tầng IDWT1D_UpSampling 1 thực hiện tái tạo ngược Haar từ (1, 64, 128) lên (1, 128, 64), sau đó cộng phần tử trực tiếp với nhánh Skip 2 qua lớp Add() để bù lại các chi tiết cao tần (đỉnh R, khấc Q/S).")
    add_bullet(doc, "Khối Decoder 1 gồm 5 tầng Conv1D 64 bộ lọc và 1 tầng 128 bộ lọc tinh chỉnh đặc trưng, đi qua IDWT1D_UpSampling 2 trở lại 256 mẫu (1, 256, 64) rồi cộng tiếp với Skip 1.")
    add_bullet(doc, "Khối Output gồm 2 tầng Conv1D 64 bộ lọc và tầng Conv1D cuối cùng 1 bộ lọc kích hoạt tuyến tính (linear), xuất tín hiệu ECG sạch kích thước (1, 256, 1). Tổng cộng đồ thị tĩnh sinh ra 31 toán tử CONV_2D với chính xác 52,002,816 phép nhân tích lũy (MACs).")

    add_heading_3(doc, "2. Chuyển đổi lớp DWT1D và IDWT1D sang đồ thị tĩnh cho TFLite Micro")
    add_paragraph(doc, "Khi huấn luyện trên GPU với TensorFlow/Keras, lớp IDWT1D_UpSampling gốc dùng tf.shape() và tf.stack() để tách và ghép xen kẽ kênh chẵn/lẻ một cách linh hoạt theo batch động. Tuy nhiên, bộ thông dịch TFLite Micro trên ESP32 yêu cầu toàn bộ hình dạng tensor phải biết trước tại thời điểm biên dịch và không hỗ trợ tốt các phép biến đổi shape động trong phép lượng tử hóa INT8. Trong export_model_for_esp32.py, nhóm đã viết hàm static_idwt_upsampling() thay phép tái tạo Haar bằng một lớp Conv1D(kernel_size=1, trainable=False) mang ma trận trực giao cố định 1/sqrt(2), theo sau bởi lệnh tf.reshape cố định về (1, length * 2, channels):")

    code_layers = """# Trích từ: training/src/models/layers/dwt_layer.py & firmware/export_model_for_esp32.py
class DWT1D_Pooling(Layer):
    def call(self, inputs):
        x_even = inputs[:, 0::2, :]
        x_odd  = inputs[:, 1::2, :]
        approx = (x_even + x_odd) * 0.7071067811865475  # 1/sqrt(2)
        detail = (x_even - x_odd) * 0.7071067811865475
        return tf.concat([approx, detail], axis=-1)

def static_idwt_upsampling(x, name):
    _, length, channels_2x = x.shape
    channels = channels_2x // 2
    scale = 1.0 / np.sqrt(2.0)
    weights = np.zeros((1, channels_2x, channels_2x), dtype=np.float32)
    for ch in range(channels):
        weights[0, ch, ch] = scale
        weights[0, channels + ch, ch] = scale
        weights[0, ch, channels + ch] = scale
        weights[0, channels + ch, channels + ch] = -scale
    conv = tf.keras.layers.Conv1D(filters=channels_2x, kernel_size=1, strides=1,
                                  use_bias=False, trainable=False, name=f"{name}_conv")
    mixed = conv(x)
    conv.set_weights([weights])
    target_shape = (1, length * 2, channels)
    return tf.keras.layers.Lambda(
        lambda t: tf.reshape(t, target_shape),
        output_shape=(length * 2, channels), name=f"{name}_reshape"
    )(mixed)
"""
    add_code_block(doc, code_layers, "So sánh DWT1D_Pooling và bản tĩnh static_idwt_upsampling dùng cho ESP32")

    add_heading_3(doc, "3. Cơ chế Skip Connections bảo toàn biên độ đỉnh sóng P-QRS-T")
    add_paragraph(doc, "Khi tín hiệu đi sâu qua nhiều tầng tích chập và giảm chiều liên tiếp, các đặc trưng tần số cao (đỉnh nhọn sóng R, độ dốc sườn QRS) dễ bị làm mịn quá mức. Hai đường kết nối tắt Skip 1 và Skip 2 cộng thẳng bản đồ đặc trưng ở độ phân giải 256 mẫu và 128 mẫu vào phía Decoder giúp mạng bảo toàn pha và biên độ của nhịp tim, trong khi nhánh chính tập trung loại bỏ thành phần tạp âm nền và nhiễu cơ.")

    add_heading_3(doc, "4. Mô hình đối chuẩn Ablation (ModelNet1) và Baseline (DNN_DAN, FCN)")
    add_paragraph(doc, "Để kiểm chứng vai trò của biến đổi Wavelet và đối chiếu năng lực khử nhiễu, nhóm giữ bộ 3 mô hình đối chuẩn cài đặt sẵn trong thư mục src/models/ của dự án:")
    add_bullet(doc, "ModelNet1 (Mô hình Ablation): Giữ nguyên hoàn toàn các khối Conv1D và nhánh Skip Connection giống DW-CNN, chỉ thay thế DWT1D_Pooling bằng Conv1D bước nhảy stride=2 và thay IDWT1D_UpSampling bằng Conv1DTranspose. Phép thử này đo tách bạch phần đóng góp thực sự của biến đổi Haar Wavelet.")
    add_bullet(doc, "DNN_DAN (Deep Convolutional Denoising Autoencoder Network): Kiến trúc tự mã hóa sâu dùng chuỗi tầng tích chập giảm chiều theo bước nhảy (Conv1D stride=2) kết hợp các nhánh khôi phục bằng chèn không/giải mã tích chập (theo chuẩn mã nguồn dự án, không phải kiến trúc Dense phẳng cổ điển).")
    add_bullet(doc, "FCN (Fully Convolutional Network): Mạng tích chập 1D encoder-decoder sử dụng cấu trúc tầng Conv1D phân cấp theo bước nhảy kết hợp giải mã đối xứng, đóng vai trò mô hình tham chiếu thứ hai bên cạnh DNN_DAN.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 7", bold_prefix="")
    headers_eval_w7 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w7 = [
        ["Cài đặt lớp DWT1D_Pooling và bản tĩnh static_idwt_upsampling", "Việt Anh", "100%"],
        ["Cấu hình đồ thị tĩnh DW-CNN 256 mẫu gồm 31 tầng CONV_2D (52.0M MACs)", "Việt Anh, Minh Quân", "100%"],
        ["Xây dựng mô hình ModelNet1 phục vụ đối chứng Ablation", "Minh Quân", "100%"],
        ["Xây dựng hai mô hình baseline DNN_DAN và FCN", "Công Tài, Anh Tú", "100%"],
        ["Kiểm tra sai số quy đổi đồ thị tĩnh Float32 và tổng kết tuần 7", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w7, rows_eval_w7, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 8
    # =========================================================================
    add_heading_1(doc, "Tuần 8: 24/11/2025 - 30/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Giải quyết bài toán ghi đệm MicroSD cho nhánh mở rộng (tránh mòn Flash khi lưu dài hạn)")
    add_paragraph(doc, "Huấn luyện mô hình trên GPU và trích xuất 12 biểu đồ dạng sóng thực nghiệm (từ kịch bản đánh giá nghiên cứu)")
    add_paragraph(doc, "Tổng hợp chỉ số định lượng SNR và RMSE qua 9 tổ hợp nhiễu MIT-BIH (0, 1.25 và 5 dB)")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 8", bold_prefix="")
    headers_w8 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w8 = [
        ["Thiết kế thuật toán đệm RAM cho cấu hình lưu MicroSD mở rộng", "Minh Quân", "Gom khối dữ liệu lớn trước khi flush nhằm hạn chế hao mòn chu kỳ ghi Flash"],
        ["Huấn luyện 4 mô hình (DW-CNN, ModelNet1, DNN_DAN, FCN) trên GPU với bộ MIT-BIH", "Việt Anh", "Theo dõi loss và lưu trọng số tốt nhất (best.weights.h5) theo từng mức SNR"],
        ["Trích xuất 12 biểu đồ đối sánh dạng sóng thực nghiệm", "Công Tài", "Biên tập các ảnh BW, EM, MA qua 3 mức 0 dB, 1.25 dB và 5.0 dB"],
        ["Tổng hợp bảng chỉ số RMSE và SNR từ tập kết quả thực nghiệm", "Anh Tú", "Đối chiếu công bằng cả nghiên cứu tổng hợp và thực nghiệm triển khai"],
        ["Cập nhật nhật ký kỹ thuật và rà soát số liệu tuần 8", "Cả nhóm", "Phân tích ưu thế gọn nhẹ của DW-CNN cho mục tiêu nhúng lên ESP32"]
    ]
    add_table(doc, headers_w8, rows_w8, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Bài toán bộ đệm khi ghi thẻ MicroSD (nhánh mở rộng tham chiếu)")
    # Embed figure: MicroSD card photo
    img_sd_problem = os.path.join(downloaded_images_dir, "microsd_card.jpg")
    add_figure(doc, img_sd_problem, "Hình 8.0: Thẻ nhớ MicroSD và bài toán gom khối ghi trên bộ đệm DRAM (cho cấu hình mở rộng)", width_in_inches=4.8)

    add_paragraph(doc, "Trong thiết kế cấu hình mở rộng có lưu log dài ngày xuống thẻ MicroSD (bổ sung cho nhánh demo gốc truyền thẳng UART về PC), nhóm lưu ý một lỗi phổ biến khi ghi trực tiếp từng mẫu đo xuống Flash NAND:")
    add_paragraph(doc, "Nếu mở tệp rồi gọi dataFile.println() và flush() liên tục theo từng chu kỳ lấy mẫu, bộ điều khiển thẻ nhớ phải xóa và ghi lại trọn một trang/khối Flash liên tục. Hậu quả là bộ nhớ mau hết chu kỳ ghi-xóa (write endurance), dòng đỉnh khi xóa khối kéo sụt nguồn 3.3V và quá trình truy xuất bus SPI làm trễ chu kỳ lấy mẫu.")
    add_paragraph(doc, "Cách xử lý cho cấu hình mở rộng là gom dữ liệu thành từng khối lớn trong RAM trước khi flush một lần xuống thẻ theo chu kỳ dài. Trong khi đó, với cấu hình Demo Lõi trên bàn thí nghiệm, nhóm không dùng MicroSD mà đẩy thẳng luồng mẫu sạch/nhiễu qua USB UART tới kịch bản Python plot_ecg_serial.py (dùng bộ đệm TX 4,608 byte của ESP32 để tránh block vòng lặp suy luận).")

    add_heading_3(doc, "2. Huấn luyện mô hình trên GPU và trích xuất kết quả thực nghiệm (BW, EM, MA)")
    add_paragraph(doc, "Ở nhánh AI trên máy trạm, nhóm hoàn tất huấn luyện 4 mô hình (DW_CNN, ModelNet1, DNN_DAN, FCN) trên dữ liệu MIT-BIH kết hợp tạp âm chuẩn NSTDB gồm 3 dạng nhiễu (BW: trôi nền, EM: chuyển động điện cực, MA: nhiễu điện cơ) ở 3 mức tỷ số tín hiệu trên nhiễu đầu vào (0 dB, 1.25 dB, 5.0 dB). Toàn bộ 12 biểu đồ đối sánh dạng sóng được xuất ra dưới đây:")

    # --- NHÓM 1: SNR = 0 dB (Khắc nghiệt) ---
    add_paragraph(doc, "A. Đánh giá tại mức SNR = 0.0 dB (Môi trường Tạp âm Cực kỳ Khắc nghiệt):", bold_prefix="2.1 ")
    add_paragraph(doc, "Tại mức tỷ số tín hiệu trên nhiễu SNR = 0 dB, công suất của tạp âm đúng bằng công suất của tín hiệu điện tim. Dạng sóng ECG thô bị vùi lấp hoàn toàn:")

    img_0_bw = os.path.join(results_dir, "plots_final", "SNR_0dB", "BW", "comparison_BW_0dB_DW_CNN.png")
    if os.path.exists(img_0_bw):
        add_figure(doc, img_0_bw, "Hình 8.1: Kết quả Khử Nhiễu Trôi Nền (Baseline Wander - BW) tại SNR 0 dB bằng DW-CNN", width_in_inches=5.8)

    img_0_em = os.path.join(results_dir, "plots_final", "SNR_0dB", "EM", "comparison_EM_0dB_DW_CNN.png")
    if os.path.exists(img_0_em):
        add_figure(doc, img_0_em, "Hình 8.2: Kết quả Khử Nhiễu Chuyển Động Điện Cực (Electrode Motion - EM) tại SNR 0 dB bằng DW-CNN", width_in_inches=5.8)

    img_0_ma = os.path.join(results_dir, "plots_final", "SNR_0dB", "MA", "comparison_MA_0dB_DW_CNN.png")
    if os.path.exists(img_0_ma):
        add_figure(doc, img_0_ma, "Hình 8.3: Kết quả Khử Nhiễu Điện Cơ (Muscle Artifact - MA) tại SNR 0 dB bằng DW-CNN", width_in_inches=5.8)

    img_0_comb = os.path.join(results_dir, "comparative", "SNR_0dB", "comparison_Combined_0dB.png")
    if os.path.exists(img_0_comb):
        add_figure(doc, img_0_comb, "Hình 8.4: Đồ thị So sánh Tổng hợp Cả 4 Mô hình (DW-CNN, ModelNet1, DNN_DAN, FCN) tại SNR 0 dB", width_in_inches=5.8)

    # --- NHÓM 2: SNR = 1.25 dB (Trung bình) ---
    add_paragraph(doc, "B. Đánh giá tại mức SNR = 1.25 dB (Môi trường Tạp âm Trung bình Thường gặp):", bold_prefix="2.2 ")
    add_paragraph(doc, "Đây là kịch bản phổ biến nhất khi người bệnh vừa đi bộ vừa theo dõi nhịp tim:")

    img_125_bw = os.path.join(results_dir, "plots_final", "SNR_1.25dB", "BW", "comparison_BW_1.25dB_DW_CNN.png")
    if os.path.exists(img_125_bw):
        add_figure(doc, img_125_bw, "Hình 8.5: Kết quả Khử Nhiễu Trôi Nền (BW) tại SNR 1.25 dB bằng DW-CNN", width_in_inches=5.8)

    img_125_em = os.path.join(results_dir, "plots_final", "SNR_1.25dB", "EM", "comparison_EM_1.25dB_DW_CNN.png")
    if os.path.exists(img_125_em):
        add_figure(doc, img_125_em, "Hình 8.6: Kết quả Khử Nhiễu Chuyển Động Điện Cực (EM) tại SNR 1.25 dB bằng DW-CNN", width_in_inches=5.8)

    img_125_ma = os.path.join(results_dir, "plots_final", "SNR_1.25dB", "MA", "comparison_MA_1.25dB_DW_CNN.png")
    if os.path.exists(img_125_ma):
        add_figure(doc, img_125_ma, "Hình 8.7: Kết quả Khử Nhiễu Điện Cơ (MA) tại SNR 1.25 dB bằng DW-CNN", width_in_inches=5.8)

    img_125_comb = os.path.join(results_dir, "comparative", "SNR_1.25dB", "comparison_Combined_1.25dB.png")
    if os.path.exists(img_125_comb):
        add_figure(doc, img_125_comb, "Hình 8.8: Đồ thị So sánh Tổng hợp Cả 4 Mô hình tại Mức SNR 1.25 dB", width_in_inches=5.8)

    # --- NHÓM 3: SNR = 5.0 dB (Nhẹ) ---
    add_paragraph(doc, "C. Đánh giá tại mức SNR = 5.0 dB (Môi trường Nhiễu Nhẹ):", bold_prefix="2.3 ")
    add_paragraph(doc, "Tín hiệu phục hồi đạt chất lượng lâm sàng cao nhất, đường nền phẳng tuyệt đối:")

    img_5_bw = os.path.join(results_dir, "plots_final", "SNR_5dB", "BW", "comparison_BW_5dB_DW_CNN.png")
    if os.path.exists(img_5_bw):
        add_figure(doc, img_5_bw, "Hình 8.9: Kết quả Khử Nhiễu Trôi Nền (BW) tại SNR 5 dB bằng DW-CNN", width_in_inches=5.8)

    img_5_em = os.path.join(results_dir, "plots_final", "SNR_5dB", "EM", "comparison_EM_5dB_DW_CNN.png")
    if os.path.exists(img_5_em):
        add_figure(doc, img_5_em, "Hình 8.10: Kết quả Khử Nhiễu Chuyển Động Điện Cực (EM) tại SNR 5 dB bằng DW-CNN", width_in_inches=5.8)

    img_5_ma = os.path.join(results_dir, "plots_final", "SNR_5dB", "MA", "comparison_MA_5dB_DW_CNN.png")
    if os.path.exists(img_5_ma):
        add_figure(doc, img_5_ma, "Hình 8.11: Kết quả Khử Nhiễu Điện Cơ (MA) tại SNR 5 dB bằng DW-CNN", width_in_inches=5.8)

    img_5_comb = os.path.join(results_dir, "comparative", "SNR_5dB", "comparison_Combined_5dB.png")
    if os.path.exists(img_5_comb):
        add_figure(doc, img_5_comb, "Hình 8.12: Đồ thị So sánh Tổng hợp Cả 4 Mô hình tại Mức SNR 5 dB", width_in_inches=5.8)

    add_paragraph(doc, "Bảng tổng hợp định lượng trung bình trên cả 9 tổ hợp nhiễu (BW, EM, MA tại 0 dB, 1.25 dB, 5.0 dB) trích từ tệp final_evaluation_results.csv:")
    headers_res = ["Mô hình", "RMSE trung bình (9 tổ hợp)", "SNR đầu ra TB (dB)", "Ghi chú thực nghiệm"]
    rows_res = [
        ["DNN_DAN", "0.1716", "11.5117 dB", "Đạt RMSE & SNR cao nhất trên đánh giá offline"],
        ["FCN", "0.1866", "10.7591 dB", "Độ mượt tín hiệu tốt trên băng thông rộng"],
        ["DW_CNN", "0.2180", "9.1853 dB", "Gọn cho nhúng (445 KB INT8), bảo toàn sóng QRS rõ"],
        ["ModelNet1", "0.2250", "8.8209 dB", "Kém hơn DW_CNN cả về RMSE và SNR (-0.36 dB)"]
    ]
    add_table(doc, headers_res, rows_res, col_widths=[1.4, 1.8, 1.6, 2.2])

    add_paragraph(doc, "Bảng đối chứng trực tiếp Ablation giữa DW_CNN (dùng Haar DWT/IDWT) và ModelNet1 (dùng Conv1D stride=2 / Transpose) theo từng mức SNR trong tệp ablation_results_20260919.csv:")
    headers_abl = ["Mức SNR đầu vào", "DW_CNN RMSE", "ModelNet1 RMSE", "Nhận xét kỹ thuật"]
    rows_abl = [
        ["0.0 dB (Nhiễu nặng)", "0.2363", "0.2436", "DW_CNN giảm sai số nhờ bảo toàn biên độ trực giao Haar"],
        ["1.25 dB (Trung bình)", "0.2303", "0.2318", "DW_CNN ổn định hơn ModelNet1 ở mức nhiễu vận động"],
        ["5.0 dB (Nhiễu nhẹ)", "0.1857", "0.1978", "DW_CNN tái tạo đường đẳng điện sát tín hiệu gốc hơn"]
    ]
    add_table(doc, headers_abl, rows_abl, col_widths=[1.8, 1.3, 1.3, 2.6])
    add_paragraph(doc, "Từ hai bảng trên có thể thấy trung thực vị trí của DW_CNN: trên bộ test tổng hợp offline, DNN_DAN và FCN cho RMSE thấp hơn DW_CNN, nhưng phép đối chứng Ablation khẳng định cơ chế Wavelet của DW_CNN luôn vượt ModelNet1 ở cả 3 mức SNR (0 dB, 1.25 dB và 5.0 dB). Cùng với dung lượng chỉ 399,361 tham số và luồng lượng tử hóa INT8 sạch sang TFLite Micro, DW_CNN là mô hình mục tiêu nhóm đưa xuống vi điều khiển ESP32.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 8", bold_prefix="")
    headers_eval_w8 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w8 = [
        ["Thiết kế thuật toán đệm RAM cho cấu hình lưu MicroSD mở rộng", "Minh Quân", "100%"],
        ["Huấn luyện 4 mô hình (DW-CNN, ModelNet1, DNN_DAN, FCN) trên GPU với bộ MIT-BIH", "Việt Anh", "100%"],
        ["Trích xuất 12 biểu đồ đối sánh dạng sóng thực nghiệm", "Công Tài", "100%"],
        ["Tổng hợp bảng chỉ số RMSE và SNR từ tập kết quả thực nghiệm", "Anh Tú", "100%"],
        ["Cập nhật nhật ký kỹ thuật và rà soát số liệu tuần 8", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w8, rows_eval_w8, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 9
    # =========================================================================
    add_heading_1(doc, "Tuần 9: 01/12/2025 - 07/12/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Lượng tử hóa mô hình DW-CNN từ Float32 sang INT8 cho đồ thị tĩnh 256 mẫu")
    add_paragraph(doc, "Nén tệp nhị phân xuống 445,216 bytes (434.78 KB, giảm 3.34 lần) kèm ảnh kiểm chứng tflite_verification.png")
    add_paragraph(doc, "Xuất tự động mảng hằng C model_data.h và dữ liệu đối chứng sample_ecg_data.h")
    add_paragraph(doc, "Đo đạc Tensor Arena thực tế 92,076 bytes (khối cấp phát 107 KB) và xác minh lý do cửa sổ 512 mẫu bị tràn DRAM")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 9", bold_prefix="")
    headers_w9 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w9 = [
        ["Viết script export_model_for_esp32.py lượng tử hóa PTQ INT8", "Việt Anh", "Dùng Representative Dataset 100 mẫu MIT-BIH (SNR 1.25 dB)"],
        ["Xuất tệp dw_cnn_256_int8.tflite (445,216 B) và kiểm tra SNR đầu ra", "Việt Anh, Minh Quân", "TFLite INT8 đạt SNR +9.53 dB từ đầu vào -1.66 dB (+11.19 dB)"],
        ["Sinh tự động model_data.h (alignas(16)) và sample_ecg_data.h", "Công Tài", "Đặt mảng trọng số trong Flash .rodata qua hàm Python trực tiếp"],
        ["Đo Tensor Arena giữa cấu hình 512 mẫu và 256 mẫu trên ESP32", "Anh Tú, Cả nhóm", "256 mẫu dùng 92,076 B Arena (< 107 KB cấp phát), 512 mẫu tràn SRAM"]
    ]
    add_table(doc, headers_w9, rows_w9, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Tối ưu hóa và nén mô hình cho vi điều khiển (TinyML INT8 Quantization)")

    add_heading_3(doc, "1. Kỹ thuật lượng tử hóa sau huấn luyện Post-Training Quantization (PTQ) INT8")
    add_paragraph(doc, "Trong môi trường huấn luyện trên GPU, toàn bộ 399,361 trọng số và các tensor trung gian dùng định dạng dấu phẩy động 32-bit (Float32). Đem nguyên cấu hình tĩnh 256 mẫu ở Float32 xuống ESP32 gặp hai rào cản lớn: file TFLite Float32 nặng 1,487,068 bytes (~1.42 MB) ngốn gần hết phân vùng chương trình, và nhân Xtensa LX6 tính phép nhân tích chập Float32 chậm gấp nhiều lần so với số nguyên.")
    add_paragraph(doc, "Nhóm áp dụng lượng tử hóa sau huấn luyện (PTQ) để đưa toàn bộ 31 tầng tích chập và activation bên trong về số nguyên có dấu 8-bit (INT8, dải [-128, 127]), đồng thời vẫn giữ giao diện đầu vào/đầu ra ở dạng Float32 (TFLite tự chèn 1 nút QUANTIZE ở đầu và 1 nút DEQUANTIZE ở cuối) để firmware giao tiếp thuận tiện với cả đầu đọc ADC lẫn dữ liệu mẫu.")

    # Embed figure: INT8 quantization mapping
    img_quant_map = os.path.join(diagrams_dir, "int8_quantization_mapping.png")
    add_figure(doc, img_quant_map, "Hình 9.1: Ánh xạ lượng tử hóa tuyến tính Affine từ Float32 sang số nguyên INT8", width_in_inches=5.8)

    # Embed figure: Quantization scheme
    img_quant_scheme = os.path.join(diagrams_dir, "quantization_scheme.png")
    add_figure(doc, img_quant_scheme, "Hình 9.2: Quy trình lượng tử hóa DW-CNN 256 mẫu (Float32 I/O + Full Internal INT8) sang C Header", width_in_inches=5.8)

    add_paragraph(doc, "Theo chuẩn lượng tử hóa Affine của TFLite, mỗi giá trị thực x được quy đổi thành số nguyên q qua hai tham số Scale (S) và Zero-point (Z):")
    add_paragraph(doc, "q = clamp(round(x / S) + Z, -128, 127), trong đó S = (x_max - x_min) / 255 và Z = round(-x_min / S) - 128.")
    add_paragraph(doc, "Để xác định chính xác khoảng biến thiên [x_min, x_max] của các tầng ẩn trước khi đóng băng hệ số, kịch bản export_model_for_esp32.py cho chạy thống kê qua hàm representative_data_gen() sử dụng 100 cửa sổ tín hiệu ECG thực tế trích từ tập kiểm thử MIT-BIH SNR 1.25 dB.")

    add_heading_3(doc, "2. Xuất FlatBuffer INT8, tỷ lệ nén 3.34 lần và kiểm chứng chất lượng")
    add_paragraph(doc, "Cấu hình bộ chuyển đổi dùng tf.lite.OpsSet.TFLITE_BUILTINS_INT8 cho đồ thị tĩnh (1, 256, 1) sinh ra tệp dw_cnn_256_int8.tflite gồm 31 tầng CONV_2D thực thi hoàn toàn bằng số nguyên.")

    headers_quant_cmp = ["Chỉ tiêu so sánh", "Đồ thị tĩnh Float32 (256 mẫu)", "TFLite INT8 (dw_cnn_256_int8.tflite)", "Ghi chú kiểm chứng"]
    rows_quant_cmp = [
        ["Kích thước file .tflite", "1,487,068 bytes (1,452.21 KB / 1.42 MB)", "445,216 bytes (434.78 KB)", "Giảm đúng 3.34 lần dung lượng Flash"],
        ["Kiểu toán tử bên trong", "Float32", "Full Internal INT8 (per-channel filter)", "Input/Output giữ Float32 qua QUANTIZE/DEQUANTIZE"],
        ["Số toán tử tích chập", "31 CONV_2D", "31 CONV_2D (52,002,816 MACs)", "Khớp tuyệt đối đồ thị tĩnh Float32"],
        ["Chất lượng trên mẫu test#0", "Mất sai số chuyển tĩnh không đáng kể", "SNR -1.66 dB -> +9.53 dB (+11.19 dB)", "Đo trực tiếp qua tflite_verification.png"]
    ]
    add_table(doc, headers_quant_cmp, rows_quant_cmp, col_widths=[1.6, 1.8, 1.8, 1.8])

    img_tflite_ver = os.path.abspath(os.path.join(diagrams_dir, "..", "..", "..", "firmware", "tflite_verification.png"))
    if os.path.exists(img_tflite_ver):
        add_figure(doc, img_tflite_ver, "Hình 9.3: Kết quả kiểm chứng suy luận dw_cnn_256_int8.tflite trên mẫu kiểm thử 256 điểm (SNR -1.66 dB -> +9.53 dB)", width_in_inches=5.8)

    add_heading_3(doc, "3. Tự động xuất mảng hằng model_data.h đặt trong Flash (.rodata)")
    add_paragraph(doc, "Thay vì chạy lệnh thủ công dễ lệch tên biến giữa các lần cập nhật mô hình, hàm write_c_model_header() trong export_model_for_esp32.py tự động ghi thẳng file model_data.h và sao chép vào thư mục sketch esp32_ecg_dwcnn/. Mảng được gắn alignas(16) const unsigned char dw_cnn_ecg_tflite[] để trình liên kết đặt hoàn toàn vào phân vùng Flash chỉ đọc (.rodata), không chiếm DRAM tĩnh lúc khởi động và đảm bảo căn lề 16-byte cho bus nạp dữ liệu.")

    code_header = """// Trích từ: firmware/esp32_ecg_dwcnn/model_data.h (sinh bởi export_model_for_esp32.py)
alignas(16) const unsigned char dw_cnn_ecg_tflite[] = {
  0x1c, 0x00, 0x00, 0x00, 0x54, 0x46, 0x4c, 0x33, 0x14, 0x00, 0x20, 0x00,
  // ... 445,216 bytes dữ liệu FlatBuffer INT8 (256 mẫu, 52M MACs) ...
  0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
};
const unsigned int dw_cnn_ecg_tflite_len = 445216;
"""
    add_code_block(doc, code_header, "Đoạn trích model_data.h thực tế đang biên dịch trên ESP32")

    add_heading_3(doc, "4. Phân bổ Tensor Arena trên SRAM ESP32: lý do chọn 256 mẫu thay cho 512 mẫu")
    add_paragraph(doc, "ESP32-D0WD-V3 không có PSRAM ngoài; dù tổng SRAM tự do lúc mới khởi động có thể đạt gần 290 KB (tùy phần cấu hình UART/RTOS), toàn bộ DRAM bị chia thành các bank không liên tục nên khối liên tiếp lớn nhất đo qua ESP.getMaxAllocHeap() chỉ đạt khoảng 114,676 bytes sau khi cấp phát khung chương trình.")
    add_paragraph(doc, "Thử nghiệm thực tế trực tiếp với tệp dw_cnn_512_int8.tflite đã khẳng định cấu hình 512 mẫu vượt quá giới hạn vật lý này: hàm AllocateTensors() yêu cầu khối arena lên tới 114,688 bytes, trong khi tại thời điểm gọi thực tế vùng khả dụng chỉ còn 85,712 bytes (thiếu hụt 28,976 bytes) nên hệ thống không thể khởi tạo bộ thông dịch.")
    add_paragraph(doc, "Khi hạ cửa sổ xuống 256 mẫu (dw_cnn_256_int8.tflite), chiều dài mỗi tensor trung gian giảm đúng một nửa, kéo dung lượng đỉnh interpreter->arena_used_bytes() xuống còn đúng 92,076 bytes (~90 KB). Trong setup(), firmware chủ động xin trước Tensor Arena ở ngay đầu hàm với ngưỡng trần kMaxTensorArenaSize = 180 * 1024 và tự co về khối liên tục (max_alloc - 4096) & ~15 — thực tế thu được khối liên tiếp 107 KB nằm gọn trong một bank DRAM, để lại phần SRAM dư (hơn 180 KB tổng heap tự do ban đầu trừ đi arena và runtime buffer) cho tầng tối ưu hóa tính toán ở các tuần sau.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 9", bold_prefix="")
    headers_eval_w9 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w9 = [
        ["Viết script export_model_for_esp32.py lượng tử hóa PTQ INT8", "Việt Anh", "100%"],
        ["Xuất tệp dw_cnn_256_int8.tflite (445,216 B) và kiểm tra SNR đầu ra", "Việt Anh, Minh Quân", "100%"],
        ["Sinh tự động model_data.h (alignas(16)) và sample_ecg_data.h", "Công Tài", "100%"],
        ["Đo Tensor Arena giữa cấu hình 512 mẫu và 256 mẫu trên ESP32", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w9, rows_eval_w9, col_widths=[3.0, 2.0, 1.8])
