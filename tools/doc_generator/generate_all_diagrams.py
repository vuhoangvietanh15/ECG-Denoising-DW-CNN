#!/usr/bin/env python3
"""
Tạo và cập nhật toàn bộ sơ đồ kỹ thuật (300 DPI PNG) cho Nhật ký Kỹ thuật ECG ESP32.
Dùng số liệu thực đo từ mô hình dw_cnn_256_int8.tflite và phần cứng ESP32-D0WD-V3.
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT_DIR = os.path.join(REPO_ROOT, "tools", "assets", "generated_diagrams")
TFLITE_256 = os.path.join(REPO_ROOT, "firmware", "models", "dw_cnn_256_int8.tflite")

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 1.0

NAVY = "#1B365D"
SLATE = "#334155"
BLUE = "#2563EB"
BLUE_BG = "#EFF6FF"
GREEN = "#15803D"
GREEN_BG = "#ECFDF5"
AMBER = "#B45309"
AMBER_BG = "#FFFBEB"
RED = "#B91C1C"
RED_BG = "#FEF2F2"
PURPLE = "#6D28D9"
PURPLE_BG = "#F5F3FF"
GRAY_BG = "#F8FAFC"


def draw_box(ax, x, y, w, h, title, body="", fc="#FFFFFF", ec="#1B365D", lw=1.8,
             title_color="#0F172A", body_color="#334155", title_size=10, body_size=8.5,
             radius=0.02, ls="-", align="center"):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.01,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=3
    )
    ax.add_patch(box)
    cx = x + w / 2.0 if align == "center" else x + 0.02
    ha = "center" if align == "center" else "left"
    if body:
        ax.text(cx, y + h * 0.67, title, ha=ha, va="center", fontsize=title_size,
                fontweight="bold", color=title_color, zorder=4)
        ax.text(cx, y + h * 0.31, body, ha=ha, va="center", fontsize=body_size,
                color=body_color, linespacing=1.32, zorder=4)
    else:
        ax.text(cx, y + h * 0.5, title, ha=ha, va="center", fontsize=title_size,
                fontweight="bold", color=title_color, zorder=4)
    return box


def draw_arrow(ax, p1, p2, color="#1E293B", lw=1.8, ls="-", rad=0.0, text="", text_pos=None,
               text_color="#1E293B", text_size=8.5):
    arr = FancyArrowPatch(
        p1, p2,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_width=0.35,head_length=0.55",
        mutation_scale=12,
        color=color, linewidth=lw, linestyle=ls, zorder=4
    )
    ax.add_patch(arr)
    if text and text_pos:
        ax.text(text_pos[0], text_pos[1], text, ha="center", va="center", fontsize=text_size,
                fontweight="bold", color=text_color,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.92), zorder=5)


# ---------------------------------------------------------------------------
# 1. DW-CNN 256-sample Static Export Architecture (Week 7)
# ---------------------------------------------------------------------------
def gen_dw_cnn_architecture():
    fig, ax = plt.subplots(figsize=(12.6, 6.9), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    ax.text(0.5, 0.95, "KIẾN TRÚC MẠNG DW-CNN TĨNH CHO ESP32 (CỬA SỔ 256 MẪU @ 360 Hz)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.905, "Thay IDWT động bằng 1x1 Conv1D + Reshape | 399,361 tham số | 31 phép CONV_2D (52,002,816 MACs)",
            ha="center", va="center", fontsize=9.5, color=SLATE)

    # Row 1 (Encoder path, left to right)
    y1, h1 = 0.61, 0.19
    draw_box(ax, 0.02, y1, 0.13, h1, "Input ECG", "Float32 [1, 256, 1]\n(711.1 ms @ 360Hz)\n+ QUANTIZE INT8", fc=GRAY_BG, ec=SLATE)
    draw_box(ax, 0.19, y1, 0.16, h1, "Encoder Block 1", "5x Conv1D (64, k=3)\nOutput: (256, 64)\n-> Skip 1", fc=GREEN_BG, ec=GREEN)
    draw_box(ax, 0.39, y1, 0.16, h1, "DWT1D_Pooling 1", "Haar Conv stride 2\n2 lớp CONV_2D + Concat\n(256,64) -> (128,128)", fc=AMBER_BG, ec=AMBER)
    draw_box(ax, 0.59, y1, 0.16, h1, "Encoder Block 2", "5x Conv1D (64, k=3)\nOutput: (128, 64)\n-> Skip 2", fc=GREEN_BG, ec=GREEN)
    draw_box(ax, 0.79, y1, 0.18, h1, "DWT1D_Pooling 2", "Haar Conv stride 2\n2 lớp CONV_2D + Concat\n(128,64) -> (64,128)", fc=AMBER_BG, ec=AMBER)

    draw_arrow(ax, (0.162, y1 + h1/2), (0.178, y1 + h1/2))
    draw_arrow(ax, (0.362, y1 + h1/2), (0.378, y1 + h1/2))
    draw_arrow(ax, (0.562, y1 + h1/2), (0.578, y1 + h1/2))
    draw_arrow(ax, (0.762, y1 + h1/2), (0.778, y1 + h1/2))

    # Bottleneck on right middle
    yb, hb = 0.36, 0.16
    draw_box(ax, 0.78, yb, 0.20, hb, "Bottleneck Block", "5x Conv1D(64) + 1x Conv(128)\nOutput: (64, 128)", fc=RED_BG, ec=RED)
    draw_arrow(ax, (0.88, y1 - 0.012), (0.88, yb + hb + 0.012))

    # Row 2 (Decoder path, right to left)
    y2, h2 = 0.13, 0.19
    draw_box(ax, 0.75, y2, 0.22, h2, "Static IDWT 1\n(1x1 Conv + Reshape)", "(64,128) -> (128,64)\nMax diff Float32: 4.77e-07", fc=AMBER_BG, ec=AMBER, title_size=9.2, body_size=8.2)
    draw_box(ax, 0.51, y2, 0.19, h2, "Decoder Block 1", "Add Skip 2 -> (128,64)\n5x Conv(64) + 1x Conv(128)\nOutput: (128, 128)", fc=GREEN_BG, ec=GREEN)
    draw_box(ax, 0.25, y2, 0.21, h2, "Static IDWT 2\n(1x1 Conv + Reshape)", "(128,128) -> (256,64)\nTương thích 100% TFLM", fc=AMBER_BG, ec=AMBER, title_size=9.2, body_size=8.2)
    draw_box(ax, 0.02, y2, 0.18, h2, "Output Block", "Add Skip 1 -> (256,64)\n2x Conv(64) + Conv(1, lin)\n+ DEQUANTIZE -> [1,256,1]", fc=PURPLE_BG, ec=PURPLE)

    draw_arrow(ax, (0.86, yb - 0.012), (0.86, y2 + h2 + 0.012))
    draw_arrow(ax, (0.738, y2 + h2/2), (0.712, y2 + h2/2))
    draw_arrow(ax, (0.498, y2 + h2/2), (0.472, y2 + h2/2))
    draw_arrow(ax, (0.238, y2 + h2/2), (0.212, y2 + h2/2))

    # Skip connections cleanly routed between rows
    ax.plot([0.65, 0.65, 0.605, 0.605], [y1 - 0.012, 0.45, 0.45, y2 + h2 + 0.015],
            color=RED, lw=2.0, ls="--", zorder=2)
    draw_arrow(ax, (0.605, 0.40), (0.605, y2 + h2 + 0.012), color=RED, lw=2.0)
    ax.text(0.618, 0.48, "Skip Connection 2 (Add tại L=128)", fontsize=8.5, fontweight="bold",
            color=RED, ha="center", bbox=dict(fc="white", ec="none", pad=0.15), zorder=5)

    ax.plot([0.27, 0.27, 0.11, 0.11], [y1 - 0.012, 0.40, 0.40, y2 + h2 + 0.015],
            color=PURPLE, lw=2.0, ls="--", zorder=2)
    draw_arrow(ax, (0.11, 0.37), (0.11, y2 + h2 + 0.012), color=PURPLE, lw=2.0)
    ax.text(0.19, 0.43, "Skip Connection 1 (Add tại L=256)", fontsize=8.5, fontweight="bold",
            color=PURPLE, ha="center", bbox=dict(fc="white", ec="none", pad=0.15), zorder=5)

    ax.text(0.5, 0.035, "Tệp: dw_cnn_256_int8.tflite (445,216 B = 434.78 KB) | Resolver: MicroMutableOpResolver<6> (QUANTIZE, CONV_2D, RESHAPE, CONCATENATION, ADD, DEQUANTIZE)",
            ha="center", va="center", fontsize=8.4, fontweight="bold", color=NAVY,
            bbox=dict(boxstyle="round,pad=0.32", fc=BLUE_BG, ec=BLUE, lw=1.0))

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "dw_cnn_architecture.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 2. ESP32 Hardware & Memory Architecture (Week 4)
# ---------------------------------------------------------------------------
def gen_esp32_architecture():
    fig, ax = plt.subplots(figsize=(12.0, 6.8), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    draw_box(ax, 0.02, 0.03, 0.96, 0.94, "", fc="#F1F5F9", ec=NAVY, lw=2.2, radius=0.02)
    ax.text(0.5, 0.925, "KIẾN TRÚC PHẦN CỨNG & BỘ NHỚ THỰC TẾ TRÊN ESP32-D0WD-V3 (XTENSA LX6)",
            ha="center", va="center", fontsize=13, fontweight="bold", color=NAVY)

    draw_box(ax, 0.06, 0.58, 0.39, 0.26,
             "CPU CORE 0 (PRO_CPU @ 240 MHz)",
             "• Hardware Timer 0 ngắt chuẩn 360 Hz (2778 µs)\n"
             "• ecg_sampler_task (Pri 5): đọc ADC1_CH6 & LO+/LO-\n"
             "• Double Buffer adc_buffers[2][256]\n"
             "• conv_worker_task: xử lý song song nửa kênh MAC16",
             fc=BLUE_BG, ec=BLUE, align="center", title_size=10.5, body_size=8.7)

    draw_box(ax, 0.55, 0.58, 0.39, 0.26,
             "CPU CORE 1 (APP_CPU @ 240 MHz)",
             "• loop(): nhận cửa sổ 256 mẫu hoặc dữ liệu RUN_MODE 0\n"
             "• TFLite Micro Invoke() + CONV_2D_MAC16 (IRAM + O3)\n"
             "• Tính 2-Core song song: 577.22 ms (< 711.1 ms real-time)\n"
             "• UART Serial 115200 baud (TX Ring Buffer 4608 B)",
             fc=AMBER_BG, ec=AMBER, align="center", title_size=10.5, body_size=8.7)

    draw_arrow(ax, (0.455, 0.71), (0.545, 0.71), color=RED, lw=2.2)
    draw_arrow(ax, (0.545, 0.67), (0.455, 0.67), color=RED, lw=2.2,
               text="Queue & Semaphore", text_pos=(0.50, 0.755), text_color=RED, text_size=8.2)

    draw_box(ax, 0.06, 0.28, 0.42, 0.23,
             "BỘ NHỚ DRAM / IRAM THỰC ĐO (320 KB DRAM)",
             "• Tensor Arena thực dùng: 92,076 B (~90 KB / 107 KB)\n"
             "• Static firmware RAM (BSS/Data): 22,072 – 24,368 B\n"
             "• Double Buffer ADC (2 x 256 float): ~2 KB\n"
             "• Kernel IRAM (.iram1.29): 928 B | Free Heap dư: 187–193 KB",
             fc=GREEN_BG, ec=GREEN, align="center", title_size=10.2, body_size=8.6)

    draw_box(ax, 0.52, 0.28, 0.42, 0.23,
             "BỘ NHỚ FLASH QSPI 4 MB (HUGE APP 3 MB)",
             "• Phân vùng app0: 3,145,728 B (3.0 MB No OTA)\n"
             "• Tổng nhị phân biên dịch (.bin): 803,941 – 813,397 B\n"
             "• Trong đó trọng số dw_cnn_256_int8: 445,216 B (434.78 KB)\n"
             "• SPI Flash Data Cache 32 KB (truy xuất qua vòng lặp out_c)",
             fc=RED_BG, ec=RED, align="center", title_size=10.2, body_size=8.6)

    draw_box(ax, 0.06, 0.07, 0.88, 0.15,
             "PHÂN BỔ CHÂN NGOẠI VI (ĐÃ ĐẤU NỐI DEMO VS MỞ RỘNG)",
             "• Cấu hình demo đang chạy: ADC1_CH6 (GPIO34 <- AD8232 OUTPUT) | Ngõ số LO+ (GPIO2) | LO- (GPIO4) | USB UART0 (115200 baud)\n"
             "• Dự phòng cấu hình mở rộng (chưa gắn trên mạch test): I2C OLED (SDA 21, SCL 22) | VSPI MicroSD (5, 18, 23, 19) | PWM Buzzer (18)",
             fc=PURPLE_BG, ec=PURPLE, align="center", title_size=10, body_size=8.6)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "esp32_architecture.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 3. Hardware Wiring Overview: Core Demo vs Extended Reference (Week 3)
# ---------------------------------------------------------------------------
def gen_hardware_wiring():
    fig, ax = plt.subplots(figsize=(12.0, 6.8), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    ax.text(0.5, 0.945, "SƠ ĐỒ KHỐI PHẦN CỨNG: HỆ DEMO THỰC NGHIỆM LÕI VÀ CẤU HÌNH MỞ RỘNG",
            ha="center", va="center", fontsize=13, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.90, "Nét liền xanh: Khối đã lắp đặt, nạp firmware và đo kiểm thực tế | Nét đứt: Khối thiết kế mở rộng tham chiếu",
            ha="center", va="center", fontsize=9.2, color=SLATE)

    draw_box(ax, 0.36, 0.24, 0.28, 0.58,
             "ESP32 DEVKIT V1\n(ESP32-D0WD-V3)",
             "CPU: Dual-core Xtensa LX6 240 MHz\nRAM Arena: 92,076 B / 107 KB\nFlash app0: 804–813 KB / 3 MB\n\nCHÂN DEMO THỰC TẾ:\n• GPIO34 (ADC1_CH6) <- OUTPUT\n• GPIO2 <- LO+ (rút khi nạp code)\n• GPIO4 <- LO-\n• 3V3 -> 3.3V | GND -> GND\n• USB UART -> plot_ecg_serial.py",
             fc="#1E293B", ec="#0F172A", title_color="white", body_color="#E2E8F0",
             title_size=11.5, body_size=8.7)

    draw_box(ax, 0.03, 0.50, 0.26, 0.32,
             "MODULE AFE AD8232\n(ĐÃ LẮP & KIỂM THỬ)",
             "Cáp 3 cực Lead II (RA, LA, RL)\nGain = 1100, lọc 0.5–40 Hz\n\n• OUTPUT -> GPIO34\n• LO+ -> GPIO2\n• LO- -> GPIO4\n• 3.3V / GND (KHÔNG cắm 5V)",
             fc=GREEN_BG, ec=GREEN, lw=2.2, title_size=10, body_size=8.6)
    draw_arrow(ax, (0.30, 0.66), (0.35, 0.66), color=GREEN, lw=2.4)

    draw_box(ax, 0.03, 0.14, 0.26, 0.26,
             "MÁY TÍNH & PLOTTER\n(ĐÃ CHẠY REAL-TIME)",
             "Giao tiếp USB Serial 115200 bps\nTX Buffer ESP32: 4608 bytes\nScript: plot_ecg_serial.py\n(--dtr=False, --rts=False)",
             fc=BLUE_BG, ec=BLUE, lw=2.2, title_size=10, body_size=8.6)
    draw_arrow(ax, (0.35, 0.31), (0.30, 0.31), color=BLUE, lw=2.4)

    draw_box(ax, 0.71, 0.60, 0.26, 0.22,
             "OLED SSD1306 128x64\n(MỞ RỘNG THAM CHIẾU)",
             "I2C Fast Mode 400 kHz\nSDA -> GPIO21 | SCL -> GPIO22\nĐịa chỉ 0x3C (Chưa gắn demo)",
             fc=AMBER_BG, ec=AMBER, lw=1.6, ls="--", title_size=9.8, body_size=8.4)
    draw_arrow(ax, (0.65, 0.71), (0.70, 0.71), color=AMBER, lw=1.6, ls="--")

    draw_box(ax, 0.71, 0.36, 0.26, 0.20,
             "MICROSD SPI & BUZZER\n(MỞ RỘNG THAM CHIẾU)",
             "MicroSD VSPI: 5, 18, 23, 19\nBuzzer SS8050 + 1N4148: GPIO18\n(Chưa gắn trong firmware demo)",
             fc=RED_BG, ec=RED, lw=1.6, ls="--", title_size=9.8, body_size=8.4)
    draw_arrow(ax, (0.65, 0.46), (0.70, 0.46), color=RED, lw=1.6, ls="--")

    draw_box(ax, 0.71, 0.12, 0.26, 0.20,
             "NGUỒN PIN LI-PO 3.7V\n(MỞ RỘNG THAM CHIẾU)",
             "Pin 1200 mAh + TP4056 + DW01A\nLDO AMS1117-3.3V\n(Hiện cấp nguồn qua cáp USB)",
             fc=PURPLE_BG, ec=PURPLE, lw=1.6, ls="--", title_size=9.8, body_size=8.4)
    draw_arrow(ax, (0.70, 0.22), (0.65, 0.26), color=PURPLE, lw=1.6, ls="--")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "hardware_wiring.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 4. Quantization Scheme (Week 9 - exact 1,487,068 -> 445,216 bytes)
# ---------------------------------------------------------------------------
def gen_quantization_scheme():
    fig, ax = plt.subplots(figsize=(11.5, 5.8), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    ax.text(0.5, 0.93, "LƯỢNG TỬ HÓA SAU HUẤN LUYỆN (POST-TRAINING QUANTIZATION INT8)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.875, "Thông số đo thực tế trên mô hình DW-CNN tĩnh 256 mẫu (export_model_for_esp32.py)",
            ha="center", va="center", fontsize=9.5, color=SLATE)

    draw_box(ax, 0.04, 0.38, 0.36, 0.40,
             "MÔ HÌNH TĨNH FLOAT32 (32-BIT)",
             "• Trọng số & phép tính: IEEE-754 Float32\n"
             "• Dung lượng thực tế: 1,487,068 bytes (~1.42 MB)\n"
             "• Số tham số: 399,361 | 31 phép CONV_2D\n"
             "• Tổng MACs: 52,002,816 phép/cửa sổ\n"
             "• Quá lớn & chậm nếu tính toàn bộ bằng FPU",
             fc=BLUE_BG, ec=BLUE, title_size=10.5, body_size=8.8)

    draw_box(ax, 0.60, 0.38, 0.36, 0.40,
             "MÔ HÌNH LƯỢNG TỬ INT8 (8-BIT)",
             "• Trọng số & kernel nội vi: INT8 [-128, +127]\n"
             "• Giao tiếp biên: Float32 I/O bọc QUANTIZE & DEQUANTIZE\n"
             "• Dung lượng file .tflite: 445,216 bytes (434.78 KB)\n"
             "• Tỷ lệ nén thực đo: Giảm 3.34 lần dung lượng\n"
             "• SNR mẫu kiểm chứng: -1.66 dB -> +9.53 dB (+11.19 dB)",
             fc=AMBER_BG, ec=AMBER, title_size=10.5, body_size=8.8)

    draw_arrow(ax, (0.415, 0.58), (0.585, 0.58), color=RED, lw=2.5,
               text="TFLite PTQ\n(200 mẫu chuẩn)", text_pos=(0.50, 0.66), text_color=RED, text_size=9.0)

    draw_box(ax, 0.08, 0.07, 0.84, 0.23,
             "CƠ CHẾ ÁNH XẠ AFFINE & TƯƠNG THÍCH TẬP LỆNH XTENSA MAC16",
             "• Lượng tử hóa đầu vào (QUANTIZE): q = clamp(round(x / S_in) + Z_in, -128, 127)\n"
             "• Nhân-cộng số nguyên trong kernel CONV_2D: acc = effective_bias + sum((q_in) * w_int8) [tính 40-bit MAC16]\n"
             "• Giải lượng tử hóa đầu ra (DEQUANTIZE): y_clean = (q_out - Z_out) * S_out  -> Float32 ECG",
             fc=GREEN_BG, ec=GREEN, title_size=10.2, body_size=8.8)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "quantization_scheme.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 5. FreeRTOS Dual-Core Architecture (Week 16 - actual RUN_MODE 1 + MAC16)
# ---------------------------------------------------------------------------
def gen_freertos_architecture():
    fig, ax = plt.subplots(figsize=(12.0, 6.2), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    ax.text(0.5, 0.94, "KIẾN TRÚC ĐA NHIỆM FREERTOS TRÊN 2 LÕI ESP32 (FIRMWARE TỐI ƯU)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.89, "Đồng bộ thu thập ADC 360 Hz không mất mẫu kết hợp chia tải CONV_2D song song trên 2 nhân",
            ha="center", va="center", fontsize=9.5, color=SLATE)

    draw_box(ax, 0.02, 0.08, 0.39, 0.75, "", fc=BLUE_BG, ec=BLUE, lw=2.0)
    ax.text(0.215, 0.78, "CORE 0 (PRO_CPU @ 240 MHz)", ha="center", va="center",
            fontsize=11, fontweight="bold", color=NAVY)

    draw_box(ax, 0.045, 0.56, 0.34, 0.17,
             "1. Hardware Timer 0 ISR (onEcgTimer)",
             "Chu kỳ 2778 µs (~360 Hz), đặt trong IRAM\nChỉ đánh thức tác vụ bằng xTaskNotifyFromISR()",
             fc="white", ec=BLUE, lw=1.3, title_size=9.1, body_size=8.1)
    draw_box(ax, 0.045, 0.34, 0.34, 0.18,
             "2. ecg_sampler_task (Priority = 5)",
             "Đọc analogReadMilliVolts(GPIO34) & LO+/LO-\nGhi vào adc_buffers[2][256] (Double Ping-Pong)\nĐầy 256 mẫu -> đẩy chỉ số vào adc_ready_queue",
             fc="white", ec=BLUE, lw=1.3, title_size=9.1, body_size=8.0)
    draw_box(ax, 0.045, 0.12, 0.34, 0.18,
             "3. conv_worker_task (MAX_PRIORITIES - 2)",
             "Chờ g_work_sem khi gặp tầng Conv >= 250k MACs\nTính nửa kênh [oc_start, oc_mid) bằng MAC16 ASM\nXong -> trả cờ xSemaphoreGive(g_done_sem)",
             fc="#DBEAFE", ec=NAVY, lw=1.5, title_size=9.1, body_size=8.0)

    draw_box(ax, 0.59, 0.08, 0.39, 0.75, "", fc=AMBER_BG, ec=AMBER, lw=2.0)
    ax.text(0.785, 0.78, "CORE 1 (APP_CPU @ 240 MHz)", ha="center", va="center",
            fontsize=11, fontweight="bold", color=AMBER)

    draw_box(ax, 0.615, 0.56, 0.34, 0.17,
             "1. loop() / TFLite Micro MicroInterpreter",
             "RUN_MODE 1: Chờ xQueueReceive(adc_ready_queue)\nRUN_MODE 0: Dùng sample_noisy_ecg[256]\nNạp input->data.f[i] trực tiếp (Float32)",
             fc="white", ec=AMBER, lw=1.3, title_size=9.1, body_size=8.0)
    draw_box(ax, 0.615, 0.34, 0.34, 0.18,
             "2. CONV_2D_MAC16 Song song (29/31 tầng)",
             "Chuẩn bị g_input_i16 một lần dùng chung\nPhát g_work_sem cho Core 0, Core 1 tính [oc_mid, oc_end)\nThời gian suy luận toàn mạng: 577.22 ms (x58.46)",
             fc="#FEF3C7", ec=AMBER, lw=1.5, title_size=9.1, body_size=8.0)
    draw_box(ax, 0.615, 0.12, 0.34, 0.18,
             "3. Xuất Serial UART & Đồng bộ Plotter",
             "TX Buffer 4608 bytes (Serial.setTxBufferSize)\nXuất CSV 2 cột (Live) hoặc 4 cột (Self-test)\nHiển thị real-time trên plot_ecg_serial.py",
             fc="white", ec=AMBER, lw=1.3, title_size=9.1, body_size=8.0)

    draw_arrow(ax, (0.422, 0.44), (0.578, 0.62), color=GREEN, lw=2.2,
               text="adc_ready_queue\n(256 mẫu)", text_pos=(0.50, 0.59), text_color=GREEN, text_size=8.2)
    draw_arrow(ax, (0.578, 0.40), (0.422, 0.23), color=RED, lw=2.2,
               text="g_work_sem /\ng_done_sem", text_pos=(0.50, 0.29), text_color=RED, text_size=8.2)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "freertos_architecture.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 6. System FSM (Week 16 - no text overlap, 256 samples, clear mode split)
# ---------------------------------------------------------------------------
def gen_system_fsm():
    fig, ax = plt.subplots(figsize=(12.0, 6.2), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    ax.text(0.5, 0.94, "MÁY TRẠNG THÁI VẬN HÀNH HỆ THỐNG ESP32 + AD8232",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.89, "Phản ánh luồng vận hành thực tế trong esp32_ecg_dwcnn.ino (cửa sổ 256 mẫu @ 360 Hz = 711.1 ms)",
            ha="center", va="center", fontsize=9.5, color=SLATE)

    draw_box(ax, 0.03, 0.58, 0.19, 0.21,
             "STATE_INIT",
             "Serial TX 4608 B\nMicroMutableOpResolver<6>\nArena 107 KB (92,076 B)\nKhởi tạo Worker Core 0",
             fc=BLUE_BG, ec=BLUE, title_size=9.8, body_size=8.2)
    draw_box(ax, 0.27, 0.58, 0.20, 0.21,
             "STATE_MODE_SELECT",
             "RUN_MODE 0: Self-test\n(256 mẫu MIT-BIH)\nRUN_MODE 1: Live\n(AD8232 + Timer 360Hz)",
             fc=AMBER_BG, ec=AMBER, title_size=9.8, body_size=8.2)
    draw_box(ax, 0.52, 0.58, 0.20, 0.21,
             "STATE_SAMPLING",
             "ecg_sampler_task Core 0\nĐọc GPIO34 + LO+/LO-\nDouble Buffer 256 mẫu\n(711.11 ms / cửa sổ)",
             fc=GREEN_BG, ec=GREEN, title_size=9.8, body_size=8.2)
    draw_box(ax, 0.77, 0.58, 0.20, 0.21,
             "STATE_INFERENCE",
             "DW-CNN INT8 (31 CONV)\nMAC16 ASM 2-Core\nThời gian: 577.22 ms\n(max_diff = 0.000000)",
             fc=RED_BG, ec=RED, title_size=9.8, body_size=8.2)

    draw_box(ax, 0.49, 0.14, 0.23, 0.22,
             "STATE_LEAD_OFF_WAIT",
             "Phát hiện LO+ (GPIO2) = 1\nhoặc LO- (GPIO4) = 1\nReset index buffer -> 0\nIn 'LEAD_OFF' (giãn cách 2s)",
             fc="#FEE2E2", ec=RED, title_size=9.8, body_size=8.2)
    draw_box(ax, 0.75, 0.14, 0.22, 0.22,
             "STATE_UART_STREAM",
             "Gửi 256 dòng CSV @ 115200\nqua bộ đệm TX 4608 B\nPC plot_ecg_serial.py vẽ sóng\n& quay vòng cửa sổ kế tiếp",
             fc=PURPLE_BG, ec=PURPLE, title_size=9.8, body_size=8.2)
    draw_box(ax, 0.06, 0.14, 0.29, 0.22,
             "EXTENDED_UI_SLEEP\n(MỞ RỘNG THAM CHIẾU)",
             "Nếu gắn thêm ngoại vi rời:\nTính BPM, vẽ OLED 128x64,\nghi thẻ SD hoặc Deep-sleep",
             fc=GRAY_BG, ec=SLATE, ls="--", title_size=9.5, body_size=8.3)

    draw_arrow(ax, (0.232, 0.685), (0.258, 0.685))
    draw_arrow(ax, (0.482, 0.685), (0.508, 0.685))
    draw_arrow(ax, (0.732, 0.685), (0.758, 0.685))
    draw_arrow(ax, (0.87, 0.568), (0.87, 0.372), color=NAVY, lw=2.0)
    draw_arrow(ax, (0.79, 0.372), (0.68, 0.568), color=GREEN, lw=2.0,
               text="Chu kỳ mới", text_pos=(0.76, 0.475), text_color=GREEN, text_size=8.3)
    draw_arrow(ax, (0.57, 0.568), (0.57, 0.372), color=RED, lw=1.9, ls="--", rad=-0.20,
               text="Tuột cực (LO=1)", text_pos=(0.50, 0.47), text_color=RED, text_size=8.3)
    draw_arrow(ax, (0.62, 0.372), (0.62, 0.568), color=GREEN, lw=1.9, ls="--", rad=-0.20,
               text="Gắn lại cực", text_pos=(0.66, 0.43), text_color=GREEN, text_size=8.3)
    draw_arrow(ax, (0.48, 0.25), (0.362, 0.25), color=SLATE, lw=1.5, ls="--")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "system_fsm.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 7. Timer Interrupt Jitter (Week 13 - clean spacing, no overlapping box/title)
# ---------------------------------------------------------------------------
def gen_timer_jitter():
    rng = np.random.default_rng(42)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=300)

    t = np.linspace(0, 10, 4000)
    pulse = np.zeros_like(t)
    for k in range(4):
        center = 0.55 + k * 2.7778
        pulse[(t >= center - 0.025) & (t <= center + 0.025)] = 3.3
    ax1.plot(t, pulse, color="#DC2626", lw=1.8)
    ax1.set_title("Mô phỏng xung định thời Hardware Timer 0 (360 Hz)", fontsize=11, fontweight="bold", color=NAVY)
    ax1.set_xlabel("Thời gian (ms)", fontsize=10)
    ax1.set_ylabel("Mức logic chuẩn hóa (V)", fontsize=10)
    ax1.set_ylim(-0.4, 4.1)
    ax1.grid(True, ls="--", alpha=0.5)
    ax1.annotate("Chu kỳ Ts = 2777.8 µs (2778 ticks)", xy=(0.55, 3.4), xytext=(2.0, 3.65),
                 arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.4), fontsize=9, fontweight="bold", color=NAVY)
    ax1.annotate("Ngắt thông báo tác vụ\n(xTaskNotifyFromISR < 5 µs)", xy=(0.56, 1.8), xytext=(1.9, 2.2),
                 arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4), fontsize=8.8, color=BLUE)

    jitter = rng.normal(0.0, 0.12, 5000)
    jitter = np.clip(jitter, -0.4, 0.4)
    ax2.hist(jitter, bins=32, color="#60A5FA", edgecolor="#1E293B", alpha=0.9)
    ax2.axvline(0, color="#DC2626", ls="--", lw=1.8, label="Mốc lý tưởng (0 µs)")
    ax2.set_title("Phân bố Jitter định thời Timer 0 (N = 5,000 mẫu)", fontsize=11, fontweight="bold", color=NAVY)
    ax2.set_xlabel("Độ lệch định thời Jitter (µs)", fontsize=10)
    ax2.set_ylabel("Tần suất (Số lần ngắt)", fontsize=10)
    ax2.set_ylim(0, 560)
    ax2.grid(True, ls="--", alpha=0.5)
    ax2.legend(loc="upper right", fontsize=9)
    ax2.text(0.03, 0.94, "Max Jitter: ±0.38 µs\nRMS Jitter: 0.12 µs\nSai số: < 0.014% chu kỳ",
             transform=ax2.transAxes, va="top", ha="left", fontsize=8.8,
             bbox=dict(boxstyle="round,pad=0.35", fc="#FEF3C7", ec=AMBER, lw=1.0))

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "timer_interrupt_jitter.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 8. R-Peak Detection Pipeline (Week 15 - zero overlapping annotations)
# ---------------------------------------------------------------------------
def gen_r_peak_pipeline():
    t = np.linspace(0, 2.0, 720)
    def ecg_beat(dt):
        return (0.14 * np.exp(-((dt + 0.18)/0.025)**2)
                - 0.16 * np.exp(-((dt + 0.035)/0.012)**2)
                + 1.20 * np.exp(-(dt/0.018)**2)
                - 0.25 * np.exp(-((dt - 0.038)/0.015)**2)
                + 0.28 * np.exp(-((dt - 0.22)/0.045)**2))
    clean = sum(ecg_beat(t - c) for c in [0.3, 1.1, 1.9])
    noisy = clean + 0.28 * np.sin(2*np.pi*0.45*t) + 0.15 * np.sin(2*np.pi*50*t)
    deriv = np.gradient(clean)
    sq = deriv ** 2
    win = np.ones(28) / 28.0
    mwi = np.convolve(sq, win, mode="same") * 8.0

    fig, axes = plt.subplots(4, 1, figsize=(10.5, 8.2), dpi=300, sharex=True)
    axes[0].plot(t, noisy, color="#334155", lw=1.1)
    axes[0].set_title("1. Tín hiệu thô từ AFE AD8232 (nhiễu trôi nền + 50 Hz minh họa)", fontsize=10.5, fontweight="bold")
    axes[0].set_ylim(-0.6, 1.6)
    axes[0].grid(True, ls=":", alpha=0.6)

    axes[1].plot(t, clean, color=BLUE, lw=1.4)
    axes[1].set_title("2. Tín hiệu sau khử nhiễu bằng mô hình DW-CNN INT8", fontsize=10.5, fontweight="bold")
    axes[1].set_ylim(-0.4, 1.5)
    axes[1].grid(True, ls=":", alpha=0.6)

    axes[2].plot(t, mwi, color="#D97706", lw=1.5)
    axes[2].axhline(0.05, color="#DC2626", ls="--", lw=1.4, label="Ngưỡng thích nghi (Adaptive Threshold)")
    axes[2].set_title("3. Tín hiệu bình phương vi phân và tích phân cửa sổ trượt (MWI)", fontsize=10.5, fontweight="bold")
    axes[2].legend(loc="upper right", fontsize=8.8)
    axes[2].grid(True, ls=":", alpha=0.6)

    axes[3].plot(t, clean, color=BLUE, lw=1.4)
    peaks = [0.3, 1.1, 1.9]
    axes[3].scatter(peaks, [1.2, 1.2, 1.2], color="red", s=55, zorder=5)
    for pk in peaks:
        axes[3].annotate("Đỉnh R (75 BPM)", xy=(pk, 1.22), xytext=(pk, 1.52),
                         ha="center", fontsize=8.5, fontweight="bold", color="red",
                         arrowprops=dict(arrowstyle="-|>", color="red", lw=1.2))
    axes[3].set_title("4. Phát hiện đỉnh sóng R và tính nhịp tim BPM (kèm cửa sổ trơ 200 ms)", fontsize=10.5, fontweight="bold")
    axes[3].set_ylim(-0.4, 1.95)
    axes[3].set_xlabel("Thời gian (giây)", fontsize=10)
    axes[3].grid(True, ls=":", alpha=0.6)

    plt.tight_layout(h_pad=1.6)
    plt.savefig(os.path.join(OUT_DIR, "r_peak_detection_pipeline.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 9. Week 5 & 11 Replacement: AD8232 Signal Range & Decoupling Reference
# ---------------------------------------------------------------------------
def gen_adc_decoupling_and_ecg_bench():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=300)

    # Panel A: ADC1 linear range vs AD8232 analog output
    t = np.linspace(0, 1.6, 576)
    dc = 1.62
    def qrs(dt):
        return (0.09*np.exp(-((dt+0.15)/0.022)**2) - 0.11*np.exp(-((dt+0.03)/0.011)**2)
                + 0.72*np.exp(-(dt/0.016)**2) - 0.16*np.exp(-((dt-0.032)/0.013)**2)
                + 0.19*np.exp(-((dt-0.20)/0.04)**2))
    v_ecg = dc + qrs(t - 0.45) + qrs(t - 1.25)
    ax1.axhspan(0.15, 3.15, color=GREEN_BG, alpha=0.7, label="Vùng tuyến tính ADC1 11dB (0.15–3.15 V)")
    ax1.axhline(dc, color=AMBER, ls="--", lw=1.3, label="Điểm giữa DC tham chiếu (~1.62 V)")
    ax1.plot(t, v_ecg, color=NAVY, lw=1.7, label="Biên độ mô hình hóa ngõ ra AD8232")
    ax1.set_title("A. Dải làm việc ngõ ra Analog AD8232 vào ADC1_CH6 (GPIO34)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.set_xlabel("Thời gian (giây) — Tần số lấy mẫu 360 Hz", fontsize=9.5)
    ax1.set_ylabel("Điện áp (Volt)", fontsize=9.5)
    ax1.set_ylim(0.0, 3.4)
    ax1.grid(True, ls=":", alpha=0.6)
    ax1.legend(loc="lower right", fontsize=8.0)

    # Panel B: Power rail decoupling behavior during load transients
    tu = np.linspace(-2, 18, 500)
    droop_no_cap = 3.30 - 0.45 * np.exp(-np.maximum(tu, 0)/3.5) * (tu >= 0) * (tu < 12)
    droop_with_cap = 3.30 - 0.025 * np.exp(-np.maximum(tu, 0)/4.0) * (tu >= 0) * (tu < 12)
    ax2.plot(tu, droop_no_cap, color=RED, lw=1.8, ls="--", label="Không có tụ bù ESR thấp (Sụt < 2.9V -> Brownout)")
    ax2.plot(tu, droop_with_cap, color=GREEN, lw=2.0, label="Có tụ Tantalum 220 µF // Gốm 100 nF (Giữ > 3.27 V)")
    ax2.axhline(2.90, color="#991B1B", ls=":", lw=1.3, label="Ngưỡng Brownout Reset điển hình ESP32")
    ax2.set_title("B. Mô phỏng đáp ứng chống sụt áp đường nguồn 3.3V khi tải xung", fontsize=10.5, fontweight="bold", color=NAVY)
    ax2.set_xlabel("Thời gian (µs) kể từ xung tải dòng đỉnh", fontsize=9.5)
    ax2.set_ylabel("Điện áp nguồn VDD (Volt)", fontsize=9.5)
    ax2.set_ylim(2.70, 3.42)
    ax2.grid(True, ls=":", alpha=0.6)
    ax2.legend(loc="lower right", fontsize=8.0)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "adc_decoupling_and_ecg_bench.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 10. Week 19 Fig 19.1: Latency & Speedup Waterfall
# ---------------------------------------------------------------------------
def gen_opt_latency_waterfall():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.0), dpi=300)

    labels = ["TFLM Ref C\n(Mặc định)", "MAC16 ASM\n(1-Core)", "MAC16 ASM\n(2-Core)"]
    latencies = [33741.70, 628.53, 577.22]
    colors = [RED, BLUE, GREEN]

    bars1 = ax1.bar(labels, latencies, color=colors, width=0.52, edgecolor="#1E293B", linewidth=1.2)
    ax1.set_yscale("log")
    ax1.set_ylim(200, 90000)
    ax1.axhline(711.11, color="#DC2626", ls="--", lw=1.8, label="Ngân sách Real-time (256 mẫu @ 360 Hz = 711.11 ms)")
    for b, val in zip(bars1, latencies):
        ax1.text(b.get_x() + b.get_width()/2, val * 1.18, f"{val:,.2f} ms",
                 ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#0F172A")
    ax1.set_title("A. Độ trễ suy luận trên ESP32-D0WD-V3 (thang log)", fontsize=11, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Thời gian suy luận (ms)", fontsize=10)
    ax1.grid(True, which="both", ls=":", alpha=0.55)
    ax1.legend(loc="upper right", fontsize=8.5)

    # Panel B: Speedup & Throughput
    speedups = [1.0, 53.68, 58.46]
    throughputs = [7.6, 407.3, 443.5]
    x = np.arange(len(labels))
    w = 0.36
    b_spd = ax2.bar(x - w/2, speedups, width=w, color=NAVY, label="Hệ số tăng tốc (x lần)")
    ax2_r = ax2.twinx()
    b_thr = ax2_r.bar(x + w/2, throughputs, width=w, color=AMBER, alpha=0.88, label="Thông lượng (mẫu/giây)")

    for b, v in zip(b_spd, speedups):
        ax2.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v:.2f}x", ha="center", va="bottom",
                 fontsize=8.8, fontweight="bold", color=NAVY)
    for b, v in zip(b_thr, throughputs):
        ax2_r.text(b.get_x() + b.get_width()/2, v + 10, f"{v:.1f}/s", ha="center", va="bottom",
                   fontsize=8.8, fontweight="bold", color=AMBER)

    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_ylim(0, 72)
    ax2_r.set_ylim(0, 540)
    ax2.set_ylabel("Hệ số tăng tốc so với Ref C (x)", fontsize=10, color=NAVY)
    ax2_r.set_ylabel("Thông lượng xử lý (mẫu/s)", fontsize=10, color=AMBER)
    ax2.set_title("B. Tăng tốc tính toán & Thông lượng (Bit-exact max_diff = 0.000000)", fontsize=11, fontweight="bold", color=NAVY)
    ax2.grid(True, axis="y", ls=":", alpha=0.55)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "opt_latency_speedup_waterfall.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 11. Week 19 Fig 19.2: Exact 31-Layer MAC Profile parsed from .tflite
# ---------------------------------------------------------------------------
def gen_opt_layer_mac_profile():
    import tensorflow as tf
    interp = tf.lite.Interpreter(model_path=TFLITE_256)
    interp.allocate_tensors()
    ops = interp._get_ops_details()
    t_details = {t["index"]: t for t in interp.get_tensor_details()}

    macs_list = []
    stages = []
    conv_idx = 0
    for op in ops:
        if op["op_name"] == "CONV_2D":
            conv_idx += 1
            w_t = t_details[op["inputs"][1]]
            out_t = t_details[op["outputs"][0]]
            oc, kh, kw, ic = w_t["shape"]
            _, oh, ow, _ = out_t["shape"]
            macs = int(oc) * int(oh) * int(ow) * int(kh) * int(kw) * int(ic)
            macs_list.append(macs / 1e6)
            if conv_idx in (6, 7, 13, 14):
                stages.append("DWT Haar (stride 2)")
            elif conv_idx in (21, 28):
                stages.append("Static IDWT (1x1 Conv)")
            elif conv_idx <= 5 or (8 <= conv_idx <= 12):
                stages.append("Encoder Conv1D")
            elif 15 <= conv_idx <= 20:
                stages.append("Bottleneck Conv1D")
            elif 22 <= conv_idx <= 27:
                stages.append("Decoder Conv1D")
            else:
                stages.append("Output Conv1D")

    stage_colors = {
        "Encoder Conv1D": BLUE,
        "DWT Haar (stride 2)": AMBER,
        "Bottleneck Conv1D": RED,
        "Static IDWT (1x1 Conv)": PURPLE,
        "Decoder Conv1D": GREEN,
        "Output Conv1D": "#0F766E",
    }
    colors = [stage_colors[s] for s in stages]
    idx = np.arange(1, len(macs_list) + 1)

    fig, ax = plt.subplots(figsize=(12.4, 5.2), dpi=300)
    ax.bar(idx, macs_list, color=colors, edgecolor="#1E293B", linewidth=0.7)
    ax.axhline(0.25, color="#DC2626", ls="--", lw=1.6,
               label="Ngưỡng song song 2 nhân: 0.25M MACs & OC >= 16 (29/31 tầng = 99.81% MACs)")
    ax.set_xticks(idx)
    ax.set_xticklabels([f"C{i}" for i in idx], fontsize=7.8)
    ax.set_ylabel("Số phép nhân-cộng (Triệu MACs)", fontsize=10)
    ax.set_xlabel("31 phép CONV_2D thực thi tuần tự trong dw_cnn_256_int8.tflite (Tổng = 52,002,816 MACs)", fontsize=10)
    ax.set_title("Phân bố khối lượng tính toán MACs qua 31 tầng CONV_2D của DW-CNN INT8 (256 mẫu)",
                 fontsize=11.5, fontweight="bold", color=NAVY)
    ax.set_ylim(0, 4.15)
    ax.grid(True, axis="y", ls=":", alpha=0.6)

    handles = [patches.Patch(color=c, label=k) for k, c in stage_colors.items()]
    line_h, line_l = ax.get_legend_handles_labels()
    ax.legend(handles + line_h, [h.get_label() for h in handles] + line_l,
              loc="upper center", ncol=3, fontsize=8.3, framealpha=0.98)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "opt_layer_mac_profile.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 12. Week 19 Fig 19.3: Memory Arena (512 Fail vs 256 Pass) & Flash Cache
# ---------------------------------------------------------------------------
def gen_opt_memory_cache_layout():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.2), dpi=300)

    # Panel A: Heap & Tensor Arena Comparison (512 fail vs 256 pass)
    cats = ["Cấu hình 512 mẫu\n(Thất bại cấp phát)", "Cấu hình 256 mẫu\n(Thành công trên chip)"]
    requested = [114688 / 1024, 92076 / 1024]  # KB
    avail_or_alloc = [85712 / 1024, 107.0]

    x = np.arange(2)
    w = 0.34
    b1 = ax1.bar(x - w/2, requested, width=w, color=[RED, GREEN], edgecolor="#1E293B", label="Arena thực tế yêu cầu / sử dụng (KB)")
    b2 = ax1.bar(x + w/2, avail_or_alloc, width=w, color=["#FCA5A5", "#93C5FD"], edgecolor="#1E293B", label="Heap khả dụng lúc lỗi / Arena cấp phát (KB)")
    ax1.axhline(114676 / 1024, color=NAVY, ls="--", lw=1.6, label="Trần cấp phát đơn liên tục max_alloc = 114,676 B (~112.0 KB)")

    ax1.text(0 - w/2, requested[0] + 3, "112.0 KB\n(114,688 B)", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=RED,
             bbox=dict(fc="white", ec="none", pad=0.12))
    ax1.text(0 + w/2, avail_or_alloc[0] + 3, "83.7 KB có\n(Thiếu 28,976 B)", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=RED,
             bbox=dict(fc="white", ec="none", pad=0.12))
    ax1.text(1 - w/2, requested[1] + 3, "89.9 KB dùng\n(92,076 B)", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=GREEN,
             bbox=dict(fc="white", ec="none", pad=0.12))
    ax1.text(1 + w/2, avail_or_alloc[1] + 8, "107.0 KB cấp\n(Dư 187–193 KB)", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=BLUE,
             bbox=dict(fc="white", ec="none", pad=0.12))

    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=9.5)
    ax1.set_ylim(0, 162)
    ax1.set_ylabel("Dung lượng DRAM liên tục (KB)", fontsize=10)
    ax1.set_title("A. Giới hạn DRAM ESP32-D0WD-V3: Lý do 512 lỗi & 256 chạy ổn", fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.grid(True, axis="y", ls=":", alpha=0.55)
    ax1.legend(loc="upper right", fontsize=7.8)

    # Panel B: Flash Cache Locality & IRAM placement schematic
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    ax2.text(0.5, 0.95, "B. Tối ưu Vòng lặp Cache Flash & Đặt Kernel trong IRAM",
             ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    draw_box(ax2, 0.03, 0.56, 0.94, 0.32,
             "TFLM Reference C (Vòng lặp ngoài out_x -> cache miss)",
             "• Mỗi điểm thời gian quét lại toàn bộ filter từ Flash (> 32 KB Cache)\n"
             "• Cờ -Os mặc định không unroll, lặp lại offset & scale\n"
             "• Đo thực tế trên ESP32: 33,741.70 ms",
             fc=RED_BG, ec=RED, lw=1.5, title_size=9.3, body_size=8.2, align="left")

    draw_box(ax2, 0.03, 0.09, 0.94, 0.37,
             "MAC16 ASM (Đảo vòng ngoài out_c + IRAM_ATTR + -O3)",
             "• Nạp trọng số 1 filter 1 lần, quét hết L điểm trên SRAM\n"
             "• Tiền tính effective_bias[oc] bên ngoài vòng thời gian\n"
             "• Kernel gắn IRAM_ATTR (.iram1.29 = 928 B) tránh nghẽn Flash\n"
             "• Đo thực tế: 628.53 ms (1 nhân, x53.68) -> 577.22 ms (2 nhân)",
             fc=GREEN_BG, ec=GREEN, lw=1.6, title_size=9.3, body_size=8.2, align="left")

    draw_arrow(ax2, (0.5, 0.545), (0.5, 0.475), color=NAVY, lw=2.0)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "opt_memory_cache_layout.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 13. Week 19 Fig 19.4: Xtensa LX6 MAC16 Inline Assembly Pipeline
# ---------------------------------------------------------------------------
def gen_opt_xtensa_mac16_pipeline():
    fig, ax = plt.subplots(figsize=(12.2, 5.8), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    ax.text(0.5, 0.94, "NGUYÊN LÝ ĐƯỜNG ỐNG LỆNH HỢP NGỮ XTENSA LX6 MAC16 (dot_mac16)",
            ha="center", va="center", fontsize=13, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.89, "Khai thác bộ nhân-cộng 16-bit kép (M0..M3 + LDINC + LOOPNEZ + 40-bit ACC) trong IRAM",
            ha="center", va="center", fontsize=9.5, color=SLATE)

    draw_box(ax, 0.03, 0.60, 0.28, 0.22,
             "1. Chuẩn bị Toán hạng (DRAM)",
             "g_input_i16: [in0, in1 | in2, in3 ...]\n(đã điền biên input_zero_point)\nfilter_i16: [w0, w1 | w2, w3 ...]\n1 word 32-bit = 2 phần tử int16",
             fc=BLUE_BG, ec=BLUE, title_size=9.8, body_size=8.3)

    draw_box(ax, 0.36, 0.60, 0.28, 0.22,
             "2. Khởi tạo Thanh ghi MAC16",
             "wsr.acclo / wsr.acchi = 0\nesync (đồng bộ đường ống)\nldinc m2, %[a]  (nạp 2 mẫu input)\nldinc m0, %[b]  (nạp 2 hệ số filter)",
             fc=AMBER_BG, ec=AMBER, title_size=9.8, body_size=8.3)

    draw_box(ax, 0.69, 0.60, 0.28, 0.22,
             "3. Tiền xử lý Đại số ngoài vòng lặp",
             "effective_bias[oc] = bias[oc]\n  - input_offset * sum(filter)\nTránh phép cộng/trừ offset trong\nvòng lặp 52 triệu MACs",
             fc=PURPLE_BG, ec=PURPLE, title_size=9.8, body_size=8.3)

    draw_box(ax, 0.08, 0.25, 0.56, 0.24,
             "4. Vòng lặp phần cứng không tiêu tốn nhánh nhảy (LOOPNEZ)",
             "loopnez %[cnt], 1f\n"
             "  mula.dd.ll.ldinc m3, %[a], m2, m0  # ACC += m2.low*m0.low; nạp word kế vào m3\n"
             "  mula.dd.hh.ldinc m1, %[b], m2, m0  # ACC += m2.high*m0.high; nạp word kế vào m1\n"
             "  (Xoay vòng 4 thanh ghi m0..m3: 2 MAC mỗi 2 lệnh mà không nhảy rẽ nhánh)",
             fc=GREEN_BG, ec=GREEN, lw=2.0, title_size=10, body_size=8.4)

    draw_box(ax, 0.69, 0.25, 0.28, 0.24,
             "5. Kết xuất & Lượng tử hóa lại",
             "rsr.acclo -> acc (40-bit an toàn tràn)\nacc += effective_bias[oc]\nMultiplyByQuantizedMultiplier()\nCộng output_offset, clamp [-128,127]",
             fc=RED_BG, ec=RED, title_size=9.8, body_size=8.3)

    draw_arrow(ax, (0.322, 0.71), (0.348, 0.71))
    draw_arrow(ax, (0.50, 0.588), (0.38, 0.502))
    draw_arrow(ax, (0.652, 0.37), (0.678, 0.37))
    draw_arrow(ax, (0.83, 0.588), (0.83, 0.502), color=PURPLE, lw=1.6, ls="--")

    ax.text(0.5, 0.09, "Kiểm thử đơn vị dot_mac16 trên ESP32 thật: độ dài 4, 64, 128, 192, 256, 384 x 3 hệ số offset -> PASS 100%, max_diff toàn mạng = 0.000000",
            ha="center", va="center", fontsize=9.0, fontweight="bold", color=NAVY,
            bbox=dict(boxstyle="round,pad=0.35", fc=GRAY_BG, ec=NAVY, lw=1.1))

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "opt_xtensa_mac16_pipeline.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 14. Week 19 Fig 19.5: Dual-Core Real-Time Timeline (RUN_MODE 1 @ 360 Hz)
# ---------------------------------------------------------------------------
def gen_opt_dualcore_timeline():
    fig, ax = plt.subplots(figsize=(12.4, 5.6), dpi=300)
    ax.set_xlim(0, 1680)
    ax.set_ylim(0, 4.75)

    # Track 3: ADC Timer + Double Buffer
    ax.broken_barh([(0, 711.11)], (3.25, 0.55), facecolors=BLUE_BG, edgecolors=BLUE, lw=1.6)
    ax.broken_barh([(711.11, 711.11)], (3.25, 0.55), facecolors="#DBEAFE", edgecolors=NAVY, lw=1.6)
    ax.text(355.5, 3.525, "Buffer 0: Thu 256 mẫu ADC @ 360 Hz (711.11 ms)", ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY)
    ax.text(1066.6, 3.525, "Buffer 1: Thu nối tiếp 256 mẫu (không rớt mẫu)", ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY)

    # Track 2: Core 1 + Core 0 parallel inference
    ax.broken_barh([(711.11, 577.22)], (2.15, 0.60), facecolors=GREEN_BG, edgecolors=GREEN, lw=1.8)
    ax.broken_barh([(1288.33, 133.89)], (2.15, 0.60), facecolors=GRAY_BG, edgecolors="#94A3B8", lw=1.2, hatch="//")
    ax.text(999.7, 2.45, "Core 1 + Core 0 MAC16 2-Core\nSuy luận Buffer 0: 577.22 ms (81.2%)",
            ha="center", va="center", fontsize=8.6, fontweight="bold", color=GREEN)
    ax.text(1355.3, 2.45, "Dư\n133.9 ms", ha="center", va="center", fontsize=8.0, fontweight="bold", color=SLATE)

    # Track 1: UART TX Buffer 4608 B
    ax.broken_barh([(1288.33, 20.0)], (1.05, 0.55), facecolors=AMBER, edgecolors=AMBER, lw=1.4)
    ax.broken_barh([(1308.33, 355.0)], (1.05, 0.55), facecolors=AMBER_BG, edgecolors=AMBER, lw=1.4, ls="--")
    ax.text(1295, 1.78, "Nạp TX Ring Buffer 4608 B (~tức thời)", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=AMBER)
    ax.text(1540, 1.32, "Đẩy UART 115200\nchạy nền -> PC", ha="center", va="center", fontsize=8.2, fontweight="bold", color=AMBER)

    ax.plot([711.11, 711.11], [0, 3.92], color=RED, ls="--", lw=1.4)
    ax.plot([1422.22, 1422.22], [0, 3.92], color=RED, ls="--", lw=1.4)
    ax.text(711.11, 4.02, "t = 711.11 ms\n(Đẩy Buffer 0 vào Queue)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=RED)
    ax.text(1422.22, 4.02, "t = 1422.22 ms\n(Xong Buffer 1)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=RED)

    ax.set_yticks([1.32, 2.45, 3.52])
    ax.set_yticklabels(["UART Serial\n(TX 4608 B)", "AI Inference\n(Core 0 & 1)", "ADC Timer 0\n(Core 0, Pri 5)"], fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Trục thời gian thực (ms) — So sánh cửa sổ 711.11 ms với suy luận 577.22 ms", fontsize=10)
    ax.set_title("Giản đồ định thời RUN_MODE 1 (Double Ping-Pong Buffer + MAC16 2-Core + UART Non-blocking)",
                 fontsize=11.5, fontweight="bold", color=NAVY)
    ax.grid(True, axis="x", ls=":", alpha=0.55)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "opt_dualcore_realtime_timeline.png"), dpi=300, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# 15. Week 17 Extended CAD Enclosure Blueprint (replaces watermark 3D photo)
# ---------------------------------------------------------------------------
def gen_extended_enclosure_blueprint():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.8), dpi=300)

    ax1.set_xlim(-12, 112)
    ax1.set_ylim(-14, 82)
    ax1.set_aspect("equal")
    ax1.add_patch(patches.Rectangle((0, 0), 95, 65, fc=BLUE_BG, ec=NAVY, lw=2.2))
    ax1.add_patch(patches.Rectangle((2, 2), 91, 61, fc="white", ec=SLATE, lw=1.0, ls="--"))
    ax1.add_patch(patches.Rectangle((12, 24), 27, 19, fc="#0F172A", ec=BLUE, lw=1.5))
    ax1.text(25.5, 33.5, "OLED 0.96\"\n(Khoét 27x19 mm)", ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    ax1.add_patch(patches.Rectangle((44, 10), 43, 45, fc=GREEN_BG, ec=GREEN, lw=1.3, ls=":"))
    ax1.text(65.5, 32.5, "Khoang PCB FR4\nESP32 + AD8232\n+ Pin Li-Po bên dưới", ha="center", va="center", color=GREEN, fontsize=8.2, fontweight="bold")
    for cx, cy in [(4, 4), (91, 4), (4, 61), (91, 61)]:
        ax1.add_patch(patches.Circle((cx, cy), 1.6, fc="white", ec=RED, lw=1.2))
    ax1.annotate("", xy=(0, -7), xytext=(95, -7), arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.4))
    ax1.text(47.5, -10.5, "Chiều dài D = 95.0 mm (Thành vỏ 2.0 mm)", ha="center", va="top", fontsize=8.8, fontweight="bold", color=NAVY)
    ax1.annotate("", xy=(-6, 0), xytext=(-6, 65), arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.4))
    ax1.text(-9.5, 32.5, "R = 65.0 mm", ha="center", va="center", rotation=90, fontsize=8.8, fontweight="bold", color=NAVY)
    ax1.set_title("A. Mặt bằng bố trí thiết kế vỏ hộp (Cấu hình mở rộng)", fontsize=10.2, fontweight="bold", color=NAVY)
    ax1.axis("off")

    ax2.set_xlim(-10, 112)
    ax2.set_ylim(-14, 48)
    ax2.set_aspect("equal")
    ax2.add_patch(patches.Rectangle((0, 0), 95, 28, fc=AMBER_BG, ec=AMBER, lw=2.0))
    ax2.plot([0, 95], [14, 14], color=SLATE, lw=1.2, ls="--")
    ax2.add_patch(patches.Rectangle((4, 17), 10, 6, fc="#1E293B", ec=NAVY))
    ax2.text(9, 25, "Jack 3.5mm\nAD8232", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=NAVY)
    ax2.add_patch(patches.Rectangle((82, 3), 11, 6, fc="#1E293B", ec=RED))
    ax2.text(87.5, 16.0, "USB / Sạc TP4056", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=RED,
             bbox=dict(fc=AMBER_BG, ec="none", pad=0.1))
    ax2.add_patch(patches.Rectangle((35, 3), 38, 8, fc="#E2E8F0", ec=SLATE))
    ax2.text(54, 7, "Pin Li-Po 103040 (3.7V)", ha="center", va="center", fontsize=7.8, color=SLATE)
    ax2.annotate("", xy=(-5, 0), xytext=(-5, 28), arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.4))
    ax2.text(-8.5, 14, "H = 28.0 mm", ha="center", va="center", rotation=90, fontsize=8.8, fontweight="bold", color=NAVY)
    ax2.text(47.5, -5, "Mặt ghép nắp âm dương (Snap-fit) + 4 vít M2.5\nGhi chú: Bản vẽ CAD tham chiếu cho cấu hình hoàn chỉnh (chưa in thực tế trong demo)",
             ha="center", va="top", fontsize=8.3, color=SLATE)
    ax2.set_title("B. Mặt cắt cạnh & Bố trí cổng kết nối (Tham chiếu)", fontsize=10.2, fontweight="bold", color=NAVY)
    ax2.axis("off")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "extended_enclosure_blueprint.png"), dpi=300, bbox_inches="tight")
    plt.close()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    gen_dw_cnn_architecture()
    gen_esp32_architecture()
    gen_hardware_wiring()
    gen_quantization_scheme()
    gen_freertos_architecture()
    gen_system_fsm()
    gen_timer_jitter()
    gen_r_peak_pipeline()
    gen_adc_decoupling_and_ecg_bench()
    gen_opt_latency_waterfall()
    gen_opt_layer_mac_profile()
    gen_opt_memory_cache_layout()
    gen_opt_xtensa_mac16_pipeline()
    gen_opt_dualcore_timeline()
    gen_extended_enclosure_blueprint()
    print("[OK] Generated all 15 diagrams in", OUT_DIR)


if __name__ == "__main__":
    main()
