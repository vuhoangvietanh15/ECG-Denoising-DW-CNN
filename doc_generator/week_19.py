# /home/vietanh/Downloads/ECG/doc_generator/week_19.py

import os
from styles import (
    add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure
)

def build_week_19(doc, diagrams_dir, results_dir, downloaded_images_dir=None):
    # =========================================================================
    # TUẦN 19
    # =========================================================================
    add_heading_1(
        doc,
        "Tuần 19: 16/02/2026 - 22/02/2026: Tối ưu hóa suy luận TinyML bằng Hợp ngữ Xtensa LX6 MAC16 và Đa nhân ESP32"
    )

    add_paragraph(doc, "Phân tích gốc rễ nút thắt 33,741.70 ms của nhân TFLM Reference C trên ESP32-D0WD-V3 (cửa sổ 256 mẫu)")
    add_paragraph(doc, "Thiết kế kernel conv_esp32_mac16 tối ưu đại số (effective_bias), đệm biên g_input_i16, đảo vòng lặp out_c và hàm IRAM -O3")
    add_paragraph(doc, "Khai thác bộ đồng xử lý Xtensa LX6 MAC16 (dot_mac16_quads dùng LDINC, LOOPNEZ, MULA.DD) rút độ trễ xuống 628.53 ms (x53.68)")
    add_paragraph(doc, "Song song hóa 2 nhân Core 0 + Core 1 FreeRTOS và chạy đồng bộ 360 Hz đạt 577.22 ms (x58.46, sai số 0.000000)")
    add_paragraph(doc, "")

    add_paragraph(doc, "Bảng phân công công việc tuần 19", bold_prefix="")
    headers_w19 = ["Công việc", "Người thực hiện", "Chú thích"]
    rows_w19 = [
        ["Hồ sơ hóa toàn bộ 31 tầng CONV_2D (52,002,816 MACs) & đo Ref C", "Việt Anh", "Xác định 33,741.70 ms (7.6 mẫu/s) chậm hơn quỹ 711.11 ms tới 47.4 lần"],
        ["Cài đặt biến đổi effective_bias, g_input_i16 và đảo vòng lặp out_c", "Việt Anh, Minh Quân", "Loại bỏ phép trừ zero-point lặp, giữ trọng số ngắn gọn trong stack SRAM"],
        ["Viết kernel hợp ngữ Xtensa MAC16 (dot_mac16_quads, IRAM_ATTR -O3)", "Việt Anh", "Xử lý 4 tích chập trên mỗi vòng LOOPNEZ; unit test 18 tổ hợp PASS 100%"],
        ["Tích hợp song song 2 nhân Core 0/Core 1 & đồng bộ live 360 Hz", "Việt Anh, Công Tài", "Đạt 577.22 ms (< 711.11 ms), Serial TX 4608 B không nghẽn"],
        ["Đo kiểm đối chứng bit-exact và tổng hợp số liệu Slide bảo vệ", "Cả nhóm", "Khớp tuyệt đối Ref C (max_diff = 0.000000), SNR -1.66 -> +9.53 dB"]
    ]
    add_table(doc, headers_w19, rows_w19, col_widths=[2.8, 1.8, 2.4])

    # =========================================================================
    # MỤC 1: BÀI TOÁN GỐC & CHẨN ĐOÁN NÚT THẮT
    # =========================================================================
    add_heading_2(doc, "1. Đặt bài toán tối ưu tại chỗ và chẩn đoán nút thắt hiệu năng")
    add_paragraph(
        doc,
        "Tại điểm chốt của Tuần 12 và Tuần 14, mô hình khử nhiễu DW-CNN sau khi cố định về cửa sổ 256 mẫu và lượng tử hóa INT8 "
        "(dw_cnn_256_int8.tflite, dung lượng 445,216 bytes) đã vượt qua bước cấp phát Tensor Arena trên bo ESP32-D0WD-V3. Cụ thể, "
        "hệ thống chỉ dùng 92,076 bytes nằm gọn trong khối DRAM liên tiếp 107 KB và chạy ra kết quả đúng. Thế nhưng phép đo bằng "
        "micros() lại cho thấy một lượt interpreter->Invoke() dùng nhân mặc định TFLM Reference C mất tới 33,741.70 ms, tức gần "
        "33.74 giây chỉ để lọc một đoạn tín hiệu dài 0.711 giây ở tần số 360 Hz."
    )
    add_paragraph(
        doc,
        "Với độ trễ hơn 33 giây, người sử dụng phải chờ quá lâu mới thấy một khung sóng trả về nên gần như không thể trình diễn "
        "đo trực tiếp. Bộ đệm thu mẫu cũng không thể gánh nổi khoảng chênh lệch 47.4 lần giữa tốc độ tính toán và tốc độ lấy mẫu. "
        "Mục tiêu của Tuần 19 là rút thời gian suy luận xuống dưới ngưỡng thời gian thực T_acq = 256 / 360 Hz = 711.11 ms trên "
        "chính bo mạch ESP32 đang cắm sẵn. Yêu cầu đi kèm là giữ nguyên kiến trúc mạng, dùng lại bộ trọng số đã huấn luyện và "
        "không làm suy giảm độ chính xác khử nhiễu."
    )

    add_heading_3(doc, "1.1. Cân nhắc 3 hướng xử lý trước khi bắt tay vào mã máy")
    add_paragraph(
        doc,
        "Trước khi quyết định viết nhân xử lý cấp thấp, nhóm đặt 3 phương án kỹ thuật lên bàn cân để so sánh về phần cứng, "
        "giấy phép thư viện, công sức sửa đổi mô hình và giá trị học thuật đối với môn Vi xử lý:"
    )

    headers_options = [
        "Tiêu chí đánh giá",
        "Hướng 1: Tối ưu MAC16 + 2 nhân trên ESP32 gốc (Đã chọn)",
        "Hướng 2: Đổi sang chip ESP32-S3 dùng thư viện ESP-NN",
        "Hướng 3: Thu hẹp số kênh/tầng rồi huấn luyện lại mô hình"
    ]
    rows_options = [
        ["Phần cứng sử dụng", "Giữ nguyên ESP32 DevKit V1 (ESP32-D0WD-V3) đã đấu nối sẵn", "Phải mua mới bo ESP32-S3 và đấu nối lại toàn bộ mạch thử", "Giữ nguyên ESP32 gốc"],
        ["Bảo toàn mô hình gốc", "Giữ 100% trọng số 399,361 tham số và tệp .tflite đã kiểm định", "Giữ nguyên mô hình nhưng đổi nền tảng chip", "Phải cắt bớt số lớp/filter và train lại trên GPU nhiều giờ"],
        ["Độ chính xác đầu ra", "Bit-exact tuyệt đối (sai số tối đa 0.000000 so với Reference C)", "Sai số nhỏ hoặc bằng 0 nhưng lệ thuộc bộ dịch vector PIE", "Suy giảm năng lực khử nhiễu SNR/RMSE ở các ca nhiễu nặng"],
        ["Tính mở & bản quyền", "TFLM Apache 2.0 + code C++/ASM tự viết hoàn toàn mở", "Thư viện ESP-NN của Espressif (Apache 2.0)", "Mã nguồn Python tự chủ"],
        ["Giá trị môn Vi xử lý", "Khai thác trực tiếp bộ nhân MAC16, IRAM, SPI Flash cache và Dual-Core FreeRTOS", "Dựa chủ yếu vào API tối ưu đóng gói sẵn theo kiến trúc LX7", "Thuần về tối ưu mô hình học sâu, ít chạm xuống phần cứng"]
    ]
    add_table(doc, headers_options, rows_options, col_widths=[1.4, 2.0, 1.9, 1.9])

    add_callout(
        doc,
        "Lý do chọn Hướng 1 (Tối ưu sâu tại chỗ bằng Xtensa LX6 MAC16 + Đa nhân)",
        "Bo ESP32-D0WD-V3 không có tập lệnh vector SIMD 128-bit (PIE) như ESP32-S3. Bù lại, nhân Xtensa LX6 mang sẵn bộ nhân "
        "tích lũy phần cứng 16x16 lên 40-bit MAC16 Option vốn không được trình biên dịch Arduino tự động dùng trong mã TFLM mặc định. "
        "Khi sắp xếp lại cách đọc bộ nhớ cho Flash cache 32 KB và chia kênh cho cả 2 nhân, hệ thống giữ trọn chất lượng khử nhiễu "
        "của DW-CNN gốc mà vẫn đạt thời gian thực ngay trên phần cứng hiện có.",
        advice_label="Điểm nhấn thuyết trình: ",
        advice="Nêu rõ ràng buộc giữ nguyên trọng số cũ và chip ESP32-D0WD-V3 làm bài toán mở đầu cho giải pháp phần mềm cấp thấp.",
        use_emoji=False
    )

    add_heading_3(doc, "1.2. Hồ sơ hóa toàn bộ 31 tầng CONV_2D của mô hình 256 mẫu (52,002,816 MACs)")
    add_paragraph(
        doc,
        "Khi kiểm tra đồ thị dw_cnn_256_int8.tflite bằng TensorFlow Lite Interpreter, mô hình tĩnh 256 mẫu có tổng cộng 31 phép "
        "CONV_2D kèm các toán tử phụ trợ QUANTIZE, RESHAPE, CONCATENATION, ADD và DEQUANTIZE. Một lượt suy luận cần thực hiện đúng "
        "52,002,816 phép nhân tích lũy (MACs). Trong số này, 51,953,664 phép tính (chiếm 99.905% khối lượng) nằm ở 30 tầng có chiều "
        "dài tích vô hướng k_cin chia hết cho 4 và số kênh đầu ra từ 16 trở lên."
    )

    img_mac_prof = os.path.join(diagrams_dir, "opt_layer_mac_profile.png")
    add_figure(
        doc,
        img_mac_prof,
        "Hình 19.1: Phân bố khối lượng tính toán 52,002,816 MACs qua 31 tầng CONV_2D của mô hình dw_cnn_256_int8.tflite",
        width_in_inches=5.8
    )

    add_paragraph(doc, "Bảng kê chi tiết toàn bộ 31 toán tử CONV_2D trích trực tiếp từ tệp dw_cnn_256_int8.tflite:")
    headers_layers = ["Tầng", "Khối trong DW-CNN", "Đầu vào (W, C)", "kw", "Đầu ra (W, C)", "k_cin", "Số MACs", "Lộ trình thực thi trong conv_esp32_mac16"]
    rows_layers = [
        ["Conv#01", "Encoder 1 (tầng 1)", "(256, 1)", "3", "(256, 64)", "3", "49,152", "C scalar tối ưu (out_c/out_w) + 2 nhân (k_cin=3 < 4)"],
        ["Conv#02", "Encoder 1 (tầng 2)", "(256, 64)", "3", "(256, 64)", "192", "3,145,728", "MAC16 ASM (48 quads/điểm) + Chia 2 nhân (32/32 ch)"],
        ["Conv#03", "Encoder 1 (tầng 3)", "(256, 64)", "3", "(256, 64)", "192", "3,145,728", "MAC16 ASM + Chia 2 nhân (6.05% tổng MAC)"],
        ["Conv#04", "Encoder 1 (tầng 4)", "(256, 64)", "3", "(256, 64)", "192", "3,145,728", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#05", "Encoder 1 (tầng 5)", "(256, 64)", "3", "(256, 64)", "192", "3,145,728", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#06", "DWT1D Pool 1 (nhánh A)", "(256, 64)", "2 (s=2)", "(128, 64)", "128", "1,048,576", "MAC16 ASM (32 quads/điểm) + Chia 2 nhân"],
        ["Conv#07", "DWT1D Pool 1 (nhánh D)", "(256, 64)", "2 (s=2)", "(128, 64)", "128", "1,048,576", "MAC16 ASM (32 quads/điểm) + Chia 2 nhân"],
        ["Conv#08", "Encoder 2 (tầng 1)", "(128, 128)", "3", "(128, 64)", "384", "3,145,728", "MAC16 ASM (96 quads/điểm) + Chia 2 nhân"],
        ["Conv#09", "Encoder 2 (tầng 2)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#10", "Encoder 2 (tầng 3)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#11", "Encoder 2 (tầng 4)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#12", "Encoder 2 (tầng 5)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#13", "DWT1D Pool 2 (nhánh A)", "(128, 64)", "2 (s=2)", "(64, 64)", "128", "524,288", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#14", "DWT1D Pool 2 (nhánh D)", "(128, 64)", "2 (s=2)", "(64, 64)", "128", "524,288", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#15", "Bottleneck (tầng 1)", "(64, 128)", "3", "(64, 64)", "384", "1,572,864", "MAC16 ASM (96 quads/điểm) + Chia 2 nhân"],
        ["Conv#16", "Bottleneck (tầng 2)", "(64, 64)", "3", "(64, 64)", "192", "786,432", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#17", "Bottleneck (tầng 3)", "(64, 64)", "3", "(64, 64)", "192", "786,432", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#18", "Bottleneck (tầng 4)", "(64, 64)", "3", "(64, 64)", "192", "786,432", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#19", "Bottleneck (tầng 5)", "(64, 64)", "3", "(64, 64)", "192", "786,432", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#20", "Bottleneck (mở rộng 128)", "(64, 64)", "3", "(64, 128)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân (64/64 ch)"],
        ["Conv#21", "IDWT1 Static (1x1 Haar)", "(64, 128)", "1", "(64, 128)", "128", "1,048,576", "MAC16 ASM (32 quads/điểm) + Chia 2 nhân"],
        ["Conv#22", "Decoder 1 (tầng 1)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#23", "Decoder 1 (tầng 2)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#24", "Decoder 1 (tầng 3)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#25", "Decoder 1 (tầng 4)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#26", "Decoder 1 (tầng 5)", "(128, 64)", "3", "(128, 64)", "192", "1,572,864", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#27", "Decoder 1 (mở rộng 128)", "(128, 64)", "3", "(128, 128)", "192", "3,145,728", "MAC16 ASM + Chia 2 nhân (64/64 ch)"],
        ["Conv#28", "IDWT2 Static (1x1 Haar)", "(128, 128)", "1", "(128, 128)", "128", "2,097,152", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#29", "Output Block (tầng 1)", "(256, 64)", "3", "(256, 64)", "192", "3,145,728", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#30", "Output Block (tầng 2)", "(256, 64)", "3", "(256, 64)", "192", "3,145,728", "MAC16 ASM + Chia 2 nhân"],
        ["Conv#31", "Output Block (Linear 1f)", "(256, 64)", "3", "(256, 1)", "192", "49,152", "MAC16 ASM + 1 nhân (oc=1 < 16)"]
    ]
    add_table(doc, headers_layers, rows_layers, col_widths=[0.7, 1.3, 0.8, 0.5, 0.8, 0.5, 0.8, 1.8])

    add_heading_3(doc, "1.3. Giải phẫu 4 nguyên nhân làm TFLM Reference C mất tới 33.74 giây")
    add_paragraph(
        doc,
        "Ở xung nhịp 240 MHz, nếu mỗi phép nhân tích lũy lý tưởng hóa ở mức 1 chu kỳ máy thì 52 triệu phép tính chỉ mất tầm 0.21 giây. "
        "Thế nhưng bản Reference C lại kéo dài hơn giới hạn đó tới hơn 150 lần. Đối chiếu mã nguồn conv.cc của TFLM với kiến trúc "
        "ESP32 chỉ ra 4 nút thắt chồng chéo lên nhau:"
    )
    add_bullet(
        doc,
        "Thứ tự vòng lặp mặc định duyệt tọa độ out_x ở ngoài và kênh out_c ở trong. Ở tầng 64 hoặc 128 kênh (như Conv#08 hay Conv#20), "
        "tập trọng số có kích thước 24 KB đến 48 KB đọc từ SPI Flash qua Data Cache 32 KB. Cách duyệt này khiến các dòng trọng số liên tục "
        "đẩy nhau ra khỏi cache theo từng điểm thời gian, buộc CPU đọc lại từ Flash ngoài."
    )
    add_bullet(
        doc,
        "Trong vòng lặp sâu nhất, Reference C luôn tính tích bằng filter_val * (input_val + input_offset). Cách viết này đẩy thêm "
        "52 triệu phép cộng offset cùng 52 triệu lượt đọc từng byte int8 và mở rộng dấu sang int32 ngay lúc chạy."
    )
    add_bullet(
        doc,
        "Hàm nhân chuẩn phải kiểm tra điều kiện biên (in_x >= 0 && in_x < input_width) trên mọi bước trượt để xử lý padding='same'. "
        "Dù phần biên lẹm chỉ nằm ở hai đầu chuỗi, toàn bộ phần thân ở giữa vẫn bị kẹp thêm câu lệnh rẽ nhánh."
    )
    add_bullet(
        doc,
        "Thư viện trong gói Arduino ESP32 được biên dịch mặc định với cờ -Os nhằm thu gọn dung lượng nhị phân. Trình biên dịch không "
        "trải vòng lặp, đặt mã thực thi trên Flash cache và hoàn toàn không gọi các lệnh chuyên dụng của khối MAC16."
    )

    add_heading_3(doc, "1.4. Bài toán SRAM Arena: lý do chốt 256 mẫu thay vì 512 mẫu")
    add_paragraph(
        doc,
        "Trước khi giải bài toán tốc độ, nhóm phải xử lý xong giới hạn bộ nhớ liên tiếp trên ESP32-D0WD-V3 (không gắn PSRAM ngoài). "
        "Tổng DRAM vật lý của ESP32 là vài trăm kilobyte nhưng bị chia làm nhiều bank không liên tục sau khi nạp driver RTOS và "
        "UART. Khi nạp tệp dw_cnn_512_int8.tflite lên bo mạch, hàm AllocateTensors() đòi một khối liên tục 114,688 bytes, trong khi "
        "khối DRAM rỗi lớn nhất tại thời điểm gọi chỉ còn 85,712 bytes (max_alloc toàn cục trước phân mảnh cũng chỉ đạt 114,676 bytes). "
        "Chênh lệch thiếu 28,976 bytes làm bộ thông dịch dừng ngay ở pha khởi tạo."
    )
    add_paragraph(
        doc,
        "Khi giảm chiều dài cửa sổ từ 512 xuống 256 mẫu, kích thước từng tensor trung gian (và đặc biệt là hai nhánh Skip Connection "
        "nối từ Encoder 1/2 sang tận Decoder) đồng loạt giảm một nửa. Nhờ đó, mức dùng thực tế của Tensor Arena giảm xuống 92,076 bytes "
        "(~90 KB). Trong setup(), firmware xin trọn khối Arena trước tiên theo công thức (max_alloc - 4096) & ~15 và nhận được khối "
        "liên tục 107 KB, rồi mới gọi ConvMac16InitRuntime() cấp phát bộ đệm làm việc g_input_i16 (36 KB) ở các vùng DRAM còn dư."
    )

    headers_mem_plan = ["Cấu hình đầu vào", "Tensor lớn nhất (Skip / DWT)", "Yêu cầu Arena thực tế", "Vùng liên tục trên chip", "Kết quả cấp phát"]
    rows_mem_plan = [
        ["512 mẫu (1, 512, 1)", "(1, 512, 64) = 32 KB/tensor", "114,688 bytes", "85,712 B khả dụng (max_alloc 114,676 B)", "THẤT BẠI (thiếu 28,976 B)"],
        ["256 mẫu (1, 256, 1)", "(1, 256, 64) = 16 KB/tensor", "92,076 bytes (~90 KB)", "109,568 bytes (107 KB)", "ĐẠT (còn dư > 17 KB trong khối)"]
    ]
    add_table(doc, headers_mem_plan, rows_mem_plan, col_widths=[1.3, 1.6, 1.3, 1.6, 1.4])

    # =========================================================================
    # MỤC 2: TỐI ƯU BỘ NHỚ & BIẾN ĐỔI TOÁN HỌC TRƯỚC HỢP NGỮ
    # =========================================================================
    add_heading_2(doc, "2. Thiết kế kiến trúc bộ nhớ & 3 tối ưu toán - hệ thống trong conv_esp32_mac16")
    add_paragraph(
        doc,
        "Viết hợp ngữ khi dữ liệu vẫn phải chờ đọc từ Flash cache sẽ không mang lại nhiều ý nghĩa vì CPU bị kẹt ở băng thông bộ nhớ. "
        "Trong tệp esp32_deployment/esp32_ecg_dwcnn/conv_esp32_mac16.cpp, nhóm tái tổ chức đường dẫn dữ liệu qua 4 bước chuẩn hóa "
        "trước khi gọi tới nhân hợp ngữ."
    )

    img_mem_cache = os.path.join(diagrams_dir, "opt_memory_cache_layout.png")
    add_figure(
        doc,
        img_mem_cache,
        "Hình 19.2: So sánh luồng truy xuất Flash Cache gây nghẽn của Reference C với bố cục SRAM + IRAM trong conv_esp32_mac16",
        width_in_inches=5.8
    )

    add_heading_3(doc, "2.1. Biến đổi đại số 'effective_bias' tại ConvFastPrepare()")
    add_paragraph(
        doc,
        "Theo chuẩn lượng tử hóa Affine INT8 của TFLite, các bộ lọc tích chập dùng lượng tử hóa đối xứng theo kênh với zero-point "
        "bằng 0. Hàm ConvFastPrepare() duyệt toàn bộ affine->zero_point để chắc chắn điều kiện all_flt_zp_zero thỏa mãn trước khi bật "
        "đường nhanh. Lúc đó, phép tính tại một vị trí đầu ra tách thành hai phần:"
    )
    add_paragraph(
        doc,
        "acc(ox, oc) = bias[oc] + Sum_{i=0}^{k_cin-1} w[oc, i] * (x_in[i] + input_offset)\n"
        "            = (bias[oc] + input_offset * Sum_{i=0}^{k_cin-1} w[oc, i]) + Sum_{i=0}^{k_cin-1} (w[oc, i] * x_in[i])\n"
        "            = effective_bias[oc] + dot_product(w[oc], x_in)"
    )
    add_paragraph(
        doc,
        "Do w[oc, i] và input_offset (= -input_zero_point) cố định hoàn toàn sau lúc nạp mô hình, phần hiệu chỉnh phía trước được "
        "cộng sẵn một lần trong ConvFastPrepare() và cất vào mảng persistent fast->effective_bias[oc]. Khi suy luận, vòng lặp bên "
        "trong chỉ cần khởi tạo bộ tích lũy bằng effective_bias[oc] rồi chạy thuần tích vô hướng trên mảng int16_t. Bước này cắt "
        "sạch 52 triệu phép cộng offset mà vẫn giữ đúng giá trị số nguyên tuyệt đối."
    )

    add_heading_3(doc, "2.2. Đệm biên và giải nén một lần (unpack_and_pad_input) vào SRAM nội bộ")
    add_paragraph(
        doc,
        "Tất cả tensor trong đồ thị 1D đều sắp theo bố cục [1, Width, Channels], nghĩa là toàn bộ k_cin = kernel_width * input_depth "
        "phần tử cần nhân cho một vị trí ox đều nằm nối tiếp sát nhau. Nhờ vậy, trước khi tính tích chập ở mỗi tầng trong ConvFastEval(), "
        "hàm unpack_and_pad_input() chỉ cần sao chép và mở rộng tensor đầu vào từ int8_t sang mảng toàn cục g_input_i16."
    )
    add_paragraph(
        doc,
        "Mảng g_input_i16 đặt trên DRAM nội bộ ESP32, căn lề 4 byte, có sức chứa kMaxUnpackedInputElems = 18,432 phần tử int16_t "
        "(tương đương 36,864 bytes). Con số này bao phủ trọn các tầng kích thước lớn như (256 + 2) * 64 = 16,512 phần tử hoặc "
        "(128 + 2) * 128 = 16,640 phần tử. Toàn bộ biên trái pad_left và biên phải pad_right được điền sẵn giá trị input_zero_point "
        "(giá trị lượng tử ứng với mức 0.0 thực), đồng thời chêm thêm 4 phần tử 0 ở đuôi cho thao tác nạp trước của lệnh LDINC."
    )
    add_bullet(doc, "Xóa bỏ 100% lệnh rẽ nhánh kiểm tra biên inside_image trong 52 triệu phép nhân nội bộ.")
    add_bullet(doc, "Chỉ ép kiểu int8 -> int16 đúng 1 lần trên mảng kích hoạt (~16,500 phần tử/tầng) thay vì ép kiểu lặp lại theo từng kênh.")
    add_bullet(doc, "Đưa toàn bộ dữ liệu đầu vào về đúng chuẩn căn lề 4 byte cho bus 32-bit của lệnh LDINC.")

    add_heading_3(doc, "2.3. Đảo trục vòng lặp (out_c ngoài, out_x trong) & Khắc phục xung đột Cache")
    add_paragraph(
        doc,
        "Hàm run_channel_range() đảo kênh đầu ra oc ra vòng lặp ngoài cùng. Mỗi khi chuyển sang một kênh oc mới, CPU chỉ phải đọc đúng "
        "một hàng trọng số flt_row dài tối đa 384 bytes (kMaxFilterElems = 512) từ Flash vào mảng cục bộ alignas(4) int16_t w_i16[kMaxFilterElems + 4] "
        "nằm ngay trên stack SRAM. Sau đó, tập trọng số ngắn gọn này nằm yên trong stack để nhân trượt liên tiếp qua toàn bộ 64 đến 256 "
        "vị trí ox. Thay vì làm tràn Data Cache 32 KB hàng trăm lần, mỗi byte trọng số chỉ đi qua SPI Flash đúng một lượt duy nhất."
    )

    add_heading_3(doc, "2.4. Cơ chế gắn kernel tùy biến an toàn (OpDataConvFast & fallback tương thích)")
    add_paragraph(
        doc,
        "Thay vì sửa trực tiếp vào thư viện TensorFlowLite_ESP32 gốc, nhóm đóng gói toàn bộ logic mới qua Register_CONV_2D_MAC16() "
        "và gắn vào resolver.AddConv2D(tflite::Register_CONV_2D_MAC16()). Trong OpDataConvFast, struct OpDataConv gốc của TFLite "
        "được đặt ngay byte 0 và khóa bằng static_assert(offsetof(OpDataConvFast, base) == 0). Nhờ vậy, nếu gặp bất kỳ cấu hình "
        "không phù hợp (ví dụ filter zero-point khác 0 hay tensor vượt quá scratch buffer), ConvFastEval() chỉ cần chuyển tiếp sang "
        "kRefConv.invoke(context, node) mà không lo sai lệch cấu trúc user_data."
    )
    add_paragraph(
        doc,
        "Hai hàm cốt lõi dot_mac16_quads() và run_channel_range() còn được gắn đồng thời IRAM_ATTR và __attribute__((optimize(\"O3\"))). "
        "Thuộc tính IRAM_ATTR đưa mã máy vòng lặp nóng vào thẳng SRAM lệnh nội bộ (.iram1), tránh hoàn toàn nguy cơ cache miss lệnh; "
        "còn optimize(\"O3\") ép GCC giữ biến cục bộ trên thanh ghi và gỡ bỏ giới hạn tối ưu của cờ -Os mặc định."
    )

    code_prep_eval = """// Trích từ conv_esp32_mac16.cpp: cấu trúc layout an toàn, effective_bias và vòng lặp đảo out_c
struct OpDataConvFast {
  OpDataConv base;          // Phải đứng ở byte 0 để fallback an toàn sang Register_CONV_2D()
  int32_t* effective_bias;
  bool can_use_fast_1d;
  int input_width, input_depth, filter_width, output_width, output_depth;
  int stride_width, pad_left, pad_right;
};
static_assert(offsetof(OpDataConvFast, base) == 0, "OpDataConv base must be at offset 0");

// Ở ConvFastPrepare(): tính trước effective_bias[oc] = bias[oc] - input_zp * sum(w)
for (int oc = 0; oc < num_channels; ++oc) {
  int32_t w_sum = 0;
  const int8_t* row = flt_data + oc * k_cin;
  for (int i = 0; i < k_cin; ++i) w_sum += static_cast<int32_t>(row[i]);
  fast->effective_bias[oc] = (bias_data ? bias_data[oc] : 0) + input_offset * w_sum;
}

// Trong run_channel_range(): chép w_i16 một lần theo từng kênh oc, trượt ox trên DRAM
for (int oc = job.ch_start; oc < job.ch_end; ++oc) {
  const int8_t* flt_row = job.filter_data + oc * k_cin;
  for (int i = 0; i < k_cin; ++i) w_i16[i] = static_cast<int16_t>(flt_row[i]);
  ...
  for (int ox = 0; ox < job.out_width; ++ox) {
    int32_t acc = use_asm ? dot_mac16_quads(w_i16, x_ptr, k_cin, bias_val) : scalar_loop(...);
    acc = MultiplyByQuantizedMultiplier(acc, mult, shift) + job.out_zp;
    *out_ptr = static_cast<int8_t>(clamp(acc, job.act_min, job.act_max));
    x_ptr += in_step; out_ptr += out_stride;
  }
}
"""
    add_code_block(doc, code_prep_eval, "Tóm lược tổ chức OpDataConvFast, precompute effective_bias và đảo vòng lặp out_c")

    add_paragraph(
        doc,
        "Một trường hợp đặc biệt cần chú ý là tầng Conv#01: vì chuỗi điện tim đầu vào chỉ có 1 kênh (input_depth = 1, kw = 3) nên "
        "độ dài vector k_cin bằng 3 (< 4). Cờ kiểm tra use_asm = ((k_cin & 3) == 0) && (k_cin >= 4) lúc này trả về false. Tuy vậy, "
        "tầng Conv#01 vẫn tận dụng trọn vẹn effective_bias, g_input_i16 đệm sẵn, vòng lặp đảo out_c và chia 2 nhân qua nhánh "
        "C scalar -O3 ngay trong run_channel_range(), nên bộ đếm vẫn thống kê đủ fast=31 và fallback=0 trên toàn mạng."
    )

    # =========================================================================
    # MỤC 3: HỢP NGỮ XTENSA LX6 MAC16 & PHÂN TÍCH TỪNG LỆNH
    # =========================================================================
    add_heading_2(doc, "3. Khai thác bộ nhân Xtensa LX6 MAC16 bằng hợp ngữ nội tuyến (628.53 ms - x53.68)")
    add_paragraph(
        doc,
        "Sau khi dọn xong rào cản Flash cache và phép trừ offset, 99.905% tổng phép tính (51,953,664 MACs từ Conv#02 tới Conv#31) "
        "quy tụ về một phép toán duy nhất: tích vô hướng của hai mảng int16_t căn lề 4 byte có số phần tử chia hết cho 4 (k_cin = 128, "
        "192 hoặc 384) cộng với init_acc 32-bit. Khối tăng tốc MAC16 trên silicon Xtensa LX6 xử lý bài toán này rất gọn."
    )

    img_mac16 = os.path.join(diagrams_dir, "opt_xtensa_mac16_pipeline.png")
    add_figure(
        doc,
        img_mac16,
        "Hình 19.3: Đường ống thực thi tập lệnh Xtensa LX6 MAC16 (nạp trước LDINC + vòng lặp 0-overhead LOOPNEZ + nhân kép 16x16)",
        width_in_inches=5.8
    )

    add_heading_3(doc, "3.1. Cơ chế phần cứng của MAC16 Option trên silicon ESP32")
    add_paragraph(
        doc,
        "Không có bộ vector SIMD 128-bit PIE như ESP32-S3, nhưng cấu hình Xtensa LX6 trên ESP32-D0WD-V3 lại tích hợp khối "
        "MAC16 Option kèm vòng lặp phần cứng LOOPNEZ. Tổ hợp phần cứng này cung cấp 4 thành phần chính:"
    )
    add_bullet(
        doc,
        "Thanh ghi cộng dồn 40-bit ghép từ ACCLO (32 bit thấp) và ACCHI (8 bit cao mở rộng dấu), đọc ghi qua cặp lệnh WSR/RSR. "
        "Với dữ liệu [-128, 127] và chiều dài vector lớn nhất 384 phần tử, trị tuyệt đối tổng cộng dồn luôn nhỏ hơn 6.3 triệu nên "
        "nằm gọn trong phần 32 bit có dấu và không bao giờ tràn 40 bit."
    )
    add_bullet(
        doc,
        "Bốn thanh ghi dữ liệu 32-bit M0, M1, M2, M3 chuyên dùng cho phép nhân 16x16. Mỗi lượt nạp word 32-bit từ SRAM sẽ mang theo "
        "hai phần tử int16_t kề nhau: phần tử chẵn nằm ở nửa thấp (.l) và phần tử lẻ nằm ở nửa cao (.h)."
    )
    add_bullet(
        doc,
        "Các lệnh kép MULA.DD.LL.LDINC và MULA.DD.HH.LDINC thực hiện song song việc nhân 16x16 cộng vào ACC đồng thời tự cộng thêm "
        "4 byte vào con trỏ địa chỉ để nạp tiếp word 32-bit mới từ RAM về thanh ghi M dự phòng."
    )
    add_bullet(
        doc,
        "Lệnh vòng lặp phần cứng LOOPNEZ giữ bộ đếm trực tiếp ở khối giải mã lệnh, tự quay về đầu vòng mà không tốn chu kỳ rẽ nhánh "
        "như cặp lệnh giảm biến và nhảy có điều kiện trong vòng for thông thường."
    )

    add_heading_3(doc, "3.2. Phân tích từng lệnh hợp ngữ trong dot_mac16_quads()")
    add_paragraph(
        doc,
        "Đoạn mã hợp ngữ nội tuyến viết trực tiếp tại các dòng 78-105 trong tệp conv_esp32_mac16.cpp:"
    )

    code_asm = """IRAM_ATTR __attribute__((always_inline, optimize("O3")))
inline int32_t dot_mac16_quads(const int16_t* w_i16, const int16_t* x_i16,
                               int n_elems, int32_t init_acc) {
  int32_t acc = init_acc;
  const int32_t hi = (init_acc < 0) ? -1 : 0;
  // LDINC cộng +4 bytes trước khi đọc word 32-bit -> lùi con trỏ đi 1 word
  const int32_t* pw = reinterpret_cast<const int32_t*>(w_i16) - 1;
  const int32_t* px = reinterpret_cast<const int32_t*>(x_i16) - 1;
  const int n_quads = n_elems >> 2;

  asm volatile(
      "wsr.acclo %[acc]\\n"
      "wsr.acchi %[hi]\\n"
      "esync\\n"
      "ldinc m0, %[pw]\\n"
      "ldinc m2, %[px]\\n"
      "loopnez %[nq], 1f\\n"
      "mula.dd.ll.ldinc m1, %[pw], m0, m2\\n"
      "mula.dd.hh.ldinc m3, %[px], m0, m2\\n"
      "mula.dd.ll.ldinc m0, %[pw], m1, m3\\n"
      "mula.dd.hh.ldinc m2, %[px], m1, m3\\n"
      "1:\\n"
      "rsr.acclo %[acc]\\n"
      : [acc] "+r"(acc), [pw] "+r"(pw), [px] "+r"(px)
      : [nq] "r"(n_quads), [hi] "r"(hi)
      : "memory");
  return acc;
}"""
    add_code_block(doc, code_asm, "Hàm dot_mac16_quads() hợp ngữ Xtensa LX6 (4 phép MAC trên 4 lệnh/vòng)")

    add_paragraph(doc, "Giải trình tác dụng của từng dòng lệnh và mẹo tránh xung đột đường ống:")
    headers_asm = ["Lệnh / Khối", "Ý nghĩa vi kiến trúc", "Chi tiết vận hành & Ràng buộc an toàn"]
    rows_asm = [
        ["pw - 1; px - 1", "Bù địa chỉ cho Pre-increment LDINC", "Lệnh LDINC thực hiện addr += 4 trước khi tải 32-bit; lùi 4 byte giúp lần LDINC đầu trỏ đúng vào w_i16[0..1]."],
        ["wsr.acclo / wsr.acchi / esync", "Nạp dấu 40-bit & đồng bộ đường ống", "Gán init_acc (effective_bias) vào ACCLO và mở rộng dấu (0 hoặc -1) lên ACCHI; esync bảo đảm giá trị ACC sẵn sàng trước lệnh MULA đầu tiên."],
        ["ldinc m0, pw; ldinc m2, px", "Nạp mồi cặp đầu tiên (0, 1)", "Đưa trước cặp (w[0], w[1]) vào m0 và (x[0], x[1]) vào m2 trước khi bước vào vòng lặp chính."],
        ["loopnez nq, 1f", "Vòng lặp 0 chu kỳ nhảy", "Xử lý n_elems / 4 nhóm; ở Conv#02..#31 có 32, 48 hoặc 96 lần lặp (mỗi lần tiêu hóa gọn 4 phần tử)."],
        ["mula.dd.ll.ldinc m1, pw, m0, m2", "Nhân phần tử chẵn & nạp tiếp w[2..3]", "Nhân m0.low * m2.low cộng vào ACC, đồng thời nạp cặp trọng số kế tiếp vào thanh ghi m1."],
        ["mula.dd.hh.ldinc m3, px, m0, m2", "Nhân phần tử lẻ & nạp tiếp x[2..3]", "Nhân m0.high * m2.high cộng vào ACC, đồng thời nạp cặp đầu vào kế tiếp vào m3."],
        ["mula.dd.ll/hh.ldinc m0/m2, m1, m3", "Đổi vai trò thanh ghi Ping-Pong", "Nhân cặp m1, m3 vừa nạp xong trong khi nạp tiếp (4, 5) về lại m0, m2 -> triệt tiêu độ trễ đọc RAM."],
        ["4 phần tử 0 ở cuối mảng", "Đệm an toàn cho lần LDINC dư cuối", "Ở vòng lặp cuối cùng, MULA vẫn đọc trước 4 byte vượt cuối mảng thật; +4 int16_t = 0 giúp truy cập nằm trong biên tuyệt đối."],
        ["rsr.acclo acc", "Trích xuất tổng 32-bit", "Lấy kết quả cuối đưa sang hàm MultiplyByQuantizedMultiplier() chuẩn TFLite để giữ khớp bit với Reference C."]
    ]
    add_table(doc, headers_asm, rows_asm, col_widths=[1.8, 1.8, 3.6])

    add_heading_3(doc, "3.3. Kết quả đo đạc bước nhảy 1-nhân: từ 33,741.70 ms xuống 628.53 ms")
    add_paragraph(
        doc,
        "Ở phép đo đối chứng chạy riêng 1 nhân (ConvMac16SetEnabled(true) và ConvMac16SetDualCore(false)) trên mẫu MIT-BIH 256 điểm "
        "trong chế độ RUN_MODE 0, thời gian suy luận tụt thẳng từ 33,741.70 ms xuống còn 628.53 ms. Tốc độ xử lý tăng từ 7.6 mẫu/giây "
        "lên 407.3 mẫu/giây, nhanh hơn 53.68 lần so với nhân gốc. So sánh trọn 256 phần tử Float32 đầu ra với Reference C cho sai số "
        "tuyệt đối lớn nhất bằng 0.000000."
    )

    add_heading_3(doc, "3.4. Chứng minh tương đương số học Bit-Exact ở khâu tái lượng tử hóa đầu ra")
    add_paragraph(
        doc,
        "Nhiều người lo ngại khi thay thế lõi nhân Reference C bằng hợp ngữ 16-bit thì sai số tích lũy sẽ làm lệch đầu ra sóng tim. "
        "Để bảo đảm sai số bằng đúng 0 (khớp hoàn toàn từng bit giữa bản tối ưu và bản gốc), phần đuôi của vòng lặp trong "
        "run_channel_range() giữ nguyên chuỗi tính toán số học nguyên 64-bit của TFLite sau khi lấy acc từ RSR.ACCLO:"
    )
    add_bullet(
        doc,
        "Đầu tiên, acc thu được từ hiệu chỉnh effective_bias + MAC16 bằng đúng tuyệt đối với tổng số nguyên 32-bit ở vòng lặp Reference C "
        "vì không có bất kỳ phép làm tròn hay tràn bit nào xảy ra trong vùng [-128, 127] x [-128, 127]."
    )
    add_bullet(
        doc,
        "Tiếp theo, gọi thẳng hàm chuẩn tflite::MultiplyByQuantizedMultiplier(acc, mult, shift) sử dụng cặp thông số "
        "per_channel_output_multiplier[oc] và per_channel_output_shift[oc] tính sẵn trong ConvFastPrepare()."
    )
    add_bullet(
        doc,
        "Cuối cùng, cộng thêm output_zero_point và kẹp giá trị vào đúng khoảng [act_min, act_max] đã mã hóa sẵn cho hàm kích hoạt ReLU "
        "(chỉ giữ ngưỡng >= output_zero_point) hoặc tuyến tính ở tầng cuối Conv#31."
    )

    code_requant = """// Chuỗi tái lượng tử hóa chuẩn xác giữ khớp bit 100% trong conv_esp32_mac16.cpp
int32_t acc = dot_mac16_quads(w_i16, x_ptr, k_cin, bias_val);
acc = MultiplyByQuantizedMultiplier(acc, mult, shift);
acc += job.out_zp;
if (acc < job.act_min) acc = job.act_min;
if (acc > job.act_max) acc = job.act_max;
*out_ptr = static_cast<int8_t>(acc);"""
    add_code_block(doc, code_requant, "Bước hậu xử lý tích lũy cố định-điểm (Fixed-point Requantization) chuẩn TFLite")

    # =========================================================================
    # MỤC 4: SONG SONG HÓA 2 NHÂN & ĐỊNH LUẬT AMDAHL
    # =========================================================================
    add_heading_2(doc, "4. Song song hóa 2 nhân FreeRTOS & Phân tích băng thông bus ESP32 (577.22 ms - x58.46)")
    add_paragraph(
        doc,
        "Mốc 628.53 ms trên 1 nhân đã vượt qua ngưỡng 711.11 ms, nhưng khoảng trống dự phòng chỉ còn lại 82.58 ms cho cả ngắt "
        "lấy mẫu 360 Hz, chuyển đổi ADC và đẩy 256 dòng tọa độ qua cổng nối tiếp. Để nới rộng biên an toàn khi chạy trực tiếp, "
        "nhóm khai thác thêm nhân Core 0 vốn đang nhàn rỗi khi tắt khối Wi-Fi/BLE."
    )

    img_waterfall = os.path.join(diagrams_dir, "opt_latency_speedup_waterfall.png")
    add_figure(
        doc,
        img_waterfall,
        "Hình 19.4: Biểu đồ thác giảm độ trễ từ Reference C (33,741.70 ms) -> MAC16 1-Core (628.53 ms) -> MAC16 2-Core (577.22 ms)",
        width_in_inches=5.8
    )

    add_heading_3(doc, "4.1. Chiến lược chia kênh theo chiều output_depth & đồng bộ không khóa")
    add_paragraph(
        doc,
        "Quan sát hình dạng một tầng tích chập đầu ra [1, out_width, out_depth], nhóm chọn cách chia việc theo chiều kênh oc "
        "thay vì chia theo chiều thời gian ox nhờ hai lợi thế rõ rệt:"
    )
    add_bullet(
        doc,
        "Hai luồng độc lập hoàn toàn: Core 0 tính nửa kênh [0, mid) và Core 1 tính nửa kênh [mid, out_depth). Cả hai chỉ đọc mảng "
        "g_input_i16 dùng chung và ghi vào các byte rời nhau trên out_data[ox * out_depth + oc]. Nhờ không bao giờ ghi đè chung ô nhớ, "
        "vòng lặp bên trong không phải khóa Mutex tốn chu kỳ."
    )
    add_bullet(
        doc,
        "Áp dụng ngưỡng kWorkerMinChannels = 16: Toàn bộ 30 tầng có số kênh đầu ra từ 16 trở lên (chiếm 99.905% số MACs) đều chia "
        "đôi cho worker conv_mac16_c0 (Core 0, stack 4 KB, mức ưu tiên 1) qua xTaskNotifyGive(g_worker_task) và chờ hoàn thành bằng "
        "xSemaphoreTake(g_worker_done_sem, portMAX_DELAY). Riêng tầng cuối Conv#31 chỉ có 1 kênh đầu ra (49,152 MACs) chạy thẳng trên "
        "Core 1 để tránh phí chuyển ngữ cảnh FreeRTOS vô ích."
    )

    add_heading_3(doc, "4.2. Vì sao bật 2 nhân chỉ giảm từ 628.53 ms xuống 577.22 ms (1.09x) thay vì giảm đôi?")
    add_paragraph(
        doc,
        "Một thắc mắc rất phổ biến khi đọc kết quả là vì sao tăng gấp đôi số nhân xử lý nhưng thời gian chỉ giảm thêm 51.31 ms "
        "(từ 628.53 ms xuống 577.22 ms, tương ứng 1.089x) mà không về tầm 314 ms. Kết quả đo phản ánh đúng 3 nút thắt phần cứng "
        "trên silicon ESP32-D0WD-V3 theo định luật Amdahl:"
    )
    add_bullet(
        doc,
        "Tranh chấp chung bus DRAM và Flash Cache: Cả PRO_CPU (Core 0) và APP_CPU (Core 1) dùng chung bộ điều khiển truy cập bộ nhớ "
        "DRAM và cùng đọc trọng số flt_row từ chung chip SPI Flash ngoài mỗi khi chuyển kênh. Ở những bước truy xuất dồn dập, hai nhân "
        "phải xếp hàng chờ lần lượt trên cùng đường bus dữ liệu."
    )
    add_bullet(
        doc,
        "Phần việc tuần tự ngoài nhân MAC16 chiếm tỷ trọng đáng kể: bước unpack_and_pad_input() phải chạy ở đầu cả 31 tầng "
        "(tổng gần 512,000 byte ép kiểu mỗi lượt Invoke). Chưa kể chuỗi toán tử QUANTIZE, DEQUANTIZE, 14 RESHAPE, 2 CONCATENATION, "
        "2 ADD và phép tính cố định-điểm 64-bit MultiplyByQuantizedMultiplier() vẫn ngốn phần thời gian không giảm theo số nhân."
    )
    add_bullet(
        doc,
        "Chi phí đánh thức FreeRTOS qua 30 tầng: Mỗi lượt suy luận có 30 lần gửi thông báo xTaskNotifyGive kết hợp Semaphore từ Core 1 "
        "sang Core 0 và đợi hội tụ. Nhờ tiết kiệm thêm 51.31 ms từ bước chạy song song, tỷ lệ sử dụng quỹ thời gian thực hạ từ 88.4% "
        "xuống còn 81.2%, nới rộng khoảng đệm an toàn lên 133.89 ms."
    )
    add_paragraph(
        doc,
        "Về câu hỏi liệu có nên bỏ hai nút QUANTIZE/DEQUANTIZE ở hai đầu mô hình để ép thẳng input/output thành int8 hay không: "
        "nút QUANTIZE đầu vào chỉ biến đổi 256 điểm và nút DEQUANTIZE đầu ra cũng chỉ xử lý 256 điểm, nên chi phí cộng lại chưa tới 1 ms "
        "trong tổng 577.22 ms. Đổi lại, giữ giao diện Float32 giúp write_model_input() và read_model_output() nhận thẳng giá trị "
        "điện áp thực từ cả sample_ecg_data.h lẫn ADC1_CH6 mà vẫn đạt mức tăng tốc x58.46."
    )

    # =========================================================================
    # MỤC 5: ĐỒNG BỘ CHẠY LIVE 360 HZ & KIỂM CHỨNG BIT-EXACT
    # =========================================================================
    add_heading_2(doc, "5. Đường ống thời gian thực hoàn chỉnh (RUN_MODE 1) & Kiểm chứng trên chip thật")
    add_paragraph(
        doc,
        "Đưa bộ suy luận 577.22 ms vào vận hành chung với mạch AD8232 trong RUN_MODE 1 đòi hỏi việc lấy mẫu 360 Hz và truyền dữ liệu "
        "qua cổng nối tiếp 115200 baud không được chặn nhịp của khung hình kế tiếp. Hình 19.5 minh họa lịch biểu chạy song song của "
        "cả hai nhân trong esp32_ecg_dwcnn.ino."
    )

    img_timeline = os.path.join(diagrams_dir, "opt_dualcore_realtime_timeline.png")
    add_figure(
        doc,
        img_timeline,
        "Hình 19.5: Lịch biểu thời gian thực 2 nhân + Double-buffer 256 mẫu + UART TX Buffer 4608 B trong RUN_MODE 1",
        width_in_inches=5.8
    )

    add_heading_3(doc, "5.1. Cơ chế chồng lấp thu mẫu (Ping-Pong) và đệm truyền UART không nghẽn")
    add_bullet(
        doc,
        "Thu mẫu ưu tiên cao trên Core 1: Timer 0 phát ngắt chu kỳ 2,778 µs gọi vTaskNotifyGiveFromISR() nằm trong IRAM để đánh thức "
        "tác vụ ecg_sampler_task (Priority 3 trên Core 1). Tác vụ này cắt ngang vòng loop() đang ở Priority 1 chỉ trong vài micro-giây "
        "để kiểm tra LO+/LO- và nạp mẫu vào adc_buffers[write_idx][], giúp tín hiệu 360 Hz không bị rớt điểm nào trong suốt lúc suy luận."
    )
    add_bullet(
        doc,
        "Mở rộng bộ đệm TX UART lên 4,608 bytes: Sau mỗi khung 711.11 ms, esp32_ecg_dwcnn.ino cần đẩy 256 cặp tọa độ Raw,Denoised "
        "(mỗi dòng khoảng 15-17 bytes, tổng gần 4 KB) về plot_ecg_serial.py ở tốc độ 115200 baud. Với TX buffer mặc định nhỏ của "
        "Arduino, hàm Serial.printf() phải đợi phần cứng phát xong byte trong ~350 ms mới chịu giải phóng buffer! Gọi sẵn lệnh "
        "Serial.setTxBufferSize(4608) ở đầu setup() giúp vòng lặp chép gọn cả 256 dòng vào hàng đợi RAM trong vài mili-giây, rồi để ngắt "
        "UART tự đẩy ngầm sang máy tính trong khi chip bước ngay sang khung kế tiếp."
    )

    add_heading_3(doc, "5.2. Nhật ký kiểm chứng đơn vị, benchmark bit-exact và chạy hai lượt nạp liên tiếp")
    add_paragraph(
        doc,
        "Để mọi thông số công bố đều có chứng cứ đo từ phần cứng thật, firmware nhúng sẵn kiểm định đơn vị run_mac16_unit_tests() "
        "chạy tự động mỗi khi bật nguồn và hàm đối chứng run_mac16_benchmark_and_verify() bật qua VERIFY_MAC16_BENCHMARK:"
    )

    code_serial_log = """[Ghi nhận thực tế từ Serial Monitor trên ESP32-D0WD-V3 @ 240 MHz]
[*] Tong Flash: 4096 KB | CPU: 240 MHz
[*] Da cap phat Tensor Arena: 109568 bytes (107 KB)
[+] AllocateTensors() OK! Arena thuc te su dung: 92076 bytes (90 KB)
[+] Unit test dot_mac16 ASM (6 kich thuoc x 3 init_acc): PASS 100%

[*] Bat dau benchmark & doi chung bit-exact...
  -> MAC16 ASM (1-Core):   628.53 ms (407.3 mau/giay | fast=31, fallback=0)
  -> MAC16 ASM (2-Core):   577.22 ms (443.5 mau/giay | fast=31, fallback=0 | diff_1v2=0.000000)
  -> Dang chay Ref C (TFLite goc) de doi chung bit-exact (~34s)...

================ KET QUA BENCHMARK & BIT-EXACT ================
  1. Ref C (TFLite goc):   33741.70 ms (7.6 mau/giay)
  2. MAC16 ASM (1-Core):     628.53 ms (407.3 mau/giay | x53.68 | max_diff=0.000000)
  3. MAC16 ASM (2-Core):     577.22 ms (443.5 mau/giay | x58.46 | max_diff=0.000000)
===============================================================

[Kiem chung do on dinh qua 2 luot nap flash lien tiep RUN_MODE 0]
  Luot 1: Thoi gian suy luan 256 mau: 577.28 ms | 443.5 mau/giay (< 711 ms -> REAL-TIME)
  Luot 2: Thoi gian suy luan 256 mau: 577.23 ms | 443.5 mau/giay (< 711 ms -> REAL-TIME)"""
    add_code_block(doc, code_serial_log, "Log kiểm định thực đo trực tiếp từ ESP32-D0WD-V3 (không qua giả lập)")

    add_paragraph(
        doc,
        "Kiểm thử đơn vị run_mac16_unit_tests() chạy tự động 18 tổ hợp ghép từ 6 kích thước vector {4, 64, 128, 192, 256, 384} với "
        "3 giá trị tích lũy khởi tạo {0, 123456, -987654}. Tất cả tổ hợp đều đã kiểm tra cả giá trị biên âm và dương cực đại "
        "(-128 * -127 và 127 * -128) và khớp 100% với vòng lặp nhân C 32-bit."
    )

    img_tflite_ver19 = os.path.abspath(os.path.join(diagrams_dir, "..", "esp32_deployment", "tflite_verification.png"))
    if os.path.exists(img_tflite_ver19):
        add_figure(
            doc,
            img_tflite_ver19,
            "Hình 19.6: Đường cong sóng ECG đầu ra (SNR -1.66 dB -> +9.53 dB) được bảo toàn 100% bit-exact sau khi tăng tốc x58.46 trên chip",
            width_in_inches=5.6
        )

    # =========================================================================
    # MỤC 6: TỔNG KẾT SO SÁNH & TƯ LIỆU DỰNG SLIDE BẢO VỆ
    # =========================================================================
    add_heading_2(doc, "6. Tổng kết đối chiếu các lần chạy & Bộ tư liệu trình bày Slide")
    add_paragraph(
        doc,
        "Bảng tổng hợp dưới đây đặt cạnh nhau toàn bộ các phiên bản từ bản 512 mẫu thất bại đến bản hoàn thiện 256 mẫu đa nhân trên "
        "ESP32-D0WD-V3, giúp đối chiếu nhanh khi đưa số liệu sang Slide bảo vệ:"
    )

    headers_final_cmp = [
        "Phiên bản / Cấu hình",
        "Đầu vào & TFLite",
        "Arena / Flash / Static RAM",
        "Độ trễ (ms)",
        "Tốc độ (mẫu/s)",
        "Tăng tốc vs Ref C",
        "Đạt Real-time (<711 ms)?"
    ]
    rows_final_cmp = [
        ["1. Bản nháp 512 mẫu", "(1, 512, 1), ~445 KB", "Lỗi AllocateTensors() (cần 114,688 B > 85,712 B)", "Không chạy được", "-", "-", "Thất bại (Tràn DRAM)"],
        ["2. 256 mẫu - Ref C mặc định", "(1, 256, 1), 445,216 B", "Arena 92,076 B / khối 107 KB", "33,741.70 ms", "7.6 mẫu/s", "x1.00 (Chuẩn)", "Chưa đạt (Chậm 47.4 lần)"],
        ["3. 256 mẫu - MAC16 (1-Core)", "(1, 256, 1), 445,216 B", "Arena 92,076 B + g_input_i16 36 KB", "628.53 ms", "407.3 mẫu/s", "x53.68 (diff=0.00)", "Đạt (88.4% quỹ, dư 82.6 ms)"],
        ["4. 256 mẫu - MAC16 (2-Core)", "(1, 256, 1), 445,216 B", "Flash 803,941-813,397 B | Static 22-24 KB", "577.22 ms", "443.5 mẫu/s", "x58.46 (diff=0.00)", "Đạt tốt (81.2% quỹ, dư 133.9 ms)"]
    ]
    add_table(doc, headers_final_cmp, rows_final_cmp, col_widths=[1.2, 1.0, 1.3, 0.8, 0.8, 0.9, 1.2])

    add_heading_3(doc, "6.1. Gợi ý bố cục 4 Slide tóm tắt cho phần tối ưu hiệu năng")
    add_paragraph(
        doc,
        "Nội dung Tuần 19 có thể chia thành 4 slide liên hoàn để người nghe nắm được ngay từ bài toán thực tế tới kết quả cuối:"
    )

    headers_slides = ["Thứ tự Slide đề xuất", "Tiêu đề & Thông điệp cốt lõi", "Biểu đồ / Số liệu nên đưa vào Slide"]
    rows_slides = [
        ["Slide 1: Bài toán Nút thắt & Lựa chọn Hướng đi",
         "512 mẫu tràn bank DRAM (thiếu 28,976 B) -> chốt 256 mẫu (92,076 B Arena); Ref C chạy 33,741.70 ms chậm gấp 47.4 lần quỹ 711.11 ms; chọn tối ưu tại chỗ giữ nguyên weight & chip cũ.",
         "Bảng so sánh 3 hướng + Hình 19.1 (31 tầng CONV_2D, 52.0M MACs)."],
        ["Slide 2: Giải quyết Nút thắt Bộ nhớ & Đại số",
         "Gom input_zp * sum(w) vào effective_bias; đệm trước g_input_i16 vào SRAM; đảo out_c ra ngoài để trọng số trên Flash Cache chỉ đọc 1 lần.",
         "Hình 19.2 (Flash Cache vs SRAM) + công thức rút gọn effective_bias."],
        ["Slide 3: Hợp ngữ Xtensa LX6 MAC16 (x53.68)",
         "Khai thác bộ nhân 16x16->40-bit nội lõi (wsr/rsr.acclo, ldinc nạp trước 2 phần tử, loopnez 0-overhead, 4 lệnh mula.dd.ll/hh.ldinc giữ pipeline kín 100%, IRAM -O3).",
         "Hình 19.3 (Pipeline MAC16) + đoạn ASM 9 dòng + kết quả 628.53 ms (max_diff = 0.000000)."],
        ["Slide 4: Song song 2 nhân & Tổng kết Real-time",
         "Chia đôi kênh (out_depth >= 16) cho Core 0 + Core 1 giảm xuống 577.22 ms (x58.46), dư 133.9 ms; giải thích bus/hạ tầng khiến 2 nhân đạt 1.09x; chạy live 360 Hz + TX 4608 B.",
         "Hình 19.4 (Thác tốc độ), Hình 19.5 (Lịch biểu 2 nhân), Hình 19.6 (SNR -1.66 -> +9.53 dB) & Bảng tổng kết 4 phiên bản."]
    ]
    add_table(doc, headers_slides, rows_slides, col_widths=[1.4, 3.0, 2.8])

    add_heading_3(doc, "6.2. Chuẩn bị các câu hỏi phản biện thường gặp khi trình bày Slide")
    add_paragraph(
        doc,
        "Bảng tổng hợp dưới đây chắt lọc 6 câu hỏi kỹ thuật thường được hỏi nhất khi thuyết trình tối ưu hóa nhúng TinyML kèm hướng trả lời ngắn gọn đúng số liệu thực tế:"
    )

    headers_qa = ["Câu hỏi phản biện dự kiến", "Trả lời ngắn gọn chuẩn số liệu thực đo"]
    rows_qa = [
        ["1. Vì sao không chạy cửa sổ 512 mẫu như báo cáo ban đầu?",
         "Bản 512 mẫu yêu cầu 114,688 B liên tục trong AllocateTensors(), nhưng sau khi khởi tạo khung ESP32 không PSRAM chỉ còn trống liên tục 85,712 B (max_alloc 114,676 B), bị thiếu 28,976 B. Bản 256 mẫu dùng 92,076 B nên vừa khít khối 107 KB."],
        ["2. Vì sao không dùng thư viện ESP-NN như trong hướng dẫn ESP32-S3?",
         "ESP-NN khai thác tối đa tập lệnh vector PIE 128-bit chỉ có trên ESP32-S3 (Xtensa LX7). Bo đang dùng là ESP32-D0WD-V3 (Xtensa LX6) không có tập lệnh PIE này nên tự viết nhân MAC16 vừa chạy thẳng trên mạch cũ vừa giữ mở hoàn toàn mã nguồn."],
        ["3. Hợp ngữ MAC16 có làm sai lệch trọng số hay độ chính xác khử nhiễu không?",
         "Không hề sai lệch: tổng tích lũy MAC16 (với 384 phần tử INT8 x INT8) hoàn toàn không tràn thanh ghi 32-bit, phần tái lượng tử hóa MultiplyByQuantizedMultiplier dùng lại đúng công thức 64-bit của TFLite nên max_diff đo trên chip bằng 0.000000."],
        ["4. Vì sao mở 2 nhân chỉ giảm từ 628.53 ms xuống 577.22 ms (~1.09 lần)?",
         "Do hai nhân dùng chung bus DRAM/Flash Cache ngoài khi chuyển kênh, lại còn phần việc tuần tự ở hàm unpack_and_pad_input(), các toán tử QUANTIZE/RESHAPE/ADD, phép tính fixed-point 64-bit và 30 lần chuyển ngữ cảnh FreeRTOS mỗi lượt Invoke()."],
        ["5. Hàm IDWT động trong nghiên cứu cũ có gây lỗi khi xuất sang TFLite không?",
         "Có, vì tf.shape và tf.stack sinh toán tử shape động không phù hợp bộ lập lịch tĩnh TFLM. Nhóm đã chuyển IDWT1D_UpSampling sang Conv1D 1x1 ma trận trực giao Haar không huấn luyện kết hợp tf.reshape cố định ở Float32 rồi mới lượng tử hóa INT8."],
        ["6. Ở chế độ đo live 360 Hz qua USB, vì sao phải tăng Serial TX Buffer lên 4608 B?",
         "Một khung 256 điểm truyền 256 dòng tọa độ dài tầm 4 KB. Buffer UART mặc định nhỏ làm Serial.printf() chặn vòng lặp suy luận chờ phát ở 115200 baud; mở TX buffer lên 4608 B giúp chép nhanh toàn bộ khung vào hàng đợi RAM để ngắt UART đẩy ngầm ở nền."]
    ]
    add_table(doc, headers_qa, rows_qa, col_widths=[2.2, 5.0])

    # Table of completion matching template
    add_paragraph(doc, "Bảng phân công công việc tuần 19", bold_prefix="")
    headers_eval_w19 = ["Công việc", "Người thực hiện", "Hoàn thành"]
    rows_eval_w19 = [
        ["Hồ sơ hóa toàn bộ 31 tầng CONV_2D (52,002,816 MACs) & đo Ref C", "Việt Anh", "100%"],
        ["Cài đặt biến đổi effective_bias, g_input_i16 và đảo vòng lặp out_c", "Việt Anh, Minh Quân", "100%"],
        ["Viết kernel hợp ngữ Xtensa MAC16 (dot_mac16_quads, IRAM_ATTR -O3)", "Việt Anh", "100%"],
        ["Tích hợp song song 2 nhân Core 0/Core 1 & đồng bộ live 360 Hz", "Việt Anh, Công Tài", "100%"],
        ["Đo kiểm đối chứng bit-exact và tổng hợp số liệu Slide bảo vệ", "Cả nhóm", "100%"]
    ]
    add_table(doc, headers_eval_w19, rows_eval_w19, col_widths=[3.0, 2.0, 1.8])
