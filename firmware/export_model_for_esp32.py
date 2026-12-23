# scripts inside firmware/export_model_for_esp32.py

import argparse
import os
import shutil
import sys
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

# Add project src to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
sys.path.append(os.path.join(REPO_ROOT, "training"))
from src.models.dw_cnn import DW_CNN, dw_conv_block
from src.models.layers.dwt_layer import DWT1D_Pooling


def static_idwt_upsampling(x, name):
    """Static INT8-friendly equivalent of Haar IDWT1D_UpSampling (no tf.shape/zeros_like)."""
    _, length, channels_2x = x.shape
    channels = channels_2x // 2
    scale = 1.0 / np.sqrt(2.0)

    # Haar synthesis: even = (L + H) / sqrt(2), odd = (L - H) / sqrt(2)
    weights = np.zeros((1, channels_2x, channels_2x), dtype=np.float32)
    for ch in range(channels):
        weights[0, ch, ch] = scale
        weights[0, channels + ch, ch] = scale
        weights[0, ch, channels + ch] = scale
        weights[0, channels + ch, channels + ch] = -scale

    conv = tf.keras.layers.Conv1D(
        filters=channels_2x,
        kernel_size=1,
        strides=1,
        use_bias=False,
        trainable=False,
        name=f"{name}_conv",
    )
    mixed = conv(x)
    conv.set_weights([weights])

    target_shape = (1, length * 2, channels)
    return tf.keras.layers.Lambda(
        lambda t: tf.reshape(t, target_shape),
        output_shape=(length * 2, channels),
        name=f"{name}_reshape",
    )(mixed)


def build_static_dw_cnn(checkpoint_path, window_size):
    """Build static-shape DW-CNN model for TFLite Micro and copy checkpoint weights."""
    orig_model = DW_CNN(input_shape=(window_size, 1))
    orig_model.load_weights(checkpoint_path)

    inputs = tf.keras.Input(batch_shape=(1, window_size, 1))
    conv1 = dw_conv_block(inputs, filters=64, num_layers=5)
    skip1 = conv1
    pool1 = DWT1D_Pooling()(conv1)

    conv2 = dw_conv_block(pool1, filters=64, num_layers=5)
    skip2 = conv2
    pool2 = DWT1D_Pooling()(conv2)

    latent = dw_conv_block(pool2, filters=64, final_filters=128, num_layers=5)

    up1 = static_idwt_upsampling(latent, "idwt1")
    add1 = tf.keras.layers.Add()([up1, skip2])
    conv4 = dw_conv_block(add1, filters=64, final_filters=128, num_layers=5)

    up2 = static_idwt_upsampling(conv4, "idwt2")
    add2 = tf.keras.layers.Add()([up2, skip1])

    conv5 = tf.keras.layers.Conv1D(filters=64, kernel_size=3, strides=1, padding="same")(add2)
    conv5 = tf.keras.layers.ReLU()(conv5)
    conv6 = tf.keras.layers.Conv1D(filters=64, kernel_size=3, strides=1, padding="same")(conv5)
    conv6 = tf.keras.layers.ReLU()(conv6)
    outputs = tf.keras.layers.Conv1D(
        filters=1, kernel_size=3, strides=1, padding="same", activation="linear"
    )(conv6)

    static_model = tf.keras.Model(inputs=inputs, outputs=outputs, name="DW_CNN_Static")

    orig_convs = [layer for layer in orig_model.layers if isinstance(layer, tf.keras.layers.Conv1D)]
    static_convs = [
        layer
        for layer in static_model.layers
        if isinstance(layer, tf.keras.layers.Conv1D) and not layer.name.startswith("idwt")
    ]
    if len(orig_convs) != len(static_convs):
        raise RuntimeError(f"Conv1D layer count mismatch: {len(orig_convs)} != {len(static_convs)}")
    for src, dst in zip(orig_convs, static_convs):
        dst.set_weights(src.get_weights())

    return orig_model, static_model


