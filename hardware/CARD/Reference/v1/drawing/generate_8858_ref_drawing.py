#!/usr/bin/env python3
"""Generate canonical ADX 8858 Form Factor v0.2 Enclosure Reference Drawing (SVG + PDF + DXF).

Focused strictly on the core dimensions an enclosure designer needs:
  1. Board outline : 88.0 x 58.0 mm (4x R4.0 corners)
  2. Mounting holes: 76.0 x 46.0 mm pitch, 4x M3 (Phi 3.30 mm, washer Phi 7.0, keepout Phi 10.0)
  3. IDC escape    : +25.5 mm beyond top edge x 45.0 mm wide (ref: C221002 + cable bend)
  4. PCB thickness : t = 1.6 mm (ref heights: top ~10.0 mm, bottom <= 3.0 mm)

Coordinate convention for DXF:
  - Origin (0, 0) = PCB center (X in [-44.0, +44.0], Y in [-29.0, +29.0])
  - Front I/O edge = Y = -29.0 mm
  - Rear IDC edge  = Y = +29.0 mm (escape zone extends to Y = +54.50 mm)
  - Units          = mm (metric)

Outputs (same directory):
  - adx_8858_v02_enclosure_ref.svg   (A4 Landscape 297x210 mm, 1:1 scale)
  - adx_8858_v02_enclosure_ref.pdf   (Vector PDF compiled via Typst, 1:1 scale)
  - adx_8858_v02_enclosure_ref.png   (Preview render for visual QA)
  - adx_8858_v02_enclosure_ref.dxf   (AutoCAD R12 ASCII DXF, 1:1 mm, board center origin)
"""

from __future__ import annotations

import math
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

OUT_DIR = Path(__file__).resolve().parent
BASENAME = "adx_8858_v02_enclosure_ref"
SVG_PATH = OUT_DIR / f"{BASENAME}.svg"
TYP_PATH = OUT_DIR / f"{BASENAME}.typ"
PDF_PATH = OUT_DIR / f"{BASENAME}.pdf"
PNG_PATH = OUT_DIR / f"{BASENAME}.png"
DXF_PATH = OUT_DIR / f"{BASENAME}.dxf"

# Sheet (A4 Landscape, mm)
SHEET_W = 297.0
SHEET_H = 210.0

# Core 8858 v0.2 dimensions (mm, relative to PCB center for clean symmetry)
PCB_W = 88.0
PCB_H = 58.0
PCB_T = 1.6
CORNER_R = 4.0

M3_PITCH_X = 76.0
M3_PITCH_Y = 46.0
M3_D = 3.30
M3_WASHER_D = 7.0
M3_KEEPOUT_D = 10.0

GUIDE_W = 3.0

# 20P Right-Angle IDC escape envelope (C221002 ref, centered on X=0)
IDC_W = 44.96          # ~45.0 mm
IDC_BACK_Y = 44.46     # PCB Y from front edge
IDC_BODY_OVER = 3.48   # +3.48 mm beyond top edge
IDC_LATCH_OVER = 14.40 # +14.40 mm beyond top edge
IDC_CABLE_OVER = 25.50 # +25.50 mm beyond top edge (Y=83.5 from front edge)
IDC_BODY_H = 8.3
IDC_MATED_H = 10.0
THT_DROP = 3.0

# Monochrome + 1 muted accent palette
INK = "#111827"
SUB = "#4b5563"
MUTED = "#6b7280"
RULE = "#d1d5db"
ACCENT = "#0f766e"       # Muted teal for IDC escape envelope
ACCENT_FILL = "#f0fdfa"
PCB_FILL = "#f9fafb"
CENTER = "#dc2626"       # Red centerlines only


