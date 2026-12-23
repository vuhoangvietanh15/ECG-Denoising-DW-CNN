#!/usr/bin/env python3
"""Generate Fritzing-style SVG wiring diagrams and a 2-tab .drawio file
for the ESP32 DevKit V1 + AD8232 ECG demo circuit.

Single source of truth for pin mapping, wire colors, and breadboard layout,
aligned with docs/hardware/DANH_SACH_LINH_KIEN_TIEP_KIEM_DEMO_ESP32_ECG.md and
firmware/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino.
"""
from __future__ import annotations

import html
import os
import sys
import xml.etree.ElementTree as ET
from typing import Dict, List, Sequence, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DRAWIO_BUILDER_DIR = "/home/vietanh/.gemini/config/skills/drawio-architect/scripts"
if DRAWIO_BUILDER_DIR not in sys.path:
    sys.path.insert(0, DRAWIO_BUILDER_DIR)

from drawio_builder import DrawioCanvas  # noqa: E402

# ---------------------------------------------------------------------------
# Single Source of Truth: Pinouts & Netlist
# ---------------------------------------------------------------------------

FONT_SANS = 'Arial, "DejaVu Sans", "Liberation Sans", sans-serif'
FONT_MONO = '"DejaVu Sans Mono", "Liberation Mono", monospace'

# Verified from esp32_ecg_dwcnn.ino (lines 36-38) & physical DevKit V1 silkscreen
ESP32_TOP_EDGE = [
    "D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5",
    "TX2", "RX2", "D4", "D2", "D15", "GND", "3V3",
]  # Antenna left -> USB right (row b in Layout B)

ESP32_BOT_EDGE = [
    "EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25",
    "D26", "D27", "D14", "D12", "GND", "D13", "VIN",
]  # Antenna left -> USB right (row j in Layout B)

AD8232_PINS = ["GND", "3.3V", "OUTPUT", "LO-", "LO+", "SDN"]

WIRES: List[Dict[str, str]] = [
    {
        "name": "Nguồn +3.3V",
        "esp32": "3V3",
        "ad8232": "3.3V",
        "color": "#DC2626",
        "color_name": "Đỏ",
        "dir": "power",
        "note": "CHỈ 3.3V — Cấm nối VIN/5V",
    },
    {
        "name": "Mass chung",
        "esp32": "GND",
        "ad8232": "GND",
        "color": "#1E293B",
        "color_name": "Đen",
        "dir": "power",
        "note": "Mass chung toàn mạch",
    },
    {
        "name": "Tín hiệu ECG",
        "esp32": "D34 (GPIO34)",
        "ad8232": "OUTPUT",
        "color": "#EA580C",
        "color_name": "Cam",
        "dir": "in",
        "note": "ADC1_CH6 (Input-Only)",
    },
    {
        "name": "Báo tuột cực +",
        "esp32": "D2 (GPIO2)",
        "ad8232": "LO+",
        "color": "#16A34A",
        "color_name": "Xanh lá",
        "dir": "in",
        "note": "Rút tạm dây này khi Upload code",
    },
    {
        "name": "Báo tuột cực -",
        "esp32": "D4 (GPIO4)",
        "ad8232": "LO-",
        "color": "#2563EB",
        "color_name": "Xanh dương",
        "dir": "in",
        "note": "Ngõ vào số báo tuột điện cực",
    },
]

RAIL_GROUPS = [(2, 6), (8, 12), (14, 18), (20, 24), (26, 30)]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


class SvgCanvas:
    """Lightweight declarative SVG builder with crisp layering."""

    def __init__(self, width: int, height: int, bg: str = "#F1F5F9") -> None:
        self.width = width
        self.height = height
        self.bg = bg
        self.defs: List[str] = []
        self.elements: List[str] = []

    def add_def(self, snippet: str) -> None:
        self.defs.append(snippet)

    def raw(self, snippet: str) -> None:
        self.elements.append(snippet)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str = "#FFFFFF",
        stroke: str = "none",
        sw: float = 1.0,
        rx: float = 0,
        opacity: float = 1.0,
        dash: str = "",
    ) -> None:
        attrs = [
            f'x="{x:.1f}"',
            f'y="{y:.1f}"',
            f'width="{w:.1f}"',
            f'height="{h:.1f}"',
            f'fill="{fill}"',
            f'stroke="{stroke}"',
            f'stroke-width="{sw}"',
        ]
        if rx:
            attrs.append(f'rx="{rx}"')
        if opacity < 1.0:
            attrs.append(f'opacity="{opacity}"')
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        self.elements.append(f"<rect {' '.join(attrs)}/>")

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: str = "#FFFFFF",
        stroke: str = "none",
        sw: float = 1.0,
        opacity: float = 1.0,
    ) -> None:
        attrs = [
            f'cx="{cx:.1f}"',
            f'cy="{cy:.1f}"',
            f'r="{r:.1f}"',
            f'fill="{fill}"',
            f'stroke="{stroke}"',
            f'stroke-width="{sw}"',
        ]
        if opacity < 1.0:
            attrs.append(f'opacity="{opacity}"')
        self.elements.append(f"<circle {' '.join(attrs)}/>")

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        stroke: str = "#1E293B",
        sw: float = 2.0,
        dash: str = "",
        marker_end: str = "",
        marker_start: str = "",
        cap: str = "round",
    ) -> None:
        attrs = [
            f'x1="{x1:.1f}"',
            f'y1="{y1:.1f}"',
            f'x2="{x2:.1f}"',
            f'y2="{y2:.1f}"',
            f'stroke="{stroke}"',
            f'stroke-width="{sw}"',
            f'stroke-linecap="{cap}"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if marker_end:
            attrs.append(f'marker-end="url(#{marker_end})"')
        if marker_start:
            attrs.append(f'marker-start="url(#{marker_start})"')
        self.elements.append(f"<line {' '.join(attrs)}/>")

    def polyline(
        self,
        pts: Sequence[Tuple[float, float]],
        stroke: str,
        sw: float = 4.0,
        fill: str = "none",
        dash: str = "",
        cap: str = "round",
        join: str = "round",
        opacity: float = 1.0,
    ) -> None:
        pstr = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        attrs = [
            f'points="{pstr}"',
            f'fill="{fill}"',
            f'stroke="{stroke}"',
            f'stroke-width="{sw}"',
            f'stroke-linecap="{cap}"',
            f'stroke-linejoin="{join}"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if opacity < 1.0:
            attrs.append(f'opacity="{opacity}"')
        self.elements.append(f"<polyline {' '.join(attrs)}/>")

    def path(
        self,
        d: str,
        stroke: str = "#1E293B",
        sw: float = 2.0,
        fill: str = "none",
        dash: str = "",
        cap: str = "round",
        join: str = "round",
    ) -> None:
        attrs = [
            f'd="{d}"',
            f'fill="{fill}"',
            f'stroke="{stroke}"',
            f'stroke-width="{sw}"',
            f'stroke-linecap="{cap}"',
            f'stroke-linejoin="{join}"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        self.elements.append(f"<path {' '.join(attrs)}/>")

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 13,
        color: str = "#0F172A",
        weight: str = "normal",
        anchor: str = "start",
        family: str = FONT_SANS,
        baseline: str = "alphabetic",
        rotate: float = 0,
    ) -> None:
        attrs = [
            f'x="{x:.1f}"',
            f'y="{y:.1f}"',
            f'font-family="{esc(family)}"',
            f'font-size="{size}"',
            f'font-weight="{weight}"',
            f'fill="{color}"',
            f'text-anchor="{anchor}"',
            f'dominant-baseline="{baseline}"',
        ]
        if rotate:
            attrs.append(f'transform="rotate({rotate} {x:.1f} {y:.1f})"')
        self.elements.append(f"<text {' '.join(attrs)}>{esc(content)}</text>")

    def pill(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        fill: str,
        text_color: str = "#FFFFFF",
        stroke: str = "none",
        size: float = 12,
        bold: bool = True,
        rx: float = 6,
    ) -> None:
        self.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.2, rx=rx)
        self.text(
            x + w / 2,
            y + h / 2 + 1,
            label,
            size=size,
            color=text_color,
            weight="bold" if bold else "normal",
            anchor="middle",
            baseline="middle",
        )

    def render(self) -> str:
        defs_xml = "\n    ".join(self.defs)
        body_xml = "\n  ".join(self.elements)
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" '
            f'height="{self.height}" viewBox="0 0 {self.width} {self.height}">\n'
            f"  <defs>\n    {defs_xml}\n  </defs>\n"
            f'  <rect x="0" y="0" width="{self.width}" height="{self.height}" fill="{self.bg}"/>\n'
            f"  {body_xml}\n"
            f"</svg>\n"
        )


def add_standard_markers(svg: SvgCanvas) -> None:
    svg.add_def(
        """<filter id="cardShadow" x="-4%" y="-4%" width="108%" height="110%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0F172A" flood-opacity="0.08"/>
    </filter>"""
    )
    for mid, col in [
        ("arrDark", "#1E293B"),
        ("arrRed", "#DC2626"),
        ("arrOrange", "#EA580C"),
        ("arrGreen", "#16A34A"),
        ("arrBlue", "#2563EB"),
    ]:
        svg.add_def(
            f'<marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{col}"/></marker>'
        )


def draw_header(svg: SvgCanvas, title: str, subtitle: str) -> None:
    svg.rect(24, 18, svg.width - 48, 76, fill="#0F172A", stroke="#1E293B", sw=1.5, rx=12)
    svg.text(48, 50, title, size=22, color="#FFFFFF", weight="bold")
    svg.text(48, 76, subtitle, size=13, color="#CBD5E1", weight="normal")
    svg.pill(
        svg.width - 280,
        34,
        234,
        42,
        "NGUỒN CHUẨN: CHỈ 3.3V",
        fill="#DC2626",
        text_color="#FFFFFF",
        size=13,
        rx=8,
    )


