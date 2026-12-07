# /home/vietanh/Downloads/ECG/dsp_generator/dsp_week_01_to_03.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_dsp_weeks_01_to_03(doc, dsp_diagrams_dir, diagrams_dir, results_dir, downloaded_images_dir):
    # =========================================================================
    # TUẦN 1
    # =========================================================================
    add_heading_1(doc, "Tuần 1: 06/10/2025 → 12/10/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Thống nhất cách viết nhật kí nghiên cứu khoa học, cách làm việc nhóm trong đề tài xử lý tín hiệu")
    add_paragraph(doc, "Xác định quy trình nghiên cứu và thiết kế kỹ thuật trong Xử lý Tín hiệu Số (DSP)")
    add_paragraph(doc, "Tìm hiểu thông tin đề tài, mục tiêu học phần Xử lý Tín hiệu Số (ET3160)")
    add_paragraph(doc, "Tham khảo các công trình khoa học, cơ sở dữ liệu y sinh PhysioNet và các báo cáo xuất sắc khóa trước")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 1", bold_prefix="")
    headers_w1 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w1 = [
        ["Thống nhất phương pháp ghi chép nhật ký nghiên cứu và quy trình làm việc nhóm", "Cả nhóm", "Họp trực tiếp tại Thư viện Tạ Quang Bửu"],
        ["Xác định 7 bước trong quy trình nghiên cứu thuật toán Xử lý Tín hiệu Số", "Việt Anh", "Phác thảo sơ đồ khối quy trình từ dữ liệu thô đến đánh giá"],
        ["Thu thập tài liệu về cơ sở dữ liệu MIT-BIH Arrhythmia Database & NSTDB", "Minh Quân", "Tìm hiểu định dạng tệp .dat, .hea, .atr trên PhysioNet"],
        ["Khảo sát lý thuyết xử lý tín hiệu: FT, STFT, Biến đổi Wavelet và Deep Learning", "Công Tài, Anh Tú", "Đọc các bài báo IEEE Trans. Biomed. Eng và BSPC"]
    ]
    add_table(doc, headers_w1, rows_w1, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Thống nhất cách viết nhật kí, cách làm việc nhóm")

    add_heading_3(doc, "1. Cách viết nhật kí")
    add_paragraph(doc, "Viết nhật kí theo từng tuần.")
    add_paragraph(doc, "Đầu mỗi tuần tổng hợp những công việc cần hoàn thành trong tuần liên quan đến xử lý tín hiệu số, thuật toán và mô phỏng.")
    add_paragraph(doc, "Cuối mỗi tuần chốt lại kết quả của tuần đó, đối chiếu với các mục tiêu toán học và chỉ số kỹ thuật đặt ra.")
    add_paragraph(doc, "Ghi lại chi tiết những gì mình đã tìm kiếm, đã đọc trên IEEE/ScienceDirect, các công thức toán học đã thiết lập, các đoạn mã MATLAB/Python đã thử nghiệm, những lỗi sai (bugs) gặp phải khi xử lý ma trận và cách khắc phục.")

    add_heading_3(doc, "2. Cách làm việc nhóm")
    add_paragraph(doc, "Họp online/offline định kì qua Google Meet và phòng thí nghiệm Xử lý Tín hiệu.")
    add_paragraph(doc, "Gặp khó khăn gì trong việc biến đổi công thức toán học hoặc viết mã mô phỏng thì nhắn lên nhóm Zalo/Telegram để các thành viên cùng giải quyết ngay.")
    add_paragraph(doc, "Phân chia công việc rõ ràng, mỗi thành viên chịu trách nhiệm chính về một phần thuật toán (toán học lý thuyết, viết mã MATLAB, huấn luyện mô hình Python, tổng hợp chỉ số thực nghiệm).")
    add_paragraph(doc, "Tất cả các tài liệu, mã nguồn mô phỏng (.m, .py, .ipynb) và dữ liệu chuẩn (.npy, .mat) được lưu trữ tập trung trên kho lưu trữ Git và Google Drive của nhóm.")

    add_heading_3(doc, "3. Quy trình thiết kế kỹ thuật")
    add_paragraph(doc, "Quy trình thiết kế kỹ thuật trong lĩnh vực Xử lý Tín hiệu Số (DSP Engineering Design Process) được nhóm xây dựng chuẩn chỉ theo 7 bước khoa học:")
    
    add_heading_3(doc, "Bước 1: Xác định vấn đề")
    add_paragraph(doc, "Tín hiệu điện tâm đồ (ECG) thu nhận từ cơ thể người là tín hiệu điện sinh học cực kỳ yếu (biên độ chỉ từ 0.5 đến 2.0 mV). Trong quá trình thu thập ngoại viện hoặc qua thiết bị đeo di động, tín hiệu bị suy giảm chất lượng nghiêm trọng bởi 4 nguồn tạp âm sinh học thực tế:")
    add_bullet(doc, "Nhiễu trôi đường đẳng điện (Baseline Wander - BW): Gây ra bởi nhịp thở của lồng ngực và cử động cơ thể (tần số thấp < 0.5 Hz).", "1. ")
    add_bullet(doc, "Nhiễu điện cơ (Muscle Artifact - MA): Gây ra bởi điện thế co bóp của các bó cơ vân ngực và tay (tần số cao 20 - 150 Hz).", "2. ")
    add_bullet(doc, "Nhiễu chuyển động điện cực (Electrode Motion - EM): Gây ra do sự biến dạng lớp tiếp xúc da - gel điện cực, tạo ra các xung bước nhảy điện áp biên độ lớn (tần số 0.1 - 10 Hz) trùng hoàn toàn với phổ năng lượng của phức hợp sóng QRS.", "3. ")
    add_bullet(doc, "Nhiễu điện lưới công nghiệp (Powerline Interference - PLI): Tần số điều hòa 50 Hz do cảm ứng điện từ từ lưới điện xoay chiều xung quanh.", "4. ")
    add_paragraph(doc, "Mục tiêu bài toán: Thiết kế một thuật toán xử lý tín hiệu số hiện đại có khả năng triệt tiêu đồng thời cả 4 loại tạp âm trên mà KHÔNG làm méo dạng sườn dốc QRS, không làm suy giảm biên độ đỉnh sóng R, và bảo toàn 100% hình thái học lâm sàng phục vụ chẩn đoán y tế.")

    add_heading_3(doc, "Bước 2: Nghiên cứu nền tảng")
    add_paragraph(doc, "Nhóm tiến hành nghiên cứu sâu rộng các lý thuyết xử lý tín hiệu kinh điển và hiện đại:")
    add_bullet(doc, "Lý thuyết Biến đổi Fourier (FT / DFT / FFT): Phân tích phổ năng lượng tín hiệu rời rạc. Tuy nhiên, FT chỉ cho biết thông tin về tần số nhưng làm mất hoàn toàn tọa độ thời gian, không phù hợp cho tín hiệu phi dừng (Non-stationary) như ECG.", "• Hạn chế của FT: ")
    add_bullet(doc, "Biến đổi Fourier thời gian ngắn (STFT): Sử dụng cửa sổ trượt phân tích thời gian - tần số. Tuy nhiên, STFT bị giới hạn bởi Nguyên lý bất định Heisenberg-Gabor: Độ dài cửa sổ cố định dẫn đến việc không thể đạt độ phân giải cao đồng thời ở cả miền thời gian và miền tần số.", "• Hạn chế của STFT: ")
    add_bullet(doc, "Biến đổi Wavelet rời rạc (DWT): Phân tích đa phân giải (MRA - Multiresolution Analysis) của Mallat. Sử dụng các hàm mẹ co giãn thích nghi, cho phép phân giải thời gian cực tốt ở dải tần số cao (sườn QRS) và phân giải tần số cực tốt ở dải tần số thấp (sóng P, T và đường trôi nền).", "• Ưu thế của Wavelet: ")
    add_bullet(doc, "Mạng nơ-ron học sâu tích hợp Wavelet (Deep Wavelet CNN): Kết hợp sức mạnh trích xuất đặc trưng phi tuyến tính của mạng tích chập sâu (1D-CNN) với tính chất bảo toàn năng lượng trực giao của biến đổi Haar Wavelet, tạo ra bộ lọc thích nghi vượt trội hơn mọi bộ lọc cổ điển.", "• Đột phá học sâu: ")

    add_heading_3(doc, "Bước 3: Xác định yêu cầu thiết kế")
    add_paragraph(doc, "Bảng tiêu chí kỹ thuật và ràng buộc thuật toán môn Xử lý Tín hiệu Số:")
    headers_req = ["Tiêu chuẩn đánh giá", "Mục tiêu kỹ thuật định lượng", "Ý nghĩa lâm sàng y sinh"]
    rows_req = [
        ["Tần số lấy mẫu tín hiệu (Fs)", "360 Hz (chu kỳ Ts = 2.778 ms)", "Chuẩn hóa theo Cơ sở dữ liệu Quốc tế PhysioNet MIT-BIH"],
        ["Độ dài khung xử lý (Frame Size)", "512 mẫu (~1.422 giây)", "Chứa trọn vẹn từ 1 đến 2 chu kỳ nhịp tim hoàn chỉnh"],
        ["Độ cải thiện tỷ số SNR (ΔSNR)", "> +12.0 dB tại mức nhiễu 0 dB & 1.25 dB", "Phục hồi rõ nét dạng sóng tim từ tín hiệu gần như bị vùi lấp"],
        ["Độ biến dạng căn bậc hai (PRD)", "< 10.0% trên toàn bộ tập kiểm thử", "Bảo toàn hình thái học, đủ tiêu chuẩn chẩn đoán bác sĩ"],
        ["Sai số toàn phương trung bình (RMSE)", "< 0.050 mV", "Đảm bảo biên độ tuyệt đối các sóng tim không bị dịch chuyển"],
        ["Độ suy hao đỉnh sóng R (R-Peak Loss)", "< 3.0% biên độ đỉnh gốc", "Không gây sai lệch thuật toán phát hiện loạn nhịp tự động"],
        ["Độ trễ thuật toán (Algorithmic Delay)", "< 100 ms trên máy tính mô phỏng", "Đảm bảo khả năng xử lý dòng dữ liệu liên tục thời gian thực"]
    ]
    add_table(doc, headers_req, rows_req, col_widths=[2.4, 2.4, 2.2])

    add_heading_3(doc, "Bước 4: Phát triển ý tưởng")
    add_paragraph(doc, "Nhóm đã đề xuất 3 phương án kiến trúc thuật toán xử lý tín hiệu số:")
    add_bullet(doc, "Phương án 1 (Bộ lọc số cổ điển): Kết hợp bộ lọc triệt dải IIR Notch 50Hz với bộ lọc dải thông IIR Butterworth bậc 4 (0.5 - 40 Hz). Ưu điểm: Đơn giản, tính toán nhanh. Nhược điểm: Gây méo pha phi tuyến, sụt giảm 15-25% biên độ đỉnh R, bất lực trước nhiễu chuyển động điện cực EM do phổ tần số trùng khớp.", "• Phương án 1: ")
    add_bullet(doc, "Phương án 2 (Khử nhiễu Wavelet ngưỡng Donoho - Wavelet Thresholding): Phân tách DWT 5 tầng bằng họ Daubechies db4, áp dụng hàm ngưỡng mềm Soft Thresholding với ngưỡng VisuShrink/SureShrink rồi tái tạo IDWT. Ưu điểm: Bảo toàn pha tốt hơn lọc IIR. Nhược điểm: Ngưỡng cố định toàn cục gây hiện tượng rung giả (pseudo-Gibbs artifacts) quanh đỉnh R, chọn ngưỡng thủ công khó thích nghi với mọi người bệnh.", "• Phương án 2: ")
    add_bullet(doc, "Phương án 3 (Deep Wavelet CNN - Đề xuất): Thiết kế mạng nơ-ron Encoder-Decoder 1D. Thay thế hoàn toàn lớp Max-Pooling (vứt bỏ 50% thông tin) bằng lớp Haar DWT1D_Pooling (bảo toàn 100% năng lượng), kết hợp các đường kết nối tắt Skip Connections để dẫn thẳng các chi tiết tần số cao từ Encoder sang Decoder. Mạng tự học phân tách nhiễu và tín hiệu thông qua tối ưu hóa hàm mất mát trên GPU.", "• Phương án 3: ")

    add_heading_3(doc, "Bước 5: Lựa chọn giải pháp tối ưu")
    add_paragraph(doc, "Bảng ma trận quyết định kỹ thuật Pugh Matrix so sánh 3 phương án xử lý tín hiệu:")
    headers_pugh = ["Tiêu chí kỹ thuật DSP", "Trọng số", "PA 1 (Lọc IIR/FIR)", "PA 2 (Wavelet Donoho)", "PA 3 (Deep Wavelet CNN)"]
    rows_pugh = [
        ["Khả năng triệt tiêu nhiễu EM (trùng dải tần)", "30%", "2 / 10 (0.60)", "5 / 10 (1.50)", "9.5 / 10 (2.85)"],
        ["Bảo toàn biên độ đỉnh sóng R (Không méo dạng)", "25%", "3 / 10 (0.75)", "6 / 10 (1.50)", "9.5 / 10 (2.38)"],
        ["Mức cải thiện tỷ số SNR (ΔSNR)", "20%", "4 / 10 (0.80)", "6.5 / 10 (1.30)", "9.0 / 10 (1.80)"],
        ["Độ biến dạng sóng PRD (< 10%)", "15%", "3 / 10 (0.45)", "6 / 10 (0.90)", "9.0 / 10 (1.35)"],
        ["Độ phức tạp tính toán & Thời gian thực", "10%", "9 / 10 (0.90)", "7 / 10 (0.70)", "8.0 / 10 (0.80)"],
        ["TỔNG ĐIỂM CÓ TRỌNG SỐ", "100%", "3.50 / 10", "5.90 / 10", "9.18 / 10"]
    ]
    add_table(doc, headers_pugh, rows_pugh, col_widths=[2.4, 0.9, 1.2, 1.2, 1.3])
    add_paragraph(doc, "→ Kết luận: Phương án 3 (Deep Wavelet CNN) đạt điểm số tuyệt đối 9.18 / 10, vượt trội hoàn toàn về khả năng loại bỏ nhiễu phức tạp mà vẫn giữ nguyên 100% độ sắc nét của đỉnh R.")

    add_heading_3(doc, "Bước 6: Xây dựng nguyên mẫu")
    add_paragraph(doc, "Cấu hình môi trường nghiên cứu và công cụ phát triển phần mềm DSP:")
    add_bullet(doc, "Ngôn ngữ mô phỏng toán học: MATLAB R2023b tích hợp Signal Processing Toolbox và Wavelet Toolbox.", "• MATLAB: ")
    add_bullet(doc, "Ngôn ngữ học sâu: Python 3.11 với các thư viện khoa học cốt lõi: NumPy, SciPy (scipy.signal), Matplotlib, PyWavelets (pywt), TensorFlow 2.15 / Keras.", "• Python: ")
    add_bullet(doc, "Bộ dữ liệu thực nghiệm: PhysioNet MIT-BIH Arrhythmia Database (48 bản ghi lâm sàng 2 kênh, lấy mẫu 360 Hz) kết hợp Noise Stress Test Database (NSTDB - chứa tạp âm thực BW, EM, MA).", "• Dữ liệu: ")

    add_heading_3(doc, "Bước 7: Kiểm thử và cải tiến")
    add_paragraph(doc, "Kế hoạch kiểm thử thuật toán và cải tiến định lượng:")
    add_bullet(doc, "Kiểm tra đáp ứng xung h[n] và hàm truyền H(z) của các bộ lọc cổ điển để đo đạc độ trễ pha phi tuyến.", "• Thử nghiệm 1: ")
    add_bullet(doc, "Thực nghiệm khử nhiễu trên 3 mức SNR khắc nghiệt: 0 dB, 1.25 dB và 5.0 dB trên cả 3 loại tạp âm BW, EM, MA.", "• Thử nghiệm 2: ")
    add_bullet(doc, "Đánh giá Ablation Study: So sánh DW-CNN với ModelNet1 (bỏ tầng Wavelet, thay bằng Max-Pooling) để chứng minh định lý bảo toàn năng lượng Parseval trên thực tế.", "• Thử nghiệm 3: ")
    add_bullet(doc, "Kiểm tra độ chính xác của thuật toán phát hiện đỉnh R Pan-Tompkins trước và sau khi khử nhiễu.", "• Thử nghiệm 4: ")

    add_heading_3(doc, "4. Thông tin đề tài")
    add_paragraph(doc, "Tên đề tài: NGHIÊN CỨU, THIẾT KẾ VÀ ĐÁNH GIÁ THUẬT TOÁN KHỬ NHIỄU TÍN HIỆU ĐIỆN TÂM ĐỒ (ECG) ỨNG DỤNG BIẾN ĐỔI WAVELET VÀ MẠNG NƠ-RON DEEP WAVELET CNN (DW-CNN) TRÊN MÔI TRƯỜNG MATLAB & PYTHON")
    add_paragraph(doc, "Môn học: Xử Lý Tín Hiệu Số (Digital Signal Processing - DSP) - Học kỳ 2025.1")
    add_paragraph(doc, "Mã học phần: ET3160 / EE3020 | Mã lớp: 161534 - Nhóm 1")
    add_paragraph(doc, "Giảng viên hướng dẫn: TS. Hàn Huy Dũng - Trường Điện - Điện tử, Đại học Bách khoa Hà Nội")
    add_paragraph(doc, "Đơn vị đào tạo: Khoa Điện tử - Viễn thông, Trường Điện - Điện tử, Đại học Bách khoa Hà Nội")
    add_paragraph(doc, "Danh sách sinh viên thực hiện:")
    add_bullet(doc, "Nguyễn Việt Anh - MSSV: 20233260 - Lớp: K68 Tài năng Điện tử Viễn thông (Nhóm trưởng - Phụ trách mô hình toán học & kiến trúc mạng DW-CNN)", "1. ")
    add_bullet(doc, "Lương Minh Quân - MSSV: 20233594 - Lớp: K68 Kỹ thuật Điện tử Viễn thông (Thành viên - Phụ trách lập trình MATLAB, phân tích phổ FFT/PSD & lọc cổ điển)", "2. ")
    add_bullet(doc, "Nguyễn Công Tài - MSSV: 20233627 - Lớp: K68 Kỹ thuật Điện tử Viễn thông (Thành viên - Phụ trách biến đổi Wavelet DWT/IDWT, chứng minh định lý Parseval)", "3. ")
    add_bullet(doc, "Phùng Anh Tú - MSSV: 20233692 - Lớp: K68 Kỹ thuật Điện tử Viễn thông (Thành viên - Phụ trách huấn luyện mô hình Python/TensorFlow & đo đạc chỉ số y sinh)", "4. ")

    add_heading_3(doc, "5. Yêu cầu chung")
    add_paragraph(doc, "Theo đề cương chi tiết môn học Xử Lý Tín Hiệu Số của Trường Điện - Điện tử, sinh viên thực hiện Bài tập lớn phải đáp ứng các chuẩn đầu ra khắt khe:")
    add_bullet(doc, "Làm chủ mô hình hóa toán học tín hiệu rời rạc: Biến đổi Z, phân tích điểm cực - điểm không (Poles-Zeros) trên mặt phẳng Z, biến đổi Fourier rời rạc DFT/FFT.", "• Chuẩn 1: ")
    add_bullet(doc, "Thành thạo kỹ thuật thiết kế bộ lọc số: Nắm vững nguyên lý và phương pháp thiết kế bộ lọc IIR (Butterworth, Chebyshev) và FIR (cửa sổ Hamming, Kaiser).", "• Chuẩn 2: ")
    add_bullet(doc, "Làm chủ các công cụ phân tích thời gian - tần số hiện đại: Phân tích STFT Spectrogram, biến đổi Wavelet liên tục (CWT) và rời rạc (DWT) theo thuật toán đa phân giải Mallat.", "• Chuẩn 3: ")
    add_bullet(doc, "Kỹ năng lập trình mô phỏng chuyên nghiệp: Triển khai trọn vẹn thuật toán trên MATLAB và Python, trực quan hóa tín hiệu khoa học, đối chuẩn định lượng khách quan.", "• Chuẩn 4: ")

    add_callout(doc, "Định hướng Phân định Chuyên môn Môn Xử lý Tín hiệu Số (DSP)",
                "Báo cáo này tập trung 100% vào bản chất TOÁN HỌC TÍN HIỆU, THUẬT TOÁN ĐA TẦN SỐ, ĐÀO TẠO MÔ HÌNH VÀ MÔ PHỎNG KIỂM CHỨNG TRÊN MATLAB & PYTHON.",
                "Toàn bộ các nội dung về phần cứng vật lý, hàn vi mạch, thiết kế vỏ hộp và thanh ghi vi điều khiển đã được trình bày trọn vẹn trong Báo cáo môn Kĩ thuật Vi Xử Lý. Tại đây, tín hiệu ECG được phân tích dưới lăng kính của lý thuyết thông tin, mật độ phổ năng lượng, đại số tuyến tính và xử lý số tín hiệu y sinh hiện đại.")

    add_heading_3(doc, "6. Tham khảo các tài liệu báo cáo của các khoá trước")
    add_paragraph(doc, "Nhóm đã nghiên cứu các đồ án DSP xuất sắc của sinh viên K65, K66, K67 và các tài liệu chuẩn quốc tế:")
    add_bullet(doc, "Khóa trước chủ yếu dừng lại ở việc áp dụng bộ lọc IIR Butterworth hoặc biến đổi Wavelet ngưỡng tĩnh (Static Thresholding), chưa giải quyết được bài toán bảo toàn biên độ đỉnh R khi nhiễu EM xuất hiện.", "• Bài học 1: ")
    add_bullet(doc, "Nhiều nhóm gặp lỗi méo biên (Edge Artifacts) khi thực hiện biến đổi DWT trên các đoạn tín hiệu hữu hạn -> Nhóm rút kinh nghiệm áp dụng kỹ thuật mở rộng đối xứng (Symmetric Extension).", "• Bài học 2: ")
    add_bullet(doc, "Các nghiên cứu trước thường thiếu phân tích trễ nhóm (Group Delay) dẫn đến việc không giải thích được hiện tượng dịch pha đỉnh R sau khi lọc.", "• Bài học 3: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 1", bold_prefix="")
    headers_eval_w1 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w1 = [
        ["Thống nhất phương pháp ghi chép nhật ký và quy trình nhóm", "Cả nhóm", "100%"],
        ["Xác định 7 bước trong quy trình nghiên cứu thuật toán DSP", "Việt Anh", "100%"],
        ["Thu thập tài liệu về cơ sở dữ liệu MIT-BIH & NSTDB", "Minh Quân", "100%"],
        ["Khảo sát lý thuyết xử lý tín hiệu: FT, STFT, Wavelet, Deep Learning", "Công Tài, Anh Tú", "100%"]
    ]
    add_table(doc, headers_eval_w1, rows_eval_w1, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 2
    # =========================================================================
    add_heading_1(doc, "Tuần 2: 13/10/2025 → 19/10/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Xác định bài toán nghiên cứu bằng phương pháp tư duy 5W1H trong Xử lý Tín hiệu Y sinh")
    add_paragraph(doc, "Tổng quan thực trạng bệnh lý tim mạch và thách thức tạp âm tín hiệu ECG tại Việt Nam")
    add_paragraph(doc, "Phân tích toán học đặc tính miền thời gian và miền tần số của 4 nguồn tạp âm chính (BW, EM, MA, PLI)")
    add_paragraph(doc, "Đánh giá các giải pháp xử lý tín hiệu kinh điển, các công trình quốc tế và hoàn thiện quy trình nghiên cứu")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 2", bold_prefix="")
    headers_w2 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w2 = [
        ["Phân tích vấn đề bằng phương pháp 5W1H", "Việt Anh", "Làm rõ What, Why, Who, Where, When, How trong DSP y tế"],
        ["Tổng hợp số liệu dịch tễ tim mạch và dải giấy đo tim lâm sàng", "Minh Quân", "Vẽ biểu đồ thống kê tử vong và rào cản theo dõi"],
        ["Phân tích toán học phổ tần số của 4 loại tạp âm (BW, EM, MA, PLI)", "Công Tài", "Mô hình hóa hàm toán học và phân tích mật độ phổ PSD"],
        ["Khảo sát các thiết bị thương mại và công trình nghiên cứu đã có", "Anh Tú", "So sánh Holter 24h, Apple Watch, KardiaMobile và lọc IIR"]
    ]
    add_table(doc, headers_w2, rows_w2, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "Đặt vấn đề: Xác định vấn đề bằng phương pháp 5W1H")
    add_paragraph(doc, "Nhóm áp dụng công cụ tư duy 5W1H để mổ xẻ tường tận bài toán xử lý tín hiệu số:")
    add_bullet(doc, "Vấn đề cốt lõi là sự biến dạng nghiêm trọng của tín hiệu điện tâm đồ do tạp âm sinh học, làm sai lệch chẩn đoán tự động của bác sĩ và thuật toán AI.", "• WHAT (Cái gì?): ")
    add_bullet(doc, "Tín hiệu ECG có biên độ cực nhỏ (~1 mV) và dải tần nhạy cảm (0.05 - 100 Hz), rất dễ bị ô nhiễm bởi điện thế co cơ vân, nhịp thở và rung lắc dây đo.", "• WHY (Tại sao?): ")
    add_bullet(doc, "Bệnh nhân tim mạch, người cao tuổi cần theo dõi điện tim liên tục tại nhà và các bác sĩ tim mạch cần bản ghi sạch để hội chẩn.", "• WHO (Ai cần?): ")
    add_bullet(doc, "Trong môi trường sinh hoạt hàng ngày (khi người bệnh đi lại, làm việc, tập thể dục) ngoài bệnh viện.", "• WHERE (Ở đâu?): ")
    add_bullet(doc, "Thời gian thực, liên tục 24/7 để không bỏ sót các cơn loạn nhịp kịch phát nguy hiểm.", "• WHEN (Khi nào?): ")
    add_bullet(doc, "Bằng cách kết hợp phép biến đổi đa phân giải Wavelet Haar bảo toàn năng lượng với mạng nơ-ron tích chập sâu Encoder-Decoder (DW-CNN).", "• HOW (Như thế nào?): ")

    add_heading_2(doc, "1. Tổng quan thực trạng bệnh lý tim mạch và theo dõi ECG tại Việt Nam")
    add_paragraph(doc, "Bệnh lý tim mạch (Cardiovascular Diseases - CVD) hiện là nguyên nhân gây tử vong hàng đầu tại Việt Nam và trên toàn thế giới:")
    add_bullet(doc, "Hàng năm tại Việt Nam có khoảng 200.000 ca tử vong do bệnh tim mạch, chiếm tới 33% tổng số ca tử vong toàn quốc (cao hơn cả bệnh ung thư).", "1. ")
    add_bullet(doc, "Tỷ lệ tăng huyết áp và loạn nhịp tim ở người trưởng thành vượt quá 25% dân số.", "2. ")
    add_bullet(doc, "Rào cản lớn nhất trong chẩn đoán sớm là các cơn rung nhĩ (AFib) và nhịp nhanh thất thường xuất hiện ngắt quãng, rất khó bắt gặp trong 10 giây đo điện tim tĩnh tại bệnh viện.", "3. ")

    # Embed figure: Vietnam Cardiovascular Stats
    img_stats = os.path.join(diagrams_dir, "vietnam_cardiovascular_stats.png")
    add_figure(doc, img_stats, "Hình 2.1: Thống kê Dịch tễ học Bệnh lý Tim mạch và Rào cản Theo dõi ECG tại Việt Nam (WHO / Bộ Y tế)", width_in_inches=6.0)

    # Embed figure: Clinical ECG paper strip
    img_paper = os.path.join(downloaded_images_dir, "ecg_paper_strip.jpg")
    add_figure(doc, img_paper, "Hình 2.2: Dải Giấy Ghi Điện Tâm Đồ Lâm Sàng Chuẩn Y Tế với Phức Hợp Sóng P-QRS-T", width_in_inches=5.5)

    add_heading_2(doc, "2. Các giải pháp đã có")
    add_paragraph(doc, "Khảo sát các giải pháp công nghệ hiện hữu:")
    
    add_heading_3(doc, "Máy Holter điện tâm đồ 24h")
    add_paragraph(doc, "Thiết bị y tế đeo bên hông người bệnh với 5 - 7 dây điện cực dán trên ngực, ghi dữ liệu liên tục vào thẻ nhớ trong 24 - 48 giờ.")
    add_bullet(doc, "Ưu điểm: Độ chính xác cao, chuẩn vàng trong chẩn đoán loạn nhịp ngoại viện.", "• ")
    add_bullet(doc, "Nhược điểm: Rất cồng kềnh, dây dợ vướng víu gây khó chịu, không có tính năng xử lý lọc nhiễu thời gian thực tại chỗ; bác sĩ phải mất hàng giờ đọc lại bản ghi thô sau khi tháo máy.", "• ")

    img_holter = os.path.join(downloaded_images_dir, "heart_monitor_holter.jpg")
    add_figure(doc, img_holter, "Hình 2.3: Máy Ghi Điện Tâm Đồ Holter 24 Giờ Y Tế Ngoại Viện", width_in_inches=3.8)

    add_heading_3(doc, "Đồng hồ thông minh Apple Watch ECG")
    add_paragraph(doc, "Tích hợp cảm biến điện cực trên mặt lưng và núm xoay Digital Crown để đo đạo trình I (Lead I) giữa hai cánh tay.")
    add_bullet(doc, "Ưu điểm: Tiện lợi, thẩm mỹ cao, người dùng dễ sử dụng.", "• ")
    add_bullet(doc, "Nhược điểm: Người dùng phải ngồi yên và giữ ngón tay trên núm xoay trong 30 giây (không theo dõi liên tục khi ngủ hoặc vận động được); thuật toán lọc tích hợp chỉ là bộ lọc IIR cơ bản, rất dễ báo động giả khi tay run.", "• ")

    img_watch = os.path.join(downloaded_images_dir, "wearable_smartwatch_ecg.jpg")
    add_figure(doc, img_watch, "Hình 2.4: Thiết Bị Đeo Cổ Tay Đo Nhịp Tim và Điện Tâm Đồ Thương Mại", width_in_inches=3.2)

    add_heading_2(doc, "3. Các nghiên cứu")
    add_paragraph(doc, "Phân tích các hướng tiếp cận khoa học trên thế giới:")
    add_bullet(doc, "Lọc số IIR/FIR cổ điển: Nghiên cứu của Thakor (1984) và Hamilton (1986). Chỉ lọc được nhiễu ngoài dải tần (50Hz hoặc trôi nền đơn giản). Khi nhiễu chuyển động điện cực EM xuất hiện, lọc dải thông làm biến dạng sườn sóng R và sụt giảm biên độ nghiêm trọng.", "1. Lọc cổ điển: ")
    add_bullet(doc, "Bộ lọc thích nghi LMS / RLS (Adaptive Filtering): Cần tín hiệu tham chiếu phụ (Reference Signal) như cảm biến gia tốc hoặc kênh điện cực giả. Trong thiết bị di động cá nhân, việc thêm cảm biến tham chiếu làm tăng kích thước và chi phí phần cứng.", "2. Lọc thích nghi LMS: ")
    add_bullet(doc, "Khử nhiễu Wavelet Thresholding (Donoho & Johnstone 1994, 1995): Rất phổ biến trong xử lý tín hiệu y sinh những năm 2000-2015. Tuy nhiên, việc chọn ngưỡng tĩnh và hàm ngưỡng (Hard/Soft) gây hiện tượng méo dạng đỉnh sóng nhọn.", "3. Wavelet cổ điển: ")
    add_bullet(doc, "Học sâu (Deep Learning - CNN / Autoencoder): Các nghiên cứu giai đoạn 2020-2024 (như FCN, U-Net 1D, DNN_DAN). Tuy nhiên, các mạng này dùng Max-Pooling làm mất mát thông tin tần số cao, hoặc kích thước quá lớn không thể tối ưu hóa.", "4. Học sâu 1D: ")

    add_heading_2(doc, "4. Các sản phẩm công nghệ, kĩ thuật")
    add_paragraph(doc, "Cơ sở sinh học và giải phẫu phức hợp sóng tim P-QRS-T:")
    
    # Embed figure: Einthoven Triangle
    img_einthoven = os.path.join(diagrams_dir, "einthoven_triangle.png")
    add_figure(doc, img_einthoven, "Hình 2.5: Tam Giác Einthoven và Cấu Hình Đạo Trình II (Lead II) Đo Điện Tâm Đồ", width_in_inches=5.5)

    # Embed figure: ECG Anatomy
    img_anatomy = os.path.join(diagrams_dir, "ecg_waveform_anatomy.png")
    add_figure(doc, img_anatomy, "Hình 2.6: Hình Thái Học và Các Thông Số Thời Gian - Biên Độ Sóng Tim Chuẩn P-QRS-T", width_in_inches=5.8)

    add_paragraph(doc, "Phân tích toán học 4 nguồn tạp âm chính:")
    
    # Embed figure: ECG Noise Types
    img_noise = os.path.join(diagrams_dir, "ecg_noise_types.png")
    add_figure(doc, img_noise, "Hình 2.7: Ba Loại Tạp Âm Sinh Học Thực Tế Gây Nhiễu ECG (BW, EM, MA)", width_in_inches=5.8)

    add_paragraph(doc, "Đặc tính phổ tần số toán học của các nguồn tạp âm:")
    add_bullet(doc, "Nhiễu trôi nền (BW): f < 0.5 Hz. Mô hình toán học là sóng sin điều hòa chậm kết hợp đa thức bậc 3 biểu diễn chuyển động cơ học lồng ngực: n_BW(t) = A_1 sin(2*pi*f_b*t) + A_2 t^2.", "1. BW: ")
    add_bullet(doc, "Nhiễu điện cơ (MA): f từ 20 Hz đến 150 Hz. Mô hình toán học là quá trình ngẫu nhiên dừng Gauss (Gaussian Random Process) với mật độ phổ công suất tập trung ở dải tần số cao, phủ lấp đỉnh nhọn sóng R.", "2. MA: ")
    add_bullet(doc, "Nhiễu chuyển động điện cực (EM): f từ 0.1 Hz đến 10 Hz. Đây là 'kẻ thù số 1' của xử lý tín hiệu y sinh! Biên độ xung EM có thể gấp 5 - 10 lần biên độ sóng tim, gây bão hòa bộ chuyển đổi ADC và làm tê liệt các bộ lọc tần số truyền thống.", "3. EM: ")
    add_bullet(doc, "Nhiễu điện lưới (PLI): f = 50.0 Hz +/- 0.2 Hz. Tạp âm hình sin đơn sắc biên độ lớn do ghép điện dung từ hệ thống lưới điện.", "4. PLI: ")

    add_heading_2(doc, "5. Viết giới thiệu về đề tài, mục đích của đề tài.")
    add_paragraph(doc, "Đề tài tập trung nghiên cứu, xây dựng và đánh giá toàn diện thuật toán khử nhiễu Deep Wavelet CNN (DW-CNN). Mục đích chính là giải quyết triệt để bài toán phục hồi tín hiệu điện tâm đồ từ môi trường bị nhiễm tạp âm nặng, bảo toàn 100% hình thái học các đỉnh sóng P, Q, R, S, T phục vụ phân tích y tế chính xác.")

    add_heading_2(doc, "6. Hoàn thiện quy trình thiết kế kĩ thuật của dự án")
    add_paragraph(doc, "Nhóm đã hoàn thiện sơ đồ quy trình nghiên cứu thuật toán xử lý tín hiệu khép kín: Chuẩn bị dữ liệu MIT-BIH -> Tiền xử lý & Tạo nhiễu tổng hợp -> Phân tích phổ & Thiết kế bộ lọc đối chuẩn -> Xây dựng kiến trúc DW-CNN tích hợp Wavelet Haar -> Huấn luyện & Đánh giá định lượng (SNR, PRD, RMSE) -> Ứng dụng phát hiện đỉnh R Pan-Tompkins.")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 2", bold_prefix="")
    headers_eval_w2 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w2 = [
        ["Phân tích vấn đề bằng phương pháp 5W1H", "Việt Anh", "100%"],
        ["Tổng hợp số liệu dịch tễ tim mạch và dải giấy đo tim", "Minh Quân", "100%"],
        ["Phân tích toán học phổ tần số 4 loại tạp âm", "Công Tài", "100%"],
        ["Khảo sát thiết bị thương mại và công trình đã có", "Anh Tú", "100%"]
    ]
    add_table(doc, headers_eval_w2, rows_eval_w2, col_widths=[3.0, 2.0, 1.8])

    # =========================================================================
    # TUẦN 3
    # =========================================================================
    add_heading_1(doc, "Tuần 3: 20/10/2025 → 26/10/2025")
    
    # Opening task summary matching template
    add_paragraph(doc, "Lựa chọn và tải về cơ sở dữ liệu tín hiệu y sinh chuẩn PhysioNet MIT-BIH Arrhythmia Database & NSTDB")
    add_paragraph(doc, "Xây dựng pipeline tiền xử lý tín hiệu: Chuẩn hóa biên độ Z-score/Min-Max và phân đoạn khung N = 512 mẫu")
    add_paragraph(doc, "Phân tích mật độ phổ công suất Welch PSD trên tín hiệu sạch và tín hiệu nhiễm tạp âm")
    add_paragraph(doc, "Thiết lập công thức toán học các chỉ số định lượng y sinh: SNR, PRD, RMSE và Cosine Similarity")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 3", bold_prefix="")
    headers_w3 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w3 = [
        ["Xử lý tệp dữ liệu PhysioNet MIT-BIH bằng thư viện WFDB Python", "Việt Anh", "Trích xuất 48 bản ghi lâm sàng đạo trình II"],
        ["Viết hàm phân đoạn khung 512 mẫu và chuẩn hóa Z-score", "Minh Quân", "Đảm bảo dữ liệu đầu vào mạng có phân bố chuẩn"],
        ["Lập trình phân tích mật độ phổ Welch PSD trong SciPy & MATLAB", "Công Tài", "Đo công suất phổ ở các dải tần số sinh lý"],
        ["Thiết lập công thức và lập trình các hàm tính chỉ số SNR, PRD, RMSE", "Anh Tú", "Xây dựng module đánh giá định lượng độc lập"]
    ]
    add_table(doc, headers_w3, rows_w3, col_widths=[2.8, 1.8, 2.4])

    add_heading_2(doc, "1. Lựa chọn cơ sở dữ liệu tín hiệu y sinh chuẩn (PhysioNet MIT-BIH Arrhythmia Database & NSTDB)")
    add_paragraph(doc, "Để đảm bảo tính khách quan và khả năng so sánh quốc tế, nhóm sử dụng hai bộ dữ liệu chuẩn y sinh danh tiếng từ Viện Công nghệ Massachusetts (MIT) và Bệnh viện Beth Israel:")
    add_bullet(doc, "Cơ sở dữ liệu MIT-BIH Arrhythmia Database: Gồm 48 bản ghi điện tâm đồ 2 kênh, mỗi bản ghi dài 30 phút, được số hóa ở tần số lấy mẫu chuẩn Fs = 360 Hz với độ phân giải 11-bit trên dải điện áp 10 mV. Toàn bộ các nhịp tim đã được các chuyên gia tim mạch hàng đầu chú giải nhãn từng nhịp (Annotation).", "1. ")
    add_bullet(doc, "Cơ sở dữ liệu MIT-BIH Noise Stress Test Database (NSTDB): Chứa các đoạn tạp âm thực nghiệm ghi lại từ người thật: Tạp âm trôi nền (bw), tạp âm điện cơ (ma), và tạp âm chuyển động điện cực (em). Dữ liệu này được phối trộn với tín hiệu sạch theo các tỷ số tín hiệu trên nhiễu (SNR) định trước để kiểm tra thuật toán.", "2. ")

    add_heading_2(doc, "2. Định dạng dữ liệu và kỹ thuật tiền xử lý tín hiệu rời rạc")
    add_paragraph(doc, "Quy trình tiền xử lý tín hiệu được chuẩn hóa theo các bước toán học chặt chẽ:")
    add_bullet(doc, "Phân đoạn khung (Windowing / Framing): Tín hiệu liên tục được chia thành các khung độ dài cố định N = 512 mẫu (tương đương 1.422 giây tại Fs = 360 Hz). Độ dài 512 là lũy thừa của 2 (2^9), cực kỳ lý tưởng cho phép biến đổi Wavelet DWT 4 tầng và biến đổi FFT nhanh.", "• Bước 1: ")
    add_bullet(doc, "Chuẩn hóa Z-Score: Đưa giá trị tín hiệu về phân bố chuẩn có kỳ vọng bằng 0 và phương sai bằng 1: x_norm[n] = (x[n] - mu) / sigma. Giúp mạng nơ-ron học sâu hội tụ nhanh chóng, tránh hiện tượng bão hòa hàm kích hoạt.", "• Bước 2: ")
    add_bullet(doc, "Tạo dữ liệu nhiễm tạp âm có kiểm soát (Synthetic Noisy Signal Generation): Tín hiệu sạch s[n] được trộn với tạp âm nhiễu d[n] theo công thức tỷ số SNR định trước: x[n] = s[n] + alpha * d[n], trong đó hệ số tỷ lệ alpha được tính theo công thức năng lượng: alpha = sqrt(P_signal / (P_noise * 10^(SNR/10))).", "• Bước 3: ")

    add_heading_2(doc, "3. Phân tích phổ năng lượng tín hiệu tim (Welch PSD & Periodogram)")
    add_paragraph(doc, "Mật độ phổ công suất PSD (Power Spectral Density) mô tả sự phân bố năng lượng của tín hiệu theo từng dải tần số. Nhóm sử dụng phương pháp Welch (chia tín hiệu thành các đoạn con có chồng lấp 50%, áp dụng cửa sổ Hanning rồi lấy trung bình Periodogram) để giảm phương sai ước lượng phổ:")

    # Embed figure: Welch PSD
    img_psd = os.path.join(dsp_diagrams_dir, "welch_psd_spectrum_analysis.png")
    add_figure(doc, img_psd, "Hình 3.1: Mật Độ Phổ Công Suất Welch PSD của Tín Hiệu Sạch, Nhiễm Tạp Âm và Sau Khử Nhiễu", width_in_inches=6.0)

    add_paragraph(doc, "Nhận xét kết quả phân tích phổ Welch:")
    add_bullet(doc, "Tín hiệu sạch MIT-BIH (đường xanh đậm): Năng lượng tập trung chủ yếu ở dải tần số 0.5 - 40 Hz, đỉnh cực đại ở 10 - 15 Hz (tần số đặc trưng của phức hợp QRS). Ngoài 40 Hz, năng lượng giảm sâu xuống dưới -60 dB.", "• Tín hiệu sạch: ")
    add_bullet(doc, "Tín hiệu nhiễm tạp âm (đường đỏ): Năng lượng ở vùng tần số thấp (< 0.5 Hz) tăng vọt do nhiễu trôi nền BW; vùng tần số cao (> 20 Hz) bị nâng sàn nhiễu lên 20 - 30 dB do nhiễu điện cơ MA; xuất hiện đỉnh nhọn đột biến tại đúng tần số 50 Hz do nhiễu điện lưới.", "• Tín hiệu nhiễu: ")
    add_bullet(doc, "Tín hiệu sau khử nhiễu bằng DW-CNN (đường xanh lá nét đứt): Phổ năng lượng bám sát hoàn hảo đường phổ tín hiệu gốc, đỉnh 50 Hz bị triệt tiêu hoàn toàn, sàn nhiễu cao tần được dập tắt về mức an toàn.", "• Tín hiệu sau lọc: ")

    add_heading_2(doc, "4. So sánh các chỉ số định lượng chất lượng tín hiệu y sinh")
    add_paragraph(doc, "Các chỉ số toán học dùng để đánh giá định lượng thuật toán khử nhiễu:")
    add_paragraph(doc, "1. Tỷ số Tín hiệu trên Nhiễu đầu ra (Output SNR - tính bằng dB):")
    add_paragraph(doc, "SNR_out = 10 * log10( Tong_n (s[n]^2) / Tong_n ((s[n] - y[n])^2) )")
    add_paragraph(doc, "Trong đó s[n] là tín hiệu chuẩn sạch (Ground Truth), y[n] là tín hiệu sau khi khử nhiễu.")
    add_paragraph(doc, "2. Mức Cải thiện Tỷ số SNR (SNR Improvement - Delta SNR):")
    add_paragraph(doc, "Delta_SNR = SNR_out - SNR_in")
    add_paragraph(doc, "Delta_SNR càng lớn chứng tỏ khả năng bóc tách tạp âm của thuật toán càng mạnh mẽ.")
    add_paragraph(doc, "3. Độ Biến dạng Căn bậc hai (Percentage Root-mean-square Difference - PRD, tính bằng %):")
    add_paragraph(doc, "PRD = sqrt( Tong_n ((s[n] - y[n])^2) / Tong_n (s[n]^2) ) * 100%")
    add_paragraph(doc, "Tiêu chuẩn y tế quốc tế quy định: PRD < 9.0% là chất lượng tái tạo 'Rất tốt' (Very Good); PRD < 5.0% là 'Xuất sắc' (Excellent).")
    add_paragraph(doc, "4. Sai số Toàn phương Trung bình (Root Mean Squared Error - RMSE, tính bằng mV):")
    add_paragraph(doc, "RMSE = sqrt( (1/N) * Tong_n ((s[n] - y[n])^2) )")

    add_heading_2(doc, "5. Thiết lập môi trường mô phỏng MATLAB & Python")
    add_paragraph(doc, "Nhóm đã cài đặt và cấu hình đồng bộ môi trường tính toán khoa học trên máy trạm:")
    add_bullet(doc, "Cấu hình phần cứng: CPU Intel Core i7 12 nhân, RAM 32 GB, Card đồ họa GPU NVIDIA RTX 4060 8GB VRAM hỗ trợ tăng tốc CUDA.", "• Phần cứng: ")
    add_bullet(doc, "Phần mềm MATLAB R2023b: Thiết lập các script .m kiểm tra hàm truyền biquad, tính toán trễ nhóm, vẽ quỹ đạo nghiệm số zplane, và hiển thị Scalogram bằng hàm cwt().", "• MATLAB: ")
    add_bullet(doc, "Môi trường Python 3.11: Thiết lập môi trường ảo conda 'dsp_ecg', cài đặt TensorFlow 2.15, PyWavelets 1.8, SciPy 1.17, Matplotlib 3.11.", "• Python: ")

    add_heading_2(doc, "6. Sơ đồ khối quy trình xử lý tín hiệu toàn diện (End-to-End DSP Pipeline)")
    add_paragraph(doc, "Toàn bộ chu trình xử lý số tín hiệu được mô hình hóa thành 5 giai đoạn liên hoàn:")
    add_bullet(doc, "Giai đoạn 1: Tiếp nhận dòng tín hiệu số hóa 360 Hz từ cơ sở dữ liệu PhysioNet hoặc bộ đệm ADC.", "1. Thu nhận: ")
    add_bullet(doc, "Giai đoạn 2: Tiền xử lý, chuẩn hóa biên độ Z-score và đóng gói thành tensor khung [Batch, 512, 1].", "2. Đóng khung: ")
    add_bullet(doc, "Giai đoạn 3: Thực thi mạng nơ-ron Deep Wavelet CNN, phân rã đa tần số qua Haar DWT, lọc bỏ nhiễu ở không gian tiềm ẩn và tái tạo sóng bằng Haar IDWT.", "3. Lọc thích nghi: ")
    add_bullet(doc, "Giai đoạn 4: Thuật toán Pan-Tompkins dò đỉnh R thích nghi, đo khoảng RR và tính nhịp tim BPM tức thời.", "4. Phát hiện R: ")
    add_bullet(doc, "Giai đoạn 5: Xuất tín hiệu sạch, tính toán các chỉ số chất lượng SNR/PRD và trực quan hóa thời gian thực.", "5. Đánh giá: ")

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 3", bold_prefix="")
    headers_eval_w3 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w3 = [
        ["Xử lý tệp dữ liệu PhysioNet MIT-BIH bằng WFDB", "Việt Anh", "100%"],
        ["Viết hàm phân đoạn khung 512 mẫu và chuẩn hóa Z-score", "Minh Quân", "100%"],
        ["Lập trình phân tích mật độ phổ Welch PSD", "Công Tài", "100%"],
        ["Thiết lập công thức và lập trình tính SNR, PRD, RMSE", "Anh Tú", "100%"]
    ]
    add_table(doc, headers_eval_w3, rows_eval_w3, col_widths=[3.0, 2.0, 1.8])
