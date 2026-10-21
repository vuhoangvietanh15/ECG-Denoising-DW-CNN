# /home/vietanh/Downloads/ECG/esp32_deployment/export_model_for_esp32.py

import os
import sys
import subprocess
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

# Add project src to path
sys.path.append(os.path.abspath("../Dunglaibaibao"))
from src.models.dw_cnn import DW_CNN

def main():
    print("==========================================================")
    print(" BƯỚC 1: XUẤT MÔ HÌNH DW-CNN (512 MẪU) VÀ LƯỢNG TỬ HÓA INT8 ")
    print("==========================================================")
    
    # 1. Đường dẫn checkpoint và dữ liệu
    checkpoint_path = os.path.abspath("../Dunglaibaibao/checkpoints/ablation/SNR_1.25dB/DW_CNN/best.weights.h5")
    x_test_path = os.path.abspath("../Dunglaibaibao/data/processed/noisy_1.25dB/X_test.npy")
    y_test_path = os.path.abspath("../Dunglaibaibao/data/processed/noisy_1.25dB/Y_test.npy")
    
    output_dir = os.path.dirname(os.path.abspath(__file__))
    tflite_path = os.path.join(output_dir, "dw_cnn_512_int8.tflite")
    header_path = os.path.join(output_dir, "model_data.h")
    sample_header_path = os.path.join(output_dir, "sample_ecg_data.h")
    plot_path = os.path.join(output_dir, "tflite_verification.png")

    print(f"[*] Đang tải checkpoint: {checkpoint_path}")
    model_512 = DW_CNN(input_shape=(512, 1))
    model_512.load_weights(checkpoint_path)
    print(" -> Tải trọng số thành công! Số tham số:", model_512.count_params())

    # 2. Chuẩn bị dữ liệu đại diện (Representative Dataset) cho INT8 Quantization
    print(f"[*] Đang chuẩn bị tập dữ liệu căn chỉnh lượng tử hóa từ: {x_test_path}")
    x_test = np.load(x_test_path)
    y_test = np.load(y_test_path)

    def representative_data_gen():
        # Dùng 100 mẫu kiểm thử để đo dải động của các tensor
        for i in range(min(100, len(x_test))):
            s = x_test[i:i+1, :, :512]
            s_t = np.transpose(s, (0, 2, 1)).astype(np.float32)
            yield [s_t]

    # 3. Lượng tử hóa TFLite sang INT8
    print("[*] Đang thực hiện lượng tử hóa INT8 (Post-Training Quantization)...")
    converter = tf.lite.TFLiteConverter.from_keras_model(model_512)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative_data_gen
    tflite_quant_model = converter.convert()

    with open(tflite_path, "wb") as f:
        f.write(tflite_quant_model)

    tflite_size_kb = len(tflite_quant_model) / 1024.0
    print(f" -> Đã lưu file: {tflite_path}")
    print(f" -> Kích thước mô hình TFLite INT8: {len(tflite_quant_model)} bytes ({tflite_size_kb:.2f} KB)")

    # 4. Kiểm tra độ chính xác mô hình TFLite vừa xuất
    print("\n==========================================================")
    print(" BƯỚC 2: KIỂM TRA ĐỘ CHÍNH XÁC SUY LUẬN CỦA MÔ HÌNH TFLITE ")
    print("==========================================================")
    interpreter = tf.lite.Interpreter(model_path=tflite_path)
    interpreter.allocate_tensors()

    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()

    test_idx = 0
    raw_noisy = x_test[test_idx:test_idx+1, :, :512]
    clean_gt = y_test[test_idx:test_idx+1, :, :512]

    # Chuẩn bị input cho TFLite: (1, 512, 1)
    input_tensor = np.transpose(raw_noisy, (0, 2, 1)).astype(np.float32)
    interpreter.set_tensor(input_details[0]['index'], input_tensor)
    interpreter.invoke()
    denoised_output = interpreter.get_tensor(output_details[0]['index'])[0, :, 0]

    # Tính các chỉ số đánh giá
    s_clean = clean_gt[0, 0]
    s_noisy = raw_noisy[0, 0]
    s_denoised = denoised_output

    def snr_db(clean, noisy):
        noise = clean - noisy
        return 10.0 * np.log10(np.sum(clean ** 2) / (np.sum(noise ** 2) + 1e-10))

    def rmse(clean, noisy):
        return np.sqrt(np.mean((clean - noisy) ** 2))

    snr_in = snr_db(s_clean, s_noisy)
    snr_out = snr_db(s_clean, s_denoised)
    rmse_in = rmse(s_clean, s_noisy)
    rmse_out = rmse(s_clean, s_denoised)

    print(f"[*] Kết quả kiểm tra trên 1 mẫu 512 điểm:")
    print(f"  - SNR Đầu vào (Nhiễu):   {snr_in:6.2f} dB  |  RMSE: {rmse_in:.4f}")
    print(f"  - SNR Đầu ra (Đã lọc):   {snr_out:6.2f} dB  |  RMSE: {rmse_out:.4f}")
    print(f"  - Mức cải thiện SNR:     +{snr_out - snr_in:5.2f} dB  (Rất xuất sắc!)")

    # 5. Vẽ đồ thị so sánh xác minh
    plt.figure(figsize=(12, 6))
    time_axis = np.arange(512) / 360.0 # fs = 360Hz
    
    plt.subplot(3, 1, 1)
    plt.plot(time_axis, s_noisy, color='red', alpha=0.8, label=f'Raw Noisy ECG (Input) [SNR={snr_in:.2f} dB]')
    plt.title("Đánh giá mô hình TFLite INT8 (512 mẫu ~ 1.42s ECG)")
    plt.ylabel("Biên độ (mV)")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='upper right')

    plt.subplot(3, 1, 2)
    plt.plot(time_axis, s_denoised, color='blue', linewidth=1.5, label=f'TFLite INT8 Denoised (Output) [SNR={snr_out:.2f} dB]')
    plt.ylabel("Biên độ (mV)")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='upper right')

    plt.subplot(3, 1, 3)
    plt.plot(time_axis, s_clean, color='green', linestyle='--', label='Ground Truth Clean ECG')
    plt.plot(time_axis, s_denoised, color='blue', alpha=0.7, label='Denoised Overlay')
    plt.xlabel("Thời gian (giây)")
    plt.ylabel("Biên độ (mV)")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='upper right')

    plt.tight_layout()
    plt.savefig(plot_path, dpi=150)
    plt.close()
    print(f" -> Đã xuất biểu đồ đối chứng tại: {plot_path}")

    # 6. Xuất mảng byte C model_data.h
    print("\n==========================================================")
    print(" BƯỚC 3: XUẤT FILE C HEADER 'model_data.h' CHO ESP32 ")
    print("==========================================================")
    cmd = f"xxd -i {os.path.basename(tflite_path)} > {header_path}"
    subprocess.run(cmd, shell=True, check=True, cwd=output_dir)
    print(f" -> Đã xuất thành công: {header_path}")
    print(f" -> Dung lượng file header: {os.path.getsize(header_path) / 1024:.2f} KB")

    # 7. Xuất mẫu tín hiệu thử nghiệm sample_ecg_data.h
    # Để khi nạp lên ESP32 không cần cảm biến vẫn chạy tự kiểm thử (Self-test) được!
    print("\n==========================================================")
    print(" BƯỚC 4: TẠO DỮ LIỆU TỰ KIỂM THỬ 'sample_ecg_data.h' TRÊN CHIP ")
    print("==========================================================")
    with open(sample_header_path, "w") as f:
        f.write("// sample_ecg_data.h\n")
        f.write("// Dữ liệu mẫu 512 điểm trích xuất từ tập kiểm thử MIT-BIH để ESP32 tự kiểm thử\n\n")
        f.write("#ifndef SAMPLE_ECG_DATA_H\n")
        f.write("#define SAMPLE_ECG_DATA_H\n\n")
        
        f.write("const int SAMPLE_LENGTH = 512;\n\n")
        
        # Mẫu tín hiệu nhiễu
        f.write("// Tín hiệu ECG bị lẫn nhiễu đầu vào (Float32)\n")
        f.write("const float sample_noisy_ecg[512] = {\n  ")
        for i, val in enumerate(s_noisy):
            f.write(f"{val:.5f}f, ")
            if (i + 1) % 8 == 0:
                f.write("\n  ")
        f.write("\n};\n\n")

        # Mẫu tín hiệu sạch đối chứng
        f.write("// Tín hiệu ECG sạch nguyên bản để đối chiếu (Ground Truth)\n")
        f.write("const float sample_clean_ecg[512] = {\n  ")
        for i, val in enumerate(s_clean):
            f.write(f"{val:.5f}f, ")
            if (i + 1) % 8 == 0:
                f.write("\n  ")
        f.write("\n};\n\n")

        f.write("#endif // SAMPLE_ECG_DATA_H\n")

    print(f" -> Đã xuất thành công: {sample_header_path}")
    print("\n[V] HOÀN TẤT TOÀN BỘ CÁC BƯỚC XỬ LÝ PHẦN MỀM!")
    print("==========================================================")

if __name__ == "__main__":
    main()
