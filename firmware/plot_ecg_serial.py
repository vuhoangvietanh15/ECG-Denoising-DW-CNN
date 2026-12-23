#!/usr/bin/env python3
"""Thu thập, vẽ đồ thị live và xuất CSV / WAV / WFDB + báo cáo chuẩn ECG-1 từ ESP32.

Hỗ trợ các định dạng dòng từ ESP32:
  1) ECG-1 live:  L,ts_us,raw_mv,iir_mv,dwcnn_mv,sqi,flags,dt_us,dropped
  2) Live cũ:     raw_value,denoised_value
  3) Self-test:   sample_index,raw_value,denoised_value,ground_truth
"""

import argparse
import csv
import json
import math
import os
import queue
import sys
import threading
import time
from collections import deque


def parse_row(line):
    """Phân tách một dòng dữ liệu từ Serial; trả về tuple (kind, payload) hoặc None."""
    s = line.strip()
    if not s:
        return None
    fields = s.split(",")
    if fields[0] == "L" and len(fields) == 9:
        try:
            ts_us = int(fields[1])
            raw_mv = float(fields[2])
            iir_mv = float(fields[3])
            dwcnn_mv = float(fields[4])
            sqi = int(fields[5])
            flags = int(fields[6])
            dt_us = int(fields[7])
            dropped = int(fields[8])
            if not all(math.isfinite(v) for v in (raw_mv, iir_mv, dwcnn_mv)):
                return None
            return ("ecg1", (ts_us, raw_mv, iir_mv, dwcnn_mv, sqi, flags, dt_us, dropped))
        except ValueError:
            return None

    if len(fields) not in (2, 4):
        return None
    try:
        numbers = [float(field.strip()) for field in fields]
    except ValueError:
        return None
    if not all(math.isfinite(value) for value in numbers):
        return None
    if len(numbers) == 2:
        return ("legacy2", numbers)
    return ("legacy4", (numbers[0], numbers[1:]))


def choose_port(requested, list_ports):
    ports = list(list_ports.comports())
    if requested != "auto":
        return requested
    if len(ports) == 1:
        return ports[0].device
    if not ports:
        raise RuntimeError("Không tìm thấy cổng serial. Hãy cắm ESP32 hoặc chỉ định --port.")
    found = ", ".join(f"{port.device} ({port.description})" for port in ports)
    raise RuntimeError(f"Có nhiều cổng serial: {found}. Chạy lại với --port TEN_CONG.")


def calc_window_drift_mv(arr):
    """Tính trung bình độ trôi đường nền (max - min mean các đoạn 64 mẫu) trên các cửa sổ 256 mẫu."""
    import numpy as np
    n = len(arr)
    if n < 64:
        return 0.0
    win = 256 if n >= 256 else n
    drifts = []
    for start in range(0, n - win + 1, win):
        seg = arr[start:start + win]
        chunks = [seg[k:k + 64] for k in range(0, len(seg) - 63, 64)]
        if chunks:
            means = [float(np.mean(c)) for c in chunks]
            drifts.append(max(means) - min(means))
    return float(np.mean(drifts)) if drifts else 0.0


def calc_band_peak_50hz(arr, fs, f_lo=48.5, f_hi=51.5):
    """Ước lượng đỉnh nhiễu điện lưới quanh 50 Hz (Hann-windowed FFT)."""
    import numpy as np
    if len(arr) < 64:
        return 0.0
    s = np.asarray(arr, dtype=np.float64)
    s = s - np.mean(s)
    w = np.hanning(len(s))
    spec = np.abs(np.fft.rfft(s * w)) * 2.0 / np.sum(w)
    fr = np.fft.rfftfreq(len(s), 1.0 / fs)
    mask = (fr >= f_lo) & (fr <= f_hi)
    if not np.any(mask):
        return 0.0
    return float(np.max(spec[mask]))