def draw_card(svg: SvgCanvas, x: float, y: float, w: float, h: float, title: str, badge: str = "") -> None:
    svg.raw(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#FFFFFF" '
        f'stroke="#CBD5E1" stroke-width="1.5" filter="url(#cardShadow)"/>'
    )
    svg.rect(x, y, w, 40, fill="#E2E8F0", stroke="none", rx=12)
    svg.rect(x, y + 24, w, 16, fill="#E2E8F0", stroke="none")
    svg.line(x, y + 40, x + w, y + 40, stroke="#CBD5E1", sw=1.2)
    if badge:
        svg.pill(x + 14, y + 8, 30, 24, badge, fill="#0F172A", size=12, rx=6)
        svg.text(x + 54, y + 25, title, size=15, color="#0F172A", weight="bold")
    else:
        svg.text(x + 18, y + 25, title, size=15, color="#0F172A", weight="bold")


def draw_breadboard_400(
    svg: SvgCanvas,
    x: float,
    y: float,
    pitch: float = 24.0,
    highlight_cols: Sequence[int] = (),
    highlight_rails: bool = True,
) -> Dict[str, object]:
    """Draw a 400-hole white breadboard (30 cols, rows a-e | f-j, top/bottom +/- rails)."""
    margin_x = 36.0
    total_w = 2 * margin_x + 29 * pitch
    top_plus_y = y + 24
    top_minus_y = y + 48
    row_ys = {
        "a": y + 88,
        "b": y + 88 + pitch,
        "c": y + 88 + 2 * pitch,
        "d": y + 88 + 3 * pitch,
        "e": y + 88 + 4 * pitch,
        "f": y + 88 + 6 * pitch,
        "g": y + 88 + 7 * pitch,
        "h": y + 88 + 8 * pitch,
        "i": y + 88 + 9 * pitch,
        "j": y + 88 + 10 * pitch,
    }
    bot_plus_y = y + 88 + 11.7 * pitch
    bot_minus_y = y + 88 + 12.7 * pitch
    total_h = (bot_minus_y - y) + 24

    def col_x(c: int) -> float:
        return x + margin_x + (c - 1) * pitch

    def hole_xy(row: str, col: int) -> Tuple[float, float]:
        if row == "+T":
            return (col_x(col), top_plus_y)
        if row == "-T":
            return (col_x(col), top_minus_y)
        if row == "+B":
            return (col_x(col), bot_plus_y)
        if row == "-B":
            return (col_x(col), bot_minus_y)
        return (col_x(col), row_ys[row])

    svg.rect(x, y, total_w, total_h, fill="#F8FAFC", stroke="#94A3B8", sw=2.0, rx=10)
    svg.rect(x + 8, y + 6, total_w - 16, total_h - 12, fill="#FFFFFF", stroke="#E2E8F0", sw=1.0, rx=7)

    rail_x0 = col_x(1) - 10
    rail_x1 = col_x(30) + 10
    svg.line(rail_x0, top_plus_y - 11, rail_x1, top_plus_y - 11, stroke="#EF4444", sw=2.0)
    svg.line(rail_x0, top_minus_y + 11, rail_x1, top_minus_y + 11, stroke="#2563EB", sw=2.0)
    svg.line(rail_x0, bot_plus_y - 11, rail_x1, bot_plus_y - 11, stroke="#EF4444", sw=2.0)
    svg.line(rail_x0, bot_minus_y + 11, rail_x1, bot_minus_y + 11, stroke="#2563EB", sw=2.0)

    svg.text(x + 14, top_plus_y + 4, "+", size=15, color="#DC2626", weight="bold", anchor="middle")
    svg.text(x + 14, top_minus_y + 4, "-", size=17, color="#2563EB", weight="bold", anchor="middle")
    svg.text(x + 14, bot_plus_y + 4, "+", size=15, color="#DC2626", weight="bold", anchor="middle")
    svg.text(x + 14, bot_minus_y + 4, "-", size=17, color="#2563EB", weight="bold", anchor="middle")

    if highlight_rails:
        svg.rect(col_x(2) - 8, top_plus_y - 7, col_x(30) - col_x(2) + 16, 14, fill="#FEE2E2", rx=6, opacity=0.75)
        svg.rect(col_x(2) - 8, top_minus_y - 7, col_x(30) - col_x(2) + 16, 14, fill="#DBEAFE", rx=6, opacity=0.75)

    trench_y = (row_ys["e"] + row_ys["f"]) / 2 - 9
    svg.rect(x + 12, trench_y, total_w - 24, 18, fill="#E2E8F0", stroke="#CBD5E1", sw=1.0, rx=4)
    svg.text(x + 110, trench_y + 12, "RÃNH CÁCH LY GIỮA (a-e không thông f-j)", size=10, color="#64748B", weight="bold")

    for col in highlight_cols:
        cx = col_x(col)
        svg.rect(cx - 8, row_ys["a"] - 8, 16, 4 * pitch + 16, fill="#DCFCE7", stroke="#86EFAC", sw=1.0, rx=6, opacity=0.9)

    for c in range(1, 31):
        cx = col_x(c)
        if c == 1 or c % 5 == 0 or c in highlight_cols:
            col_color = "#0F172A" if c in highlight_cols else "#64748B"
            col_w = "bold" if c in highlight_cols else "normal"
            svg.text(cx, row_ys["a"] - 14, str(c), size=10, color=col_color, weight=col_w, anchor="middle")
            svg.text(cx, row_ys["j"] + 18, str(c), size=10, color=col_color, weight=col_w, anchor="middle")

    for r, ry in row_ys.items():
        svg.text(x + 17, ry + 4, r, size=11, color="#475569", weight="bold", anchor="middle")
        svg.text(x + total_w - 17, ry + 4, r, size=11, color="#475569", weight="bold", anchor="middle")

    hole_sz = 7.4
    for g0, g1 in RAIL_GROUPS:
        for c in range(g0, g1 + 1):
            cx = col_x(c)
            for ry in (top_plus_y, top_minus_y, bot_plus_y, bot_minus_y):
                svg.rect(cx - hole_sz / 2, ry - hole_sz / 2, hole_sz, hole_sz, fill="#334155", stroke="#94A3B8", sw=0.6, rx=1.2)

    for c in range(1, 31):
        cx = col_x(c)
        for ry in row_ys.values():
            svg.rect(cx - hole_sz / 2, ry - hole_sz / 2, hole_sz, hole_sz, fill="#334155", stroke="#CBD5E1", sw=0.5, rx=1.2)

    return {"x": x, "y": y, "w": total_w, "h": total_h, "hole_xy": hole_xy, "col_x": col_x, "row_ys": row_ys}


def draw_esp32_devkit_horiz(
    svg: SvgCanvas,
    x: float,
    y: float,
    pin_pitch: float = 28.0,
    highlight_pins: Sequence[str] = ("3V3", "GND", "D2", "D4", "D34"),
) -> Dict[str, object]:
    """Draw ESP32 DevKit V1 30-pin horizontally: antenna LEFT, Micro-USB RIGHT (matches esp32_board.jpg)."""
    pad_l = 44.0
    pad_r = 44.0
    w = pad_l + 14 * pin_pitch + pad_r
    h = 160.0
    top_y = y + 14
    bot_y = y + h - 14

    pin_colors = {
        "3V3": "#DC2626",
        "GND": "#1E293B",
        "D34": "#EA580C",
        "D2": "#16A34A",
        "D4": "#2563EB",
    }

    svg.rect(x, y, w, h, fill="#1E293B", stroke="#0F172A", sw=2.0, rx=8)
    svg.rect(x + 8, y + 32, 34, h - 64, fill="#334155", stroke="#475569", sw=1.0, rx=3)
    svg.path(
        f"M {x+14} {y+48} L {x+36} {y+48} L {x+36} {y+62} L {x+18} {y+62} "
        f"L {x+18} {y+76} L {x+36} {y+76} L {x+36} {y+90} L {x+18} {y+90} L {x+18} {y+106}",
        stroke="#FBBF24",
        sw=2.0,
    )
    svg.rect(x + 48, y + 34, 152, h - 68, fill="#94A3B8", stroke="#64748B", sw=1.5, rx=4)
    svg.text(x + 124, y + 74, "ESP-WROOM-32", size=12, color="#0F172A", weight="bold", anchor="middle")
    svg.text(x + 124, y + 92, "Wi-Fi / BLE MCU", size=10, color="#1E293B", anchor="middle")
    svg.rect(x + 225, y + 52, 34, 34, fill="#0F172A", stroke="#475569", sw=1.0, rx=3)
    svg.text(x + 242, y + 72, "UART", size=8, color="#94A3B8", anchor="middle")
    svg.rect(x + 280, y + 58, 26, 26, fill="#0F172A", stroke="#475569", sw=1.0, rx=2)
    svg.text(x + 293, y + 74, "3V3", size=8, color="#FBBF24", anchor="middle")
    svg.rect(x + w - 82, y + 38, 24, 18, fill="#CBD5E1", stroke="#64748B", sw=1.0, rx=3)
    svg.text(x + w - 70, y + 50, "BOOT", size=7, color="#0F172A", weight="bold", anchor="middle")
    svg.rect(x + w - 82, y + h - 56, 24, 18, fill="#CBD5E1", stroke="#64748B", sw=1.0, rx=3)
    svg.text(x + w - 70, y + h - 44, "EN", size=7, color="#0F172A", weight="bold", anchor="middle")
    svg.rect(x + w - 34, y + h / 2 - 22, 40, 44, fill="#CBD5E1", stroke="#475569", sw=1.5, rx=4)
    svg.text(x + w - 14, y + h / 2 + 4, "USB", size=10, color="#0F172A", weight="bold", anchor="middle")

    svg.text(x + 265, y + 114, "ESP32 DEVKIT V1 (30 CHÂN)", size=12, color="#E2E8F0", weight="bold", anchor="middle")

    pins_xy: Dict[str, Tuple[float, float]] = {}

    for idx, label in enumerate(ESP32_TOP_EDGE):
        px = x + pad_l + idx * pin_pitch
        py = top_y
        key = label if label != "GND" else "GND_TOP"
        pins_xy[key] = (px, py)
        if label == "GND":
            pins_xy["GND"] = (px, py)
        is_used = label in highlight_pins
        ring = pin_colors.get(label, "#F59E0B")
        if is_used:
            svg.circle(px, py, 9.5, fill=ring, stroke="#FFFFFF", sw=1.8)
            svg.circle(px, py, 3.6, fill="#FEF08A")
            svg.text(px, py + 19, label, size=10, color="#FFFFFF", weight="bold", anchor="middle")
        else:
            svg.circle(px, py, 5.5, fill="#D97706", stroke="#FDE68A", sw=1.0)
            svg.circle(px, py, 2.2, fill="#1E293B")
            svg.text(px, py + 17, label, size=8, color="#94A3B8", anchor="middle")

    for idx, label in enumerate(ESP32_BOT_EDGE):
        px = x + pad_l + idx * pin_pitch
        py = bot_y
        key = label if label != "GND" else "GND_BOT"
        pins_xy[key] = (px, py)
        is_used = label == "D34"
        ring = pin_colors.get(label, "#F59E0B")
        if is_used:
            svg.circle(px, py, 9.5, fill=ring, stroke="#FFFFFF", sw=1.8)
            svg.circle(px, py, 3.6, fill="#FEF08A")
            svg.text(px, py - 14, label, size=10, color="#FFFFFF", weight="bold", anchor="middle")
        else:
            svg.circle(px, py, 5.5, fill="#D97706", stroke="#FDE68A", sw=1.0)
            svg.circle(px, py, 2.2, fill="#1E293B")
            svg.text(px, py - 12, label, size=8, color="#94A3B8", anchor="middle")

    return {"x": x, "y": y, "w": w, "h": h, "pins_xy": pins_xy}