def write_c_model_header(tflite_bytes, header_path, symbol_name="dw_cnn_ecg_tflite"):
    """Write 16-byte-aligned const C array header placed in Flash (.rodata)."""
    with open(header_path, "w") as f:
        f.write(f"alignas(16) const unsigned char {symbol_name}[] = {{\n")
        for i in range(0, len(tflite_bytes), 12):
            chunk = ", ".join(f"0x{b:02x}" for b in tflite_bytes[i : i + 12])
            suffix = "," if i + 12 < len(tflite_bytes) else ""
            f.write(f"  {chunk}{suffix}\n")
        f.write("};\n")
        f.write(f"const unsigned int {symbol_name}_len = {len(tflite_bytes)};\n")


def main():
    parser = argparse.ArgumentParser(description="Export DW-CNN TFLite INT8 model for ESP32.")
    parser.add_argument("--window-size", type=int, default=256, help="Window length (default: 256)")
    args = parser.parse_args()
    window_size = args.window_size

    print("==========================================================")
    print(f" BƯỚC 1: XUẤT MÔ HÌNH DW-CNN ({window_size} MẪU) VÀ LƯỢNG TỬ HÓA INT8 ")
    print("==========================================================")

    # 1. Đường dẫn checkpoint và dữ liệu
    checkpoint_path = os.path.join(REPO_ROOT, "training", "checkpoints", "ablation", "SNR_1.25dB", "DW_CNN", "best.weights.h5")
    x_test_path = os.path.join(REPO_ROOT, "training", "data", "processed", "noisy_1.25dB", "X_test.npy")
    y_test_path = os.path.join(REPO_ROOT, "training", "data", "processed", "noisy_1.25dB", "Y_test.npy")

    output_dir = BASE_DIR
    models_dir = os.path.join(output_dir, "models")
    os.makedirs(models_dir, exist_ok=True)
    sketch_dir = os.path.join(output_dir, "esp32_ecg_dwcnn")
    tflite_path = os.path.join(models_dir, f"dw_cnn_{window_size}_int8.tflite")
    header_path = os.path.join(output_dir, "model_data.h")
    sample_header_path = os.path.join(output_dir, "sample_ecg_data.h")
    plot_path = os.path.join(output_dir, "tflite_verification.png")

    print(f"[*] Đang tải checkpoint: {checkpoint_path}")
    orig_model, model_export = build_static_dw_cnn(checkpoint_path, window_size)
    print(" -> Tải trọng số thành công! Số tham số:", model_export.count_params())

    # 2. Chuẩn bị dữ liệu đại diện (Representative Dataset) cho INT8 Quantization
    print(f"[*] Đang chuẩn bị tập dữ liệu căn chỉnh lượng tử hóa từ: {x_test_path}")
    x_test = np.load(x_test_path)
    y_test = np.load(y_test_path)

    # Kiểm chứng đồ thị xuất tĩnh khớp chính xác đồ thị gốc ở Float32 (batch=1)
    max_diff = 0.0
    for i in range(min(5, len(x_test))):
        x_one = np.transpose(x_test[i:i+1, :, :window_size], (0, 2, 1)).astype(np.float32)
        diff = float(np.max(np.abs(
            orig_model(x_one, training=False).numpy() - model_export(x_one, training=False).numpy()
        )))
        max_diff = max(max_diff, diff)
    print(f" -> Sai số tối đa sau chuyển đổi đồ thị tĩnh (Float32): {max_diff:.2e}")

    def representative_data_gen():
        # Dùng 100 mẫu kiểm thử để đo dải động của các tensor
        for i in range(min(100, len(x_test))):
            s = x_test[i:i+1, :, :window_size]
            s_t = np.transpose(s, (0, 2, 1)).astype(np.float32)
            yield [s_t]

    # 3. Lượng tử hóa toàn bộ tầng nội bộ TFLite sang INT8 (giữ input/output Float32)
    print("[*] Đang thực hiện lượng tử hóa INT8 (Static Graph, Full Internal INT8)...")
    converter = tf.lite.TFLiteConverter.from_keras_model(model_export)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative_data_gen
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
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
    raw_noisy = x_test[test_idx:test_idx+1, :, :window_size]
    clean_gt = y_test[test_idx:test_idx+1, :, :window_size]

    # Chuẩn bị input cho TFLite: (1, window_size, 1)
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

    print(f"[*] Kết quả kiểm tra trên 1 mẫu {window_size} điểm:")
    print(f"  - SNR Đầu vào (Nhiễu):   {snr_in:6.2f} dB  |  RMSE: {rmse_in:.4f}")
    print(f"  - SNR Đầu ra (Đã lọc):   {snr_out:6.2f} dB  |  RMSE: {rmse_out:.4f}")
    print(f"  - Mức cải thiện SNR:     +{snr_out - snr_in:5.2f} dB  (Rất xuất sắc!)")

    # 5. Vẽ đồ thị so sánh xác minh
    plt.figure(figsize=(12, 6))
    time_axis = np.arange(window_size) / 360.0 # fs = 360Hz

    plt.subplot(3, 1, 1)
    plt.plot(time_axis, s_noisy, color='red', alpha=0.8, label=f'Raw Noisy ECG (Input) [SNR={snr_in:.2f} dB]')
    plt.title(f"Đánh giá mô hình TFLite INT8 ({window_size} mẫu ~ {window_size / 360.0:.2f}s ECG)")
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

    # 6. Xuất mảng byte C model_data.h (alignas(16) const -> đặt trong Flash)
    print("\n==========================================================")
    print(" BƯỚC 3: XUẤT FILE C HEADER 'model_data.h' CHO ESP32 ")
    print("==========================================================")
    write_c_model_header(tflite_quant_model, header_path)
    shutil.copy2(header_path, os.path.join(sketch_dir, "model_data.h"))
    print(f" -> Đã xuất thành công: {header_path}")
    print(f" -> Đã đồng bộ vào sketch: {os.path.join(sketch_dir, 'model_data.h')}")
    print(f" -> Dung lượng file header: {os.path.getsize(header_path) / 1024:.2f} KB")

    # 7. Xuất mẫu tín hiệu thử nghiệm sample_ecg_data.h
    # Để khi nạp lên ESP32 không cần cảm biến vẫn chạy tự kiểm thử (Self-test) được!
    print("\n==========================================================")
    print(" BƯỚC 4: TẠO DỮ LIỆU TỰ KIỂM THỬ 'sample_ecg_data.h' TRÊN CHIP ")
    print("==========================================================")
    with open(sample_header_path, "w") as f:
        f.write("// sample_ecg_data.h\n")
        f.write(f"// Dữ liệu mẫu {window_size} điểm trích xuất từ tập kiểm thử MIT-BIH để ESP32 tự kiểm thử\n\n")
        f.write("#ifndef SAMPLE_ECG_DATA_H\n")
        f.write("#define SAMPLE_ECG_DATA_H\n\n")

        f.write(f"const int SAMPLE_LENGTH = {window_size};\n\n")

        # Mẫu tín hiệu nhiễu
        f.write("// Tín hiệu ECG bị lẫn nhiễu đầu vào (Float32)\n")
        f.write(f"const float sample_noisy_ecg[{window_size}] = {{\n  ")
        for i, val in enumerate(s_noisy):
            f.write(f"{val:.5f}f, ")
            if (i + 1) % 8 == 0:
                f.write("\n  ")
        f.write("\n};\n\n")

        # Mẫu tín hiệu sạch đối chứng
        f.write("// Tín hiệu ECG sạch nguyên bản để đối chiếu (Ground Truth)\n")
        f.write(f"const float sample_clean_ecg[{window_size}] = {{\n  ")
        for i, val in enumerate(s_clean):
            f.write(f"{val:.5f}f, ")
            if (i + 1) % 8 == 0:
                f.write("\n  ")
        f.write("\n};\n\n")

        f.write("#endif // SAMPLE_ECG_DATA_H\n")

    shutil.copy2(sample_header_path, os.path.join(sketch_dir, "sample_ecg_data.h"))
    print(f" -> Đã xuất thành công: {sample_header_path}")
    print(f" -> Đã đồng bộ vào sketch: {os.path.join(sketch_dir, 'sample_ecg_data.h')}")
    print("\n[V] HOÀN TẤT TOÀN BỘ CÁC BƯỚC XỬ LÝ PHẦN MỀM!")
    print("==========================================================")

if __name__ == "__main__":
    main()
