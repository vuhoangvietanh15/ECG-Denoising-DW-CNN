# /home/vietanh/Downloads/ECG/dsp_generator/build_dsp_document.py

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

from dsp_week_01_to_03 import build_dsp_weeks_01_to_03
from dsp_week_04_to_06 import build_dsp_weeks_04_to_06
from dsp_week_07_to_09 import build_dsp_weeks_07_to_09
from dsp_week_10_to_12 import build_dsp_weeks_10_to_12
from dsp_week_13_to_15 import build_dsp_weeks_13_to_15
from dsp_week_16_to_18 import build_dsp_weeks_16_to_18
from dsp_appendix import build_dsp_appendices

def build_cover_page(doc):
    # Title 1 matching template
    p1 = doc.add_paragraph(style='Title')
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(4)
    r1 = p1.add_run("Nhật kí Kĩ thuật\nNghiên cứu, Thiết kế và Đánh giá Thuật toán Khử nhiễu Tín hiệu Điện tâm đồ (ECG) ứng dụng Biến đổi Wavelet và Mạng Nơ-ron Deep Wavelet CNN (DW-CNN) trên Môi trường MATLAB & Python")
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(22)
    r1.font.bold = True
    r1.font.color.rgb = COLOR_BLACK

    # Title 2 matching template
    p2 = doc.add_paragraph(style='Title')
    p2.paragraph_format.space_before = Pt(4)
    p2.paragraph_format.space_after = Pt(14)
    r2 = p2.add_run("Bài tập lớn môn Xử lý Tín hiệu Số (Digital Signal Processing)")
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

def main():
    print("==========================================================")
    print("  CHƯƠNG TRÌNH KHỞI TẠO BÁO CÁO DSP 18 TUẦN (MATLAB/PYTHON) ")
    print("==========================================================")
    
    repo_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    dsp_diagrams_dir = os.path.join(repo_root, "tools", "assets", "dsp_diagrams")
    diagrams_dir = os.path.join(repo_root, "tools", "assets", "generated_diagrams")
    downloaded_images_dir = os.path.join(repo_root, "tools", "assets", "downloaded_images")
    results_dir = os.path.join(repo_root, "training", "results")
    output_docx = os.path.join(repo_root, "docs", "reports", "Nhat_ki_Ki_thuat_Loc_nhieu_ECG_Xu_ly_tin_hieu_so_DSP_MATLAB.docx")
    
    print("[*] Khoi tao document voi phong cach Academic Navy & HUST Standard...")
    doc = init_document()
    
    print("[*] Dang tao Trang bia (Cover Page) va Danh sach thanh vien...")
    build_cover_page(doc)
    
    print("[*] Dang tong hop Tuan 1 den Tuan 3 (Co so du lieu, tien xu ly, Welch PSD)...")
    build_dsp_weeks_01_to_03(doc, dsp_diagrams_dir, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 4 den Tuan 6 (So sanh FT/STFT/Wavelet, Bo loc co dien, DWT 4 tang)...")
    build_dsp_weeks_04_to_06(doc, dsp_diagrams_dir, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 7 den Tuan 9 (Kien truc DW-CNN, 12 do thi SNR 0/1.25/5dB, Bang doi chuan)...")
    build_dsp_weeks_07_to_09(doc, dsp_diagrams_dir, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 10 den Tuan 12 (Pan-Tompkins, Do doc Slew Rate, Luong tu hoa SQNR)...")
    build_dsp_weeks_10_to_12(doc, dsp_diagrams_dir, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 13 den Tuan 15 (Dem Overlap-Save, Profiling MACs, Giao dien Da mien)...")
    build_dsp_weeks_13_to_15(doc, dsp_diagrams_dir, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop Tuan 16 den Tuan 18 (State Machine, Do thuc te tren nguoi, 8 TestCases, Danh gia)...")
    build_dsp_weeks_16_to_18(doc, dsp_diagrams_dir, diagrams_dir, results_dir, downloaded_images_dir)
    
    print("[*] Dang tong hop cac Phu luc chuyen sau DSP A, B, C, D (Code MATLAB, Python, So tay)...")
    build_dsp_appendices(doc, dsp_diagrams_dir, diagrams_dir, results_dir)
    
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
