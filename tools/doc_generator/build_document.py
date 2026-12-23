# /home/vietanh/Downloads/ECG/doc_generator/build_document.py

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from styles import (
    init_document, add_heading_1, add_heading_2, add_heading_3,
    add_paragraph, add_bullet, add_table, add_callout,
    add_code_block, add_figure,
    COLOR_PRIMARY_NAVY, COLOR_SECONDARY_SLATE, COLOR_DARK_RED, COLOR_BLACK
)

from week_01_to_03 import build_weeks_01_to_03
from week_04_to_06 import build_weeks_04_to_06
from week_07_to_09 import build_weeks_07_to_09
from week_10_to_12 import build_weeks_10_to_12
from week_13_to_15 import build_weeks_13_to_15
from week_16_to_18 import build_weeks_16_to_18
from week_19 import build_week_19
from appendix import build_appendices

def build_cover_page(doc):
    # Title 1 matching template
    p1 = doc.add_paragraph(style='Title')
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(4)
    r1 = p1.add_run("Nhật kí Kĩ thuật\nThiết bị đo, giám sát và khử nhiễu tín hiệu điện tâm đồ (ECG) ứng dụng mạng nơ-ron Deep Wavelet CNN (DW-CNN) trên vi điều khiển ESP32 (TinyML)")
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(22)
    r1.font.bold = True
    r1.font.color.rgb = COLOR_BLACK

    # Title 2 matching template
    p2 = doc.add_paragraph(style='Title')
    p2.paragraph_format.space_before = Pt(4)
    p2.paragraph_format.space_after = Pt(14)
    r2 = p2.add_run("Bài tập lớn Kĩ thuật Vi xử lí")
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(18)
    r2.font.bold = True
    r2.font.color.rgb = COLOR_BLACK

    # Meta paragraphs matching template
    p_m1 = doc.add_paragraph()
    p_m1.paragraph_format.space_after = Pt(2)
    r_m1 = p_m1.add_run("Mã lớp: 161534\t\t\tNhóm: 1")
    r_m1.font.name = 'Times New Roman'
    r_m1.font.size = Pt(12)

    p_m2 = doc.add_paragraph()
    p_m2.paragraph_format.space_after = Pt(2)
    r_m2 = p_m2.add_run("Lớp: Tài năng Điện tử - Viễn thông K68\t\tKhoa: Điện tử - Viễn thông")
    r_m2.font.name = 'Times New Roman'
    r_m2.font.size = Pt(12)

    p_m3 = doc.add_paragraph()
    p_m3.paragraph_format.space_after = Pt(2)
    r_m3 = p_m3.add_run("Giảng viên hướng dẫn: TS. Hàn Huy Dũng")
    r_m3.font.name = 'Times New Roman'
    r_m3.font.size = Pt(12)

    p_m4 = doc.add_paragraph()
    p_m4.paragraph_format.space_after = Pt(10)
    r_m4 = p_m4.add_run("Thời gian thực hiện: 06/10/2025 đến 15/02/2026")
    r_m4.font.name = 'Times New Roman'
    r_m4.font.size = Pt(12)

    # Table 0: 4 students matching template Table 0
    headers_team = ["Sinh viên", "MSSV"]
    rows_team = [
        ["Nguyễn Việt Anh", "20233260"],
        ["Lương Minh Quân", "20233594"],
        ["Nguyễn Công Tài", "20233627"],
        ["Phùng Anh Tú", "20233692"]
    ]
    add_table(doc, headers_team, rows_team, col_widths=[3.5, 2.5])

