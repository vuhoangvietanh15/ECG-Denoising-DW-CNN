#!/usr/bin/env python3
"""Kiểm định offline bit-accurate chuỗi Anti-Clip (Hermite) -> IIR (HPF 0.30 Hz + Notch 50 Hz Q=6) -> DW-CNN INT8."""
import csv
import os
import sys
import numpy as np
import tensorflow as tf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
MODEL_PATH = os.path.join(BASE_DIR, "models", "dw_cnn_256_int8.tflite")
CAP_CSV = os.path.join(BASE_DIR, "captures", "ecg_capture_256x6", "ecg_recording.csv")
X_TEST = os.path.join(REPO_ROOT, "training", "data", "processed", "noisy_1.25dB", "X_test.npy")
Y_TEST = os.path.join(REPO_ROOT, "training", "data", "processed", "noisy_1.25dB", "Y_test.npy")

FS = 360.0
WIN = 256
HPF_FC = 0.30
NOTCH_F0 = 50.0
NOTCH_Q = 6.0
CLIP_SHORT_MAX_RUN = 10
CLIP_HERMITE_CTX = 4


def hpf_coeffs(fs, fc):
    w0 = 2.0 * np.pi * fc / fs
    alpha = np.sin(w0) / np.sqrt(2.0)
    a0 = 1.0 + alpha
    return (
        np.float32(((1.0 + np.cos(w0)) * 0.5) / a0),
        np.float32(-(1.0 + np.cos(w0)) / a0),
        np.float32(((1.0 + np.cos(w0)) * 0.5) / a0),
        np.float32((-2.0 * np.cos(w0)) / a0),
        np.float32((1.0 - alpha) / a0),
    )


def notch_coeffs(fs, f0, q):
    w0 = 2.0 * np.pi * f0 / fs
    alpha = np.sin(w0) / (2.0 * q)
    a0 = 1.0 + alpha
    return (
        np.float32(1.0 / a0),
        np.float32((-2.0 * np.cos(w0)) / a0),
        np.float32(1.0 / a0),
        np.float32((-2.0 * np.cos(w0)) / a0),
        np.float32((1.0 - alpha) / a0),
    )


def apply_anticlip_guard(raw_mv, sat_mask, max_run=CLIP_SHORT_MAX_RUN, ctx=CLIP_HERMITE_CTX):
    work = raw_mv.astype(np.float32, copy=True)
    repaired_mask = np.zeros(len(raw_mv), dtype=bool)
    long_mask = np.zeros(len(raw_mv), dtype=bool)
    n = len(raw_mv)
    i = 0
    while i < n:
        if not sat_mask[i]:
            i += 1
            continue
        j = i
        while j < n and sat_mask[j]:
            j += 1
        run_len = j - i
        did_repair = False
        if run_len <= max_run and i >= 2 and (n - j) >= 2:
            l_idx = [p for p in range(i - 1, max(-1, i - ctx - 1), -1) if not sat_mask[p]][:2]
            r_idx = [p for p in range(j, min(n, j + ctx)) if not sat_mask[p]][:2]
            if len(l_idx) == 2 and len(r_idx) == 2:
                x0, y0 = float(l_idx[0]), float(raw_mv[l_idx[0]])
                x1, y1 = float(r_idx[0]), float(raw_mv[r_idx[0]])
                m0 = float(raw_mv[l_idx[0]] - raw_mv[l_idx[1]]) / max(1.0, float(l_idx[0] - l_idx[1]))
                m1 = float(raw_mv[r_idx[1]] - raw_mv[r_idx[0]]) / max(1.0, float(r_idx[1] - r_idx[0]))
                max_slope = max(abs(m0), abs(m1), 0.1)
                m0 = float(np.clip(m0, -max_slope, max_slope))
                m1 = float(np.clip(m1, -max_slope, max_slope))
                span = x1 - x0
                for k in range(i, j):
                    t = (k - x0) / span
                    h00 = 2.0 * t**3 - 3.0 * t**2 + 1.0
                    h10 = t**3 - 2.0 * t**2 + t
                    h01 = -2.0 * t**3 + 3.0 * t**2
                    h11 = t**3 - t**2
                    val = h00 * y0 + h10 * span * m0 + h01 * y1 + h11 * span * m1
                    work[k] = np.float32(np.clip(val, -4.0, 4.0))
                    repaired_mask[k] = True
                did_repair = True
        if not did_repair:
            long_mask[i:j] = True
        i = j
    return work, repaired_mask, long_mask


def run_pre_iir(x, freeze_mask=None, use_hpf=True, warmup=128):
    hb = hpf_coeffs(FS, HPF_FC)
    nb = notch_coeffs(FS, NOTCH_F0, NOTCH_Q)
    hz1 = hz2 = nz1 = nz2 = np.float32(0.0)
    last_y = np.float32(0.0)

    def step(v):
        nonlocal hz1, hz2, nz1, nz2, last_y
        v = np.float32(v)
        if use_hpf:
            y = np.float32(hb[0] * v + hz1)
            hz1 = np.float32(hb[1] * v - hb[3] * y + hz2)
            hz2 = np.float32(hb[2] * v - hb[4] * y)
        else:
            y = v
        y2 = np.float32(nb[0] * y + nz1)
        nz1 = np.float32(nb[1] * y - nb[3] * y2 + nz2)
        nz2 = np.float32(nb[2] * y - nb[4] * y2)
        last_y = y2
        return y2

    for _ in range(warmup):
        step(x[0])

    out = np.empty(len(x), dtype=np.float32)
    for i in range(len(x)):
        if freeze_mask is not None and freeze_mask[i]:
            out[i] = last_y
        else:
            out[i] = step(x[i])
    return out


