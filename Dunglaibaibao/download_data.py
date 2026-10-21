# download_data.py
# Script tải tự động toàn bộ dataset từ PhysioNet về đúng cấu trúc thư mục của dự án

import os
import wfdb

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MITDB_DIR = os.path.join(ROOT_DIR, "data", "raw", "MITDB")
NSTDB_DIR = os.path.join(ROOT_DIR, "data", "raw", "NSTDB")

os.makedirs(MITDB_DIR, exist_ok=True)
os.makedirs(NSTDB_DIR, exist_ok=True)

CLEAN_RECORDS = ['103', '105', '111', '116', '122', '205', '213', '219', '223', '230']
NOISE_RECORDS = ['bw', 'em', 'ma']

print("==========================================================")
print("[1/2] Đang tải 10 bản ghi ECG sạch từ MIT-BIH Arrhythmia Database...")
print(f"      Đích đến: {MITDB_DIR}")
print("==========================================================")
wfdb.dl_database('mitdb', MITDB_DIR, records=CLEAN_RECORDS)

print("\n==========================================================")
print("[2/2] Đang tải 3 loại nhiễu thực tế từ MIT-BIH NSTDB (bw, em, ma)...")
print(f"      Đích đến: {NSTDB_DIR}")
print("==========================================================")
wfdb.dl_database('nstdb', NSTDB_DIR, records=NOISE_RECORDS)

print("\n==========================================================")
print(">>> TẢI DATASET THÀNH CÔNG!")
print("==========================================================")