class SvgBuilder:
    def __init__(self, width: float, height: float) -> None:
        self.w = width
        self.h = height
        self.els: list[str] = []

    def add(self, s: str) -> None:
        self.els.append(s)

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        stroke: str = INK,
        sw: float = 0.25,
        dash: str | None = None,
        opacity: float | None = None,
        m_start: str | None = None,
        m_end: str | None = None,
    ) -> None:
        attrs = [
            f'x1="{x1:.3f}"', f'y1="{y1:.3f}"', f'x2="{x2:.3f}"', f'y2="{y2:.3f}"',
            f'stroke="{stroke}"', f'stroke-width="{sw:.3f}"', 'fill="none"',
            'stroke-linecap="round"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        if m_start:
            attrs.append(f'marker-start="url(#{m_start})"')
        if m_end:
            attrs.append(f'marker-end="url(#{m_end})"')
        self.add(f'<line {" ".join(attrs)} />')

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        rx: float = 0.0,
        fill: str = "none",
        stroke: str = "none",
        sw: float = 0.25,
        dash: str | None = None,
    ) -> None:
        attrs = [
            f'x="{x:.3f}"', f'y="{y:.3f}"', f'width="{w:.3f}"', f'height="{h:.3f}"',
            f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{sw:.3f}"',
        ]
        if rx > 0:
            attrs.append(f'rx="{rx:.3f}" ry="{rx:.3f}"')
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        self.add(f'<rect {" ".join(attrs)} />')

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: str = "none",
        stroke: str = INK,
        sw: float = 0.25,
        dash: str | None = None,
    ) -> None:
        attrs = [
            f'cx="{cx:.3f}"', f'cy="{cy:.3f}"', f'r="{r:.3f}"',
            f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{sw:.3f}"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        self.add(f'<circle {" ".join(attrs)} />')

    def text(
        self,
        x: float,
        y: float,
        label: str,
        size: float = 2.6,
        fill: str = INK,
        weight: str = "normal",
        anchor: str = "middle",
        rotate: float | None = None,
        bg: str | None = None,
    ) -> None:
        tf = f' transform="rotate({rotate:.2f} {x:.3f} {y:.3f})"' if rotate is not None else ""
        if bg:
            est_w = sum(1.05 if ord(c) > 127 else 0.58 for c in label) * size + 1.4
            est_h = size + 1.0
            rx_x = x - est_w / 2.0 if anchor == "middle" else (x - est_w if anchor == "end" else x)
            ry_y = y - est_h / 2.0
            self.add(
                f'<rect x="{rx_x:.3f}" y="{ry_y:.3f}" width="{est_w:.3f}" height="{est_h:.3f}" '
                f'fill="{bg}" stroke="none"{tf} />'
            )
        self.add(
            f'<text x="{x:.3f}" y="{y:.3f}" font-family="Noto Sans CJK JP, sans-serif" '
            f'font-size="{size:.2f}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" dominant-baseline="central"{tf}>{escape(label)}</text>'
        )

    def dim_h(
        self,
        x1: float,
        x2: float,
        y_dim: float,
        y_ext1: float,
        y_ext2: float,
        label: str,
        size: float = 2.5,
        color: str = INK,
        label_dy: float = -2.0,
        weight: str = "normal",
        outside: bool = False,
        bg: str | None = "#ffffff",
    ) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
            y_ext1, y_ext2 = y_ext2, y_ext1
        s1 = -1.0 if y_dim < y_ext1 else 1.0
        s2 = -1.0 if y_dim < y_ext2 else 1.0
        self.line(x1, y_ext1 + s1 * 0.8, x1, y_dim + s1 * 1.6, "#64748b", 0.16)
        self.line(x2, y_ext2 + s2 * 0.8, x2, y_dim + s2 * 1.6, "#64748b", 0.16)
        if outside:
            self.line(x1 - 4.5, y_dim, x1, y_dim, color, 0.20, m_end="arr-e")
            self.line(x2 + 4.5, y_dim, x2, y_dim, color, 0.20, m_end="arr-e")
            self.line(x1, y_dim, x2, y_dim, color, 0.20)
        else:
            self.line(x1, y_dim, x2, y_dim, color, 0.20, m_start="arr-s", m_end="arr-e")
        self.text((x1 + x2) / 2.0, y_dim + label_dy, label, size=size, fill=color, weight=weight, bg=bg)

    def dim_v(
        self,
        y1: float,
        y2: float,
        x_dim: float,
        x_ext1: float,
        x_ext2: float,
        label: str,
        size: float = 2.5,
        color: str = INK,
        label_dx: float = -2.2,
        weight: str = "normal",
        rotate: float = -90.0,
        outside: bool = False,
        bg: str | None = "#ffffff",
    ) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
            x_ext1, x_ext2 = x_ext2, x_ext1
        s1 = -1.0 if x_dim < x_ext1 else 1.0
        s2 = -1.0 if x_dim < x_ext2 else 1.0
        self.line(x_ext1 + s1 * 0.8, y1, x_dim + s1 * 1.6, y1, "#64748b", 0.16)
        self.line(x_ext2 + s2 * 0.8, y2, x_dim + s2 * 1.6, y2, "#64748b", 0.16)
        if outside:
            self.line(x_dim, y1 - 4.2, x_dim, y1, color, 0.20, m_end="arr-e")
            self.line(x_dim, y2 + 4.2, x_dim, y2, color, 0.20, m_end="arr-e")
            self.line(x_dim, y1, x_dim, y2, color, 0.20)
        else:
            self.line(x_dim, y1, x_dim, y2, color, 0.20, m_start="arr-s", m_end="arr-e")
        self.text((x_dim + label_dx), (y1 + y2) / 2.0, label, size=size, fill=color, weight=weight, rotate=rotate, bg=bg)

    def leader(
        self,
        px: float,
        py: float,
        ex: float,
        ey: float,
        tx: float,
        label: str,
        sublabel: str | None = None,
        size: float = 2.3,
        color: str = INK,
    ) -> None:
        self.line(px, py, ex, ey, color, 0.20, m_start="arr-s")
        self.line(ex, ey, tx, ey, color, 0.20)
        anchor = "start" if tx >= ex else "end"
        pad = 1.0 if anchor == "start" else -1.0
        if sublabel:
            self.text(tx + pad, ey - 1.3, label, size=size, fill=color, anchor=anchor)
            self.text(tx + pad, ey + 1.8, sublabel, size=size - 0.35, fill=SUB, anchor=anchor)
        else:
            self.text(tx + pad, ey, label, size=size, fill=color, anchor=anchor)

    def render(self) -> str:
        defs = f"""<defs>
  <marker id="arr-e" viewBox="0 0 10 6" refX="10" refY="3" markerWidth="6.4" markerHeight="3.8" orient="auto">
    <path d="M0,0 L10,3 L0,6 z" fill="{INK}" />
  </marker>
  <marker id="arr-s" viewBox="0 0 10 6" refX="0" refY="3" markerWidth="6.4" markerHeight="3.8" orient="auto">
    <path d="M10,0 L0,3 L10,6 z" fill="{INK}" />
  </marker>
  <pattern id="hatch-idc" width="2.8" height="2.8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="2.8" stroke="#99f6e4" stroke-width="0.45" />
  </pattern>
  <pattern id="hatch-pcb" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="1.6" stroke="#334155" stroke-width="0.22" />
  </pattern>
</defs>"""
        body = "\n  ".join(self.els)
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w:.1f}mm" height="{self.h:.1f}mm" '
            f'viewBox="0 0 {self.w:.1f} {self.h:.1f}">\n'
            f'{defs}\n'
            f'<rect x="0" y="0" width="{self.w:.1f}" height="{self.h:.1f}" fill="#ffffff" />\n'
            f'  {body}\n'
            f'</svg>\n'
        )


