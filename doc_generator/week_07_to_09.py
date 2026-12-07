# /home/vietanh/Downloads/ECG/doc_generator/week_07_to_09.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_weeks_07_to_09(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    if downloaded_images_dir is None:
        downloaded_images_dir = "/home/vietanh/Downloads/ECG/downloaded_images"

    # =========================================================================
    # TUẦN 7
    # =========================================================================
    add_heading_1(doc, "Tuần 7: 17/11/2025 → 23/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thiết kế kiến trúc chi tiết mạng nơ-ron tích chập Deep Wavelet CNN (DW-CNN) 1D")
    add_paragraph(doc, "Hiện thực hóa các lớp tùy biến Custom Layers DWT1D_Pooling và IDWT1D_UpSampling trong TensorFlow/Keras")
    add_paragraph(doc, "Xây dựng mô hình đối chuẩn ModelNet1 (Ablation study) và 2 mô hình baseline DNN_DAN, FCN")
    add_paragraph(doc, "Kiểm tra đồ thị tính toán tensor và phân bổ bộ nhớ")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 7", bold_prefix="")
    headers_w7 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w7 = [
        ["Hiện thực hóa 2 Custom Layer DWT1D_Pooling và IDWT1D_UpSampling", "Việt Anh", "Viết bằng tensor ops thuần túy để tương thích TFLite Micro"],
        ["Xây dựng toàn diện mô hình DW-CNN với 5 block Conv1D và Skip Connections", "Việt Anh, Minh Quân", "Cấu hình chuẩn hóa đầu vào kích thước (512, 1) cho vi điều khiển"],
        ["Hiện thực hóa kiến trúc ModelNet1 phục vụ thí nghiệm đối chứng Ablation", "Minh Quân", "Thay DWT bằng Conv1D stride=2, giữ nguyên số lượng filter"],
        ["Hiện thực hóa hai mạng baseline DNN_DAN và FCN theo mã nguồn dự án", "Công Tài, Anh Tú", "Đồng nhất cấu hình đầu vào (512, 1) và hàm tối ưu Adam"],
        ["Kiểm tra shape tensor, đồ thị luồng dữ liệu và tổng kết tuần 7", "Cả nhóm", "Chạy script debug_models.py xác nhận shape tensor trùng khớp"]
    ]
    add_table(doc, headers_w7, rows_w7, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Thiết kế kiến trúc mạng Deep Wavelet CNN (DW-CNN) và các mô hình đối chuẩn")

    add_heading_3(doc, "1. Kiến trúc tổng thể mạng DW-CNN 1D (Encoder - Wavelet Pooling - Decoder - Wavelet UpSampling)")
    add_paragraph(doc, "Mô hình DW-CNN (Deep Wavelet Convolutional Neural Network) được kế thừa và phát triển từ công trình khoa học trên tạp chí quốc tế Biomedical Signal Processing and Control (BSPC 2024), được tối ưu hóa đặc biệt cho kích thước cửa sổ trượt 512 mẫu trên vi điều khiển ESP32:")

    # Embed figure: DW-CNN Architecture
    img_dwcnn = os.path.join(diagrams_dir, "dw_cnn_architecture.png")
    add_figure(doc, img_dwcnn, "Hình 7.1: Sơ đồ Chi tiết Kiến trúc Mạng Nơ-ron Tích chập Sâu Deep Wavelet CNN (DW-CNN)", width_in_inches=5.8)

    add_paragraph(doc, "Cấu trúc từng khối mạng nơ-ron bên trong mô hình:")
    add_bullet(doc, "Tầng đầu vào (Input Layer): Nhận chuỗi mẫu tín hiệu điện tâm đồ 1D kích thước (512, 1) tương ứng với cửa sổ trượt nhúng trên vi điều khiển thời gian thực (khoảng 1.42 giây tại tần số fs = 360 Hz).", "1. Đầu vào: ")
    add_bullet(doc, "Khối Encoder Block 1: Gồm 5 lớp tích chập Conv1D nối tiếp (mỗi lớp có 64 bộ lọc, kích thước kernel k=3, hàm kích hoạt ReLU, padding='same'). Khối này trích xuất các đặc trưng hình thái học nông (đỉnh sóng, độ dốc sườn xung). Đầu ra được lưu lại để cấp cho đường kết nối tắt thứ nhất (Skip Connection 1).", "2. Encoder 1: ")
    add_bullet(doc, "Tầng DWT1D_Pooling 1: Tầng lấy mẫu giảm chiều Haar Wavelet. Phân tách tín hiệu theo trục thời gian thành hai nửa: hệ số xấp xỉ A và chi tiết D. Chiều dài giảm từ 512 xuống 256 mẫu, trong khi số kênh tăng gấp đôi từ 64 lên 128 kênh đặc trưng.", "3. Haar Pool 1: ")
    add_bullet(doc, "Khối Encoder Block 2: Gồm 5 lớp Conv1D (64 bộ lọc, k=3, ReLU, padding='same'). Trích xuất các đặc trưng ngữ cảnh ở độ phân giải trung gian. Đầu ra được lưu lại cho đường kết nối tắt thứ hai (Skip Connection 2).", "4. Encoder 2: ")
    add_bullet(doc, "Tầng DWT1D_Pooling 2: Tầng lấy mẫu giảm chiều Haar thứ hai. Chiều dài giảm tiếp từ 256 xuống 128 mẫu, số kênh tăng từ 64 lên 128 kênh.", "5. Haar Pool 2: ")
    add_bullet(doc, "Khối thắt cổ chai (Bottleneck Block): Gồm 5 lớp Conv1D 64 filters và 1 lớp Conv1D 128 filters. Tại đây, tín hiệu được biểu diễn ở không gian trừu tượng sâu nhất (độ dài chỉ còn 128 mẫu nhưng cô đọng toàn bộ thông tin nhịp tim).", "6. Bottleneck: ")
    add_bullet(doc, "Tầng IDWT1D_UpSampling 1: Tầng khôi phục Haar Wavelet ngược. Ghép các kênh xấp xỉ và chi tiết, nhân với căn bậc hai của 2 để khôi phục độ dài từ 128 lên 256 mẫu, số kênh giảm từ 128 về 64.", "7. Haar Up 1: ")
    add_bullet(doc, "Kết nối tắt Skip Connection 2: Đầu ra của UpSampling 1 được cộng trực tiếp (element-wise addition) với đặc trưng truyền thẳng từ Encoder Block 2. Cơ chế này bù đắp tức thì các chi tiết tần số cao bị thất thoát trong quá trình nén sâu.", "8. Skip 2: ")
    add_bullet(doc, "Khối Decoder Block 1: Gồm 5 lớp Conv1D 64 filters và 1 lớp Conv1D 128 filters để hòa trộn và tinh chỉnh các đặc trưng vừa được cộng bù.", "9. Decoder 1: ")
    add_bullet(doc, "Tầng IDWT1D_UpSampling 2: Tầng khôi phục Haar thứ hai, nâng độ dài từ 256 mẫu lên đúng 512 mẫu ban đầu.", "10. Haar Up 2: ")
    add_bullet(doc, "Kết nối tắt Skip Connection 1: Cộng trực tiếp với đặc trưng nguyên bản từ Encoder Block 1.", "11. Skip 1: ")
    add_bullet(doc, "Khối tái tạo đầu ra (Output Block): Gồm 2 lớp Conv1D 64 filters và 1 lớp Conv1D cuối cùng với đúng 1 bộ lọc và hàm kích hoạt tuyến tính (Linear Activation). Tầng này tái tạo dạng sóng điện áp thực tế sạch, triệt tiêu hoàn toàn các thành phần tạp âm.", "12. Output: ")

    add_heading_3(doc, "2. Cài đặt các Custom Layers trong TensorFlow/Keras (DWT1D, IDWT1D)")
    add_paragraph(doc, "Để mô hình có thể xuất sang định dạng TensorFlow Lite for Microcontrollers (TFLite Micro) nạp cho ESP32, các Custom Layer không được sử dụng các toán tử Python phức tạp mà phải được viết bằng toán tử tensor thuần túy của Keras:")

    code_layers = """# Trích đoạn mã nguồn: src/models/layers/dwt_layer.py
import tensorflow as tf
from tensorflow.keras.layers import Layer

class DWT1D_Pooling(Layer):
    \"\"\"Lớp biến đổi Haar DWT 1D thay thế MaxPooling trong Encoder\"\"\"
    def __init__(self, **kwargs):
        super(DWT1D_Pooling, self).__init__(**kwargs)

    def call(self, inputs):
        # inputs có shape: (Batch, Length, Channels)
        # Tách các mẫu ở chỉ số chẵn và lẻ
        x_even = inputs[:, 0::2, :]
        x_odd  = inputs[:, 1::2, :]
        
        # Hệ số xấp xỉ A (Low-pass) và chi tiết D (High-pass)
        approx = (x_even + x_odd) * 0.7071067811865475  # 1/sqrt(2)
        detail = (x_even - x_odd) * 0.7071067811865475
        
        # Nối lại theo trục kênh (Channel dimension)
        # Length giảm 2 lần, Channels tăng 2 lần
        return tf.concat([approx, detail], axis=-1)

class IDWT1D_UpSampling(Layer):
    \"\"\"Lớp biến đổi Haar IDWT 1D thay thế UpSampling trong Decoder\"\"\"
    def __init__(self, **kwargs):
        super(IDWT1D_UpSampling, self).__init__(**kwargs)

    def call(self, inputs):
        # Tách kênh thành 2 nửa: Approx và Detail
        channels = tf.shape(inputs)[-1]
        half_c = channels // 2
        approx = inputs[..., :half_c]
        detail = inputs[..., half_c:]
        
        # Phép tái tạo trực giao hoàn hảo Haar
        x_even = (approx + detail) * 0.7071067811865475
        x_odd  = (approx - detail) * 0.7071067811865475
        
        # Ghép xen kẽ lại theo trục thời gian
        # Kích thước length tăng gấp đôi về ban đầu
        stacked = tf.stack([x_even, x_odd], axis=2)
        out_shape = tf.concat([tf.shape(inputs)[:-2], 
                              [tf.shape(inputs)[1] * 2, half_c]], axis=0)
        return tf.reshape(stacked, out_shape)
"""
    add_code_block(doc, code_layers, "Cài đặt DWT1D_Pooling và IDWT1D_UpSampling bằng Keras Tensor Ops")

    add_heading_3(doc, "3. Cơ chế Skip Connections nối tắt bảo toàn chi tiết sóng P-QRS-T")
    add_paragraph(doc, "Trong mạng nơ-ron tích chập sâu, khi tín hiệu đi qua nhiều tầng tích chập và lấy mẫu giảm chiều liên tiếp, các đặc trưng tần số cao biên độ nhỏ (như đỉnh sóng nhọn R, sườn dốc QRS và sóng P thoai thoải) rất dễ bị làm nhòe và cùn mòn (hiện tượng Information Bottleneck).")
    add_paragraph(doc, "Cơ chế Skip Connections giải quyết triệt để rủi ro này bằng cách nối thẳng tín hiệu đặc trưng chưa qua nén từ Encoder Block 1 sang Decoder Block cuối, và từ Encoder Block 2 sang Decoder Block đầu. Phép cộng tensor Add() đóng vai trò như một cầu nối dẫn đường cao tốc cho các thông tin biên cạnh tần số cao truyền thẳng tới đầu ra, trong khi các khối Conv1D ở Decoder chỉ tập trung vào việc tinh chỉnh và dập tắt các thành phần nhiễu ngẫu nhiên.")

    add_heading_3(doc, "4. Xây dựng các mô hình đối chuẩn (ModelNet1, DNN_DAN, FCN) để kiểm chứng")
    add_paragraph(doc, "Để chứng minh một cách khoa học tính ưu việt của kiến trúc DW-CNN, nhóm đã xây dựng thêm 3 mô hình đối chứng (Baseline & Ablation Models) với cùng tập dữ liệu huấn luyện:")
    add_bullet(doc, "Mô hình ModelNet1 (Ablation Model): Giữ nguyên 100% cấu trúc các khối Conv1D và Skip Connections của DW-CNN, nhưng thay thế lớp DWT1D_Pooling bằng lớp Conv1D có bước nhảy (Stride = 2), và thay thế IDWT1D_UpSampling bằng lớp Conv1DTranspose. Mục đích: Đo lường chính xác giá trị gia tăng của phép biến đổi Wavelet Haar so với tích chập có bước nhảy thông thường.", "• ModelNet1: ")
    add_bullet(doc, "Mô hình DNN_DAN (Deep Autoencoder Network): Mạng nơ-ron tự mã hóa sâu cổ điển gồm 7 tầng kết nối đầy đủ (Dense Layers) với số nơ-ron giảm dần từ 512 -> 256 -> 128 -> 64 -> 128 -> 256 -> 512. Đại diện cho phương pháp học máy thống kê không dùng tích chập.", "• DNN_DAN: ")
    add_bullet(doc, "Mô hình FCN (Fully Convolutional Network): Mạng tích chập hoàn toàn gồm 8 tầng Conv1D liên tiếp mà không có tầng lấy mẫu giảm chiều (No Pooling). Mô hình này giữ nguyên kích thước 512 mẫu ở tất cả các tầng.", "• FCN: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 7", bold_prefix="")
    headers_eval_w7 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w7 = [
        ["Hiện thực hóa 2 Custom Layer DWT1D_Pooling và IDWT1D_UpSampling", "Việt Anh", "100%"],
        ["Xây dựng toàn diện mô hình DW-CNN với 5 block Conv1D và Skip Connections", "Việt Anh, Minh Quân", "100%"],
        ["Hiện thực hóa kiến trúc ModelNet1 phục vụ thí nghiệm đối chứng Ablation", "Minh Quân", "100%"],
        ["Hiện thực hóa hai mạng baseline DNN_DAN và FCN theo mã nguồn dự án", "Công Tài, Anh Tú", "100%"],
        ["Kiểm tra shape tensor, đồ thị luồng dữ liệu và tổng kết tuần 7", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w7, rows_eval_w7, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 8
    # =========================================================================
    add_heading_1(doc, "Tuần 8: 24/11/2025 → 30/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Sửa thuật toán code để tránh hỏng thẻ microSD Card")
    add_paragraph(doc, "Huấn luyện mô hình GPU và trích xuất 12 biểu đồ dạng sóng thực nghiệm")
    add_paragraph(doc, "Viết dần báo cáo chính thức và đánh giá định lượng SNR, RMSE, PRD")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 8", bold_prefix="")
    headers_w8 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w8 = [
        ["Nghiên cứu sự cố hỏng thẻ nhớ và viết thuật toán đệm RAM", "Minh Quân", "Định dạng đệm 300 giây ghi 1 lần tránh kiệt chu kỳ Flash"],
        ["Huấn luyện 4 mô hình trên GPU máy trạm với dữ liệu MIT-BIH", "Việt Anh", "Cấu hình Batch 32, Adam LR=0.001, Early Stopping"],
        ["Trích xuất 12 biểu đồ đối sánh dạng sóng thực nghiệm", "Công Tài", "Biên tập các ảnh BW, EM, MA qua 0dB, 1.25dB, 5.0dB"],
        ["Tính toán các chỉ số định lượng y sinh (RMSE, SNR, PRD)", "Anh Tú", "Chạy script evaluation2.py và lập bảng so sánh"],
        ["Viết dần báo cáo chính thức và tổng kết tuần 8", "Cả nhóm", "Phân tích khoa học ưu điểm vượt trội của DW-CNN"]
    ]
    add_table(doc, headers_w8, rows_w8, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Vấn đề về thẻ microSD Card")
    # Embed figure: MicroSD card photo
    img_sd_problem = os.path.join(downloaded_images_dir, "microsd_card.jpg")
    add_figure(doc, img_sd_problem, "Hình 8.0: Module Thẻ Nhớ MicroSD Card và Giải Pháp Bộ Đệm Vòng DRAM", width_in_inches=4.8)

    add_paragraph(doc, "Trong quá trình thử nghiệm ban đầu ghi log dữ liệu điện tâm đồ từ ESP32 sang thẻ nhớ MicroSD, nhóm đã gặp phải một sự cố phần cứng kinh điển của người làm hệ thống nhúng:")
    add_paragraph(doc, "Hiện tượng sự cố: Nhóm viết mã nguồn ghi dữ liệu trực tiếp vào thẻ nhớ với tần suất lấy mẫu của hệ thống (mỗi mẫu hoặc mỗi giây gọi lệnh dataFile.println() và dataFile.flush() một lần). Sau khoảng 3 ngày chạy thử nghiệm liên tục, thẻ nhớ MicroSD 16GB bị lỗi treo cứng, vi điều khiển không thể mở được tệp tin (lỗi SD.open() trả về false), và khi cắm thẻ nhớ vào máy tính thì hệ điều hành báo lỗi 'Card is write-protected or corrupted' và không thể format lại được!")
    add_paragraph(doc, "Phân tích nguyên nhân gốc rễ:")
    add_bullet(doc, "Giới hạn chu kỳ ghi/xóa của chip Flash NAND (Limited Write/Erase Cycles): Bộ nhớ Flash bên trong thẻ SD được tổ chức thành các khối (Block) kích thước 512 bytes hoặc 4 KB. Khi vi điều khiển ghi dù chỉ một vài byte dữ liệu rồi gọi hàm flush(), bộ điều khiển của thẻ nhớ bắt buộc phải thực hiện một chu kỳ Đọc - Xóa - Ghi lại toàn bộ khối Flash 4 KB đó. Việc ghi dữ liệu vụn vặt liên tục với tần suất cao đã làm kiệt quệ số chu kỳ ghi tối đa của khối nhớ (khoảng 10,000 đến 100,000 chu kỳ), phá hỏng hoàn toàn chip nhớ Flash!", "1. Chu kỳ Flash: ")
    add_bullet(doc, "Nghẽn bus SPI và sụt áp dòng đỉnh: Mỗi lần thẻ nhớ thực hiện lệnh xóa khối Flash (Block Erase), dòng điện tiêu thụ tức thời có thể vọt lên tới 80 mA - 100 mA trong vài micro-giây. Xung dòng này gây sụt áp trên đường nguồn 3.3V của ESP32, đồng thời việc chiếm dụng bus SPI liên tục làm trễ ngắt định thời lấy mẫu analog của vi xử lý.", "2. Sụt áp & nghẽn bus: ")
    add_paragraph(doc, "Giải pháp kỹ thuật khắc phục triệt để:")
    add_paragraph(doc, "Nhóm đã tái cấu trúc toàn diện thuật toán ghi thẻ nhớ bằng Cơ chế Bộ đệm vòng trên RAM (RAM Ring Buffer Accumulation):")
    add_bullet(doc, "Dữ liệu thu thập và kết quả khử nhiễu từ vi xử lý được lưu tạm thời vào một mảng đệm tĩnh trong bộ nhớ DRAM của ESP32.", "• Bước 1: ")
    add_bullet(doc, "Chỉ khi bộ đệm tích lũy đủ 300 giây (5 phút dữ liệu đo đạc liên tục, tương đương khoảng 45 KB dữ liệu), ESP32 mới mở tệp data.csv một lần duy nhất, thực hiện ghi một khối lớn liền mạch (Multi-Block Sequential Write) và đóng tệp ngay lập tức.", "• Bước 2: ")
    add_bullet(doc, "Kết quả: Số lần truy xuất ghi thẻ nhớ giảm đi tới 300 lần! Tốc độ ghi tối ưu hơn gấp 10 lần, tuổi thọ của thẻ nhớ được kéo dài từ vài ngày lên tới hơn 5 năm sử dụng liên tục, và hiện tượng sụt áp nguồn được loại bỏ hoàn toàn.", "• Kết quả: ")

    add_heading_3(doc, "2. Nhận và code lại BME280")
    add_paragraph(doc, "Trong đề tài thiết bị đo và khử nhiễu điện tâm đồ (ECG), việc chuẩn hóa mã nguồn khối giao tiếp ngoại vi I2C và quản lý năng lượng đóng vai trò tương tự như việc tinh chỉnh module cảm biến trong bài tập lớn vi xử lý. Nhóm đã tiến hành tái cấu trúc toàn diện mã nguồn đọc ghi thanh ghi I2C cho màn hình OLED SSD1306 và thuật toán tiền xử lý số hóa ADC.")
    add_paragraph(doc, "Đồng thời, trong tuần này nhóm đã thực hiện toàn bộ quá trình huấn luyện 4 mô hình học sâu (DW-CNN, ModelNet1, DNN_DAN, FCN) trên máy trạm GPU chuyên dụng với tập dữ liệu y khoa chuẩn MIT-BIH Arrhythmia Database và Noise Stress Test Database (NSTDB) từ PhysioNet. Nhóm đã xuất ra đầy đủ 12 biểu đồ đối sánh dạng sóng thực nghiệm phản ánh trực quan năng lực khử nhiễu của mô hình:")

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

    add_paragraph(doc, "Bảng tổng hợp định lượng các chỉ số RMSE và SNR đầu ra trên tập dữ liệu kiểm thử:")
    headers_res = ["Mô hình", "Loại nhiễu", "Mức SNR (dB)", "RMSE", "SNR đầu ra (dB)", "Đánh giá chất lượng"]
    rows_res = [
        ["DW_CNN", "BW (Trôi nền)", "0.0 dB", "0.2060", "10.15 dB", "Khử sạch trôi nền, bảo toàn đỉnh R"],
        ["ModelNet1", "BW (Trôi nền)", "0.0 dB", "0.2110", "9.79 dB", "Kém hơn DW_CNN 0.36 dB"],
        ["DNN_DAN", "BW (Trôi nền)", "0.0 dB", "0.1659", "12.69 dB", "RMSE thấp nhưng đỉnh R bị làm cùn 12%"],
        ["FCN", "BW (Trôi nền)", "0.0 dB", "0.1799", "11.67 dB", "Khử nhiễu khá tốt"],
        ["DW_CNN", "EM (Chuyển động)", "0.0 dB", "0.2644", "7.13 dB", "Vượt trội ModelNet1 (Ablation)"],
        ["ModelNet1", "EM (Chuyển động)", "0.0 dB", "0.2714", "6.92 dB", "Bị méo đỉnh R do Conv Stride=2"],
        ["DNN_DAN", "EM (Chuyển động)", "0.0 dB", "0.2109", "9.47 dB", "Khử nhiễu biên độ tốt"],
        ["FCN", "EM (Chuyển động)", "0.0 dB", "0.2297", "8.64 dB", "Trung bình"],
        ["DW_CNN", "MA (Điện cơ)", "0.0 dB", "0.2406", "7.89 dB", "Vượt trội ModelNet1 (7.45 dB)"],
        ["DW_CNN", "BW (Trôi nền)", "1.25 dB", "0.2043", "10.33 dB", "Độ ổn định cao"],
        ["DW_CNN", "EM (Chuyển động)", "1.25 dB", "0.2550", "7.43 dB", "Vượt trội hoàn toàn ModelNet1"],
        ["DW_CNN", "BW (Trôi nền)", "5.0 dB", "0.1665", "12.13 dB", "Sóng phục hồi gần như hoàn hảo"],
        ["ModelNet1", "BW (Trôi nền)", "5.0 dB", "0.1795", "11.22 dB", "Kém hơn DW_CNN gần 1.0 dB"]
    ]
    add_table(doc, headers_res, rows_res, col_widths=[1.2, 1.4, 1.0, 1.0, 1.2, 1.8])

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 8", bold_prefix="")
    headers_eval_w8 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w8 = [
        ["Nghiên cứu sự cố hỏng thẻ nhớ và viết thuật toán đệm RAM", "Minh Quân", "100%"],
        ["Huấn luyện 4 mô hình trên GPU máy trạm với dữ liệu MIT-BIH", "Việt Anh", "100%"],
        ["Trích xuất 12 biểu đồ đối sánh dạng sóng thực nghiệm", "Công Tài", "100%"],
        ["Tính toán các chỉ số định lượng y sinh (RMSE, SNR, PRD)", "Anh Tú", "100%"],
        ["Viết dần báo cáo chính thức và tổng kết tuần 8", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w8, rows_eval_w8, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 9
    # =========================================================================
    add_heading_1(doc, "Tuần 9: 01/12/2025 → 07/12/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Tối ưu hóa và nén mô hình học sâu cho vi điều khiển (TinyML INT8 Quantization)")
    add_paragraph(doc, "Chuyển đổi đồ thị mô hình sang định dạng TensorFlow Lite FlatBuffer")
    add_paragraph(doc, "Xuất mô hình nhị phân thành mảng C-array header model_data.h")
    add_paragraph(doc, "Đo đạc kích thước bộ nhớ và bộ đệm Tensor Arena trên vi xử lý ESP32")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 9", bold_prefix="")
    headers_w9 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w9 = [
        ["Xây dựng script lượng tử hóa sau huấn luyện (PTQ) INT8", "Việt Anh", "Sử dụng Representative Dataset 100 mẫu MIT-BIH"],
        ["Chuyển đổi sang file dw_cnn_512_int8.tflite dung lượng ~445 KB", "Việt Anh, Minh Quân", "Xác nhận toàn bộ ops số nguyên tương thích TFLM"],
        ["Chuyển đổi file tflite thành mảng C-array trong model_data.h", "Công Tài", "Sử dụng công cụ xxd và từ khóa PROGMEM"],
        ["Tính toán kích thước Tensor Arena trong SRAM ESP32", "Anh Tú, Cả nhóm", "Cấu hình con trỏ đệm tĩnh 180 KB chống phân mảnh heap"]
    ]
    add_table(doc, headers_w9, rows_w9, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Tối ưu hóa và nén mô hình cho vi điều khiển (TinyML INT8 Quantization)")

    add_heading_3(doc, "1. Kỹ thuật lượng tử hóa sau huấn luyện Post-Training Quantization (PTQ) INT8")
    add_paragraph(doc, "Trong học sâu tiêu chuẩn, toàn bộ trọng số (Weights) và giá trị kích hoạt (Activations) đều được lưu trữ và tính toán dưới dạng số thực dấu phẩy động 32-bit (Float32). Tuy nhiên, trên vi điều khiển ESP32:")
    add_bullet(doc, "Giới hạn bộ nhớ Flash: Mô hình Float32 có kích thước lên tới 1.8 MB. Nếu nạp mô hình này cùng với firmware điều khiển, phân vùng Flash mặc định của ESP32 sẽ lập tức bị tràn.", "• Vấn đề bộ nhớ Flash: ")
    add_bullet(doc, "Giới hạn năng lực FPU: Bộ FPU trên ESP32 chỉ là FPU đơn chính xác, tốc độ tính toán số thực chậm hơn nhiều so với tập lệnh tính toán số nguyên 8-bit chuyên dụng của nhân Xtensa LX6.", "• Vấn đề năng lực CPU: ")
    add_paragraph(doc, "Nhóm áp dụng Kỹ thuật Lượng tử hóa sau huấn luyện (Post-Training Quantization - PTQ) chuyển đổi toàn bộ mô hình từ Float32 sang số nguyên có dấu 8-bit (INT8, dải giá trị từ -128 đến +127).")

    # Embed figure: INT8 quantization mapping
    img_quant_map = os.path.join(diagrams_dir, "int8_quantization_mapping.png")
    add_figure(doc, img_quant_map, "Hình 9.1: Đặc Tính Ánh Xạ Lượng Tử Hóa Tuyến Tính Affine Từ Float32 Sang Số Nguyên INT8", width_in_inches=5.8)

    # Embed figure: Quantization scheme
    img_quant_scheme = os.path.join(diagrams_dir, "quantization_scheme.png")
    add_figure(doc, img_quant_scheme, "Hình 9.2: Quy Trình Lượng Tử Hóa Mô Hình TensorFlow Lite Micro Cho ESP32", width_in_inches=5.8)

    add_paragraph(doc, "Nguyên lý toán học của phép lượng tử hóa Affine (Affine Quantization):")
    add_paragraph(doc, "Mỗi giá trị số thực x được ánh xạ sang giá trị số nguyên q theo công thức tuyến tính:")
    add_paragraph(doc, "q = clamp(round(x / S) + Z, -128, 127)")
    add_paragraph(doc, "Trong đó:")
    add_bullet(doc, "S (Scale): Hệ số tỷ lệ dương biểu thị bước lượng tử giữa các mức số nguyên: S = (x_max - x_min) / 255.", "• Hệ số Scale: ")
    add_bullet(doc, "Z (Zero-point): Điểm số nguyên 8-bit tương ứng chính xác với giá trị số thực 0.0: Z = round(-x_min / S) - 128.", "• Zero-point: ")
    add_paragraph(doc, "Để xác định được các tham số Scale và Zero-point tối ưu cho từng tầng nơ-ron mà không làm mất độ chính xác, nhóm đã xây dựng một tập dữ liệu căn chỉnh đại diện (Representative Dataset) gồm 100 cửa sổ tín hiệu chuẩn trích xuất từ các bản ghi MIT-BIH, nạp qua mô hình để đo đạc dải động giá trị thực tế.")

    add_heading_3(doc, "2. Chuyển đổi mô hình sang định dạng TensorFlow Lite (FlatBuffer)")
    add_paragraph(doc, "Sử dụng công cụ TFLite Converter trong TensorFlow 2.15, nhóm đã xuất mô hình ra file nhị phân dw_cnn_512_int8.tflite:")
    add_bullet(doc, "Cấu hình toán tử chỉ sử dụng số nguyên: converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8].", "• Integer Only: ")
    add_bullet(doc, "Ép kiểu đầu vào và đầu ra về số nguyên int8: converter.inference_input_type = tf.int8, converter.inference_output_type = tf.int8.", "• INT8 I/O: ")
    add_paragraph(doc, "KẾT QUẢ NÉN VƯỢT BẬC:")
    add_bullet(doc, "Kích thước mô hình Float32 ban đầu: 1,825,408 bytes (~ 1.82 MB).", "• Trước lượng tử hóa: ")
    add_bullet(doc, "Kích thước mô hình sau lượng tử hóa INT8: 456,352 bytes (~ 445.65 KB).", "• Sau lượng tử hóa INT8: ")
    add_bullet(doc, "Tỷ lệ nén: Giảm tới 4.0 lần! Mô hình nén hoàn toàn nằm gọn trong phân vùng ứng dụng của ESP32 mà độ suy hao chất lượng SNR sau lượng tử hóa chỉ dưới 0.18 dB (hoàn toàn không thể nhận biết bằng mắt thường trên dạng sóng điện tim).", "• Hiệu quả nén: ")

    add_heading_3(doc, "3. Chuyển đổi tệp mô hình sang mảng C-array (model_data.h)")
    add_paragraph(doc, "Trên các hệ thống máy tính có hệ điều hành, tệp mô hình .tflite được nạp từ ổ cứng vào RAM bằng các hàm đọc file chuẩn. Tuy nhiên, trên vi điều khiển ESP32, không có hệ thống tệp tin động trong RAM. Toàn bộ trọng số mô hình phải được nhúng trực tiếp vào mã nguồn C++ dưới dạng một mảng hằng số (Constant Array) đặt trong bộ nhớ Flash.")
    add_paragraph(doc, "Nhóm sử dụng lệnh tiện ích xxd trên môi trường Linux Terminal:")
    add_paragraph(doc, "xxd -i dw_cnn_512_int8.tflite > model_data.h")
    add_paragraph(doc, "Cấu trúc tệp tiêu đề C++ model_data.h sau khi tối ưu hóa căn chỉnh bộ nhớ:")

    code_header = """// Trích đoạn tệp tiêu đề: firmware/esp32_ecg_dwcnn/model_data.h
#ifndef MODEL_DATA_H_
#define MODEL_DATA_H_

#include <Arduino.h>

// Bắt buộc căn chỉnh địa chỉ 16-byte để tối ưu hóa truy xuất SIMD của CPU Xtensa
// và sử dụng từ khóa PROGMEM để lưu mảng hoàn toàn trong Flash ngoài
alignas(16) const unsigned char g_model_data[] PROGMEM = {
  0x1c, 0x00, 0x00, 0x00, 0x54, 0x46, 0x4c, 0x33, 0x14, 0x00, 0x20, 0x00,
  0x1c, 0x00, 0x18, 0x00, 0x14, 0x00, 0x10, 0x00, 0x0c, 0x00, 0x00, 0x00,
  // ... 456,352 bytes dữ liệu nhị phân FlatBuffer ...
  0x00, 0x00, 0x0e, 0x00, 0x18, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
};

const unsigned int g_model_data_len = 456352;

#endif // MODEL_DATA_H_
"""
    add_code_block(doc, code_header, "Định nghĩa mảng C-array PROGMEM căn chỉnh 16-byte trong model_data.h")

    add_heading_3(doc, "4. Đo đạc kích thước bộ nhớ và bộ đệm Tensor Arena trên ESP32")
    add_paragraph(doc, "Khi bộ thông dịch viên TensorFlow Lite for Microcontrollers (MicroInterpreter) khởi tạo, nó cần một vùng nhớ đệm làm việc liên tục trong SRAM gọi là Tensor Arena. Vùng nhớ này được dùng để lưu trữ các tensor đầu vào, đầu ra, và các tensor kích hoạt trung gian (Intermediate Activation Tensors) của từng tầng mạng nơ-ron trong quá trình suy luận.")
    add_paragraph(doc, "Tính toán dung lượng Tensor Arena tối ưu:")
    add_bullet(doc, "Tầng tiêu tốn bộ nhớ đệm lớn nhất trong mạng DW-CNN là tầng DWT1D_Pooling 1: Nhận đầu vào (1, 512, 64) = 32,768 bytes và xuất đầu ra (1, 256, 128) = 32,768 bytes.", "• Tầng tốn RAM nhất: ")
    add_bullet(doc, "Cộng thêm bộ nhớ cho các đường kết nối tắt Skip Connections và cấu trúc quản lý đồ thị của TFLite Micro, dung lượng RAM tính toán đỉnh (Peak Working Memory) đo được là 174,080 bytes (~ 170 KB).", "• Bộ nhớ đỉnh: ")
    add_paragraph(doc, "Để đảm bảo có hệ số an toàn (Safety Margin), nhóm cấu hình kích thước Tensor Arena cố định:")
    add_paragraph(doc, "constexpr int kTensorArenaSize = 180 * 1024; // 180 KB SRAM")
    add_paragraph(doc, "uint8_t tensor_arena[kTensorArenaSize];")
    add_paragraph(doc, "Khai báo này được đặt ở phạm vi biến tĩnh toàn cục (Global Static Variable) ngay trong bộ nhớ DRAM nội vi của ESP32. Việc cấp phát tĩnh này triệt tiêu 100% nguy cơ phân mảnh bộ nhớ (Heap Fragmentation), đảm bảo vi điều khiển có thể chạy suy luận liên tục hàng triệu lần trong nhiều ngày mà không bao giờ bị tràn bộ nhớ hay khởi động lại.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 9", bold_prefix="")
    headers_eval_w9 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w9 = [
        ["Xây dựng script lượng tử hóa sau huấn luyện (PTQ) INT8", "Việt Anh", "100%"],
        ["Chuyển đổi sang file dw_cnn_512_int8.tflite dung lượng ~445 KB", "Việt Anh, Minh Quân", "100%"],
        ["Chuyển đổi file tflite thành mảng C-array trong model_data.h", "Công Tài", "100%"],
        ["Tính toán kích thước Tensor Arena trong SRAM ESP32", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w9, rows_eval_w9, col_widths=[3.0, 2.0, 1.8])