def build_executive_summary(doc, diagrams_dir):
    add_heading_1(doc, "TỔNG QUAN ĐỒ ÁN VÀ LỜI NÓI ĐẦU")
    add_paragraph(doc, "Tài liệu 'Nhật kí Kĩ thuật' (Engineering Notebook) này ghi lại toàn bộ lộ trình nghiên cứu, thiết kế, triển khai phần cứng, tối ưu hóa thuật toán và thực nghiệm lâm sàng của Đồ án Bài tập lớn môn Kĩ thuật Vi Xử Lý trong suốt 18 tuần của học kỳ 2025.1. Đề tài tập trung vào việc giải quyết một bài toán cấp thiết trong kỹ thuật y sinh hiện đại: Thu nhận và khử sạch các loại tạp âm sinh học thực tế (nhiễu trôi nền, nhiễu điện cơ, nhiễu chuyển động điện cực) trên tín hiệu điện tâm đồ (ECG) thời gian thực bằng việc ứng dụng mô hình học sâu Deep Wavelet CNN (DW-CNN) được tối ưu hóa lượng tử INT8 và nhúng trực tiếp xuống vi điều khiển ESP32 (TinyML).")
    
    add_heading_2(doc, "1. Bối cảnh Kỹ thuật và Tầm nhìn Đồ án")
    add_paragraph(doc, "Trong kỷ nguyên bùng nổ của thiết bị y tế cá nhân thông minh (IoMT - Internet of Medical Things), việc theo dõi liên tục điện tâm đồ tại nhà đóng vai trò sống còn trong việc phát hiện sớm các cơn nhồi máu cơ tim, rung nhĩ và đột tử tim. Tuy nhiên, rào cản lớn nhất của các thiết bị đeo di động là chất lượng tín hiệu cực kỳ kém do cử động hàng ngày của người bệnh gây ra các loại tạp âm phức tạp. Các bộ lọc số cổ điển (IIR/FIR) hoặc làm méo dạng sườn dốc QRS, hoặc bất lực trước nhiễu chuyển động điện cực do dải tần số trùng khớp.")
    add_paragraph(doc, "Môn học Kĩ thuật Vi Xử Lý trang bị cho sinh viên nền tảng vững chắc về kiến trúc máy tính, tổ chức bộ nhớ, hoạt động của các thanh ghi và ngoại vi định thời, truyền thông. Đồ án này là sự kết hợp hoàn hảo giữa lý thuyết vi xử lý kinh điển và công nghệ Trí tuệ nhân tạo biên (Edge AI) hiện đại nhất: chứng minh rằng một vi điều khiển giá rẻ như ESP32 hoàn toàn có thể thực thi các mạng nơ-ron học sâu phức tạp nếu người kỹ sư nắm vững bản chất kiến trúc phần cứng và kỹ thuật nén lượng tử hóa.")

    add_heading_2(doc, "2. Sơ đồ Cấu trúc Toàn diện của Hệ thống Đo và Khử nhiễu ECG")
    add_paragraph(doc, "Hệ thống được thiết kế dạng module khép kín từ khâu tiếp nhận sinh học đến hiển thị và cảnh báo:")
    add_bullet(doc, "Khối Cảm biến Analog Front-End (AD8232): Tiếp nhận tín hiệu vi sai từ 3 điện cực dán trên ngực (Đạo trình II), khuếch đại độ lợi Gain = 1100, lọc dải thông 0.5 - 40 Hz, tích hợp mạch Right Leg Drive (RLD) triệt nhiễu 50Hz và mạch so sánh phát hiện tuột điện cực Leads-off (LO+/LO-).", "1. Tầng Analog: ")
    add_bullet(doc, "Khối Số hóa và Định thời Vi xử lý: Sử dụng kênh ADC1_CH6 (GPIO34) của ESP32 kết hợp Hardware Timer 0 ngắt định thời chính xác 360 Hz (chu kỳ 2778 µs), ghi mẫu liên tục vào bộ đệm kép Double Ping-Pong Buffer 512 mẫu không độ trễ.", "2. Tầng Thu thập: ")
    add_bullet(doc, "Khối Trí tuệ Nhân tạo Nhúng (TinyML DW-CNN INT8): Mô hình học sâu 1D Encoder-Decoder tích hợp biến đổi Wavelet Haar trực giao (DWT1D_Pooling & IDWT1D_UpSampling) kết hợp Skip Connections. Mô hình được lượng tử hóa INT8 sau huấn luyện (PTQ), kích thước nén chỉ 445 KB, vận hành hoàn hảo trong 180 KB SRAM Tensor Arena, thời gian suy luận chỉ 412 ms trên xung nhịp 240 MHz.", "3. Tầng AI Biên: ")
    add_bullet(doc, "Khối Giao diện Người dùng và Cảnh báo: Màn hình OLED 0.96 inch SSD1306 giao tiếp I2C tốc độ 400 kHz hiển thị dạng sóng mịn 30 FPS và chỉ số nhịp tim BPM được tính toán qua thuật toán đỉnh R thích nghi; còi chip Piezo Buzzer phát tiếng bíp nhịp tim và báo động nguy hiểm.", "4. Tầng Giao tiếp: ")
    add_bullet(doc, "Hệ điều hành Thời gian thực FreeRTOS: Điều phối đa nhiệm trên 2 lõi đối xứng: Core 0 lấy mẫu phần cứng tốc độ cao, Core 1 chạy suy luận nơ-ron và giao tiếp người dùng, đồng bộ hóa bằng Semaphore và Mutex.", "5. Tầng Điều hành: ")
    add_bullet(doc, "Khối Nguồn Di động: Pin Li-Po 3.7V 1200 mAh tích hợp mạch sạc bảo vệ TP4056 + DW01A và IC LDO AMS1117-3.3V, đảm bảo thời lượng hoạt động liên tục hơn 11.6 giờ.", "6. Tầng Nguồn: ")

    add_callout(doc, "Quy chuẩn Biên soạn Nhật ký Kỹ thuật 18 Tuần",
                "Toàn bộ 18 tuần tiếp theo được trình bày chi tiết theo đúng cấu trúc tiêu chuẩn của một tài liệu kỹ thuật công nghiệp: Bảng mục tiêu tuần -> Bảng phân công công việc chi tiết -> Nội dung triển khai kỹ thuật chuyên sâu (có sơ đồ, hình ảnh thực nghiệm, công thức toán học, thanh ghi phần cứng và mã nguồn minh họa có chú thích) -> Nhật ký sự cố và gỡ lỗi (Debugging Log) -> Bảng nghiệm thu đánh giá hoàn thành tuần -> Định hướng tuần tiếp theo.",
                "Tài liệu được biên soạn với văn phong sư phạm chặt chẽ, tận tâm của người thầy giáo truyền nghề, giúp người đọc từ trình độ cơ bản cũng có thể thấu hiểu bản chất kỹ thuật từ gốc rễ.")

