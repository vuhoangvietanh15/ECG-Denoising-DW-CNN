#!/usr/bin/env python3
"""Plot ECG samples streamed by esp32_ecg_dwcnn over USB serial.

Accepted data rows:
  live mode:   raw_value,denoised_value
  self-test:   sample_index,raw_value,denoised_value,ground_truth

Non-numeric startup/log lines and CSV headers are ignored.
"""

import argparse
import math
import queue
import sys
import threading
from collections import deque


def parse_row(line):
    """Return (x, values), or None for headers/logs/unsupported rows."""
    fields = line.strip().split(",")
    if len(fields) not in (2, 4):
        return None
    try:
        numbers = [float(field.strip()) for field in fields]
    except ValueError:
        return None
    if not all(math.isfinite(value) for value in numbers):
        return None
    if len(numbers) == 2:
        return None, numbers
    return numbers[0], numbers[1:]


def choose_port(requested, list_ports):
    ports = list(list_ports.comports())
    if requested != "auto":
        return requested
    if len(ports) == 1:
        return ports[0].device
    if not ports:
        raise RuntimeError("Không tìm thấy cổng serial. Hãy cắm ESP32 hoặc chỉ định --port.")
    found = ", ".join(f"{port.device} ({port.description})" for port in ports)
    raise RuntimeError(
        f"Có nhiều cổng serial: {found}. Chạy lại với --port TEN_CONG."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default="auto", help="Cổng ESP32, ví dụ /dev/ttyUSB0; mặc định tự tìm nếu chỉ có một cổng")
    parser.add_argument("--baud", type=int, default=115200, help="Tốc độ serial (mặc định 115200)")
    parser.add_argument("--fs", type=float, default=360.0, help="Tần số lấy mẫu để ghi trục thời gian (mặc định 360 Hz)")
    parser.add_argument("--window", type=int, default=512, help="Số điểm hiển thị (mặc định 512)")
    args = parser.parse_args()

    try:
        import serial
        from serial.tools import list_ports
        import matplotlib.pyplot as plt
        from matplotlib.animation import FuncAnimation
    except ImportError as exc:
        print(
            "Thiếu thư viện Python. Cài bằng: python3 -m pip install -r "
            "esp32_deployment/requirements-plot.txt",
            file=sys.stderr,
        )
        raise SystemExit(2) from exc

    try:
        port_name = choose_port(args.port, list_ports)
        connection = serial.Serial(port_name, args.baud, timeout=0.2)
    except (RuntimeError, serial.SerialException) as exc:
        print(f"Không mở được serial: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    print(f"Đang đọc {port_name} ở {args.baud} baud. Đóng cửa sổ đồ thị để thoát.")
    print("Đóng Serial Monitor/Serial Plotter của Arduino trước; một cổng chỉ mở được bởi một chương trình.")

    samples = queue.Queue(maxsize=4096)
    stop_reader = threading.Event()

    def read_serial():
        while not stop_reader.is_set():
            try:
                line = connection.readline().decode("utf-8", errors="ignore")
            except serial.SerialException:
                break
            if not line:
                continue
            row = parse_row(line)
            if row is None:
                continue
            try:
                samples.put_nowait(row)
            except queue.Full:
                # Discard the oldest display data so the graph stays live.
                try:
                    samples.get_nowait()
                except queue.Empty:
                    pass
                try:
                    samples.put_nowait(row)
                except queue.Full:
                    pass

    reader = threading.Thread(target=read_serial, daemon=True)
    reader.start()

    x_data = deque(maxlen=args.window)
    raw_data = deque(maxlen=args.window)
    filtered_data = deque(maxlen=args.window)
    clean_data = deque(maxlen=args.window)
    figure, axis = plt.subplots(figsize=(11, 5))
    raw_line, = axis.plot([], [], color="tab:gray", linewidth=0.9, label="ECG raw")
    filtered_line, = axis.plot([], [], color="tab:blue", linewidth=1.2, label="ECG denoised")
    clean_line, = axis.plot([], [], color="tab:green", linewidth=0.9, alpha=0.7, label="Ground truth (self-test)")
    clean_line.set_visible(False)
    axis.set_xlabel("Thời gian trong cửa sổ (giây)")
    axis.set_ylabel("Giá trị tín hiệu (theo thang model)")
    axis.set_title("ECG từ ESP32 — chờ dữ liệu serial…")
    axis.grid(True, alpha=0.25)
    axis.legend(loc="upper right")

    self_test_base = 0.0
    previous_index = None
    live_index = 0
    received = 0

    def update(_frame):
        nonlocal self_test_base, previous_index, live_index, received
        changed = False
        while True:
            try:
                x_value, values = samples.get_nowait()
            except queue.Empty:
                break

            if len(values) == 3:
                # Self-test index restarts at zero each 512-point cycle.
                index = x_value
                if previous_index is not None and index < previous_index:
                    self_test_base += args.window / args.fs
                previous_index = index
                x_value = self_test_base + index / args.fs
                raw_value, filtered_value, clean_value = values
                clean_data.append(clean_value)
                clean_line.set_visible(True)
            else:
                x_value = live_index / args.fs
                live_index += 1
                raw_value, filtered_value = values
                clean_data.append(float("nan"))

            x_data.append(x_value)
            raw_data.append(raw_value)
            filtered_data.append(filtered_value)
            received += 1
            changed = True

        if changed:
            raw_line.set_data(x_data, raw_data)
            filtered_line.set_data(x_data, filtered_data)
            clean_line.set_data(x_data, clean_data)
            axis.set_xlim(max(0.0, x_data[-1] - (args.window - 1) / args.fs), max(args.window / args.fs, x_data[-1]))
            visible_values = list(raw_data) + list(filtered_data)
            if clean_line.get_visible():
                visible_values += [value for value in clean_data if math.isfinite(value)]
            low, high = min(visible_values), max(visible_values)
            margin = max((high - low) * 0.12, 0.05)
            axis.set_ylim(low - margin, high + margin)
            axis.set_title(f"ECG từ ESP32 — {received} mẫu nhận được")
        return raw_line, filtered_line, clean_line

    animation = FuncAnimation(figure, update, interval=40, blit=False, cache_frame_data=False)
    try:
        plt.show()
    finally:
        stop_reader.set()
        connection.close()
        reader.join(timeout=1.0)
        del animation


if __name__ == "__main__":
    main()