def export_all_formats(save_dir, fs, records, bench_lines, elapsed_s):
    """Xuất WAV, WFDB (.dat + .hea) và báo cáo thống kê Jitter / Mất mẫu / SQI."""
    import numpy as np
    from scipy.io import wavfile
    import wfdb

    os.makedirs(save_dir, exist_ok=True)
    n = len(records["raw_mv"])
    if n == 0:
        print("[!] Không có mẫu ECG-1 nào để xuất WAV/WFDB/Report.")
        return

    raw_arr = np.asarray(records["raw_mv"], dtype=np.float64)
    iir_arr = np.asarray(records["iir_mv"], dtype=np.float64)
    dwcnn_arr = np.asarray(records["dwcnn_mv"], dtype=np.float64)
    dt_arr = np.asarray(records["dt_us"], dtype=np.float64)
    sqi_arr = np.asarray(records["sqi"], dtype=np.float64)
    flags_arr = np.asarray(records["flags"], dtype=np.int32)
    dropped_total = int(records["dropped_total"][-1]) if records["dropped_total"] else 0

    # 1. Xuất WAV 3 kênh PCM 16-bit @ fs (scale ±5.0 mV -> ±32767)
    wav_path = os.path.join(save_dir, "ecg_recording.wav")
    scale_mv = 5.0
    stacked = np.column_stack([raw_arr, iir_arr, dwcnn_arr])
    clipped = np.clip(stacked / scale_mv, -1.0, 1.0)
    pcm16 = np.round(clipped * 32767.0).astype(np.int16)
    wavfile.write(wav_path, int(round(fs)), pcm16)

    # 2. Xuất WFDB (.dat + .hea) tương thích PhysioNet
    wfdb.wrsamp(
        record_name="ecg_wfdb",
        fs=int(round(fs)),
        units=["mV", "mV", "mV"],
        sig_name=["RAW", "IIR_FILT", "DWCNN_FILT"],
        p_signal=stacked,
        fmt=["16", "16", "16"],
        comments=["ESP32 ECG-1 + AD8232 + IIR Biquad + DW-CNN INT8 MAC16"],
        write_dir=save_dir,
    )

    # 3. Tính các chỉ số định lượng ECG-1 & Cascade Anti-Clip
    target_dt_us = 1e6 / fs
    valid_dt = dt_arr[1:] if len(dt_arr) > 1 else dt_arr
    jitter_ms = np.abs(valid_dt - target_dt_us) / 1000.0
    total_expected = n + dropped_total
    loss_pct = (100.0 * dropped_total / total_expected) if total_expected > 0 else 0.0

    # Tính tần số lấy mẫu thực đo từ tổng dt_us
    total_time_s = float(np.sum(valid_dt)) / 1e6 if len(valid_dt) > 0 else elapsed_s
    actual_fs = (len(valid_dt) / total_time_s) if total_time_s > 0 else fs

    lead_off_mask = (flags_arr & 0x01) != 0
    raw_sat_mask = (flags_arr & 0x02) != 0
    repaired_mask = (flags_arr & 0x04) != 0
    clip_long_mask = (flags_arr & 0x08) != 0
    effective_clip_mask = clip_long_mask

    # Thống kê cửa sổ 256 mẫu bị loại do clip dài
    win = 256
    n_wins = n // win
    rejected_wins = 0
    valid_win_indices = []
    for w_idx in range(n_wins):
        sl = slice(w_idx * win, (w_idx + 1) * win)
        if np.any(clip_long_mask[sl]):
            rejected_wins += 1
        else:
            valid_win_indices.append(w_idx)
    rejected_windows_pct = (100.0 * rejected_wins / n_wins) if n_wins > 0 else 0.0

    # Nhiễu 50 Hz (toàn đoạn và trên các cửa sổ không clip dài)
    raw_50hz = calc_band_peak_50hz(raw_arr, fs)
    iir_50hz = calc_band_peak_50hz(iir_arr, fs)
    cas_50hz = calc_band_peak_50hz(dwcnn_arr, fs)
    att_iir_db = 20.0 * math.log10((raw_50hz + 1e-12) / (iir_50hz + 1e-12)) if raw_50hz > 0 else 0.0
    att_cas_db = 20.0 * math.log10((raw_50hz + 1e-12) / (cas_50hz + 1e-12)) if raw_50hz > 0 else 0.0

    valid_sqi_mean = float(np.mean([np.mean(sqi_arr[w_idx * win:(w_idx + 1) * win]) for w_idx in valid_win_indices])) if valid_win_indices else 0.0

    report = {
        "duration_wall_s": round(elapsed_s, 2),
        "duration_timer_s": round(total_time_s, 2),
        "total_samples_received": int(n),
        "dropped_samples": dropped_total,
        "loss_pct": round(loss_pct, 6),
        "target_fs_hz": fs,
        "actual_fs_hz": round(actual_fs, 4),
        "jitter_p50_ms": round(float(np.percentile(jitter_ms, 50)), 4),
        "jitter_p95_ms": round(float(np.percentile(jitter_ms, 95)), 4),
        "jitter_p99_ms": round(float(np.percentile(jitter_ms, 99)), 4),
        "jitter_max_ms": round(float(np.max(jitter_ms)), 4),
        "baseline_drift_raw_mv": round(calc_window_drift_mv(raw_arr), 4),
        "baseline_drift_iir_mv": round(calc_window_drift_mv(iir_arr), 4),
        "baseline_drift_dwcnn_mv": round(calc_window_drift_mv(dwcnn_arr), 4),
        "peak_50hz_raw_mv": round(raw_50hz, 5),
        "peak_50hz_iir_mv": round(iir_50hz, 5),
        "peak_50hz_cascade_mv": round(cas_50hz, 5),
        "atten_50hz_iir_db": round(att_iir_db, 2),
        "atten_50hz_cascade_db": round(att_cas_db, 2),
        "sqi_mean_pct": round(float(np.mean(sqi_arr)), 2),
        "sqi_valid_windows_mean_pct": round(valid_sqi_mean, 2),
        "lead_off_pct": round(float(100.0 * np.mean(lead_off_mask)), 2),
        "saturation_pct": round(float(100.0 * np.mean(raw_sat_mask)), 2),
        "clip_repaired_pct": round(float(100.0 * np.mean(repaired_mask)), 2),
        "clip_long_pct": round(float(100.0 * np.mean(effective_clip_mask)), 2),
        "rejected_windows_count": int(rejected_wins),
        "total_windows_count": int(n_wins),
        "rejected_windows_pct": round(rejected_windows_pct, 2),
        "files": {
            "csv": os.path.join(save_dir, "ecg_recording.csv"),
            "wav": wav_path,
            "wfdb_hea": os.path.join(save_dir, "ecg_wfdb.hea"),
            "wfdb_dat": os.path.join(save_dir, "ecg_wfdb.dat"),
        },
        "onchip_benchmark_logs": bench_lines,
    }

    json_path = os.path.join(save_dir, "ecg_report.json")
    with open(json_path, "w", encoding="utf-8") as fj:
        json.dump(report, fj, ensure_ascii=False, indent=2)

    txt_path = os.path.join(save_dir, "ecg_report.txt")
    with open(txt_path, "w", encoding="utf-8") as ft:
        ft.write("=== BAO CAO THU THAP & KIEM DINH ECG-1 ===\n")
        for k, v in report.items():
            if k not in ("files", "onchip_benchmark_logs"):
                ft.write(f"{k}: {v}\n")
        if bench_lines:
            ft.write("\n--- BENCHMARK TRADE-OFF TRUC TIEP TREN CHIP ---\n")
            for bl in bench_lines:
                ft.write(bl + "\n")

    print("\n================ BAO CAO KET QUA DO ECG-1 ================")
    print(f"  Thoi gian thu (wall / timer): {report['duration_wall_s']}s / {report['duration_timer_s']}s")
    print(f"  Tong mau nhan / Mat mau:      {n} / {dropped_total} ({report['loss_pct']:.5f}%)")
    print(f"  Tan so thuc te:               {report['actual_fs_hz']} Hz (muc tieu {fs} Hz)")
    print(f"  Jitter (p50 / p95 / p99):     {report['jitter_p50_ms']} / {report['jitter_p95_ms']} / {report['jitter_p99_ms']} ms (max={report['jitter_max_ms']} ms)")
    print(f"  Baseline drift (Raw->IIR->AI):{report['baseline_drift_raw_mv']} -> {report['baseline_drift_iir_mv']} -> {report['baseline_drift_dwcnn_mv']} mV")
    print(f"  50Hz (Raw->IIR->Cascade):     {report['peak_50hz_raw_mv']} -> {report['peak_50hz_iir_mv']} ({report['atten_50hz_iir_db']:+.1f} dB) -> {report['peak_50hz_cascade_mv']} ({report['atten_50hz_cascade_db']:+.1f} dB)")
    print(f"  SQI TB (valid wins) | LO:     {report['sqi_mean_pct']}% ({report['sqi_valid_windows_mean_pct']}%) | {report['lead_off_pct']}%")
    print(f"  Clip raw | repaired | long:   {report['saturation_pct']}% | {report['clip_repaired_pct']}% | {report['clip_long_pct']}% (reject {report['rejected_windows_count']}/{report['total_windows_count']} win)")
    print(f"  Da xuat CSV, WAV, WFDB tai:   {save_dir}")
    print("===========================================================\n", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default="auto", help="Cổng ESP32 (mặc định auto)")
    parser.add_argument("--baud", type=int, default=921600, help="Tốc độ serial (mặc định 921600)")
    parser.add_argument("--fs", type=float, default=360.0, help="Tần số lấy mẫu (mặc định 360 Hz)")
    parser.add_argument("--window", type=int, default=512, help="Số điểm hiển thị đồ thị (mặc định 512)")
    parser.add_argument("--save-dir", default="", help="Thư mục lưu CSV, WAV, WFDB và báo cáo")
    parser.add_argument("--duration", type=float, default=0.0, help="Thời gian thu tự động dừng (giây; 0 = chạy tới khi tắt)")
    parser.add_argument("--headless", action="store_true", help="Chạy nền không mở GUI đồ thị (khuyên dùng cho test 30 phút)")
    parser.add_argument("--run-bench", action="store_true", help="Gửi lệnh BENCH để chạy benchmark trade-off khi kết nối")
    args = parser.parse_args()

    try:
        import serial
        from serial.tools import list_ports
        if args.save_dir:
            import numpy, scipy, wfdb  # noqa: F401
        if not args.headless:
            import matplotlib.pyplot as plt
    except ImportError as exc:
        print(f"Thiếu thư viện Python: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc

    try:
        port_name = choose_port(args.port, list_ports)
        connection = serial.Serial()
        connection.port = port_name
        connection.baudrate = args.baud
        connection.timeout = 0.2
        connection.dtr = False
        connection.rts = False
        connection.open()
    except (RuntimeError, serial.SerialException) as exc:
        print(f"Không mở được serial: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    print(f"Đang đọc {port_name} ở {args.baud} baud (duration={args.duration}s, headless={args.headless}).", flush=True)
    if args.run_bench:
        time.sleep(0.3)
        connection.write(b"BENCH\n")
        connection.flush()

    csv_file = None
    csv_writer = None
    if args.save_dir:
        os.makedirs(args.save_dir, exist_ok=True)
        csv_path = os.path.join(args.save_dir, "ecg_recording.csv")
        csv_file = open(csv_path, "w", newline="", encoding="utf-8")
        csv_writer = csv.writer(csv_file)
        csv_writer.writerow(["sample_idx", "timestamp_us", "dt_us", "raw_mv", "iir_mv", "dwcnn_mv", "sqi_pct", "flags", "dropped_total"])

    records = {
        "ts_us": [],
        "dt_us": [],
        "raw_mv": [],
        "iir_mv": [],
        "dwcnn_mv": [],
        "sqi": [],
        "flags": [],
        "dropped_total": [],
    }
    bench_lines = []
    samples_q = queue.Queue(maxsize=8192)
    stop_event = threading.Event()
    start_wall = time.monotonic()

    def process_ecg1_sample(payload):
        ts_us, raw_mv, iir_mv, dwcnn_mv, sqi, flags, dt_us, dropped = payload
        idx = len(records["raw_mv"])
        records["ts_us"].append(ts_us)
        records["dt_us"].append(dt_us)
        records["raw_mv"].append(raw_mv)
        records["iir_mv"].append(iir_mv)
        records["dwcnn_mv"].append(dwcnn_mv)
        records["sqi"].append(sqi)
        records["flags"].append(flags)
        records["dropped_total"].append(dropped)
        if csv_writer is not None:
            csv_writer.writerow([idx, ts_us, dt_us, f"{raw_mv:.4f}", f"{iir_mv:.4f}", f"{dwcnn_mv:.4f}", sqi, flags, dropped])
            if (idx & 255) == 255:
                csv_file.flush()

    def read_serial():
        last_lead_off = 0.0
        while not stop_event.is_set():
            try:
                line = connection.readline().decode("utf-8", errors="ignore")
            except (serial.SerialException, TypeError, OSError, ValueError):
                break
            if not line:
                continue
            parsed = parse_row(line)
            if parsed is None:
                text = line.strip()
                if text:
                    if text.startswith("[BENCH]"):
                        bench_lines.append(text)
                        print(text, flush=True)
                    elif text == "LEAD_OFF":
                        now = time.monotonic()
                        if now - last_lead_off >= 2.0:
                            print("[ESP32] LEAD_OFF (Chưa gắn / hở điện cực)", flush=True)
                            last_lead_off = now
                    else:
                        print(f"[ESP32] {text}", flush=True)
                continue
            try:
                samples_q.put_nowait(parsed)
            except queue.Full:
                try:
                    samples_q.get_nowait()
                except queue.Empty:
                    pass
                try:
                    samples_q.put_nowait(parsed)
                except queue.Full:
                    pass

    reader = threading.Thread(target=read_serial, daemon=True)
    reader.start()

    try:
        if args.headless:
            last_report = time.monotonic()
            while not stop_event.is_set():
                elapsed = time.monotonic() - start_wall
                if args.duration > 0 and elapsed >= args.duration:
                    break
                drained = 0
                while drained < 1024:
                    try:
                        kind, payload = samples_q.get(timeout=0.05)
                    except queue.Empty:
                        break
                    if kind == "ecg1":
                        process_ecg1_sample(payload)
                    drained += 1
                now = time.monotonic()
                if now - last_report >= 30.0:
                    n_cur = len(records["raw_mv"])
                    sqi_cur = records["sqi"][-1] if n_cur else 0
                    drop_cur = records["dropped_total"][-1] if n_cur else 0
                    print(f"[TIEN DO {elapsed:6.1f}s] Mau={n_cur} | SQI={sqi_cur}% | Dropped={drop_cur}", flush=True)
                    last_report = now
        else:
            x_data = deque(maxlen=args.window)
            raw_data = deque(maxlen=args.window)
            iir_data = deque(maxlen=args.window)
            dwcnn_data = deque(maxlen=args.window)
            figure, axis = plt.subplots(figsize=(11, 5))
            raw_line, = axis.plot([], [], color="tab:gray", linewidth=0.8, alpha=0.7, label="Raw ECG (ADC Cal)")
            iir_line, = axis.plot([], [], color="tab:orange", linewidth=1.1, label="IIR (HPF 0.3Hz + Notch 50Hz Q=6)")
            dwcnn_line, = axis.plot([], [], color="tab:blue", linewidth=1.3, label="Cascade IIR -> DW-CNN INT8")
            axis.set_xlabel("Thời gian (giây)")
            axis.set_ylabel("Biên độ (mV)")
            axis.set_title("ESP32 ECG-1 — chờ dữ liệu…")
            axis.grid(True, alpha=0.25)
            axis.legend(loc="upper right")

            live_index = 0
            last_sqi = 0

            def update():
                nonlocal live_index, last_sqi
                if args.duration > 0 and (time.monotonic() - start_wall) >= args.duration:
                    plt.close(figure)
                    return
                changed = False
                while True:
                    try:
                        kind, payload = samples_q.get_nowait()
                    except queue.Empty:
                        break
                    if kind == "ecg1":
                        process_ecg1_sample(payload)
                        _, raw_mv, iir_mv, dwcnn_mv, sqi, _, _, _ = payload
                        last_sqi = sqi
                    elif kind == "legacy2":
                        raw_mv, dwcnn_mv = payload
                        iir_mv = dwcnn_mv
                    else:
                        _, vals = payload
                        raw_mv, dwcnn_mv, _ = vals
                        iir_mv = dwcnn_mv

                    x_data.append(live_index / args.fs)
                    raw_data.append(raw_mv)
                    iir_data.append(iir_mv)
                    dwcnn_data.append(dwcnn_mv)
                    live_index += 1
                    changed = True

                if changed:
                    raw_line.set_data(x_data, raw_data)
                    iir_line.set_data(x_data, iir_data)
                    dwcnn_line.set_data(x_data, dwcnn_data)
                    axis.set_xlim(max(0.0, x_data[-1] - (args.window - 1) / args.fs), max(args.window / args.fs, x_data[-1]))
                    vis = list(raw_data) + list(iir_data) + list(dwcnn_data)
                    low, high = min(vis), max(vis)
                    margin = max((high - low) * 0.12, 0.05)
                    axis.set_ylim(low - margin, high + margin)
                    axis.set_title(f"ESP32 ECG-1 — {live_index} mẫu | SQI={last_sqi}%")
                    figure.canvas.draw_idle()

            timer = figure.canvas.new_timer(interval=40)
            timer.add_callback(update)
            timer.start()
            try:
                plt.show()
            finally:
                timer.stop()
    except KeyboardInterrupt:
        print("\n[!] Đã dừng thu theo yêu cầu người dùng.")
    finally:
        # Xả nốt các mẫu còn lại trong queue
        while True:
            try:
                kind, payload = samples_q.get_nowait()
                if kind == "ecg1":
                    process_ecg1_sample(payload)
            except queue.Empty:
                break
        stop_event.set()
        reader.join(timeout=1.0)
        try:
            connection.close()
        except Exception:
            pass
        if csv_file is not None:
            csv_file.flush()
            csv_file.close()

    elapsed_total = time.monotonic() - start_wall
    if args.save_dir:
        export_all_formats(args.save_dir, args.fs, records, bench_lines, elapsed_total)


if __name__ == "__main__":
    main()