def snr_ac_db(clean, sig):
    c = clean - np.mean(clean)
    s = sig - np.mean(sig)
    return float(10.0 * np.log10((np.sum(c**2) + 1e-12) / (np.sum((c - s)**2) + 1e-12)))


def band_peak_50hz(sig):
    s = sig - np.mean(sig)
    w = np.hanning(len(s))
    spec = np.abs(np.fft.rfft(s * w)) * 2.0 / np.sum(w)
    fr = np.fft.rfftfreq(len(s), 1.0 / FS)
    return float(np.max(spec[(fr >= 48.5) & (fr <= 51.5)]))


def main():
    interp = tf.lite.Interpreter(model_path=MODEL_PATH)
    interp.allocate_tensors()
    in_d = interp.get_input_details()[0]
    out_d = interp.get_output_details()[0]

    def run_cnn(x):
        interp.set_tensor(in_d["index"], x.reshape(1, WIN, 1).astype(np.float32))
        interp.invoke()
        return interp.get_tensor(out_d["index"])[0, :, 0].copy()

    # 1. Kiểm chứng trên ecg_capture_256x6
    rows = list(csv.DictReader(open(CAP_CSV, encoding="utf-8")))
    raw = np.array([float(r["raw_mv"]) for r in rows], dtype=np.float32)
    flags = np.array([int(r["flags"]) for r in rows], dtype=np.int32)
    sat = (flags & 0x02) != 0

    work, rep_mask, long_mask = apply_anticlip_guard(raw, sat)
    pre_iir = run_pre_iir(work, freeze_mask=long_mask, use_hpf=True, warmup=128)
    cas = np.concatenate([run_cnn(pre_iir[i * WIN:(i + 1) * WIN]) for i in range(6)])

    valid_segs = [0, 2, 3, 5]
    raw_50 = np.mean([band_peak_50hz(raw[i * WIN:(i + 1) * WIN]) for i in valid_segs])
    iir_50 = np.mean([band_peak_50hz(pre_iir[i * WIN:(i + 1) * WIN]) for i in valid_segs])
    cas_50 = np.mean([band_peak_50hz(cas[i * WIN:(i + 1) * WIN]) for i in valid_segs])
    att_iir = 20.0 * np.log10((raw_50 + 1e-12) / (iir_50 + 1e-12))
    att_cas = 20.0 * np.log10((raw_50 + 1e-12) / (cas_50 + 1e-12))

    print("=== [1] REAL CAPTURE ecg_capture_256x6 ===")
    print(f"  raw_sat={sat.sum()}/{len(sat)} ({100*sat.mean():.2f}%) | repaired={rep_mask.sum()} | long={long_mask.sum()}")
    print(f"  valid_segs 50Hz: RAW={raw_50:.5f} -> IIR={iir_50:.5f} ({att_iir:+.1f} dB) -> Cascade={cas_50:.5f} ({att_cas:+.1f} dB)")
    print(f"  Seg 6 R-peak: RAW={raw[1280:1536].max():.4f} -> Hermite={work[1280:1536].max():.4f}")

    # 2. Kiểm chứng trên 60 cửa sổ MIT-BIH
    x_test = np.load(X_TEST)
    y_test = np.load(Y_TEST)
    idxs = np.linspace(0, len(x_test) - 1, 60, dtype=int)
    t = np.arange(WIN) / FS
    print("\n=== [2] MIT-BIH 60 WINDOWS BENCHMARK ===")
    for name, fn in [
        ("orig (no 50Hz)", lambda s: s),
        ("+BW + 50.0Hz(0.25)", lambda s: s + 0.60 * np.sin(2 * np.pi * 0.35 * t) + 0.25 * np.sin(2 * np.pi * 50.0 * t)),
        ("+BW + 50.7Hz(0.25)", lambda s: s + 0.60 * np.sin(2 * np.pi * 0.35 * t) + 0.25 * np.sin(2 * np.pi * 50.7 * t)),
    ]:
        old_s, new_s = [], []
        for k in idxs:
            x = fn(x_test[k, 0, :WIN].astype(np.float32))
            c = y_test[k, 0, :WIN].astype(np.float32)
            old_s.append(snr_ac_db(c, run_cnn(x)))
            new_s.append(snr_ac_db(c, run_cnn(run_pre_iir(x, use_hpf=True, warmup=128))))
        print(f"  {name:20s}: DW-CNN(raw)={np.mean(old_s):.2f} dB -> Cascade={np.mean(new_s):.2f} dB ({np.mean(new_s)-np.mean(old_s):+.2f} dB)")

    # 3. Assertions kiểm tra tiêu chí tối thiểu
    assert att_iir >= 20.0, f"IIR 50Hz attenuation too low: {att_iir:.2f} dB"
    assert att_cas >= 18.0, f"Cascade 50Hz attenuation too low: {att_cas:.2f} dB"
    print("\n[PASS] Tat ca tieu chi offline deu dat!")


if __name__ == "__main__":
    main()