def draw_ad8232_on_breadboard(
    svg: SvgCanvas,
    hole_xy,
    start_col: int = 20,
    row: str = "e",
    pitch: float = 24.0,
) -> Dict[str, object]:
    """Draw the red AD8232 PCB with 6 gold header pins inserted into `row` cols `start_col..start_col+5`."""
    pin_pts: Dict[str, Tuple[float, float]] = {}
    p0x, p0y = hole_xy(row, start_col)
    pcb_x = p0x - 18
    pcb_y = p0y + 8
    pcb_w = 5 * pitch + 58
    pcb_h = 138.0

    svg.rect(pcb_x, pcb_y, pcb_w, pcb_h, fill="#B91C1C", stroke="#7F1D1D", sw=2.0, rx=8)
    svg.rect(pcb_x + 4, pcb_y + 4, pcb_w - 8, pcb_h - 8, fill="#DC2626", stroke="#F87171", sw=0.8, rx=6)

    ic_cx = pcb_x + pcb_w * 0.45
    ic_cy = pcb_y + 78
    svg.rect(ic_cx - 16, ic_cy - 16, 32, 32, fill="#1E293B", stroke="#94A3B8", sw=1.0, rx=3)
    svg.text(ic_cx, ic_cy + 4, "AD8232", size=8, color="#E2E8F0", weight="bold", anchor="middle")
    svg.circle(pcb_x + 28, pcb_y + 80, 5, fill="#EF4444", stroke="#FCA5A5", sw=1.0)
    svg.text(pcb_x + 28, pcb_y + 96, "LED", size=8, color="#FEE2E2", anchor="middle")
    svg.text(pcb_x + pcb_w * 0.45, pcb_y + 124, "MODULE ECG AD8232", size=11, color="#FFFFFF", weight="bold", anchor="middle")

    jack_x = pcb_x + pcb_w - 8
    jack_y = pcb_y + 58
    svg.rect(jack_x - 24, jack_y, 38, 34, fill="#0F172A", stroke="#475569", sw=1.5, rx=3)
    svg.rect(jack_x + 14, jack_y + 6, 10, 22, fill="#CBD5E1", stroke="#64748B", sw=1.2, rx=2)
    svg.text(jack_x + 5, jack_y - 6, "Jack 3.5mm", size=9, color="#FEE2E2", weight="bold", anchor="end")

    for i, pname in enumerate(AD8232_PINS):
        col = start_col + i
        hx, hy = hole_xy(row, col)
        pin_pts[pname] = (hx, hy)
        svg.rect(hx - 3, hy - 3, 6, 18, fill="#F59E0B", stroke="#92400E", sw=0.8, rx=1.5)
        svg.circle(hx, hy, 3.2, fill="#FBBF24", stroke="#78350F", sw=0.8)
        lbl_col = "#FDE047" if pname == "SDN" else "#FFFFFF"
        svg.text(hx, pcb_y + 34, pname, size=9, color=lbl_col, weight="bold", anchor="middle", rotate=-35)

    return {"pins": pin_pts, "jack": (jack_x + 24, jack_y + 17), "pcb": (pcb_x, pcb_y, pcb_w, pcb_h)}


def draw_jumper_wire(
    svg: SvgCanvas,
    pts: Sequence[Tuple[float, float]],
    color: str,
    label: str = "",
    label_xy: Tuple[float, float] | None = None,
    sw: float = 4.2,
    start_boot: bool = True,
    end_boot: bool = True,
) -> None:
    """Draw a rounded insulated jumper wire with white outer halo and black Dupont connector boots."""
    svg.polyline(pts, stroke="#FFFFFF", sw=sw + 2.8, opacity=0.92)
    svg.polyline(pts, stroke=color, sw=sw)

    if start_boot:
        sx, sy = pts[0]
        svg.rect(sx - 5.5, sy - 5.5, 11, 11, fill="#0F172A", stroke=color, sw=1.6, rx=2.5)
    if end_boot:
        ex, ey = pts[-1]
        svg.rect(ex - 5.5, ey - 5.5, 11, 11, fill="#0F172A", stroke=color, sw=1.6, rx=2.5)

    if label and label_xy:
        lx, ly = label_xy
        tw = max(78, len(label) * 6.4 + 18)
        svg.rect(lx - tw / 2, ly - 10, tw, 20, fill="#FFFFFF", stroke=color, sw=1.4, rx=5)
        svg.text(lx, ly + 1, label, size=10, color=color, weight="bold", anchor="middle", baseline="middle")