def main():
    print("==========================================================")
    print("  CHƯƠNG TRÌNH KHỞI TẠO TÀI LIỆU NHẬT KÝ KỸ THUẬT 19 TUẦN  ")
    print("==========================================================")
    
    repo_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    diagrams_dir = os.path.join(repo_root, "tools", "assets", "generated_diagrams")
    downloaded_images_dir = os.path.join(repo_root, "tools", "assets", "downloaded_images")
    results_dir = os.path.join(repo_root, "training", "results")
    output_docx = os.path.join(repo_root, "docs", "reports", "Nhat_ki_Ki_thuat_Thiet_bi_Do_va_Khu_nhieu_ECG_ESP32_TinyML.docx")
    
    print("[*] Khoi tao document voi phong cach Academic Navy & HUST Standard...")
    doc = init_document()
    
    print("[*] Dang tao Trang bia (Cover Page) va Danh sach thanh vien...")
    build_cover_page(doc)
    
    print("[*] Dang tong hop Tuan 1 den Tuan 3...")
    build_weeks_01_to_03(doc, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 4 den Tuan 6...")
    build_weeks_04_to_06(doc, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 7 den Tuan 9 (kem 12 bieu do thuc nghiem)...")
    build_weeks_07_to_09(doc, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 10 den Tuan 12...")
    build_weeks_10_to_12(doc, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 13 den Tuan 15...")
    build_weeks_13_to_15(doc, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 16 den Tuan 18...")
    build_weeks_16_to_18(doc, diagrams_dir, results_dir, downloaded_images_dir)
    print("[*] Dang tong hop Tuan 19 (Toi uu hoa TinyML MAC16 & Da nhan)...")
    build_week_19(doc, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop cac Phu luc chuyen sau A, B, C, D, E...")
    build_appendices(doc, diagrams_dir, results_dir)
    
    print(f"[*] Dang luu file xuat ra: {output_docx} ...")
    doc.save(output_docx)
    print(" -> LUU FILE DOCX THANH CONG!")
    
    file_size_mb = os.path.getsize(output_docx) / (1024.0 * 1024.0)
    print(f"[*] Kich thuoc file DOCX: {file_size_mb:.2f} MB")
    
    doc_verify = docx.Document(output_docx)
    total_paras = len(doc_verify.paragraphs)
    total_tables = len(doc_verify.tables)
    total_words = sum(len(p.text.split()) for p in doc_verify.paragraphs)
    for t in doc_verify.tables:
        for r in t.rows:
            for c in r.cells:
                total_words += len(c.text.split())
                
    print(f"[*] Tong so Paragraphs: {total_paras}")
    print(f"[*] Tong so Tables: {total_tables}")
    print(f"[*] Tong so Tu (Words): {total_words}")
    print("==========================================================")

if __name__ == "__main__":
    main()