def build_drawing() -> SvgBuilder:
    svg = SvgBuilder(SHEET_W, SHEET_H)

    # Outer border
    svg.rect(8.0, 8.0, SHEET_W - 16.0, SHEET_H - 16.0, fill="none", stroke=INK, sw=0.50)

    # Header bar
    svg.text(14.0, 15.8, "ADX 8858 Form Factor v0.2 — 筐体設計 基本寸法図", size=4.1, weight="bold", anchor="start")
    svg.text(283.0, 15.8, "Scale 1:1  /  A4 横  /  Unit: mm", size=2.3, fill=SUB, anchor="end")
    svg.line(8.0, 22.0, SHEET_W - 8.0, 22.0, stroke=INK, sw=0.30)

    # Subtle column divider
    SPLIT_X = 166.0
    svg.line(SPLIT_X, 22.0, SPLIT_X, SHEET_H - 8.0, stroke=RULE, sw=0.25)

    # -----------------------------------------------------------------------
    # LEFT: TOP VIEW (平面図, 1:1 scale, centered coordinates)
    # -----------------------------------------------------------------------
    CX = 86.0
    CY = 123.0

    def px(x: float) -> float:
        return CX + x

    def py(y_from_center: float) -> float:
        return CY - y_from_center

    svg.text(CX, 30.5, "平面図 / TOP VIEW  (1:1)", size=3.0, weight="bold")

    y_pcb_top = PCB_H / 2.0                # +29.0
    y_pcb_bot = -PCB_H / 2.0               # -29.0
    y_idc_back = IDC_BACK_Y - PCB_H / 2.0  # +15.46
    y_idc_body = y_pcb_top + IDC_BODY_OVER
    y_idc_latch = y_pcb_top + IDC_LATCH_OVER
    y_idc_cable = y_pcb_top + IDC_CABLE_OVER

    svg.rect(
        px(-IDC_W / 2.0), py(y_idc_cable),
        IDC_W, y_idc_cable - y_pcb_top,
        fill="url(#hatch-idc)", stroke=ACCENT, sw=0.32, dash="2.0,1.0",
    )
    svg.line(px(-IDC_W / 2.0), py(y_idc_latch), px(IDC_W / 2.0), py(y_idc_latch), stroke=ACCENT, sw=0.18, dash="1.2,1.0")
    svg.line(px(-IDC_W / 2.0), py(y_idc_body), px(IDC_W / 2.0), py(y_idc_body), stroke=ACCENT, sw=0.18, dash="1.2,1.0")

    # PCB outline (88 x 58 mm, R4.0)
    svg.rect(px(-PCB_W / 2.0), py(y_pcb_top), PCB_W, PCB_H, rx=CORNER_R, fill=PCB_FILL, stroke=INK, sw=0.60)

    # IDC footprint body inside PCB
    svg.rect(px(-IDC_W / 2.0), py(y_idc_body), IDC_W, y_idc_body - y_idc_back,
             fill="#e2e8f0", stroke="#475569", sw=0.25, dash="1.4,0.8")

    # Centerlines (drawn before text labels so lines never cross glyphs)
    svg.line(px(0.0), py(y_idc_cable + 4.0), px(0.0), py(y_pcb_bot - 6.0),
             stroke=CENTER, sw=0.18, dash="4.0,1.2,0.6,1.2", opacity=0.72)
    svg.line(px(-PCB_W / 2.0 - 6.0), py(0.0), px(PCB_W / 2.0 + 6.0), py(0.0),
             stroke=CENTER, sw=0.18, dash="4.0,1.2,0.6,1.2", opacity=0.72)

    svg.text(CX, py(y_pcb_top + 19.8), "IDC 逃がしゾーン", size=2.3, fill=ACCENT, weight="bold", bg="#f0fdfa")
    svg.text(CX, py(y_pcb_top + 9.2), "(ラッチ +14.4 / 本体 +3.5)", size=1.75, fill="#0f766e", bg="#f0fdfa")
    svg.text(CX, py((y_idc_body + y_idc_back) / 2.0), "20P Right-Angle IDC", size=2.0, fill="#334155", bg="#e2e8f0")

    # Center mark
    svg.circle(px(0.0), py(0.0), 1.2, fill="#ffffff", stroke=CENTER, sw=0.30)
    svg.text(px(2.4), py(-3.0), "中心 (0, 0)", size=1.9, fill=CENTER, anchor="start", bg=PCB_FILL)

    # 4x M3 Mounting Holes (±38, ±23)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            hx = sx * M3_PITCH_X / 2.0
            hy = sy * M3_PITCH_Y / 2.0
            # Keepout Φ10
            svg.circle(px(hx), py(hy), M3_KEEPOUT_D / 2.0, fill="#ffffff", stroke="#9ca3af", sw=0.20, dash="1.2,0.8")
            # Recommended M3 flat washer OD Φ7.0 (JIS/ISO)
            svg.circle(px(hx), py(hy), M3_WASHER_D / 2.0, fill="none", stroke="#4b5563", sw=0.22, dash="0.7,0.5")
            # Drill Φ3.3
            svg.circle(px(hx), py(hy), M3_D / 2.0, fill="#ffffff", stroke=INK, sw=0.40)
            svg.line(px(hx - 2.8), py(hy), px(hx + 2.8), py(hy), CENTER, 0.14)
            svg.line(px(hx), py(hy - 2.8), px(hx), py(hy + 2.8), CENTER, 0.14)

    svg.text(CX, py(y_pcb_bot + 3.2), "前面 I/O 側", size=1.9, fill=MUTED, bg=PCB_FILL)

    # Essential Dimensions
    svg.dim_h(px(-PCB_W / 2.0), px(PCB_W / 2.0), 42.0, py(y_pcb_top - CORNER_R), py(y_pcb_top - CORNER_R),
              "88.0  (±44.0)", size=2.9, weight="bold", label_dy=-2.4)
    svg.dim_h(px(-IDC_W / 2.0), px(IDC_W / 2.0), 53.0, py(y_idc_cable), py(y_idc_cable),
              "45.0  (IDC 幅)", size=2.3, color=ACCENT, label_dy=-2.0, bg="#ffffff")

    svg.dim_h(px(-M3_PITCH_X / 2.0), px(M3_PITCH_X / 2.0), 165.0, py(-M3_PITCH_Y / 2.0), py(-M3_PITCH_Y / 2.0),
              "76.0  (M3 ピッチ / ±38.0)", size=2.7, weight="bold", label_dy=-2.2)
    svg.dim_h(px(-PCB_W / 2.0), px(-M3_PITCH_X / 2.0), 174.0, py(y_pcb_bot + CORNER_R), py(-M3_PITCH_Y / 2.0),
              "6.0", size=2.0, label_dy=-2.0, outside=True)
    svg.dim_h(px(M3_PITCH_X / 2.0), px(PCB_W / 2.0), 174.0, py(-M3_PITCH_Y / 2.0), py(y_pcb_bot + CORNER_R),
              "6.0", size=2.0, label_dy=-2.0, outside=True)

    svg.dim_v(py(y_pcb_top), py(y_pcb_bot), 22.0, px(-PCB_W / 2.0 + CORNER_R), px(-PCB_W / 2.0 + CORNER_R),
              "58.0  (±29.0)", size=2.9, weight="bold", label_dx=-2.4)
    svg.dim_v(py(M3_PITCH_Y / 2.0), py(-M3_PITCH_Y / 2.0), 32.0, px(-M3_PITCH_X / 2.0), px(-M3_PITCH_X / 2.0),
              "46.0  (M3 / ±23.0)", size=2.5, weight="bold", label_dx=-2.2)
    svg.dim_v(py(-M3_PITCH_Y / 2.0), py(y_pcb_bot), 32.0, px(-M3_PITCH_X / 2.0), px(-PCB_W / 2.0 + CORNER_R),
              "6.0", size=1.9, label_dx=-2.0, outside=True)

    svg.dim_v(py(y_idc_cable), py(y_pcb_top), 140.5, px(IDC_W / 2.0), px(PCB_W / 2.0 - CORNER_R),
              "+25.5", size=2.8, color=ACCENT, weight="bold", label_dx=3.0)

    ang_r = math.radians(135.0)
    svg.leader(
        px(-PCB_W / 2.0 + CORNER_R + CORNER_R * math.cos(ang_r)),
        py(y_pcb_top - CORNER_R + CORNER_R * math.sin(ang_r)),
        px(-49.0), py(y_pcb_top + 6.5), px(-64.0),
        "4× R4.0", size=2.3,
    )
    ang_m = math.radians(-25.0)
    svg.leader(
        px(M3_PITCH_X / 2.0 + (M3_D / 2.0) * math.cos(ang_m)),
        py(-M3_PITCH_Y / 2.0 + (M3_D / 2.0) * math.sin(ang_m)),
        px(48.0), py(-29.0), px(50.5),
        "4× Φ3.3 (M3)", sublabel="推奨座金 Φ7.0 / 座面禁止 Φ10", size=2.15,
    )

    svg.text(CX, 188.5, "※ 左右端 3.0 × 50.0 mm: ガイド帯（標準筐体溝: 高 2.0 / 掛かり 2.5 / 底間 89.0）・前面 I/O 突出 +1.0〜+1.5 mm", size=1.68, fill=SUB)
    svg.text(CX, 194.2, "※ ボード間ピッチ目安（任意・設計自在）:  スリム 18 mm  /  標準 20 mm  /  ワイド 40 mm（2 Slot）", size=1.80, fill=INK, weight="bold")

    # -----------------------------------------------------------------------
    # RIGHT TOP: SIDE VIEW (側面図, 1:1 scale)
    # -----------------------------------------------------------------------
    SX0 = 186.0
    SZ0 = 62.0

    def sx(y: float) -> float:
        return SX0 + y

    def sz(z: float) -> float:
        return SZ0 - z

    svg.text(227.5, 30.5, "側面図 / SIDE VIEW  (1:1)", size=3.0, weight="bold")
    svg.text(227.5, 35.5, "左: 前面 I/O 側  →  右: 背面 IDC / ケーブル側", size=1.9, fill=SUB)

    svg.rect(sx(IDC_BACK_Y), sz(PCB_T + IDC_MATED_H), (PCB_H + IDC_CABLE_OVER) - IDC_BACK_Y, IDC_MATED_H,
             fill="url(#hatch-idc)", stroke=ACCENT, sw=0.28, dash="1.8,1.0")
    svg.rect(sx(IDC_BACK_Y), sz(PCB_T + IDC_BODY_H), (PCB_H + IDC_BODY_OVER) - IDC_BACK_Y, IDC_BODY_H,
             fill="#e2e8f0", stroke="#334155", sw=0.35)
    svg.text(sx(53.0), sz(PCB_T + IDC_BODY_H / 2.0), "IDC", size=2.0, fill="#334155", weight="bold")

    svg.rect(sx(44.5), sz(0.0), 5.0, THT_DROP, fill="#e2e8f0", stroke="#475569", sw=0.20, dash="1.0,0.6")
    svg.rect(sx(0.0), sz(PCB_T), PCB_H, PCB_T, fill="url(#hatch-pcb)", stroke=INK, sw=0.50)

    svg.dim_v(sz(PCB_T), sz(0.0), 178.5, sx(0.0), sx(0.0), "t=1.6", size=2.2, weight="bold", label_dx=-4.6, rotate=0.0, outside=True)
    svg.dim_v(sz(PCB_T + IDC_MATED_H), sz(PCB_T), 275.5, sx(PCB_H + IDC_CABLE_OVER), sx(PCB_H + IDC_CABLE_OVER),
              "~10.0", size=2.0, color=SUB, label_dx=4.2, rotate=0.0)
    svg.dim_v(sz(0.0), sz(-THT_DROP), 255.0, sx(49.5), sx(49.5), "≤3.0", size=1.9, color=SUB, label_dx=4.0, rotate=0.0, outside=True)

    svg.dim_h(sx(0.0), sx(PCB_H), 74.0, sz(0.0), sz(0.0), "58.0", size=2.4, weight="bold", label_dy=-1.9)
    svg.dim_h(sx(PCB_H), sx(PCB_H + IDC_CABLE_OVER), 74.0, sz(0.0), sz(PCB_T), "+25.5", size=2.5, color=ACCENT, weight="bold", label_dy=-1.9)

    svg.line(SPLIT_X, 85.0, SHEET_W - 8.0, 85.0, stroke=RULE, sw=0.25)

    # -----------------------------------------------------------------------
    # RIGHT MIDDLE: THE 4 CORE DIMENSIONS SUMMARY CARD
    # -----------------------------------------------------------------------
    CX2 = 175.0
    CY2 = 93.0
    CW = 105.0
    svg.text(CX2, CY2, "筐体設計の 4 大基本寸法", size=3.0, weight="bold", anchor="start")

    cards = [
        ("1", "外形", "88.0 × 58.0 mm", "四隅 R4.0（直線辺 80 × 50 / 中心から ±44 × ±29）"),
        ("2", "ネジ穴", "76.0 × 46.0 mm  /  M3", "Φ3.30 NPTH（±38 × ±23 / 推奨座金 Φ7.0・禁止 Φ10）"),
        ("3", "IDC 逃がし", "上辺から +25.5 mm", "幅 45.0 mm（本体 +3.5 / ラッチ +14.4 / 推奨 +27）"),
        ("4", "基板厚み", "t = 1.6 mm", "参考高さ: 上面 ~10.0 mm（嵌合） / 下面 ≤ 3.0 mm"),
    ]
    y_row = CY2 + 5.5
    for idx, (num, title, big, note) in enumerate(cards):
        rh = 13.5
        svg.rect(CX2, y_row, CW, rh, rx=1.2, fill="#f8fafc" if idx != 2 else ACCENT_FILL,
                 stroke=ACCENT if idx == 2 else "#cbd5e1", sw=0.25)
        svg.circle(CX2 + 6.0, y_row + rh / 2.0, 3.2, fill=ACCENT if idx == 2 else INK, stroke="none")
        svg.text(CX2 + 6.0, y_row + rh / 2.0, num, size=2.4, fill="#ffffff", weight="bold")
        svg.text(CX2 + 12.2, y_row + 4.8, title, size=2.0, fill=SUB, weight="bold", anchor="start")
        svg.text(CX2 + 34.0, y_row + 4.8, big, size=2.7, fill=ACCENT if idx == 2 else INK, weight="bold", anchor="start")
        svg.text(CX2 + 12.2, y_row + 9.9, note, size=1.75, fill=MUTED, anchor="start")
        y_row += rh + 2.8

    # -----------------------------------------------------------------------
    # RIGHT BOTTOM: 1:1 50 mm Scale Bar + Clean Title Block
    # -----------------------------------------------------------------------
    SBX = 175.0
    SBY = 165.0
    svg.text(SBX, SBY, "1:1 印刷確認スケール (50 mm)", size=1.85, fill=SUB, weight="bold", anchor="start")
    for i in range(5):
        svg.rect(SBX + i * 10.0, SBY + 2.2, 10.0, 2.5, fill=INK if i % 2 == 0 else "#ffffff", stroke=INK, sw=0.22)
        svg.text(SBX + i * 10.0, SBY + 7.2, str(i * 10), size=1.65, fill=SUB)
    svg.text(SBX + 50.0, SBY + 7.2, "50 mm", size=1.65, fill=INK, weight="bold")

    TBX = SPLIT_X
    TBY = 177.0
    TBW = (SHEET_W - 8.0) - TBX
    TBH = (SHEET_H - 8.0) - TBY
    svg.rect(TBX, TBY, TBW, TBH, fill="#f8fafc", stroke=INK, sw=0.35)
    svg.line(TBX + 41.0, TBY, TBX + 41.0, TBY + TBH, stroke=RULE, sw=0.22)
    svg.line(TBX + 82.0, TBY, TBX + 82.0, TBY + TBH, stroke=RULE, sw=0.22)
    svg.line(TBX, TBY + 8.5, TBX + TBW, TBY + 8.5, stroke=RULE, sw=0.22)

    svg.text(TBX + 2.5, TBY + 4.3, "規格: 8858 v0.2", size=2.1, weight="bold", anchor="start")
    svg.text(TBX + 43.5, TBY + 4.3, "状態: 現行標準", size=2.1, fill=ACCENT, weight="bold", anchor="start")
    svg.text(TBX + 84.5, TBY + 4.3, "尺度: 1:1 (mm)", size=2.1, weight="bold", anchor="start")
    svg.text(TBX + 2.5, TBY + 12.8, "2026-12-27", size=1.9, fill=SUB, anchor="start")
    svg.text(TBX + 43.5, TBY + 12.8, "公差: 外形 ±0.2 mm", size=1.9, fill=SUB, anchor="start")
    svg.text(TBX + 84.5, TBY + 12.8, "CC-BY-4.0", size=1.9, fill=SUB, anchor="start")

    return svg