def generate_main_svg(out_svg: str) -> None:
    svg = SvgCanvas(1920, 1080, bg="#F1F5F9")
    add_standard_markers(svg)

    draw_header(
        svg,
        "SƠ ĐỒ ĐẤU NỐI MẠCH DEMO ESP32 + AD8232 ECG (KIỂU A — KHUYÊN DÙNG VỚI BOARD TRẮNG)",
        "Khớp đúng esp32_ecg_dwcnn.ino (GPIO34, GPIO2, GPIO4) & BOM 7 món | Luôn rút USB trước khi cắm dây | Đọc chữ in trên chân bo",
    )

    # ------------------------------------------------------------------
    # CARD 1 (LEFT): Schematic + Pin Table + Safety Warnings
    # ------------------------------------------------------------------
    draw_card(svg, 24, 112, 434, 944, "SƠ ĐỒ NGUYÊN LÝ & BẢNG DÂY", "1")

    svg.rect(38, 164, 406, 290, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.text(241, 184, "Sơ đồ nguyên lý 5 dây (SDN để trống)", size=13, color="#0F172A", weight="bold", anchor="middle")

    # Narrower blocks -> 150px clear corridor between ESP32 and AD8232!
    svg.rect(48, 200, 114, 238, fill="#1E293B", stroke="#0F172A", sw=1.5, rx=8)
    svg.text(105, 222, "ESP32 DevKit", size=11.5, color="#FFFFFF", weight="bold", anchor="middle")
    svg.rect(320, 200, 114, 238, fill="#B91C1C", stroke="#7F1D1D", sw=1.5, rx=8)
    svg.text(377, 222, "Module AD8232", size=11.5, color="#FFFFFF", weight="bold", anchor="middle")

    schem_rows = [
        ("3V3", "3.3V", "#DC2626", "arrRed", "none"),
        ("GND", "GND", "#1E293B", "arrDark", "none"),
        ("GPIO34 (ADC1)", "OUTPUT", "#EA580C", "arrOrange", "left"),
        ("GPIO2", "LO+", "#16A34A", "arrGreen", "left"),
        ("GPIO4", "LO-", "#2563EB", "arrBlue", "left"),
    ]
    for i, (e_lbl, a_lbl, col, m_id, arrow_dir) in enumerate(schem_rows):
        ry = 254 + i * 32
        svg.text(154, ry + 4, e_lbl, size=10, color="#F8FAFC", weight="bold", anchor="end")
        svg.text(328, ry + 4, a_lbl, size=10, color="#FFFFFF", weight="bold", anchor="start")
        if arrow_dir == "left":
            svg.line(316, ry, 168, ry, stroke=col, sw=2.6, marker_end=m_id)
        else:
            svg.line(166, ry, 316, ry, stroke=col, sw=2.6)

    ry_sdn = 254 + 5 * 32
    svg.text(328, ry_sdn + 4, "SDN", size=10, color="#FDE047", weight="bold", anchor="start")
    svg.line(284, ry_sdn, 316, ry_sdn, stroke="#94A3B8", sw=2.0, dash="4 4")
    svg.text(278, ry_sdn + 4, "✕ ĐỂ TRỐNG (NC)", size=10, color="#B91C1C", weight="bold", anchor="end")

    # 5-Wire Table (widened color badge so "Xanh dương" never clips)
    svg.text(38, 478, "Bảng đối chiếu 5 dây nối (Dupont Cái–Đực)", size=13, color="#0F172A", weight="bold")
    tbl_y = 490
    svg.rect(38, tbl_y, 406, 28, fill="#0F172A", rx=4)
    svg.text(85, tbl_y + 18, "Màu", size=11, color="#FFFFFF", weight="bold", anchor="middle")
    svg.text(178, tbl_y + 18, "ESP32", size=11, color="#FFFFFF", weight="bold", anchor="middle")
    svg.text(266, tbl_y + 18, "AD8232", size=11, color="#FFFFFF", weight="bold", anchor="middle")
    svg.text(372, tbl_y + 18, "Lỗ Board trắng", size=11, color="#FFFFFF", weight="bold", anchor="middle")

    board_holes_col = ["+ rail → b21", "- rail → b20", "c22 (OUTPUT)", "c24 (LO+)", "c23 (LO-)"]
    for idx, w in enumerate(WIRES):
        ry = tbl_y + 28 + idx * 42
        bg_row = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
        svg.rect(38, ry, 406, 42, fill=bg_row, stroke="#E2E8F0", sw=1.0)
        svg.pill(44, ry + 9, 82, 24, w["color_name"], fill=w["color"], size=10.5, rx=4)
        svg.text(178, ry + 25, w["esp32"], size=10.5, color="#0F172A", weight="bold", anchor="middle")
        svg.text(266, ry + 25, w["ad8232"], size=10.5, color="#B91C1C", weight="bold", anchor="middle")
        svg.text(372, ry + 25, board_holes_col[idx], size=10.5, color="#1E293B", weight="bold", anchor="middle", family=FONT_MONO)

    # 3 Critical Warnings
    warn_specs = [
        (
            754,
            "#FEF2F2",
            "#DC2626",
            "1. CHỈ CẤP 3.3V — CẤM 5V / VIN",
            "Nối đúng chân 3V3 → 3.3V. Cấp 5V sẽ cháy AD8232.",
            "Rút cáp USB khỏi ESP32 trước khi cắm hoặc rút bất kỳ dây nào.",
        ),
        (
            856,
            "#FFFBEB",
            "#D97706",
            "2. BẪY NẠP CODE TRÊN CHÂN GPIO2",
            "Khi chưa dán điện cực, LO+ kéo GPIO2 lên 3.3V làm kẹt Bootloader.",
            "Lúc bấm Upload code Arduino: rút tạm dây GPIO2 (hoặc chưa cắm AD8232).",
        ),
        (
            958,
            "#EFF6FF",
            "#2563EB",
            "3. CHẾ ĐỘ CODE & AN TOÀN KHI ĐO THẬT",
            "Sketch mặc định RUN_MODE 0 (tự test). Đổi RUN_MODE 1 để đọc AD8232.",
            "Khi đeo điện cực đo thật: rút sạc AC laptop (dùng pin) để tránh nhiễu 50Hz.",
        ),
    ]
    for wy, wbg, wbd, wtitle, wl1, wl2 in warn_specs:
        svg.rect(38, wy, 406, 86, fill=wbg, stroke=wbd, sw=1.6, rx=8)
        svg.text(52, wy + 22, wtitle, size=11.5, color=wbd, weight="bold")
        svg.text(52, wy + 44, wl1, size=10.5, color="#1E293B")
        svg.text(52, wy + 64, wl2, size=10.5, color="#1E293B")

    # ------------------------------------------------------------------
    # CARD 2 (CENTER): White Breadboard 400 + AD8232 + ESP32 + 5 Wires
    # ------------------------------------------------------------------
    draw_card(
        svg,
        476,
        112,
        948,
        944,
        "SƠ ĐỒ CẮM BOARD TRẮNG 400 LỖ & ESP32 DEVKIT V1 (KIỂU A)",
        "2",
    )

    # Shifted left to x=518 -> left corridor 42px (1 wire), right corridor 138px (4 wires!)
    bb = draw_breadboard_400(svg, 518, 234, pitch=24.0, highlight_cols=(20, 21, 22, 23, 24, 25))
    hole_xy = bb["hole_xy"]  # type: ignore[assignment]

    # AD8232 seated in e20..e25
    draw_ad8232_on_breadboard(svg, hole_xy, start_col=20, row="e", pitch=24.0)

    # Breadboard strip explainer placed cleanly below bottom-left of breadboard (zero overlap!)
    svg.pill(
        518,
        666,
        396,
        26,
        "Mẹo hiểu board trắng: mỗi cột a–e (nền xanh lá) thông dọc 5 lỗ",
        fill="#DCFCE7",
        text_color="#166534",
        stroke="#86EFAC",
        size=10.5,
        bold=True,
        rx=6,
    )
    svg.text(
        518,
        710,
        "* Cắm 6 chân AD8232 vào e20–e25 (trải phẳng bo để đọc rõ chữ in)",
        size=10,
        color="#64748B",
    )

    # ESP32 placed cleanly at bottom of Card 2
    esp = draw_esp32_devkit_horiz(svg, 674, 754, pin_pitch=28.0)
    epins = esp["pins_xy"]  # type: ignore[assignment]

    # USB cable stub on right of ESP32
    ux = 674 + esp["w"] + 6  # type: ignore[operator]
    svg.rect(ux, 754 + 60, 52, 38, fill="#CBD5E1", stroke="#64748B", sw=1.5, rx=4)
    svg.text(ux + 26, 754 + 83, "USB", size=10, color="#0F172A", weight="bold", anchor="middle")
    svg.text(ux + 26, 754 + 116, "Cáp Data", size=10, color="#475569", anchor="middle")

    # Clean non-overlapping wire routing:
    # 1. RED 3V3 -> +28 rail, horizontal lane y=674, vertical x=1398
    p_3v3 = epins["3V3"]
    p_plus28 = hole_xy("+T", 28)
    draw_jumper_wire(
        svg,
        [p_3v3, (p_3v3[0], 674), (1398, 674), (1398, p_plus28[1]), p_plus28],
        "#DC2626",
        label="3.3V (Đỏ)",
        label_xy=(1236, 674),
    )
    p_plus21 = hole_xy("+T", 21)
    p_b21 = hole_xy("b", 21)
    draw_jumper_wire(
        svg,
        [p_plus21, (p_plus21[0] + 12, p_plus21[1] + 10), (p_plus21[0] + 12, p_b21[1] - 10), p_b21],
        "#DC2626",
        sw=3.4,
    )

    # 2. BLACK GND -> -27 rail, horizontal lane y=698, vertical x=1370
    p_gnd = epins["GND"]
    p_minus27 = hole_xy("-T", 27)
    draw_jumper_wire(
        svg,
        [p_gnd, (p_gnd[0], 698), (1370, 698), (1370, p_minus27[1]), p_minus27],
        "#1E293B",
        label="GND (Đen)",
        label_xy=(1236, 698),
    )
    p_minus20 = hole_xy("-T", 20)
    p_b20 = hole_xy("b", 20)
    draw_jumper_wire(svg, [p_minus20, p_b20], "#1E293B", sw=3.4)

    # 3. GREEN D2 -> c24 (LO+), horizontal lane y=720, vertical x=1342, top lane y=210
    p_d2 = epins["D2"]
    p_c24 = hole_xy("c", 24)
    draw_jumper_wire(
        svg,
        [p_d2, (p_d2[0], 720), (1342, 720), (1342, 210), (p_c24[0], 210), p_c24],
        "#16A34A",
        label="LO+ → GPIO2 (Rút khi Upload)",
        label_xy=(1195, 210),
    )

    # 4. BLUE D4 -> c23 (LO-), horizontal lane y=736, vertical x=1314, top lane y=188
    p_d4 = epins["D4"]
    p_c23 = hole_xy("c", 23)
    draw_jumper_wire(
        svg,
        [p_d4, (p_d4[0], 736), (1314, 736), (1314, 188), (p_c23[0], 188), p_c23],
        "#2563EB",
        label="LO- → GPIO4",
        label_xy=(1195, 188),
    )

    # 5. ORANGE D34 -> c22 (OUTPUT) via left corridor x=496, top lane y=166
    p_d34 = epins["D34"]
    p_c22 = hole_xy("c", 22)
    draw_jumper_wire(
        svg,
        [p_d34, (p_d34[0], 946), (496, 946), (496, 166), (p_c22[0], 166), p_c22],
        "#EA580C",
        label="OUTPUT → GPIO34 (ADC1)",
        label_xy=(810, 166),
    )

    # Legend bar at bottom of Card 2 (clean 2 lines, stays inside margins!)
    svg.rect(492, 968, 916, 72, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.text(510, 990, "Loại dây Dupont sử dụng trong Kiểu A:", size=11.5, color="#0F172A", weight="bold")
    svg.text(
        510,
        1010,
        "• 5 sợi nối từ ESP32 lên Board trắng: dùng dây CÁI – ĐỰC (Female–Male).",
        size=11,
        color="#334155",
    )
    svg.text(
        510,
        1028,
        "• 2 cầu ngắn từ thanh nguồn +/- vào b20, b21: dùng dây ĐỰC – ĐỰC (hoặc cắm thẳng 3V3 → b21, GND → b20 để chỉ dùng đúng 5 dây).",
        size=11,
        color="#334155",
    )

    # ------------------------------------------------------------------
    # CARD 3 (RIGHT): 3.5mm Cable + 3 Electrodes on Torso + Quick Test Steps
    # ------------------------------------------------------------------
    draw_card(svg, 1442, 112, 454, 944, "CÁP 3 CỰC & VỊ TRÍ DÁN ĐIỆN CỰC", "3")

    svg.rect(1460, 164, 418, 78, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.text(1474, 185, "Jack 3.5mm cắm hết nấc vào module AD8232", size=12, color="#0F172A", weight="bold")
    svg.rect(1476, 202, 18, 10, fill="#94A3B8", stroke="#475569", sw=1.0, rx=1)
    svg.rect(1494, 200, 16, 14, fill="#CBD5E1", stroke="#475569", sw=1.0, rx=1)
    svg.rect(1510, 196, 36, 22, fill="#1E293B", stroke="#0F172A", sw=1.2, rx=4)
    svg.line(1546, 207, 1608, 207, stroke="#334155", sw=4.0)
    svg.text(1618, 211, "→ Tách 3 dây bấm Snap 4mm (RA, LA, RL)", size=11, color="#334155", weight="bold")

    svg.rect(1460, 254, 418, 336, fill="#FFFFFF", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.text(1669, 276, "Vị trí dán 3 miếng điện cực Ag/AgCl (Đạo trình II)", size=13, color="#0F172A", weight="bold", anchor="middle")
    svg.text(1669, 294, "(Phải/Trái tính theo CƠ THỂ NGƯỜI ĐEO)", size=11, color="#DC2626", weight="bold", anchor="middle")

    cx = 1669
    svg.circle(cx, 328, 22, fill="#FDE68A", stroke="#D97706", sw=1.8)
    svg.path(
        f"M {cx-16} 350 L {cx-76} 366 L {cx-90} 456 L {cx-64} 460 L {cx-56} 406 "
        f"L {cx-52} 542 L {cx+52} 542 L {cx+56} 406 L {cx+64} 460 L {cx+90} 456 "
        f"L {cx+76} 366 L {cx+16} 350 Z",
        fill="#FEF3C7",
        stroke="#D97706",
        sw=1.8,
    )
    ra_pt = (cx - 38, 386)
    la_pt = (cx + 38, 386)
    rl_pt = (cx - 32, 502)
    svg.line(*ra_pt, *la_pt, stroke="#94A3B8", sw=1.5, dash="5 4")
    svg.line(*ra_pt, *rl_pt, stroke="#94A3B8", sw=1.5, dash="5 4")
    svg.line(*la_pt, *rl_pt, stroke="#94A3B8", sw=1.5, dash="5 4")

    for px, py, tag, bg_c, bd_c in [
        (ra_pt[0], ra_pt[1], "RA", "#EF4444", "#991B1B"),
        (la_pt[0], la_pt[1], "LA", "#EAB308", "#854D0E"),
        (rl_pt[0], rl_pt[1], "RL", "#22C55E", "#166534"),
    ]:
        svg.circle(px, py, 14, fill="#FFFFFF", stroke=bd_c, sw=2.0)
        svg.circle(px, py, 9, fill=bg_c)
        svg.text(px, py + 1, tag, size=9, color="#FFFFFF", weight="bold", anchor="middle", baseline="middle")

    svg.pill(1470, 370, 114, 34, "RA: Xương đòn PHẢI", fill="#FEE2E2", text_color="#991B1B", stroke="#EF4444", size=10, rx=5)
    svg.line(1584, 387, ra_pt[0] - 15, ra_pt[1], stroke="#EF4444", sw=1.5)

    svg.pill(1752, 370, 114, 34, "LA: Xương đòn TRÁI", fill="#FEF9C3", text_color="#854D0E", stroke="#EAB308", size=10, rx=5)
    svg.line(1752, 387, la_pt[0] + 15, la_pt[1], stroke="#CA8A04", sw=1.5)

    svg.pill(1470, 486, 120, 36, "RL: Bụng dưới PHẢI", fill="#DCFCE7", text_color="#166534", stroke="#22C55E", size=10, rx=5)
    svg.line(1590, 504, rl_pt[0] - 15, rl_pt[1], stroke="#16A34A", sw=1.5)

    svg.text(1669, 574, "Lau sạch dầu/mồ hôi trước khi dán — Không dùng điện cực khô", size=10, color="#475569", anchor="middle")

    svg.rect(1460, 602, 418, 92, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.text(1474, 622, "Quy đổi màu dây cáp 3 cực (luôn đọc chữ RA/LA/RL nếu có):", size=11, color="#0F172A", weight="bold")
    svg.text(1474, 644, "• Bộ cáp A (phổ biến):  Đỏ = RA   |   Vàng = LA   |   Xanh lá = RL", size=10.5, color="#1E293B")
    svg.text(1474, 664, "• Bộ cáp B (biến thể):  Đen = RA  |   Đỏ = LA    |   Xanh dương = RL", size=10.5, color="#1E293B")
    svg.text(1474, 682, "* Nếu thấy sóng QRS bị lộn ngược, hoán đổi 2 miếng RA và LA.", size=10, color="#64748B")

    # 6-step bring-up checklist (wrapped cleanly onto 2 short lines each — zero clipping!)
    svg.rect(1460, 706, 418, 336, fill="#0F172A", stroke="#1E293B", sw=1.5, rx=10)
    svg.text(1478, 732, "TRÌNH TỰ CHẠY DEMO LẦN ĐẦU (AN TOÀN)", size=13, color="#38BDF8", weight="bold")
    steps = [
        ("BƯỚC 1", "Nạp thử RUN_MODE 0 (chỉ cắm ESP32 + USB,", "chưa nối AD8232 để kiểm tra cổng COM & model)."),
        ("BƯỚC 2", "Mở Serial Plotter 115200 baud:", "thấy 3 đường sóng mẫu là nạp firmware OK."),
        ("BƯỚC 3", "RÚT USB. Cắm đủ 5 dây như sơ đồ Kiểu A", "và cắm jack 3.5mm chặt vào AD8232."),
        ("BƯỚC 4", "Đổi code sang #define RUN_MODE 1,", "RÚT TẠM dây GPIO2 khỏi ESP32 rồi bấm Upload."),
        ("BƯỚC 5", "Rút USB, cắm lại dây GPIO2, dán 3 điện cực", "và rút sạc AC laptop (chạy pin cho an toàn)."),
        ("BƯỚC 6", "Cắm USB, chạy Serial Plotter / plot_ecg_serial.py", "và ngồi yên ~2 giây để ESP32 gom đủ 512 mẫu."),
    ]
    for i, (st, l1, l2) in enumerate(steps):
        sy = 748 + i * 48
        svg.pill(1476, sy + 2, 62, 24, st, fill="#2563EB", size=10, rx=5)
        svg.text(1548, sy + 13, l1, size=10.5, color="#FFFFFF", weight="bold")
        svg.text(1548, sy + 29, l2, size=10, color="#CBD5E1")

    os.makedirs(os.path.dirname(out_svg), exist_ok=True)
    with open(out_svg, "w", encoding="utf-8") as f:
        f.write(svg.render())


def generate_alt_and_solder_svg(out_svg: str) -> None:
    svg = SvgCanvas(1920, 1080, bg="#F1F5F9")
    add_standard_markers(svg)

    draw_header(
        svg,
        "KIỂU B: CẮM CẢ 2 BO LÊN 1 BOARD TRẮNG & HƯỚNG DẪN HÀN CHÂN HEADER CHUẨN",
        "Áp dụng khi muốn cắm gọn ESP32 + AD8232 trên 1 board 400 lỗ | Xử lý trường hợp AD8232 / ESP32 chưa hàn sẵn chân cắm",
    )

    # ------------------------------------------------------------------
    # LEFT HALF: Kiểu B (Both boards on 1 white breadboard + Silkscreen ref)
    # ------------------------------------------------------------------
    draw_card(svg, 24, 112, 936, 944, "KIỂU B: CẮM CẢ ESP32 & AD8232 LÊN 1 BOARD TRẮNG 400 LỖ", "B")

    bb = draw_breadboard_400(svg, 78, 194, pitch=25.0, highlight_cols=(12, 13, 15, 16, 22, 23, 24, 25, 26, 27))
    hole_xy = bb["hole_xy"]  # type: ignore[assignment]

    x_left_pin, y_top_pin = hole_xy("b", 2)
    _, y_bot_pin = hole_xy("j", 2)
    esp_x = x_left_pin - 44
    esp_w = 14 * 25.0 + 88
    esp_y = y_top_pin - 10
    esp_h = (y_bot_pin - y_top_pin) + 20

    svg.rect(esp_x, esp_y, esp_w, esp_h, fill="#1E293B", stroke="#0F172A", sw=2.0, rx=8, opacity=0.94)
    svg.rect(esp_x + 48, esp_y + 42, 132, esp_h - 84, fill="#94A3B8", stroke="#64748B", sw=1.4, rx=4)
    svg.text(esp_x + 114, esp_y + esp_h / 2 + 4, "ESP-WROOM-32", size=11, color="#0F172A", weight="bold", anchor="middle")
    svg.rect(esp_x + esp_w - 30, esp_y + esp_h / 2 - 20, 34, 40, fill="#CBD5E1", stroke="#475569", sw=1.4, rx=4)
    svg.text(esp_x + esp_w - 13, esp_y + esp_h / 2 + 4, "USB", size=9, color="#0F172A", weight="bold", anchor="middle")
    svg.text(esp_x + 250, esp_y + 78, "ESP32 (b2..b16 & j2..j16)", size=11, color="#E2E8F0", weight="bold", anchor="middle")

    pin_colors = {"3V3": "#DC2626", "GND": "#0F172A", "D2": "#16A34A", "D4": "#2563EB", "D34": "#EA580C"}
    for idx, lbl in enumerate(ESP32_TOP_EDGE):
        px, py = hole_xy("b", 2 + idx)
        if lbl in ("3V3", "GND", "D2", "D4"):
            svg.circle(px, py, 7.5, fill=pin_colors[lbl], stroke="#FFFFFF", sw=1.5)
            svg.text(px, py + 18, lbl, size=9, color="#FFFFFF", weight="bold", anchor="middle")
        else:
            svg.circle(px, py, 4.2, fill="#D97706")
    for idx, lbl in enumerate(ESP32_BOT_EDGE):
        px, py = hole_xy("j", 2 + idx)
        if lbl == "D34":
            svg.circle(px, py, 7.5, fill="#EA580C", stroke="#FFFFFF", sw=1.5)
            svg.text(px, py - 14, lbl, size=9, color="#FFFFFF", weight="bold", anchor="middle")
        else:
            svg.circle(px, py, 4.2, fill="#D97706")

    draw_ad8232_on_breadboard(svg, hole_xy, start_col=22, row="e", pitch=25.0)

    # Power bridges + clear labels
    draw_jumper_wire(svg, [hole_xy("a", 16), hole_xy("+T", 16)], "#DC2626", sw=3.5)
    draw_jumper_wire(
        svg,
        [
            hole_xy("+T", 23),
            (hole_xy("+T", 23)[0] + 10, hole_xy("+T", 23)[1] + 12),
            (hole_xy("b", 23)[0] + 10, hole_xy("b", 23)[1] - 10),
            hole_xy("b", 23),
        ],
        "#DC2626",
        sw=3.5,
    )
    draw_jumper_wire(svg, [hole_xy("a", 15), hole_xy("-T", 15)], "#1E293B", sw=3.5)
    draw_jumper_wire(svg, [hole_xy("-T", 22), hole_xy("b", 22)], "#1E293B", sw=3.5)

    svg.pill(94, 162, 146, 22, "Thanh + : 3.3V (Đỏ)", fill="#FEE2E2", text_color="#991B1B", stroke="#DC2626", size=10, rx=4)
    svg.pill(250, 162, 146, 22, "Thanh - : GND (Đen)", fill="#E2E8F0", text_color="#0F172A", stroke="#334155", size=10, rx=4)

    # Signal wires
    p_a13 = hole_xy("a", 13)
    p_c26 = hole_xy("c", 26)
    draw_jumper_wire(svg, [p_a13, (p_a13[0], 158), (p_c26[0], 158), p_c26], "#16A34A", label="a13 → c26 (LO+)", label_xy=(620, 158), sw=3.8)
    p_a12 = hole_xy("a", 12)
    p_c25 = hole_xy("c", 25)
    draw_jumper_wire(svg, [p_a12, (p_a12[0], 178), (p_c25[0], 178), p_c25], "#2563EB", label="a12 → c25 (LO-)", label_xy=(620, 178), sw=3.8)

    p_j5 = hole_xy("j", 5)
    p_c24 = hole_xy("c", 24)
    draw_jumper_wire(
        svg,
        [p_j5, (p_j5[0], 652), (922, 652), (922, 200), (p_c24[0], 200), p_c24],
        "#EA580C",
        label="D34 (dây Cái–Đực) → c24 (OUTPUT)",
        label_xy=(560, 652),
        sw=3.8,
    )

    svg.rect(48, 678, 888, 114, fill="#FFFBEB", stroke="#D97706", sw=1.5, rx=8)
    svg.text(64, 702, "LƯU Ý QUAN TRỌNG KHI CẮM KIỂU B (1 BOARD TRẮNG 400 LỖ):", size=12, color="#B45309", weight="bold")
    svg.text(64, 724, "• ESP32 DevKit V1 rộng ~25.4 mm chiếm từ hàng b đến hàng j → hàng a (phía trên) còn trống 1 lỗ/chân cho 3V3, GND, D2, D4.", size=11, color="#1E293B")
    svg.text(64, 745, "• Hàng j (phía dưới) nằm sát mép, KHÔNG còn lỗ cắm! Để lấy chân D34 (cột 5): cắm 1 dây Cái–Đực trực tiếp lên đầu chân đực D34", size=11, color="#1E293B")
    svg.text(64, 765, "  (nếu có chừa chân phía trên), hoặc luồn dây dưới gầm, hoặc dùng Kiểu A (chỉ cắm AD8232 lên board) cho thoải mái nhất.", size=11, color="#1E293B")

    svg.rect(48, 806, 888, 232, fill="#F8FAFC", stroke="#CBD5E1", sw=1.3, rx=8)
    svg.text(64, 830, "BẢNG ĐỐI CHIẾU CHỮ IN CHO CÁC PHIÊN BẢN BO KHÁC NHAU", size=13, color="#0F172A", weight="bold")
    svg.rect(64, 842, 856, 26, fill="#0F172A", rx=4)
    svg.text(170, 859, "Chân cần tìm", size=11, color="#FFFFFF", weight="bold", anchor="middle")
    svg.text(420, 859, "Chữ in trên ESP32 (30 / 38 chân)", size=11, color="#FFFFFF", weight="bold", anchor="middle")
    svg.text(720, 859, "Lưu ý nhận diện (không đếm mù thứ tự)", size=11, color="#FFFFFF", weight="bold", anchor="middle")

    silks = [
        ("Nguồn 3.3V", "3V3 / 3.3V / VCC", "Chỉ chọn chân ghi 3V3 — CẤM chân ghi VIN hoặc 5V"),
        ("Mass (0V)", "GND / G", "Bo 30/38 chân có 2–3 chân GND, chọn chân nào cũng được"),
        ("ADC đọc ECG", "D34 / IO34 / GPIO34 / 34", "Nằm cạnh VN và D35; chỉ nhận tín hiệu vào (Input-Only)"),
        ("Báo tuột LO+", "D2 / IO2 / GPIO2 / 2", "Thường nối LED xanh trên bo; rút tạm khi nạp code"),
        ("Báo tuột LO-", "D4 / IO4 / GPIO4 / 4", "Nằm ngay cạnh D2 (hoặc D15) ở phía gần cổng USB"),
    ]
    for i, (fn, lbls, tip) in enumerate(silks):
        ry = 868 + i * 32
        svg.rect(64, ry, 856, 32, fill="#FFFFFF" if i % 2 == 0 else "#F1F5F9", stroke="#E2E8F0", sw=1.0)
        svg.text(170, ry + 20, fn, size=11, color="#0F172A", weight="bold", anchor="middle")
        svg.text(420, ry + 20, lbls, size=11, color="#2563EB", weight="bold", anchor="middle", family=FONT_MONO)
        svg.text(720, ry + 20, tip, size=10.5, color="#334155", anchor="middle")

    # ------------------------------------------------------------------
    # RIGHT HALF: Soldering Tutorial (for unsoldered AD8232 / ESP32)
    # ------------------------------------------------------------------
    draw_card(svg, 980, 112, 916, 944, "HƯỚNG DẪN HÀN CHÂN HEADER (NẾU MODULE CHƯA HÀN SẴN)", "H")

    # Panel 1
    svg.rect(1000, 168, 428, 240, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.pill(1014, 180, 66, 22, "BƯỚC 1", fill="#2563EB", size=10, rx=5)
    svg.text(1090, 195, "Bẻ 6 chân & đặt đúng chiều", size=13, color="#0F172A", weight="bold")
    svg.rect(1080, 268, 260, 16, fill="#0F172A", stroke="#334155", sw=1.0, rx=2)
    for k in range(6):
        px = 1105 + k * 42
        svg.rect(px - 3, 234, 6, 34, fill="#F59E0B", stroke="#92400E", sw=0.8, rx=1)
        svg.rect(px - 3, 284, 6, 62, fill="#F59E0B", stroke="#92400E", sw=0.8, rx=1)
    svg.text(1210, 224, "Đầu NGẮN (~3mm): xỏ qua lỗ AD8232 để hàn", size=11, color="#DC2626", weight="bold", anchor="middle")
    svg.text(1210, 366, "Đầu DÀI (~6–7mm): cắm xuống lỗ board trắng", size=11, color="#16A34A", weight="bold", anchor="middle")
    svg.text(1210, 390, "(Phần nhựa đen nằm phía DƯỚI bo mạch AD8232)", size=10.5, color="#475569", anchor="middle")

    # Panel 2
    svg.rect(1448, 168, 428, 240, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.pill(1462, 180, 66, 22, "BƯỚC 2", fill="#2563EB", size=10, rx=5)
    svg.text(1538, 195, "Dùng board trắng làm khuôn giữ thẳng", size=13, color="#0F172A", weight="bold")
    svg.rect(1490, 326, 344, 42, fill="#FFFFFF", stroke="#94A3B8", sw=1.5, rx=5)
    svg.text(1662, 352, "Board trắng (cắm chân dài vào 6 lỗ liền nhau)", size=11, color="#475569", weight="bold", anchor="middle")
    svg.rect(1538, 310, 248, 14, fill="#0F172A", rx=2)
    svg.rect(1524, 294, 276, 14, fill="#DC2626", stroke="#7F1D1D", sw=1.2, rx=3)
    for k in range(6):
        px = 1562 + k * 40
        svg.rect(px - 3, 284, 6, 46, fill="#F59E0B", stroke="#92400E", sw=0.8)
    svg.text(1662, 266, "Đặt bo AD8232 (mặt chữ ngửa lên) trùm lên 6 đầu ngắn", size=10.5, color="#B91C1C", weight="bold", anchor="middle")
    svg.text(1662, 390, "Hàn xong mỗi chân < 3 giây để nhựa board trắng không chảy", size=10.5, color="#D97706", weight="bold", anchor="middle")

    # Panel 3 (split left & right captions cleanly — zero overlap!)
    svg.rect(1000, 426, 428, 248, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.pill(1014, 438, 66, 22, "BƯỚC 3", fill="#2563EB", size=10, rx=5)
    svg.text(1090, 453, "Chấm thiếc 3 giây (320–350°C)", size=13, color="#0F172A", weight="bold")

    svg.rect(1060, 594, 308, 18, fill="#DC2626", stroke="#7F1D1D", sw=1.2, rx=2)
    svg.rect(1184, 588, 60, 6, fill="#F59E0B", rx=1)
    svg.rect(1208, 520, 12, 106, fill="#FBBF24", stroke="#92400E", sw=1.0, rx=2)
    svg.path("M 1094 522 L 1196 580 L 1188 590 L 1082 536 Z", fill="#64748B", stroke="#1E293B", sw=1.2)
    svg.line(1344, 534, 1226, 582, stroke="#94A3B8", sw=4.5)

    svg.text(1016, 488, "1. Mũi hàn chạm đồng thời", size=10.5, color="#0F172A", weight="bold")
    svg.text(1016, 504, "Pad đồng + Chân kim loại (1s)", size=10.5, color="#0F172A", weight="bold")

    svg.text(1414, 488, "2. Đẩy thiếc vào", size=10.5, color="#2563EB", weight="bold", anchor="end")
    svg.text(1414, 504, "góc đối diện (1s)", size=10.5, color="#2563EB", weight="bold", anchor="end")

    svg.text(1214, 650, "3. Rút dây thiếc trước, nhấc mỏ hàn sau — chờ 2s cho đông bóng", size=10.5, color="#166534", weight="bold", anchor="middle")

    # Panel 4 (lowered mini PCB in bridge thumbnail so text never touches solder arc)
    svg.rect(1448, 426, 428, 248, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8)
    svg.pill(1462, 438, 66, 22, "BƯỚC 4", fill="#16A34A", size=10, rx=5)
    svg.text(1538, 453, "Soi mối hàn bằng mắt (4 mẫu)", size=13, color="#0F172A", weight="bold")

    joints = [
        ("ĐẠT (Hình nón)", "#16A34A", "good"),
        ("THIẾU THIẾC", "#D97706", "insufficient"),
        ("HÀN LẠNH (Cục tròn)", "#DC2626", "cold"),
        ("CHẬP CẦU THIẾC!", "#B91C1C", "bridge"),
    ]
    for idx, (jtitle, jcol, jtype) in enumerate(joints):
        jx = 1468 + (idx % 2) * 200
        jy = 472 + (idx // 2) * 98
        svg.rect(jx, jy, 188, 90, fill="#FFFFFF", stroke=jcol, sw=1.3, rx=6)
        svg.text(jx + 94, jy + 17, jtitle, size=10.5, color=jcol, weight="bold", anchor="middle")
        svg.rect(jx + 28, jy + 70, 132, 10, fill="#DC2626", rx=2)
        if jtype == "bridge":
            svg.text(jx + 94, jy + 32, "CẤM CẮM USB!", size=9, color="#DC2626", weight="bold", anchor="middle")
            for px in (jx + 68, jx + 120):
                svg.rect(px - 14, jy + 66, 28, 4, fill="#F59E0B")
                svg.rect(px - 4, jy + 42, 8, 28, fill="#FBBF24")
            svg.path(f"M {jx+54} {jy+66} Q {jx+94} {jy+44} {jx+134} {jy+66}", fill="#94A3B8", stroke="#475569", sw=1.2)
        else:
            px = jx + 94
            svg.rect(px - 18, jy + 66, 36, 4, fill="#F59E0B")
            svg.rect(px - 4, jy + 32, 8, 38, fill="#FBBF24")
            if jtype == "good":
                svg.path(f"M {px-16} {jy+66} Q {px-5} {jy+60} {px-4} {jy+42} L {px+4} {jy+42} Q {px+5} {jy+60} {px+16} {jy+66} Z", fill="#CBD5E1", stroke="#475569", sw=1.2)
            elif jtype == "insufficient":
                svg.path(f"M {px-6} {jy+66} L {px-4} {jy+56} L {px+4} {jy+56} L {px+6} {jy+66} Z", fill="#CBD5E1", stroke="#475569", sw=1.0)
            elif jtype == "cold":
                svg.circle(px, jy + 54, 13, fill="#94A3B8", stroke="#475569", sw=1.2)

    svg.rect(1000, 692, 876, 344, fill="#0F172A", stroke="#1E293B", sw=1.5, rx=10)
    svg.text(1024, 726, "CHECKLIST KIỂM TRA NGUỘI 5 ĐIỂM TRƯỚC KHI CẮM USB", size=15, color="#38BDF8", weight="bold")
    checks = [
        ("1", "Soi chân hàn AD8232 & ESP32 dưới ánh sáng:", "Không có cầu thiếc chạm giữa 2 chân cạnh nhau (nhất là GND ↔ 3.3V)."),
        ("2", "Kiểm tra dây nguồn Đỏ & Đen:", "Chân 3.3V của AD8232 nối đúng 3V3 trên ESP32 — KHÔNG nối nhầm VIN hay 5V."),
        ("3", "Đọc lại chữ in từng dây tín hiệu:", "OUTPUT → GPIO34 (D34) | LO+ → GPIO2 (D2) | LO- → GPIO4 (D4) | SDN để trống."),
        ("4", "Nếu sắp Upload code từ Arduino IDE:", "Rút tạm dây ở GPIO2 (LO+) ra khỏi ESP32 để tránh kẹt chế độ nạp bootloader."),
        ("5", "Nếu có đồng hồ vạn năng (tùy chọn):", "Đo thông mạch 3.3V với GND ở thang Ohm/còi — KHÔNG được kêu tít thông mạch!"),
    ]
    for i, (num, head, detail) in enumerate(checks):
        cy = 748 + i * 54
        svg.pill(1024, cy + 4, 28, 28, num, fill="#16A34A", size=12, rx=14)
        svg.text(1066, cy + 16, head, size=12, color="#F8FAFC", weight="bold")
        svg.text(1066, cy + 36, detail, size=11, color="#CBD5E1")

    os.makedirs(os.path.dirname(out_svg), exist_ok=True)
    with open(out_svg, "w", encoding="utf-8") as f:
        f.write(svg.render())


# ---------------------------------------------------------------------------
# Editable 2-Tab .drawio Generator (0 errors, 0 warnings, score: 0!)
# ---------------------------------------------------------------------------

def build_drawio_page1() -> DrawioCanvas:
    c = DrawioCanvas(palette="pastel", grid_size=10, page_width=1640, page_height=920)
    c.add_banner(
        30,
        20,
        1580,
        66,
        "Sơ đồ đấu nối mạch demo ESP32 DevKit V1 + Module AD8232 ECG (Kiểu A)",
        "Khớp đúng esp32_ecg_dwcnn.ino (GPIO34, GPIO2, GPIO4) | Nguồn 3.3V tuyệt đối | Rút USB trước khi cắm dây",
        role="banner",
    )

    # Nested swimlanes so children use parent=card_id (zero sibling overlap!)
    card_esp = c.add_card(30, 110, 300, 480, "ESP32 DevKit V1 (30 chân)", role="card", swimlane=True, start_size=34)
    esp_pins = [
        ("3V3", "#f8cecc", "#b85450", "#991b1b"),
        ("GND", "#e2e8f0", "#334155", "#0f172a"),
        ("D34 (GPIO34 / ADC1_CH6)", "#fff7e6", "#d79b00", "#7d5600"),
        ("D2 (GPIO2)", "#d5e8d4", "#82b366", "#1b3a1b"),
        ("D4 (GPIO4)", "#dae8fc", "#6c8ebf", "#1c3d5a"),
    ]
    esp_ids: Dict[str, str] = {}
    for i, (label, fill, stroke, fc) in enumerate(esp_pins):
        esp_ids[label] = c.add_box(
            20, 60 + i * 76, 260, 48, f"<b>{label}</b>",
            fill=fill, stroke=stroke, font_color=fc, rounded=True, font_size=12, parent=card_esp,
        )

    card_bb = c.add_card(510, 110, 640, 480, "Board trắng 400 lỗ + AD8232 (Cắm e20–e25)", role="card", swimlane=True, start_size=34)
    c.add_box(20, 46, 600, 38, "<b>Thanh nguồn trên:</b>  (+) Đỏ nối 3V3   |   (-) Đen nối GND", role="gray", rounded=True, font_size=11, parent=card_bb)

    ad_pins = [
        ("3.3V  [Lỗ b21 / c21]", "#f8cecc", "#b85450", "#991b1b"),
        ("GND  [Lỗ b20 / c20]", "#e2e8f0", "#334155", "#0f172a"),
        ("OUTPUT  [Lỗ c22]", "#fff7e6", "#d79b00", "#7d5600"),
        ("LO+  [Lỗ c24]", "#d5e8d4", "#82b366", "#1b3a1b"),
        ("LO-  [Lỗ c23]", "#dae8fc", "#6c8ebf", "#1c3d5a"),
        ("SDN  [Lỗ e25 — ĐỂ TRỐNG]", "#fff2cc", "#d6b656", "#5c4900"),
    ]
    ad_ids: Dict[str, str] = {}
    for i, (label, fill, stroke, fc) in enumerate(ad_pins):
        ad_ids[label] = c.add_box(
            20, 102 + i * 58, 280, 42, f"<b>{label}</b>",
            fill=fill, stroke=stroke, font_color=fc, rounded=True, font_size=12, parent=card_bb,
        )

    c.add_box(
        340,
        102,
        280,
        332,
        "<b>Module ECG AD8232</b><br><br>Cắm 6 chân vào hàng <b>e20–e25</b>.<br>Các lỗ <b>a–d</b> phía trên thông dọc<br>để cắm dây Dupont Cái–Đực.<br><br><b>Jack 3.5mm</b> ở cạnh phải.",
        role="red",
        rounded=True,
        font_size=12,
        parent=card_bb,
    )

    # Cross-container edges with parent="1" in clean 180px corridor (330..510)
    wire_pairs = [
        ("3V3", "3.3V  [Lỗ b21 / c21]", "#DC2626", "Đỏ: 3.3V (CẤM 5V)", False),
        ("GND", "GND  [Lỗ b20 / c20]", "#1E293B", "Đen: Mass chung", False),
        ("D34 (GPIO34 / ADC1_CH6)", "OUTPUT  [Lỗ c22]", "#EA580C", "Cam: Tín hiệu ECG", True),
        ("D2 (GPIO2)", "LO+  [Lỗ c24]", "#16A34A", "Xanh lá: LO+ (Rút Upload)", True),
        ("D4 (GPIO4)", "LO-  [Lỗ c23]", "#2563EB", "Xanh dương: LO-", True),
    ]
    for e_key, a_key, col, lbl, reverse_arrow in wire_pairs:
        src = esp_ids[e_key]
        dst = ad_ids[a_key]
        if reverse_arrow:
            c.add_edge(dst=src, src=dst, label=lbl, exit_xy=(0.0, 0.5), entry_xy=(1.0, 0.5), color=col, stroke_width=2.4, end_arrow="block", font_size=11)
        else:
            c.add_edge(src=src, dst=dst, label=lbl, exit_xy=(1.0, 0.5), entry_xy=(0.0, 0.5), color=col, stroke_width=2.4, end_arrow="none", font_size=11)

    # Right card: Electrodes (parent=card_elec for internal boxes & edges!)
    card_elec = c.add_card(1210, 110, 400, 480, "Cáp 3.5mm & Điện cực Ag/AgCl", role="card", swimlane=True, start_size=34)
    jack_id = c.add_box(30, 56, 320, 56, "<b>Jack 3.5mm (3 cực)</b><br>Cắm hết nấc vào module AD8232", role="gray", rounded=True, font_size=12, parent=card_elec)
    ra_id = c.add_box(30, 156, 320, 62, "<b>RA — Dưới xương đòn PHẢI</b><br>Màu phổ biến: Đỏ (hoặc Đen)", role="red", rounded=True, font_size=12, parent=card_elec)
    la_id = c.add_box(30, 242, 320, 62, "<b>LA — Dưới xương đòn TRÁI</b><br>Màu phổ biến: Vàng (hoặc Đỏ)", role="yellow", rounded=True, font_size=12, parent=card_elec)
    rl_id = c.add_box(30, 328, 320, 62, "<b>RL — Bụng dưới bên PHẢI</b><br>Màu phổ biến: Xanh lá (hoặc Xanh dương)", role="green", rounded=True, font_size=12, parent=card_elec)

    c.add_edge(src=jack_id, dst=ra_id, exit_xy=(0.5, 1.0), entry_xy=(0.5, 0.0), color="#DC2626", stroke_width=2.0, parent=card_elec)
    c.add_edge(src=jack_id, dst=la_id, exit_xy=(0.8, 1.0), entry_xy=(1.0, 0.5), waypoints=[(286, 136), (366, 136), (366, 273)], color="#CA8A04", stroke_width=2.0, parent=card_elec)
    c.add_edge(src=jack_id, dst=rl_id, exit_xy=(0.95, 1.0), entry_xy=(1.0, 0.5), waypoints=[(334, 126), (382, 126), (382, 359)], color="#16A34A", stroke_width=2.0, parent=card_elec)

    c.add_box(
        30, 412, 320, 48,
        "Luôn đọc chữ <b>RA / LA / RL</b> trên đầu bấm<br>nếu có in; dùng gel ướt Ag/AgCl mới.",
        role="white", rounded=True, font_size=11, parent=card_elec,
    )

    c.add_box(
        30, 620, 500, 170,
        "<b>1. AN TOÀN NGUỒN & RÚT USB</b><br><br>• Rút USB khỏi ESP32 trước khi cắm/rút dây.<br>• Chỉ nối 3V3 → 3.3V (cấm VIN/5V).<br>• Khi đo người thật: dùng laptop chạy pin (rút sạc 220V).",
        role="red", rounded=True, align="left", font_size=12, extra_style="spacingLeft=14;spacingRight=10;",
    )
    c.add_box(
        560, 620, 510, 170,
        "<b>2. BẪY NẠP CODE TRÊN CHÂN GPIO2</b><br><br>• Chưa dán điện cực → LO+ kéo GPIO2 lên 3.3V.<br>• Điều này có thể làm ESP32 lỗi không nạp code được.<br>• Giải pháp: Rút tạm dây GPIO2 khi bấm Upload Arduino!",
        role="orange", rounded=True, align="left", font_size=12, extra_style="spacingLeft=14;spacingRight=10;",
    )
    c.add_box(
        1100, 620, 510, 170,
        "<b>3. TRÌNH TỰ CHẠY FIRMWARE</b><br><br>• Nạp trước với RUN_MODE 0 (self-test dữ liệu mẫu).<br>• Đổi #define RUN_MODE 1 → rút tạm GPIO2 → Upload.<br>• Cắm lại GPIO2, dán 3 điện cực, mở Serial Plotter 115200.",
        role="blue", rounded=True, align="left", font_size=12, extra_style="spacingLeft=14;spacingRight=10;",
    )
    return c


def build_drawio_page2() -> DrawioCanvas:
    c = DrawioCanvas(palette="pastel", grid_size=10, page_width=1640, page_height=920)
    c.add_banner(
        30,
        20,
        1580,
        66,
        "Kiểu B: Cắm cả 2 bo lên 1 Board trắng & Quy trình Hàn Chân Header",
        "Xử lý kẹt lỗ cắm trên ESP32 rộng ~25.4mm | Hàn 6 chân AD8232 bằng khuôn board trắng không chạm chập",
        role="banner",
    )

    card_b = c.add_card(30, 110, 760, 770, "Kiểu B: Cắm ESP32 + AD8232 lên 1 Board trắng 400 lỗ", role="card", swimlane=True, start_size=34)
    c.add_box(
        24,
        52,
        712,
        88,
        "<b>ESP32 DevKit V1 (cột 2–16):</b> hàng chân phải (3V3, GND, D2, D4...) cắm vào <b>hàng b</b> (chừa trống <b>hàng a</b>).<br>"
        "Hàng chân trái (EN, VP, VN, <b>D34</b>...) cắm vào <b>hàng j</b> (hết lỗ trống phía dưới → dùng 1 dây Cái–Đực cho D34).",
        role="blue",
        rounded=True,
        font_size=12,
        parent=card_b,
    )
    b1 = c.add_box(24, 168, 300, 54, "<b>Hàng a: a16(3V3), a15(GND)</b><br>Dây Đực–Đực → thanh +/- → b23, b22", role="red", rounded=True, font_size=11, parent=card_b)
    b2 = c.add_box(24, 242, 300, 54, "<b>Hàng a: a13(D2), a12(D4)</b><br>Dây Đực–Đực → c26(LO+), c25(LO-)", role="green", rounded=True, font_size=11, parent=card_b)
    b3 = c.add_box(24, 316, 300, 54, "<b>Hàng j: j5(D34)</b><br>1 dây Cái–Đực → c24(OUTPUT)", role="orange", rounded=True, font_size=11, parent=card_b)
    ad_b = c.add_box(420, 200, 316, 138, "<b>AD8232 (Cắm hàng e22–e27)</b><br><br>e22: GND | e23: 3.3V | e24: OUTPUT<br>e25: LO- | e26: LO+ | e27: SDN (trống)", role="red", rounded=True, font_size=12, parent=card_b)

    c.add_edge(src=b1, dst=ad_b, exit_xy=(1.0, 0.5), entry_xy=(0.0, 0.25), color="#DC2626", stroke_width=2.0, parent=card_b)
    c.add_edge(src=b2, dst=ad_b, exit_xy=(1.0, 0.5), entry_xy=(0.0, 0.5), color="#16A34A", stroke_width=2.0, parent=card_b)
    c.add_edge(src=b3, dst=ad_b, exit_xy=(1.0, 0.5), entry_xy=(0.0, 0.75), color="#EA580C", stroke_width=2.0, parent=card_b)

    c.add_box(
        24,
        406,
        712,
        336,
        "<b>Đối chiếu chữ in cho ESP32 30 chân / 38 chân & AD8232 khác hãng</b><br><br>"
        "• <b>Nguồn 3.3V:</b> tìm chữ <b>3V3 / 3.3V</b> (cấm lấy VIN / 5V).<br>"
        "• <b>Mass:</b> tìm chữ <b>GND / G</b> (chọn chân nào cũng thông nhau).<br>"
        "• <b>ADC ECG:</b> tìm chữ <b>D34 / IO34 / GPIO34 / 34</b>.<br>"
        "• <b>LO+:</b> tìm chữ <b>D2 / IO2 / GPIO2 / 2</b>.<br>"
        "• <b>LO-:</b> tìm chữ <b>D4 / IO4 / GPIO4 / 4</b>.<br>"
        "• <b>AD8232:</b> luôn nhìn chữ in cạnh 6 lỗ (thứ tự LO+/LO- có thể đổi tùy shop).",
        role="white",
        rounded=True,
        align="left",
        font_size=12,
        extra_style="spacingLeft=16;spacingRight=12;",
        parent=card_b,
    )

    card_h = c.add_card(830, 110, 780, 770, "Quy trình hàn chân Header 6 chân (nếu chưa hàn sẵn)", role="card", swimlane=True, start_size=34)
    s1 = c.add_box(30, 56, 720, 76, "<b>Bước 1 — Bẻ 6 chân header thẳng, đặt đúng chiều</b><br>Chân DÀI hướng xuống dưới để cắm board trắng | Chân NGẮN xỏ qua bo AD8232 để hàn", role="blue", rounded=True, font_size=12, parent=card_h)
    s2 = c.add_box(30, 166, 720, 76, "<b>Bước 2 — Cắm vào board trắng làm khuôn giữ vuông góc 90°</b><br>Cắm 6 chân dài xuống 6 lỗ liên tiếp, đặt AD8232 (mặt chữ ngửa lên) trùm lên đầu ngắn", role="purple", rounded=True, font_size=12, parent=card_h)
    s3 = c.add_box(30, 276, 720, 76, "<b>Bước 3 — Chấm thiếc tối đa 3 giây / chân (320–350°C)</b><br>Chạm đồng thời pad đồng + chân kim loại 1s → đẩy thiếc 1s → rút thiếc trước, nhấc mỏ hàn sau", role="orange", rounded=True, font_size=12, parent=card_h)
    s4 = c.add_box(30, 386, 720, 96, "<b>Bước 4 — Soi lỗi mối hàn bằng mắt & lau nhựa thông</b><br>✅ ĐẠT: hình nón lõm bóng mượt phủ kín vòng đồng.<br>❌ LỖI: cục tròn (hàn lạnh) hoặc cầu thiếc dính 2 chân kế bên (đặc biệt 3.3V–GND → CẤM CẮM USB!).", role="green", rounded=True, font_size=12, parent=card_h)

    c.add_edge(src=s1, dst=s2, exit_xy=(0.5, 1.0), entry_xy=(0.5, 0.0), color="#333333", stroke_width=2.0, parent=card_h)
    c.add_edge(src=s2, dst=s3, exit_xy=(0.5, 1.0), entry_xy=(0.5, 0.0), color="#333333", stroke_width=2.0, parent=card_h)
    c.add_edge(src=s3, dst=s4, exit_xy=(0.5, 1.0), entry_xy=(0.5, 0.0), color="#333333", stroke_width=2.0, parent=card_h)

    c.add_box(
        30,
        516,
        720,
        226,
        "<b>Checklist kiểm tra nguội 5 điểm trước khi cắm USB</b><br><br>"
        "1. Không có cầu thiếc chập giữa 2 chân kế cận trên AD8232 / ESP32.<br>"
        "2. Dây Đỏ 3.3V nối đúng 3V3 (không dính VIN/5V).<br>"
        "3. Dây Đen GND nối đúng GND chung.<br>"
        "4. Đúng 3 chân tín hiệu OUTPUT→GPIO34, LO+→GPIO2, LO-→GPIO4, SDN để trống.<br>"
        "5. Rút tạm dây GPIO2 trước khi bấm Upload code Arduino IDE.",
        role="red",
        rounded=True,
        align="left",
        font_size=12,
        extra_style="spacingLeft=16;spacingRight=12;",
        parent=card_h,
    )
    return c


def save_multipage_drawio(pages: Sequence[Tuple[str, str, DrawioCanvas]], out_path: str) -> None:
    mxfile = ET.Element("mxfile", {"host": "app.diagrams.net", "agent": "drawio-architect"})
    for pid, pname, canvas in pages:
        diag_el = ET.SubElement(mxfile, "diagram", {"id": pid, "name": pname})
        diag_el.append(canvas.model)
    tree = ET.ElementTree(mxfile)
    ET.indent(tree, space="  ")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(mxfile, encoding="unicode") + "\n")


def main() -> None:
    svg_main = os.path.join(SCRIPT_DIR, "esp32_ad8232_wiring_main.svg")
    svg_alt = os.path.join(SCRIPT_DIR, "esp32_ad8232_breadboard_alt_and_solder.svg")
    drawio_path = os.path.join(SCRIPT_DIR, "esp32_ad8232_wiring.drawio")

    generate_main_svg(svg_main)
    generate_alt_and_solder_svg(svg_alt)
    save_multipage_drawio(
        [
            ("page-1", "Noi mach Chinh (Kieu A)", build_drawio_page1()),
            ("page-2", "Kieu B & Han Header", build_drawio_page2()),
        ],
        drawio_path,
    )
    print(f"Generated:\n  {svg_main}\n  {svg_alt}\n  {drawio_path}")


if __name__ == "__main__":
    main()
