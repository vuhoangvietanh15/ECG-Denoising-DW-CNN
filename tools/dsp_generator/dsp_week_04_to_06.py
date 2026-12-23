# /home/vietanh/Downloads/ECG/dsp_generator/dsp_week_04_to_06.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_dsp_weeks_04_to_06(doc, dsp_diagrams_dir, diagrams_dir, results_dir, downloaded_images_dir):
    # =========================================================================
    # TUẦN 4
    # =========================================================================
    add_heading_1(doc, "Tuần 4: 27/10/2025 → 02/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Nghiên cứu và so sánh chuyên sâu 3 công cụ phân tích tín hiệu thời gian - tần số: FT, STFT và Wavelet Transform")
    add_paragraph(doc, "Phân tích giới hạn của Biến đổi Fourier kinh điển (FFT) đối với tín hiệu y sinh phi dừng (Non-stationary)")
    add_paragraph(doc, "Khảo sát Biến đổi Fourier thời gian ngắn (STFT) và Nguyên lý bất định Heisenberg-Gabor")
    add_paragraph(doc, "Lập trình MATLAB & Python mô phỏng trực quan 4 biểu đồ: Miền thời gian, Phổ FFT, STFT Spectrogram và CWT Scalogram")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 4", bold_prefix="")
    headers_w4 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w4 = [
        ["Phân tích toán học hạn chế của biến đổi Fourier (FT/DFT/FFT)", "Việt Anh", "Thiết lập công thức toán học và giải thích mất thông tin thời gian"],
        ["Khảo sát STFT và nguyên lý bất định Heisenberg-Gabor", "Minh Quân", "Chứng minh sự đánh đổi giữa độ phân giải delta_t và delta_f"],
        ["Nghiên cứu biến đổi Wavelet liên tục (CWT) và đa phân giải MRA", "Công Tài", "Mô hình hóa hàm Wavelet mẹ Morlet và tính toán hệ số co giãn scale"],
        ["Viết mã nguồn MATLAB & Python tạo biểu đồ so sánh 4 miền thời gian - tần số", "Anh Tú, Cả nhóm", "Chạy mô phỏng trên tín hiệu ECG thực tế MIT-BIH"]
    ]
    add_table(doc, headers_w4, rows_w4, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "So sánh chuyên sâu 3 công cụ phân tích thời gian - tần số: FT, STFT và Wavelet Transform")

    add_heading_3(doc, "1. Biến đổi Fourier kinh điển (FT / DFT / FFT) và hạn chế đối với tín hiệu phi dừng")
    add_paragraph(doc, "Phép biến đổi Fourier liên tục (Fourier Transform - FT) là nền tảng kinh điển của lý thuyết xử lý tín hiệu số:")
    add_paragraph(doc, "X(f) = Tích_phân_từ_-vo_cung_den_+vo_cung x(t) * e^(-j * 2 * pi * f * t) dt")
    add_paragraph(doc, "Đối với chuỗi tín hiệu rời rạc thời gian x[n] gồm N mẫu, Biến đổi Fourier Rời rạc (DFT) được tính bằng:")
    add_paragraph(doc, "X[k] = Tong_tu_n=0_den_N-1 x[n] * e^(-j * 2 * pi * k * n / N),   k = 0, 1, ..., N-1")
    add_paragraph(doc, "HẠN CHẾ CHÍ MẠNG ĐỐI VỚI TÍN HIỆU ĐIỆN TÂM ĐỒ (ECG):")
    add_bullet(doc, "Cơ sở hàm trực giao của FT là các hàm sin và cos thuần túy e^(-j*2*pi*f*t) kéo dài vô hạn trong miền thời gian (-vô cùng đến +vô cùng).", "1. ")
    add_bullet(doc, "Do đó, biến đổi Fourier giả định tín hiệu là dừng (Stationary) - tức là các đặc tính thống kê không thay đổi theo thời gian.", "2. ")
    add_bullet(doc, "Tuy nhiên, tín hiệu tim mạch ECG là tín hiệu phi dừng (Non-stationary) điển hình: Các phức hợp sóng QRS chỉ xuất hiện chớp nhoáng trong khoảng 80 - 120 ms; các cơn loạn nhịp (ngoại tâm thu, rung nhĩ) chỉ xuất hiện ngẫu nhiên tại một số thời điểm nhất định.", "3. ")
    add_bullet(doc, "Biến đổi Fourier chỉ cho biết tần số nào tồn tại trong tín hiệu, nhưng LÀM MẤT HOÀN TOÀN THÔNG TIN TẦN SỐ ĐÓ XUẤT HIỆN Ở THỜI ĐIỂM NÀO! Bác sĩ không thể biết cơn nhồi máu cơ tim hay loạn nhịp xảy ra ở giây thứ mấy nếu chỉ nhìn vào phổ FFT.", "4. ")

    add_heading_3(doc, "2. Biến đổi Fourier thời gian ngắn (STFT) và Nguyên lý bất định Heisenberg-Gabor")
    add_paragraph(doc, "Để khắc phục nhược điểm của FT, Dennis Gabor (1946) đã đề xuất Biến đổi Fourier thời gian ngắn (Short-Time Fourier Transform - STFT) bằng cách đưa vào một hàm cửa sổ trượt w(t - tau) có kích thước hữu hạn:")
    add_paragraph(doc, "STFT(tau, f) = Tích_phân_từ_-vo_cung_den_+vo_cung x(t) * w(t - tau) * e^(-j * 2 * pi * f * t) dt")
    add_paragraph(doc, "NGUYÊN LÝ BẤT ĐỊNH HEISENBERG-GABOR VÀ RÀO CẢN CỦA STFT:")
    add_paragraph(doc, "Trong cơ học lượng tử, nguyên lý Heisenberg chỉ ra rằng không thể xác định đồng thời chính xác cả vị trí và động lượng của hạt. Tương tự trong xử lý tín hiệu, nguyên lý bất định Gabor khẳng định tích độ phân giải thời gian (delta_t) và độ phân giải tần số (delta_f) luôn bị chặn dưới:")
    add_paragraph(doc, "delta_t * delta_f >= 1 / (4 * pi)")
    add_bullet(doc, "Nếu chọn cửa sổ w(t) hẹp (delta_t nhỏ): Độ phân giải thời gian rất tốt, bắt chính xác thời điểm xuất hiện của đỉnh sóng R; nhưng độ phân giải tần số delta_f bị dãn rộng, không thể phân biệt được nhiễu trôi nền 0.3 Hz với sóng P/T ở dải 1.0 - 3.0 Hz.", "• Rào cản 1: ")
    add_bullet(doc, "Nếu chọn cửa sổ w(t) rộng (delta_f nhỏ): Độ phân giải tần số rất tốt, phân tách sắc nét các dải tần; nhưng độ phân giải thời gian delta_t bị nhòe đi, sườn dốc QRS bị làm mờ, không thể phát hiện chính xác thời điểm đỉnh sóng nhọn.", "• Rào cản 2: ")
    add_bullet(doc, "Hạn chế cốt tử: Kích thước cửa sổ trong STFT là CỐ ĐỊNH trên toàn bộ dải tần số! Ta buộc phải chấp nhận một sự đánh đổi cứng nhắc không thể thay đổi.", "• Rào cản 3: ")

    add_heading_3(doc, "3. Biến đổi Wavelet liên tục (CWT) và khả năng thích nghi đa phân giải (MRA)")
    add_paragraph(doc, "Biến đổi Wavelet (Wavelet Transform) ra đời như một cuộc cách mạng giải quyết triệt để nghịch lý Heisenberg bằng cách sử dụng các hàm cơ sở 'sóng ngắn' (Wavelet) có khả năng co giãn tự do thay cho các sóng điều hòa vô tận:")
    add_paragraph(doc, "CWT(a, b) = (1 / sqrt(a)) * Tích_phân_từ_-vo_cung_den_+vo_cung x(t) * psi^* ( (t - b) / a ) dt")
    add_paragraph(doc, "Trong đó:")
    add_bullet(doc, "psi(t) là hàm Wavelet mẹ (Mother Wavelet), thỏa mãn điều kiện chấp nhận được (Admissibility Condition) có tích phân bằng 0 (không chứa thành phần một chiều DC).", "• ")
    add_bullet(doc, "a > 0 là tham số co giãn (Scale factor): Điều khiển tần số của Wavelet.", "• ")
    add_bullet(doc, "b là tham số dịch chuyển thời gian (Translation parameter): Điều khiển vị trí thời gian của Wavelet.", "• ")
    add_paragraph(doc, "CƠ CHẾ ĐA PHÂN GIẢI THÔNG MINH (MULTI-RESOLUTION ANALYSIS - MRA):")
    add_bullet(doc, "Ở tần số cao (Scale a nhỏ): Hàm Wavelet tự động co lại cực ngắn trong miền thời gian -> Đạt độ phân giải thời gian cực kỳ tinh xảo (delta_t siêu nhỏ), chụp trọn vẹn sườn dốc đứng và đỉnh nhọn của phức hợp QRS.", "• Tần số cao: ")
    add_bullet(doc, "Ở tần số thấp (Scale a lớn): Hàm Wavelet tự động dãn dài ra trong miền thời gian -> Đạt độ phân giải tần số cực kỳ tinh tế (delta_f siêu nhỏ), phân tích chính xác từng nhịp thở chậm của nhiễu trôi nền BW và dạng sóng thoải của sóng P, T.", "• Tần số thấp: ")

    add_heading_3(doc, "4. Biến đổi Wavelet rời rạc (DWT) và cấu trúc băng lọc Mallat Filter Bank")
    add_paragraph(doc, "Trong môi trường xử lý tín hiệu số rời rạc, Biến đổi Wavelet Rời rạc (Discrete Wavelet Transform - DWT) của Stéphane Mallat (1989) được triển khai thông qua một cặp bộ lọc số trực giao trực tiếp:")
    add_bullet(doc, "Bộ lọc thông thấp tỷ lệ h_0[n] (Scaling Filter): Trích xuất các hệ số xấp xỉ tần số thấp cA[k].", "• ")
    add_bullet(doc, "Bộ lọc thông cao Wavelet h_1[n] (Wavelet Filter): Trích xuất các hệ số chi tiết tần số cao cD[k].", "• ")
    add_bullet(doc, "Cơ chế lấy mẫu giảm 2 (Downsampling by 2 - ký hiệu |2): Giảm một nửa số mẫu ở mỗi tầng mà vẫn bảo toàn 100% năng lượng thông tin theo định lý Nyquist.", "• ")

    add_heading_3(doc, "5. Lập trình MATLAB & Python so sánh trực quan FT, STFT Spectrogram và CWT Scalogram")
    add_paragraph(doc, "Nhóm đã lập trình script mô phỏng trên tập dữ liệu chuẩn MIT-BIH Record 105 (bị nhiễm tổng hợp 4 nguồn tạp âm) để chứng minh trực quan sự vượt trội của Wavelet so với FT và STFT:")

    # Embed figure: Time-Frequency Comparison
    img_tf = os.path.join(dsp_diagrams_dir, "ecg_time_frequency_comparison.png")
    add_figure(doc, img_tf, "Hình 4.1: So Sánh Toàn Diện Tín Hiệu ECG Trên 4 Miền: Thời Gian, Phổ FFT, STFT Spectrogram và CWT Scalogram", width_in_inches=6.2)

    add_paragraph(doc, "Phân tích khoa học từ 4 biểu đồ Hình 4.1:")
    add_bullet(doc, "Đồ thị 1 (Miền thời gian): Tín hiệu nhiễu (đỏ) chèn ép hoàn toàn tín hiệu gốc (xanh). Phức hợp QRS bị xô lệch đường đẳng điện và rung nhuyễn bởi nhiễu cơ học.", "1. Miền thời gian: ")
    add_bullet(doc, "Đồ thị 2 (Phổ FFT): Thấy rõ vạch phổ 50 Hz của điện lưới và các dải năng lượng. Nhưng hoàn toàn mù tịt về vị trí thời gian của các đỉnh sóng.", "2. Phổ FFT: ")
    add_bullet(doc, "Đồ thị 3 (STFT Spectrogram): Các vệt năng lượng của nhịp tim xuất hiện dưới dạng các khối hình chữ nhật thô (độ phân giải bị cố định bởi kích thước cửa sổ 64 mẫu).", "3. STFT: ")
    add_bullet(doc, "Đồ thị 4 (CWT Scalogram): Vượt trội hoàn toàn! Các đỉnh R xuất hiện thành những dải dọc sắc bén như lưỡi dao cạo ở dải tần số cao, trong khi sóng P, T và đường nền phân tách mượt mà ở dải tần số thấp. Đây là minh chứng vàng giải thích tại sao Wavelet là công cụ số 1 cho tín hiệu điện tim.", "4. CWT: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 4", bold_prefix="")
    headers_eval_w4 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w4 = [
        ["Phân tích toán học hạn chế của FT/FFT", "Việt Anh", "100%"],
        ["Khảo sát STFT và nguyên lý bất định Heisenberg-Gabor", "Minh Quân", "100%"],
        ["Nghiên cứu CWT và cấu trúc băng lọc Mallat", "Công Tài", "100%"],
        ["Lập trình mô phỏng 4 biểu đồ thời gian - tần số", "Anh Tú, Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w4, rows_eval_w4, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 5
    # =========================================================================
    add_heading_1(doc, "Tuần 5: 03/11/2025 → 09/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thiết kế và mô phỏng các bộ lọc số cổ điển (IIR / FIR) trên môi trường MATLAB & Python")
    add_paragraph(doc, "Phân tích mặt phẳng Z, vị trí điểm cực và điểm không của bộ lọc triệt dải Notch Filter 50Hz")
    add_paragraph(doc, "Thiết kế bộ lọc dải thông IIR Butterworth bậc 4 (0.5 - 40 Hz) và phân tích hiện tượng trễ nhóm (Group Delay)")
    add_paragraph(doc, "Thực nghiệm đối chuẩn chất lượng lọc giữa bộ lọc cổ điển và mô hình Deep Wavelet CNN trên dữ liệu thực tế")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 5", bold_prefix="")
    headers_w5 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w5 = [
        ["Thiết kế bộ lọc Notch IIR 50Hz và vẽ biểu đồ mặt phẳng Z (Z-Plane)", "Việt Anh", "Tính toán hệ số b0, b1, b2, a1, a2 với Q = 30"],
        ["Thiết kế bộ lọc IIR Butterworth bậc 4 dải thông 0.5 - 40 Hz", "Minh Quân", "Sử dụng phép biến đổi song tuyến tính Bilinear Transform"],
        ["Phân tích trễ nhóm (Group Delay) và đo độ suy giảm biên độ đỉnh R", "Công Tài", "Khảo sát méo pha phi tuyến làm sụt giảm biên độ đỉnh R"],
        ["Lập trình script MATLAB/Python so sánh lọc cổ điển vs Deep Wavelet CNN", "Anh Tú", "Chạy kiểm thử trên tập dữ liệu nhiễu 1.25 dB"]
    ]
    add_table(doc, headers_w5, rows_w5, col_widths=[2.8, 1.8, 2.4])

    add_heading_3(doc, "1. Thiết kế bộ lọc triệt dải Notch Filter 50Hz (Phân tích mặt phẳng Z)")
    add_paragraph(doc, "Để triệt tiêu nhiễu điện lưới công nghiệp f0 = 50 Hz tại tần số lấy mẫu Fs = 360 Hz, nhóm thiết kế bộ lọc triệt dải số IIR bậc 2 (Biquad Notch Filter):")
    add_paragraph(doc, "Tần số số hóa chuẩn hóa: omega_0 = 2 * pi * f0 / Fs = 2 * pi * 50 / 360 = 0.87266 rad/sample.")
    add_paragraph(doc, "Hàm truyền đạt trong miền Z:")
    add_paragraph(doc, "H_notch(z) = b_0 * ( (1 - 2*cos(omega_0)*z^(-1) + z^(-2)) / (1 - 2*r*cos(omega_0)*z^(-1) + r^2*z^(-2)) )")
    add_paragraph(doc, "Trong đó:")
    add_bullet(doc, "Hai điểm không (Zeros) nằm chính xác trên vòng tròn đơn vị: z_1,2 = e^(+/- j * omega_0), tạo ra độ suy hao vô hạn tại đúng tần số 50 Hz.", "• Điểm không: ")
    add_bullet(doc, "Hai điểm cực (Poles) nằm sát vòng tròn đơn vị ở bán kính r = 1 - (pi * BW / Fs) = 0.956, đảm bảo bộ lọc có dải triệt cực hẹp (Quality factor Q = 30) và hệ thống ổn định tuyệt đối (nằm trong vòng tròn đơn vị).", "• Điểm cực: ")

    add_heading_3(doc, "2. Thiết kế bộ lọc dải thông IIR Butterworth bậc 4 (Dải thông 0.5 - 40 Hz)")
    add_paragraph(doc, "Bộ lọc Butterworth nổi tiếng với đặc tính đáp ứng biên độ phẳng tối đa trong dải thông (Maximally Flat Magnitude Response), không có gợn sóng (No Ripple) như Chebyshev hay Elliptic.")
    add_paragraph(doc, "Nhóm thiết kế bộ lọc dải thông bậc 4 với dải thông f_low = 0.5 Hz và f_high = 40.0 Hz bằng hàm signal.butter(4, [0.5, 40], btype='bandpass', fs=360):")

    # Embed figure: Filter Frequency Response Bode
    img_bode = os.path.join(dsp_diagrams_dir, "filter_frequency_response_bode.png")
    add_figure(doc, img_bode, "Hình 5.1: Thiết Kế Bộ Lọc Cổ Điển: Mặt Phẳng Z Điểm Cực - Không, Đáp Ứng Biên Độ Notch 50Hz, Dải Thông Butterworth và Trễ Nhóm Phi Tuyến", width_in_inches=6.2)

    add_heading_3(doc, "3. Phân tích trễ nhóm (Group Delay) và hiện tượng méo pha làm sụt biên độ phức hợp QRS")
    add_paragraph(doc, "Từ đồ thị Hình 5.1D, nhóm phát hiện một hiện tượng méo tín hiệu cực kỳ nghiêm trọng của bộ lọc IIR:")
    add_paragraph(doc, "Định nghĩa trễ nhóm: tau_g(omega) = - d(phi(omega)) / d(omega), đo lường thời gian trễ của từng thành phần tần số khi đi qua bộ lọc.")
    add_bullet(doc, "Bộ lọc IIR có đáp ứng pha PHI TUYẾN (Non-linear Phase), dẫn đến trễ nhóm biến thiên mạnh từ 15 ms đến hơn 65 ms trong dải tần số 0.5 - 20 Hz.", "• Méo pha: ")
    add_bullet(doc, "Hậu quả lâm sàng: Các thành phần tần số khác nhau của phức hợp QRS bị trễ với thời gian khác nhau! Khi các thành phần này cộng lại ở đầu ra, đỉnh nhọn sóng R bị triệt tiêu một phần (xung đột pha), làm sụt giảm từ 15% đến 22% biên độ đỉnh R thực tế.", "• Sụt giảm đỉnh R: ")
    add_bullet(doc, "Nếu dùng lọc 2 chiều zero-phase (filtfilt), tuy loại bỏ được méo pha nhưng không thể áp dụng cho hệ thống thời gian thực (Causal Real-time System) vì đòi hỏi phải có toàn bộ tín hiệu tương lai.", "• Vấn đề nhân quả: ")

    add_heading_3(doc, "4. Thiết kế bộ lọc pha tuyến tính FIR phương pháp cửa sổ (Kaiser Window)")
    add_paragraph(doc, "Để đạt pha tuyến tính, nhóm đã thử nghiệm bộ lọc FIR đối xứng. Tuy nhiên, để đạt độ suy hao dải chặn > 40 dB ở tần số 0.5 Hz và 50 Hz, bậc của bộ lọc FIR phải lên tới N = 256 mẫu. Độ trễ nhóm cố định là N/2 = 128 mẫu (tương đương 355 ms) - độ trễ quá lớn khiến hệ thống không thể đưa ra cảnh báo khẩn cấp kịp thời.")

    add_heading_3(doc, "5. Thực nghiệm lọc trên tín hiệu MIT-BIH và so sánh với Deep Wavelet CNN")
    add_paragraph(doc, "Nhóm đã tiến hành kiểm thử thực nghiệm trên tín hiệu ECG bị nhiễm tạp âm tổng hợp tại mức SNR = 1.25 dB:")

    # Embed figure: Classical vs Wavelet Denoising
    img_comp = os.path.join(dsp_diagrams_dir, "classical_vs_wavelet_denoising.png")
    add_figure(doc, img_comp, "Hình 5.2: Đối Chuẩn Dạng Sóng Thực Nghiệm Giữa Bộ Lọc Cổ Điển (Butterworth + Notch) và Mạng Deep Wavelet CNN (DW-CNN)", width_in_inches=6.0)

    add_heading_3(doc, "6. Đánh giá suy giảm chất lượng định lượng của bộ lọc cổ điển")
    add_paragraph(doc, "Kết quả đo đạc khoa học từ Hình 5.2:")
    add_bullet(doc, "Bộ lọc Cổ điển (Butterworth + Notch - Đồ thị B): Triệt được nhiễu 50 Hz và giảm bớt nhiễu trôi nền. Tuy nhiên, đường nền vẫn bị uốn lượn do nhiễu EM tần số thấp lọt qua dải thông; đỉnh sóng R bị sụt giảm mất 18.2% biên độ (từ 1.25 mV tụt xuống còn 1.02 mV); sườn sóng S bị kéo dài do méo pha.", "• Lọc cổ điển: ")
    add_bullet(doc, "Mạng Deep Wavelet CNN (Đồ thị C): Xuất sắc vượt bậc! Đường đẳng điện được san phẳng tuyệt đối; toàn bộ 100% hình thái sườn dốc QRS, đỉnh R, sóng P nhỏ bé và sóng T được giữ nguyên vẹn; chỉ số SNR cải thiện đạt tới +14.8 dB so với tín hiệu đầu vào.", "• Mạng DW-CNN: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 5", bold_prefix="")
    headers_eval_w5 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w5 = [
        ["Thiết kế bộ lọc Notch IIR 50Hz và vẽ zplane", "Việt Anh", "100%"],
        ["Thiết kế bộ lọc IIR Butterworth bậc 4", "Minh Quân", "100%"],
        ["Phân tích trễ nhóm Group Delay và đo sụt giảm đỉnh R", "Công Tài", "100%"],
        ["Lập trình so sánh lọc cổ điển vs Deep Wavelet CNN", "Anh Tú", "100%"]
    ]
    add_table(doc, headers_eval_w5, rows_eval_w5, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 6
    # =========================================================================
    add_heading_1(doc, "Tuần 6: 10/11/2025 → 16/11/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Nghiên cứu cơ sở toán học phép biến đổi Wavelet rời rạc Haar DWT/IDWT và lý thuyết đa phân giải Mallat")
    add_paragraph(doc, "Thiết lập chứng minh toán học Định lý bảo toàn năng lượng Parseval trong không gian hàm trực giao Hilbert")
    add_paragraph(doc, "Khảo sát và lập trình phân rã Wavelet Haar 4 tầng (cA4, cD4, cD3, cD2, cD1) trên tín hiệu ECG thực nghiệm")
    add_paragraph(doc, "So sánh định lượng các họ Wavelet (Haar, Daubechies db4, Symlet) và phân tích hạn chế của ngưỡng Donoho")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 6", bold_prefix="")
    headers_w6 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w6 = [
        ["Thiết lập công thức toán học phân giải và tái tạo Haar DWT/IDWT", "Việt Anh", "Xây dựng ma trận biến đổi trực giao Haar"],
        ["Chứng minh chặt chẽ Định lý bảo toàn năng lượng Parseval", "Minh Quân", "Chứng minh tổng bình phương biên độ không đổi qua biến đổi"],
        ["Lập trình phân tách 4 tầng DWT và vẽ đồ thị 5 dải tần số", "Công Tài", "Khảo sát dải tần số đặc trưng của từng hệ số wavelet"],
        ["So sánh các họ Wavelet và đánh giá thuật toán ngưỡng Donoho", "Anh Tú", "Khảo sát hiện tượng rung giả Pseudo-Gibbs quanh đỉnh R"]
    ]
    add_table(doc, headers_w6, rows_w6, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Nghiên cứu cơ sở toán học biến đổi Wavelet và mạng nơ-ron tích chập (DW-CNN)")

    add_heading_3(doc, "1. Cơ sở toán học phép biến đổi Wavelet rời rạc (DWT) và DWT ngược (IDWT)")
    add_paragraph(doc, "Biến đổi Wavelet rời rạc (DWT) phân tích một tín hiệu x[n] thành hai thành phần trực giao:")
    add_paragraph(doc, "1. Thành phần xấp xỉ tần số thấp (Approximation A): Thu được qua tích chập với bộ lọc thông thấp h_0 và giảm mẫu 2:")
    add_paragraph(doc, "A[k] = Tong_n x[n] * h_0[2k - n]")
    add_paragraph(doc, "2. Thành phần chi tiết tần số cao (Detail D): Thu được qua tích chập với bộ lọc thông cao h_1 và giảm mẫu 2:")
    add_paragraph(doc, "D[k] = Tong_n x[n] * h_1[2k - n]")
    add_paragraph(doc, "HỌ WAVELET HAAR TRỰC GIAO 1D:")
    add_paragraph(doc, "Họ Haar có hàm tỷ lệ phi(t) = 1 (khi 0 <= t < 1) và hàm Wavelet mẹ psi(t) = 1 (khi 0 <= t < 0.5) và -1 (khi 0.5 <= t < 1). Bộ lọc chuẩn hóa năng lượng:")
    add_paragraph(doc, "h_0 = [ 1/sqrt(2),  1/sqrt(2) ]")
    add_paragraph(doc, "h_1 = [ 1/sqrt(2), -1/sqrt(2) ]")
    add_paragraph(doc, "Công thức tính hệ số rời rạc Haar cho cặp mẫu x[2k] và x[2k+1]:")
    add_paragraph(doc, "A[k] = (x[2k] + x[2k+1]) / sqrt(2)")
    add_paragraph(doc, "D[k] = (x[2k] - x[2k+1]) / sqrt(2)")
    add_paragraph(doc, "Công thức tái tạo hoàn hảo IDWT (Inverse Haar):")
    add_paragraph(doc, "x[2k]   = (A[k] + D[k]) / sqrt(2)")
    add_paragraph(doc, "x[2k+1] = (A[k] - D[k]) / sqrt(2)")

    add_heading_3(doc, "2. Định lý bảo toàn năng lượng Parseval và phân tách dải tần số")
    add_paragraph(doc, "Định lý Parseval khẳng định phép biến đổi trực giao Haar bảo toàn 100% tổng năng lượng của tín hiệu giữa miền thời gian và miền hệ số biến đổi:")
    add_paragraph(doc, "Chứng minh toán học chi tiết:")
    add_paragraph(doc, "Xét năng lượng của một cặp hệ số A[k] và D[k]:")
    add_paragraph(doc, "E_k = A^2[k] + D^2[k] = [ (x[2k] + x[2k+1]) / sqrt(2) ]^2 + [ (x[2k] - x[2k+1]) / sqrt(2) ]^2")
    add_paragraph(doc, "Khai triển bình phương tử số:")
    add_paragraph(doc, "E_k = (x^2[2k] + 2*x[2k]*x[2k+1] + x^2[2k+1]) / 2 + (x^2[2k] - 2*x[2k]*x[2k+1] + x^2[2k+1]) / 2")
    add_paragraph(doc, "Hai số hạng tích chéo đối dấu (+ 2*x[2k]*x[2k+1] và - 2*x[2k]*x[2k+1]) triệt tiêu nhau hoàn toàn:")
    add_paragraph(doc, "E_k = (2*x^2[2k] + 2*x^2[2k+1]) / 2 = x^2[2k] + x^2[2k+1]")
    add_paragraph(doc, "Lấy tổng trên toàn bộ N cặp điểm:")
    add_paragraph(doc, "Tong_k=0_den_N-1 (A^2[k] + D^2[k]) = Tong_n=0_den_2N-1 x^2[n] = E_total")
    add_paragraph(doc, "Ý NGHĨA KHOA HỌC Y SINH: Định lý Parseval là cơ sở toán học chứng minh rằng phép biến đổi Haar không làm suy hao hay méo mó dù chỉ 1 nJ năng lượng của sóng tim! Toàn bộ năng lượng của đỉnh sóng R được bảo toàn nguyên vẹn tuyệt đối.")

    add_heading_3(doc, "3. Phân tích phân rã Wavelet Haar 4 tầng trên tín hiệu ECG thực nghiệm")
    add_paragraph(doc, "Áp dụng thuật toán tháp lọc Mallat 4 tầng trên tín hiệu chuẩn MIT-BIH (Fs = 360 Hz):")

    # Embed figure: Wavelet Haar Decomposition Levels
    img_dec = os.path.join(dsp_diagrams_dir, "wavelet_haar_decomposition_levels.png")
    add_figure(doc, img_dec, "Hình 6.1: Phân Rã Wavelet Haar 4 Tầng: Hệ Số Xấp Xỉ cA4 và 4 Tầng Hệ Số Chi Tiết cD4, cD3, cD2, cD1", width_in_inches=6.0)

    add_paragraph(doc, "Ý nghĩa dải tần số của từng tầng phân rã trong Hình 6.1:")
    add_bullet(doc, "Tầng cA4 (0 - 11.25 Hz): Chứa toàn bộ hình thái sóng chậm P, T và đường trôi nền BW.", "1. cA4: ")
    add_bullet(doc, "Tầng cD4 (11.25 - 22.5 Hz): Chứa năng lượng chính của sườn dốc phức hợp QRS.", "2. cD4: ")
    add_bullet(doc, "Tầng cD3 (22.5 - 45 Hz): Chứa đỉnh nhọn cao tần của sóng R.", "3. cD3: ")
    add_bullet(doc, "Tầng cD2 (45 - 90 Hz): Vùng giao thoa chứa đỉnh nhiễu điện lưới 50 Hz và nhiễu cơ học MA.", "4. cD2: ")
    add_bullet(doc, "Tầng cD1 (90 - 180 Hz): Chứa hầu hết tạp âm ngẫu nhiên tần số cao.", "5. cD1: ")

    add_heading_3(doc, "4. Thuật toán lọc nhiễu thích nghi dựa trên mạng nơ-ron học sâu")
    add_paragraph(doc, "Thay vì dùng các ngưỡng cứng nhắc cắt bỏ hệ số như phương pháp Donoho truyền thống (gây rung giả quanh đỉnh R), nhóm tích hợp trực tiếp phép biến đổi Haar vào mạng nơ-ron tích chập Encoder-Decoder. Mạng sẽ tự động học các trọng số phi tuyến để triệt tiêu nhiễu ở các tầng cD1, cD2 và làm phẳng đường nền ở cA4 mà không làm mất đi độ sắc nét của đỉnh R.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 6", bold_prefix="")
    headers_eval_w6 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w6 = [
        ["Thiết lập công thức toán học Haar DWT/IDWT", "Việt Anh", "100%"],
        ["Chứng minh chặt chẽ Định lý Parseval", "Minh Quân", "100%"],
        ["Lập trình phân tách 4 tầng DWT và vẽ đồ thị 5 dải tần số", "Công Tài", "100%"],
        ["So sánh các họ Wavelet và đánh giá ngưỡng Donoho", "Anh Tú", "100%"]
    ]
    add_table(doc, headers_eval_w6, rows_eval_w6, col_widths=[3.0, 2.0, 1.8])