# ---------------------------------------------------------------------------
# AutoCAD R12 (AC1009) ASCII DXF Writer (zero external dependencies)
# Origin: PCB center (0.0, 0.0) mm
# ---------------------------------------------------------------------------
class DxfR12Writer:
    def __init__(self) -> None:
        self.layers: list[tuple[str, int, str]] = []  # (name, ACI color, linetype)
        self.entities: list[str] = []

    def add_layer(self, name: str, color: int = 7, ltype: str = "CONTINUOUS") -> None:
        self.layers.append((name, color, ltype))

    def _pair(self, code: int, val: str | int | float) -> str:
        if isinstance(val, float):
            return f"{code}\n{val:.6f}\n"
        return f"{code}\n{val}\n"

    def line(self, layer: str, x1: float, y1: float, x2: float, y2: float) -> None:
        self.entities.append(
            "0\nLINE\n"
            + self._pair(8, layer)
            + self._pair(10, x1) + self._pair(20, y1) + self._pair(30, 0.0)
            + self._pair(11, x2) + self._pair(21, y2) + self._pair(31, 0.0)
        )

    def arc(self, layer: str, cx: float, cy: float, r: float, a_start: float, a_end: float) -> None:
        self.entities.append(
            "0\nARC\n"
            + self._pair(8, layer)
            + self._pair(10, cx) + self._pair(20, cy) + self._pair(30, 0.0)
            + self._pair(40, r)
            + self._pair(50, a_start)
            + self._pair(51, a_end)
        )

    def circle(self, layer: str, cx: float, cy: float, r: float) -> None:
        self.entities.append(
            "0\nCIRCLE\n"
            + self._pair(8, layer)
            + self._pair(10, cx) + self._pair(20, cy) + self._pair(30, 0.0)
            + self._pair(40, r)
        )

    def rect(self, layer: str, x1: float, y1: float, x2: float, y2: float) -> None:
        self.line(layer, x1, y1, x2, y1)
        self.line(layer, x2, y1, x2, y2)
        self.line(layer, x2, y2, x1, y2)
        self.line(layer, x1, y2, x1, y1)

    def text(self, layer: str, x: float, y: float, height: float, content: str) -> None:
        # ASCII-safe labels in R12 DXF for maximum CAD importer compatibility
        self.entities.append(
            "0\nTEXT\n"
            + self._pair(8, layer)
            + self._pair(10, x) + self._pair(20, y) + self._pair(30, 0.0)
            + self._pair(40, height)
            + self._pair(1, content)
        )

    def render(self) -> str:
        hw = PCB_W / 2.0
        hh = PCB_H / 2.0
        ext_max_y = hh + IDC_CABLE_OVER + 10.0

        parts = [
            "0\nSECTION\n2\nHEADER\n",
            "9\n$ACADVER\n1\nAC1009\n",
            "9\n$MEASUREMENT\n70\n1\n",  # 1 = Metric (mm)
            f"9\n$EXTMIN\n10\n{-hw - 10.0:.6f}\n20\n{-hh - 10.0:.6f}\n30\n0.000000\n",
            f"9\n$EXTMAX\n10\n{hw + 10.0:.6f}\n20\n{ext_max_y:.6f}\n30\n0.000000\n",
            "0\nENDSEC\n",
            # TABLES section: LTYPE + LAYER
            "0\nSECTION\n2\nTABLES\n",
            "0\nTABLE\n2\nLTYPE\n70\n3\n",
            "0\nLTYPE\n2\nCONTINUOUS\n70\n0\n3\nSolid line\n72\n65\n73\n0\n40\n0.0\n",
            "0\nLTYPE\n2\nDASHED\n70\n0\n3\nDashed line __ __ __\n72\n65\n73\n2\n40\n3.0\n49\n2.0\n49\n-1.0\n",
            "0\nLTYPE\n2\nCENTER\n70\n0\n3\nCenter ____ _ ____\n72\n65\n73\n4\n40\n6.0\n49\n3.5\n49\n-0.8\n49\n0.9\n49\n-0.8\n",
            "0\nENDTAB\n",
            f"0\nTABLE\n2\nLAYER\n70\n{len(self.layers) + 1}\n",
            "0\nLAYER\n2\n0\n70\n0\n62\n7\n6\nCONTINUOUS\n",
        ]
        for name, color, ltype in self.layers:
            parts.append(f"0\nLAYER\n2\n{name}\n70\n0\n62\n{color}\n6\n{ltype}\n")
        parts.append("0\nENDTAB\n0\nENDSEC\n")
        parts.append("0\nSECTION\n2\nENTITIES\n")
        parts.extend(self.entities)
        parts.append("0\nENDSEC\n0\nEOF\n")
        return "".join(parts)


def build_dxf() -> DxfR12Writer:
    dxf = DxfR12Writer()
    dxf.add_layer("OUTLINE", color=7, ltype="CONTINUOUS")        # White/Black: 88x58 R4.0
    dxf.add_layer("M3_HOLES", color=1, ltype="CONTINUOUS")       # Red: 4x Phi 3.30
    dxf.add_layer("M3_WASHER_7MM", color=8, ltype="DASHED")      # Gray: 4x Phi 7.00
    dxf.add_layer("M3_KEEPOUT_10MM", color=30, ltype="DASHED")   # Orange: 4x Phi 10.00
    dxf.add_layer("IDC_BODY", color=5, ltype="CONTINUOUS")       # Blue: 20P IDC body
    dxf.add_layer("IDC_ESCAPE", color=4, ltype="DASHED")         # Cyan: +25.5 mm escape zone
    dxf.add_layer("CARD_GUIDE", color=6, ltype="DASHED")         # Magenta: L/R 3.0 mm guide strip
    dxf.add_layer("CENTERLINES", color=1, ltype="CENTER")        # Red centerlines
    dxf.add_layer("NOTES", color=7, ltype="CONTINUOUS")          # ASCII notes

    hw = PCB_W / 2.0      # 44.0
    hh = PCB_H / 2.0      # 29.0
    r = CORNER_R          # 4.0
    ax = hw - r           # 40.0
    ay = hh - r           # 25.0

    # 1. Exact closed PCB outline (4 LINE + 4 ARC, CCW)
    dxf.line("OUTLINE", -ax, -hh, +ax, -hh)          # Bottom straight (80 mm)
    dxf.arc("OUTLINE", +ax, -ay, r, 270.0, 360.0)    # BR fillet
    dxf.line("OUTLINE", +hw, -ay, +hw, +ay)          # Right straight (50 mm)
    dxf.arc("OUTLINE", +ax, +ay, r, 0.0, 90.0)       # TR fillet
    dxf.line("OUTLINE", +ax, +hh, -ax, +hh)          # Top straight (80 mm)
    dxf.arc("OUTLINE", -ax, +ay, r, 90.0, 180.0)     # TL fillet
    dxf.line("OUTLINE", -hw, +ay, -hw, -ay)          # Left straight (50 mm)
    dxf.arc("OUTLINE", -ax, -ay, r, 180.0, 270.0)    # BL fillet

    # 2. Mounting holes (4x M3 at ±38.0, ±23.0) + Washer Phi 7.0 + Keepout Phi 10.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            hx = sx * M3_PITCH_X / 2.0
            hy = sy * M3_PITCH_Y / 2.0
            dxf.circle("M3_HOLES", hx, hy, M3_D / 2.0)
            dxf.circle("M3_WASHER_7MM", hx, hy, M3_WASHER_D / 2.0)
            dxf.circle("M3_KEEPOUT_10MM", hx, hy, M3_KEEPOUT_D / 2.0)

    # 3. 20P Right-Angle IDC Body & Escape Envelope (C221002 ref)
    idc_hw = IDC_W / 2.0
    y_idc_back = IDC_BACK_Y - hh             # +15.46
    y_idc_body = hh + IDC_BODY_OVER          # +32.48
    y_idc_latch = hh + IDC_LATCH_OVER        # +43.40
    y_idc_cable = hh + IDC_CABLE_OVER        # +54.50

    dxf.rect("IDC_BODY", -idc_hw, y_idc_back, +idc_hw, y_idc_body)
    dxf.rect("IDC_ESCAPE", -idc_hw, hh, +idc_hw, y_idc_cable)
    dxf.line("IDC_ESCAPE", -idc_hw, y_idc_latch, +idc_hw, y_idc_latch)

    # 4. Left/Right Card Guide Regions (3.0 mm x 50.0 mm)
    dxf.rect("CARD_GUIDE", -hw, -ay, -hw + GUIDE_W, +ay)
    dxf.rect("CARD_GUIDE", +hw - GUIDE_W, -ay, +hw, +ay)

    # 5. Symmetry Centerlines
    dxf.line("CENTERLINES", 0.0, -hh - 5.0, 0.0, y_idc_cable + 5.0)
    dxf.line("CENTERLINES", -hw - 5.0, 0.0, +hw + 5.0, 0.0)

    # 6. Minimal ASCII reference notes (toggle NOTES layer off in CAD if unwanted)
    dxf.text("NOTES", -hw, -hh - 7.5, 2.0, "ADX 8858 v0.2 | Origin=(0,0) PCB Center | Unit=mm | t=1.6mm")
    dxf.text("NOTES", -idc_hw + 1.0, y_idc_cable + 1.5, 1.8, "IDC ESCAPE +25.5mm x 45.0mm (LATCH +14.4 / BODY +3.5)")
    dxf.text("NOTES", -11.0, -hh + 1.8, 1.6, "FRONT I/O EDGE")

    return dxf


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. SVG + PDF + PNG
    svg = build_drawing()
    SVG_PATH.write_text(svg.render(), encoding="utf-8")
    typ_content = (
        '#set page(width: 297mm, height: 210mm, margin: 0mm)\n'
        f'#image("{SVG_PATH.name}", width: 297mm, height: 210mm)\n'
    )
    TYP_PATH.write_text(typ_content, encoding="utf-8")
    subprocess.run(["typst", "compile", str(TYP_PATH), str(PDF_PATH)], check=True)

    import fitz  # noqa: PLC0415

    doc = fitz.open(PDF_PATH)
    pix = doc[0].get_pixmap(dpi=180, alpha=False)
    pix.save(PNG_PATH)
    r = doc[0].rect

    # 2. DXF (AutoCAD R12, center origin, mm)
    dxf = build_dxf()
    DXF_PATH.write_text(dxf.render(), encoding="utf-8")

    print(f"OK SVG: {SVG_PATH.name}")
    print(f"OK PDF: {PDF_PATH.name} ({r.width*25.4/72:.2f}x{r.height*25.4/72:.2f} mm)")
    print(f"OK PNG: {PNG_PATH.name} ({pix.width}x{pix.height})")
    print(f"OK DXF: {DXF_PATH.name} ({DXF_PATH.stat().st_size} bytes, {len(dxf.entities)} entities)")


if __name__ == "__main__":
    main()
