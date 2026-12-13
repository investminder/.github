#!/usr/bin/env python3
"""
Investminder Animated Pixel-Art GitHub Banner Generator (HD P=2 Detail Edition).

Generates two self-contained, GitHub-compatible animated SVGs (light & dark themes)
and a local preview.html page using Python 3 standard library only.

Features:
- Fine P=2 pixel-art resolution for official Investminder logo (IM icon + Investminder
  wordmark), bullish stock-market curve, monitors, blueprint, shopping cart, cash register,
  dollar bill & surfboard, paired with crisp 16x20 hero sprites on the aligned P=4 grid
- Retro 16-bit side-scrolling horizontal camera transitions across Scenes 1 -> 4 -> 5
- Seamless infinite ascending bullish stock-market chart (diagonal treadmill loop)
- Optimized relative-path RLE compiler + <defs>/<use> reuse keeping SVGs well under 80 KB
"""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

# =============================================================================
# CONFIGURATION
# =============================================================================

CONFIG = {
    "width": 900,
    "height": 220,
    "radius": 12,
    "pixel_size": 4,       # Base hero sprite pixel unit (16x20 -> 64x80 px)
    "fine_pixel": 2,       # High-detail P=2 grid for logo, curve, props & decors (450x110 logical)
    "title": "Investminder",
    "slogan": "PLAN. PICK. RIDE THE MARKET.",
    "intro_duration": 11.8,
    "surf_loop_duration": 5.0,
    "surf_keyframe_steps": 16,
    "surfer_x": 620,
    # Bullish stock chart parameters (diagonal seamless treadmill over L=900, dy=72)
    "wave_left_y": 192.0,
    "wave_rise_px": 72.0,
    "grid_size_px": 36,    # Exact divisor of 900 (25 cols) and 72 (2 rows)
    "wave_step_px": 4,     # Horizontal sample spacing with P=2 vertical quantization
    "max_tilt_deg": 14.0,
}

# 16 financial chart pivots relative to the bullish trendline (negative = rally UP, positive = pullback DOWN).
STOCK_CHART_OFFSETS: List[float] = [
    8.0,    # k=0:  support bounce
    -2.0,   # k=1:  strong rally
    3.0,    # k=2:  quick micro-pullback
    -9.0,   # k=3:  breakout rally
    -5.0,   # k=4:  bull flag consolidation
    -14.0,  # k=5:  sharp bull surge
    -3.0,   # k=6:  profit-taking dip
    5.0,    # k=7:  healthy higher-low pullback
    -5.0,   # k=8:  rebound rally
    -2.0,   # k=9:  tight consolidation
    -13.0,  # k=10: breakout leg
    -7.0,   # k=11: minor breather
    -15.0,  # k=12: new local peak
    -4.0,   # k=13: pullback
    4.0,    # k=14: base building
    11.0,   # k=15: pre-rally dip
]

# =============================================================================
# COLOR THEMES (Investminder Design Tokens)
# =============================================================================

THEMES: Dict[str, Dict[str, str]] = {
    "light": {
        "bg": "#f8fafc",
        "panel": "#ffffff",
        "neutral": "#f1f5f9",
        "border": "#e2e8f0",
        "primary": "#113589",
        "primary_light": "#1a4ec9",
        "primary_dark": "#081d4c",
        "secondary": "#25b6b2",
        "secondary_light": "#8cebe9",
        "secondary_dark": "#20a19d",
        "info": "#38a3dd",
        "success": "#15803d",
        "success_light": "#22c55e",
        "success_dark": "#14532d",
        "warning": "#ffab00",
        "warning_light": "#fde047",
        "warning_dark": "#b45309",
        "error": "#dc2626",
        "text": "#1e293b",
        "text_secondary": "#475569",
        "text_muted": "#94a3b8",
        "grid": "#e2e8f0",
        "floor": "#cbd5e1",
        "floor_hi": "#e2e8f0",
        "floor_sub": "#e2e8f0",
        "floor_tile": "#cbd5e1",
        "ticker_bg": "#081d4c",
        "ticker_border": "#113589",
        "ticker_text": "#f8fafc",
        "monitor_bezel": "#1e293b",
        "monitor_bezel_hi": "#334155",
        "monitor_screen": "#081d4c",
        "monitor_grid": "#132a5e",
        "blueprint_bg": "#113589",
        "blueprint_grid": "#1a4ec9",
        "blueprint_line": "#8cebe9",
        "desk_wood": "#92400e",
        "desk_wood_light": "#b45309",
        "desk_wood_dark": "#78350f",
        "desk_leg": "#475569",
        "shelf_bg": "#e2e8f0",
        "shelf_bar": "#64748b",
        "shelf_bar_hi": "#94a3b8",
        "shelf_label_bg": "#113589",
        "shelf_label_fg": "#ffffff",
        "counter_top": "#cbd5e1",
        "counter_top_hi": "#f1f5f9",
        "counter_body": "#e2e8f0",
        "counter_accent": "#113589",
        "wave_fill_opacity": "0.17",
        "wave_band_opacity": "0.10",
        "ma_line": "#38a3dd",
        "vol_bar": "#25b6b2",
        "vol_bar_cap": "#8cebe9",
        # Official Logo tokens (6-stop gradient for IM icon + Invest / minder)
        "logo_invest": "#1fc9b8",
        "logo_minder": "#1546a8",
        "logo_shadow": "#e2e8f0",
        "logo_g0": "#22d3c5",
        "logo_g1": "#1fc2d1",
        "logo_g2": "#1fa7db",
        "logo_g3": "#1c82d8",
        "logo_g4": "#175bc8",
        "logo_g5": "#113589",
        "slogan_color": "#475569",
        # Character tokens
        "char_outline": "#081d4c",
        "char_hair": "#1e293b",
        "char_hair_hi": "#334155",
        "char_skin": "#fcd5b5",
        "char_skin_sh": "#e5a980",
        "char_suit": "#113589",
        "char_suit_hi": "#1a4ec9",
        "char_shirt": "#ffffff",
        "char_tie": "#25b6b2",
        "char_pants": "#081d4c",
        "char_shoe": "#334155",
        "cart_metal": "#475569",
        "cart_light": "#94a3b8",
        "cart_wheel": "#081d4c",
        "cart_grip": "#25b6b2",
    },
    "dark": {
        "bg": "#081d4c",
        "panel": "#0f2454",
        "neutral": "#132a5e",
        "border": "#1e3a6e",
        "primary": "#1a4ec9",
        "primary_light": "#38a3dd",
        "primary_dark": "#081d4c",
        "secondary": "#25b6b2",
        "secondary_light": "#8cebe9",
        "secondary_dark": "#20a19d",
        "info": "#38a3dd",
        "success": "#22c55e",
        "success_light": "#86efac",
        "success_dark": "#15803d",
        "warning": "#ffab00",
        "warning_light": "#fde047",
        "warning_dark": "#b45309",
        "error": "#ef4444",
        "text": "#f8fafc",
        "text_secondary": "#cbd5e1",
        "text_muted": "#64748b",
        "grid": "#1e3a6e",
        "floor": "#274c8f",
        "floor_hi": "#38a3dd",
        "floor_sub": "#132a5e",
        "floor_tile": "#1e3a6e",
        "ticker_bg": "#040f2a",
        "ticker_border": "#1e3a6e",
        "ticker_text": "#f8fafc",
        "monitor_bezel": "#274c8f",
        "monitor_bezel_hi": "#38a3dd",
        "monitor_screen": "#040f2a",
        "monitor_grid": "#10234d",
        "blueprint_bg": "#0f2454",
        "blueprint_grid": "#1a4ec9",
        "blueprint_line": "#8cebe9",
        "desk_wood": "#b45309",
        "desk_wood_light": "#d97706",
        "desk_wood_dark": "#78350f",
        "desk_leg": "#64748b",
        "shelf_bg": "#0f2454",
        "shelf_bar": "#38a3dd",
        "shelf_bar_hi": "#8cebe9",
        "shelf_label_bg": "#1a4ec9",
        "shelf_label_fg": "#f8fafc",
        "counter_top": "#38a3dd",
        "counter_top_hi": "#8cebe9",
        "counter_body": "#0f2454",
        "counter_accent": "#1a4ec9",
        "wave_fill_opacity": "0.24",
        "wave_band_opacity": "0.14",
        "ma_line": "#38a3dd",
        "vol_bar": "#25b6b2",
        "vol_bar_cap": "#8cebe9",
        # Official Logo tokens (brightened gradient for crisp contrast on #081d4c)
        "logo_invest": "#2de2ce",
        "logo_minder": "#f8fafc",
        "logo_shadow": "#040f2a",
        "logo_g0": "#2ee6d6",
        "logo_g1": "#29d4e3",
        "logo_g2": "#38b8ea",
        "logo_g3": "#3b95f6",
        "logo_g4": "#306ef0",
        "logo_g5": "#2554e0",
        "slogan_color": "#cbd5e1",
        # Character tokens
        "char_outline": "#040d24",
        "char_hair": "#334155",
        "char_hair_hi": "#64748b",
        "char_skin": "#fcd5b5",
        "char_skin_sh": "#e5a980",
        "char_suit": "#1a4ec9",
        "char_suit_hi": "#38a3dd",
        "char_shirt": "#f8fafc",
        "char_tie": "#25b6b2",
        "char_pants": "#0f2454",
        "char_shoe": "#475569",
        "cart_metal": "#94a3b8",
        "cart_light": "#cbd5e1",
        "cart_wheel": "#38a3dd",
        "cart_grip": "#25b6b2",
    },
}

# =============================================================================
# 5x7 BITMAP PIXEL FONT (Ticker, Blueprint, Shelves, Slogan)
# =============================================================================

PIXEL_FONT: Dict[str, List[str]] = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", ".#.#.", ".#.#.", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ".": [".....", ".....", ".....", ".....", ".....", "##...", "##..."],
    ",": [".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "%": ["##..#", "##.#.", "..#..", ".#...", "#..##", "...##", "....."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    ":": [".....", "..#..", ".....", ".....", ".....", "..#..", "....."],
    "^": [".....", "..#..", ".###.", "#####", ".....", ".....", "....."],
    "v": [".....", ".....", "#####", ".###.", "..#..", ".....", "....."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}

NARROW_ADVANCE = {".": 3, " ": 4, "!": 4, ":": 4}


def _lookup_glyph(ch: str) -> List[str]:
    if ch in PIXEL_FONT:
        return PIXEL_FONT[ch]
    return PIXEL_FONT.get(ch.upper(), PIXEL_FONT[" "])


def measure_text(text: str, scale: int) -> int:
    if not text:
        return 0
    total_cols = 0
    for idx, ch in enumerate(text):
        key = ch if ch in PIXEL_FONT else ch.upper()
        adv = NARROW_ADVANCE.get(key, 6)
        if idx == len(text) - 1:
            adv = max(1, adv - 1) if key != " " else adv
        total_cols += adv
    return total_cols * scale


def _fmt_move(dx: int, dy: int, first: bool) -> str:
    """Compact SVG M/m command omitting unnecessary spaces before negative numbers."""
    cmd = "M" if first else "m"
    sep = "" if dy < 0 else " "
    return f"{cmd}{dx}{sep}{dy}"


def _runs_to_merged_path(
    row_runs: List[Tuple[int, int, int]], ox: int, oy: int, scale: int
) -> str:
    """
    Merge horizontal (col_start, col_end) runs across consecutive rows and encode
    using compact relative 'm' moves for maximum SVG byte efficiency.
    """
    if not row_runs:
        return ""
    active: Dict[Tuple[int, int], Tuple[int, int]] = {}
    rects: List[Tuple[int, int, int, int]] = []

    row_runs.sort(key=lambda t: (t[0], t[1]))
    idx = 0
    n = len(row_runs)
    while idx < n:
        r = row_runs[idx][0]
        while idx < n and row_runs[idx][0] == r:
            _, c0, c1 = row_runs[idx]
            span = (c0, c1)
            if span in active and active[span][1] == r - 1:
                active[span] = (active[span][0], r)
            else:
                if span in active:
                    r0, r_last = active[span]
                    rects.append((c0, r0, c1 - c0, r_last - r0 + 1))
                active[span] = (r, r)
            idx += 1
        to_flush = [sp for sp, (_, r_last) in active.items() if r_last < r]
        for sp in to_flush:
            r0, r_last = active.pop(sp)
            rects.append((sp[0], r0, sp[1] - sp[0], r_last - r0 + 1))

    for sp, (r0, r_last) in active.items():
        rects.append((sp[0], r0, sp[1] - sp[0], r_last - r0 + 1))

    rects.sort(key=lambda t: (t[1], t[0]))
    cmds: List[str] = []
    cur_x = 0
    cur_y = 0
    for i, (c0, r0, w, h) in enumerate(rects):
        x = ox + c0 * scale
        y = oy + r0 * scale
        pw = w * scale
        ph = h * scale
        if i == 0:
            cmds.append(f"{_fmt_move(x, y, True)}h{pw}v{ph}h-{pw}z")
        else:
            cmds.append(f"{_fmt_move(x - cur_x, y - cur_y, False)}h{pw}v{ph}h-{pw}z")
        cur_x, cur_y = x, y
    return "".join(cmds)


def render_text_path(text: str, x: int, y: int, scale: int, color: str) -> str:
    """Compile bitmap text into a single compact horizontal-RLE SVG <path>."""
    row_runs: List[Tuple[int, int, int]] = []
    cursor_col = 0
    for ch in text:
        glyph = _lookup_glyph(ch)
        key = ch if ch in PIXEL_FONT else ch.upper()
        for row_idx, row in enumerate(glyph):
            col = 0
            n = len(row)
            while col < n:
                if row[col] == "#":
                    start = col
                    while col < n and row[col] == "#":
                        col += 1
                    row_runs.append((row_idx, cursor_col + start, cursor_col + col))
                else:
                    col += 1
        cursor_col += NARROW_ADVANCE.get(key, 6)
    d = _runs_to_merged_path(row_runs, x, y, scale)
    if not d:
        return ""
    return f'<path d="{d}" fill="{color}"/>'


# =============================================================================
# HIGH-RESOLUTION P=2 OFFICIAL LOGO GENERATOR (IM ICON + INVESTMINDER WORDMARK)
# =============================================================================


def build_logo_icon_grid() -> List[str]:
    """
    Rasterize the official Investminder IM monogram onto a crisp 30x24 logical grid
    (60x48 px at P=2) with a smooth 6-stop horizontal turquoise-to-navy gradient ('0'..'5').
    """
    W, H = 30, 24
    rows: List[str] = []
    for y in range(H):
        line: List[str] = []
        for x in range(W):
            filled = False
            # Left I pillar: x in [0..4], 45-deg top & bottom bevels (\)
            if 0 <= x <= 4 and x <= y <= 19 + x:
                filled = True
            # M left pillar: x in [7..11], top continues I's 45-deg diagonal, bottom bevels (/)
            elif 7 <= x <= 11 and (x - 1) <= y <= 23 - (x - 7):
                filled = True
            # M descending V arm: x in [7..15], 5px vertical band down to center vertex
            elif 7 <= x <= 15 and (x - 1) <= y <= (x + 3):
                filled = True
            # M ascending V arm: x in [15..29], 5px vertical band up to top-right peak
            elif 15 <= x <= 29 and (29 - x) <= y <= (33 - x):
                filled = True
            # M right pillar: x in [25..29], top bevels (/), bottom bevels (/)
            elif 25 <= x <= 29 and (29 - x) <= y <= 23 - (x - 25):
                filled = True

            if filled:
                band = min(5, x // 5)
                line.append(str(band))
            else:
                line.append(".")
        rows.append("".join(line))
    return rows


# Crisp 20-row (40px tall at P=2) sculpted glyphs for official "Invest" (bold) + "minder" (regular)
LOGO_BOLD_GLYPHS: Dict[str, List[str]] = {
    "I": [
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
        "####",
    ],
    "n": [
        ".............",
        ".............",
        ".............",
        ".............",
        ".............",
        ".............",
        "###..#####...",
        "####.#######.",
        "############.",
        "#####...#####",
        "####.....####",
        "####.....####",
        "####.....####",
        "####.....####",
        "####.....####",
        "####.....####",
        "####.....####",
        "####.....####",
        "####.....####",
        "####.....####",
    ],
    "v": [
        ".............",
        ".............",
        ".............",
        ".............",
        ".............",
        ".............",
        "####.....####",
        "####.....####",
        ".####...####.",
        ".####...####.",
        "..###...###..",
        "..####.####..",
        "...###.###...",
        "...#######...",
        "....#####....",
        "....#####....",
        ".....###.....",
        ".....###.....",
        "......#......",
        "......#......",
    ],
    "e": [
        ".............",
        ".............",
        ".............",
        ".............",
        ".............",
        ".............",
        "...#######...",
        ".###########.",
        "#####...#####",
        "####.....####",
        "####.....####",
        "#############",
        "#############",
        "#############",
        "####.........",
        "####.........",
        "####.....####",
        "#####...####.",
        ".###########.",
        "...#######...",
    ],
    "s": [
        "...........",
        "...........",
        "...........",
        "...........",
        "...........",
        "...........",
        "..#######..",
        ".#########.",
        "####...####",
        "####....###",
        "######.....",
        ".########..",
        "...#######.",
        "......#####",
        ".......####",
        "###....####",
        "####...####",
        ".#########.",
        "..#######..",
        "...........",
    ],
    "t": [
        "..........",
        "..........",
        "..####....",
        "..####....",
        "..####....",
        "..####....",
        "#########.",
        "#########.",
        "#########.",
        "..####....",
        "..####....",
        "..####....",
        "..####....",
        "..####....",
        "..####....",
        "..####....",
        "..#####..#",
        "..########",
        "...#######",
        "....#####.",
    ],
}

LOGO_REG_GLYPHS: Dict[str, List[str]] = {
    "m": [
        ".................",
        ".................",
        ".................",
        ".................",
        ".................",
        ".................",
        "##.#####..#####..",
        "########.#######.",
        "###...#####...###",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
        "##.....###.....##",
    ],
    "i": [
        "...",
        ".#.",
        "###",
        ".#.",
        "...",
        "...",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
        "##.",
    ],
    "n": [
        "...........",
        "...........",
        "...........",
        "...........",
        "...........",
        "...........",
        "##..#####..",
        "###.######.",
        "####...####",
        "##.......##",
        "##.......##",
        "##.......##",
        "##.......##",
        "##.......##",
        "##.......##",
        "##.......##",
        "##.......##",
        "##.......##",
        "##.......##",
        "##.......##",
    ],
    "d": [
        "..........##",
        "..........##",
        "..........##",
        "..........##",
        "..........##",
        "..........##",
        "...#######@#".replace("@", "#"),
        "..##########",
        ".###......##",
        "##........##",
        "##........##",
        "##........##",
        "##........##",
        "##........##",
        "##........##",
        "##........##",
        "##........##",
        ".###......##",
        "..##########",
        "...#######@#".replace("@", "#"),
    ],
    "e": [
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
        "...######...",
        ".##########.",
        "###......###",
        "##........##",
        "##........##",
        "############",
        "############",
        "##..........",
        "##..........",
        "##..........",
        "##........##",
        "###......###",
        ".##########.",
        "...######...",
    ],
    "r": [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "##..####",
        "###.####",
        "####....",
        "##......",
        "##......",
        "##......",
        "##......",
        "##......",
        "##......",
        "##......",
        "##......",
        "##......",
        "##......",
        "##......",
    ],
}


def render_wordmark_part(
    word: str,
    glyph_map: Dict[str, List[str]],
    gap_cols: int,
    ox: int,
    oy: int,
    scale: int,
    color: str,
) -> Tuple[str, int]:
    """Compile a multi-row sculpted wordmark into a single compact RLE <path> and return (svg, width_px)."""
    row_runs: List[Tuple[int, int, int]] = []
    cursor = 0
    for idx, ch in enumerate(word):
        glyph = glyph_map[ch]
        w = len(glyph[0])
        for r_idx, row in enumerate(glyph):
            col = 0
            while col < w:
                if row[col] == "#":
                    start = col
                    while col < w and row[col] == "#":
                        col += 1
                    row_runs.append((r_idx, cursor + start, cursor + col))
                else:
                    col += 1
        cursor += w + (gap_cols if idx < len(word) - 1 else 0)
    d = _runs_to_merged_path(row_runs, ox, oy, scale)
    return f'<path d="{d}" fill="{color}"/>', cursor * scale


# =============================================================================
# PIXEL ART SPRITES (Hero at P=4, Detailed Props at P=2!)
# =============================================================================

SPRITES: Dict[str, List[str]] = {
    # Hero sprites: 16 x 20 logical pixels (64 x 80 px at P=4)
    "char_observe_1": [
        ".....oooooo.....",
        "....ohHHhhho....",
        "...ohHhhhhhho...",
        "...ohhhhhhhho...",
        "...oossssssoo...",
        "...osesesesoo...",
        "...osssssSSoo...",
        "....osssssso....",
        ".....ooSSoo.....",
        "...oobwtwboo....",
        "..obBbwtwbBbo...",
        "..obbbwtwbsso...",
        "..obbbbtbbso....",
        "..osbbbtbbbo....",
        "...oobbbbbbo....",
        "....oppppppo....",
        "....opp..ppo....",
        "....opp..ppo....",
        "...oddo..oddo...",
        "...ooo....ooo...",
    ],
    "char_observe_2": [
        ".....oooooo.....",
        "....ohHHhhho....",
        "...ohHhhhhhho...",
        "...ohhhhhhhho...",
        "...oossssssoo...",
        "...osssssssoo...",
        "...osesesSSoo...",
        "....osssssso....",
        ".....ooSSoo.....",
        "...oobwtwboo....",
        "..obBbwtwbBbo...",
        "..obbbwtwbsoo...",
        "..obbbbtbbso....",
        "..osbbbtbbbo....",
        "...oobbbbbbo....",
        "....oppppppo....",
        "....opp..ppo....",
        "....opp..ppo....",
        "...oddo..oddo...",
        "...ooo....ooo...",
    ],
    "char_jog_1": [
        ".....oooooo.....",
        "....ohHHhhho....",
        "...ohHhhhhhho...",
        "...ohhhhhhhho...",
        "....ossssssoo...",
        "....ossssesoo...",
        "....ossssssso...",
        ".....osssSSo....",
        "..tt.ooSSoo.....",
        ".ttooobwto......",
        "..obBbwtobbo....",
        ".osbbbwtbbbsso..",
        ".oobbbbtbbboo...",
        "....oppppppo....",
        "...oppp..pppo...",
        "..opp.....pppo..",
        "..oddo....oddo..",
        "...ooo.....ooo..",
        "................",
        "................",
    ],
    "char_jog_2": [
        "................",
        ".....oooooo.....",
        "....ohHHhhho....",
        "...ohHhhhhhho...",
        "...ohhhhhhhho...",
        "....ossssssoo...",
        "....ossssesoo...",
        "....ossssssso...",
        "...ttooSSoo.....",
        "..ttoobwto......",
        "...obBbwtooo....",
        "...obbbwtbbo....",
        "...osbbbtbso....",
        "....opppppo.....",
        "....opp.ppo.....",
        "....opp.ppo.....",
        "...oddo.oddo....",
        "...ooo...ooo....",
        "................",
        "................",
    ],
    "char_draw_1": [
        "....oooooo......",
        "...ohHHhhho.....",
        "..ohHhhhhhho....",
        "..ohhhhhhhho....",
        "...ossssssoo....",
        "...ossssesoo....",
        "...ossssssso....",
        "....osssSSo.....",
        "....ooSSoo......",
        "...oobwto.......",
        "..obBbwtooo.....",
        "..obbbwtbbbooy..",
        "..obbbbtbbssyy..",
        "..obbbbtbbooo...",
        "...obbbbbo......",
        "...opppppo......",
        "...opp..ppo.....",
        "...opp..ppo.....",
        "..oddo..oddo....",
        "..ooo....ooo....",
    ],
    "char_draw_2": [
        "....oooooo......",
        "...ohHHhhho.....",
        "..ohHhhhhhho....",
        "..ohhhhhhhho....",
        "...ossssssoo....",
        "...ossssesoo....",
        "...ossssssso....",
        "....osssSSo.....",
        "....ooSSoo......",
        "...oobwto...yy..",
        "..obBbwtooooss..",
        "..obbbwtbbbboo..",
        "..obbbbtbboo....",
        "..obbbbtbo......",
        "...obbbbbo......",
        "...opppppo......",
        "...opp..ppo.....",
        "...opp..ppo.....",
        "..oddo..oddo....",
        "..ooo....ooo....",
    ],
    "char_walk_1": [
        "....oooooo......",
        "...ohHHhhho.....",
        "..ohHhhhhhho....",
        "..ohhhhhhhho....",
        "...ossssssoo....",
        "...ossssesoo....",
        "...ossssssso....",
        "....osssSSo.....",
        "....ooSSoo......",
        "...oobwto.......",
        "..obBbwtooooo...",
        "..obbbwtbbbss...",
        "..obbbbtbbboo...",
        "...obbbtbo......",
        "...opppppo......",
        "..oppp..ppo.....",
        ".opp.....ppo....",
        ".oddo....oddo...",
        "..ooo.....ooo...",
        "................",
    ],
    "char_walk_2": [
        "................",
        "....oooooo......",
        "...ohHHhhho.....",
        "..ohHhhhhhho....",
        "..ohhhhhhhho....",
        "...ossssssoo....",
        "...ossssesoo....",
        "...ossssssso....",
        "....osssSSo.....",
        "....ooSSoo......",
        "...oobwtooooo...",
        "..obBbwtobbss...",
        "..obbbwtbbboo...",
        "...obbbtbo......",
        "...opppppo......",
        "...opp.ppo......",
        "...opp.ppo......",
        "..oddo.oddo.....",
        "..ooo...ooo.....",
        "................",
    ],
    "char_pay_1": [
        "....oooooo......",
        "...ohHHhhho.....",
        "..ohHhhhhhho....",
        "..ohhhhhhhho....",
        "...ossssssoo....",
        "...ossssesoo....",
        "...ossssssso....",
        "....osssSSo.....",
        "....ooSSoo......",
        "...oobwto.......",
        "..obBbwtooooo...",
        "..obbbwtbbbss...",
        "..obbbbtbbboo...",
        "..obbbbtbo......",
        "...obbbbbo......",
        "...opppppo......",
        "...opp..ppo.....",
        "...opp..ppo.....",
        "..oddo..oddo....",
        "..ooo....ooo....",
    ],
    "char_pay_2": [
        ".....oooooo.....",
        "....ohHHhhho....",
        "...ohHhhhhhho...",
        "...ohhhhhhhho...",
        "....ossssssoo...",
        "....ossssesoo...",
        "....ossssssso...",
        ".....osssSSo....",
        "....ooSSoo......",
        "...oobwto.......",
        "..obBbwtooooo...",
        "..obbbwtbbbss...",
        "..obbbbtbbboo...",
        "..obbbbtbo......",
        "...obbbbbo......",
        "...opppppo......",
        "...opp..ppo.....",
        "...opp..ppo.....",
        "..oddo..oddo....",
        "..ooo....ooo....",
    ],
    "char_jump": [
        ".....oooooo.....",
        "....ohHHhhho....",
        "...ohHhhhhhho...",
        "...ohhhhhhhho...",
        "....ossssssoo...",
        "....ossssesoo...",
        "....ossssssso...",
        ".....osssSSo....",
        ".tt.ooSSoo......",
        ".ttobBwtooo.....",
        "osbbBbwtobbbo...",
        "oobbbbwtbbbsso..",
        "..oobbbbbbboo...",
        "....oppppppo....",
        "...opp...pppo...",
        "..opp.....ppoo..",
        "..oddo....oddo..",
        "...ooo.....ooo..",
        "................",
        "................",
    ],
    "char_surf_1": [
        ".....oooooo.....",
        "....ohHHhhho....",
        "...ohHhhhhhho...",
        "...ohhhhhhhho...",
        "....ossssssoo...",
        "....ossssesoo...",
        "....ossssssso...",
        ".....osssSSo....",
        ".tt.ooSSoo......",
        "ttooobwtoooo....",
        "osbBBbwtobbbsso.",
        ".oobbbwtbbbboo..",
        "...obbbbbbbo....",
        "...opppppppo....",
        "..oppp...pppo...",
        "..opp.....ppo...",
        ".opp.......ppo..",
        ".oddo.....oddo..",
        ".oooo.....oooo..",
        "................",
    ],
    "char_surf_2": [
        "................",
        ".....oooooo.....",
        "....ohHHhhho....",
        "...ohHhhhhhho...",
        "...ohhhhhhhho...",
        "....ossssssoo...",
        "....ossssesoo...",
        "....ossssssso...",
        "..ttooSSoo......",
        "tttoobwtoooo....",
        ".osbBBbwtobbbsso",
        "..oobbbwtbbbboo.",
        "...obbbbbbbo....",
        "...opppppppo....",
        "..oppp...pppo...",
        "..opp.....ppo...",
        ".opp.......ppo..",
        ".oddo.....oddo..",
        ".oooo.....oooo..",
        "................",
    ],
    # =========================================================================
    # HIGH-DETAIL P=2 PROPS (2x finer pixel resolution!)
    # =========================================================================
    # Detailed Lightbulb (16 x 19 at P=2 -> 32 x 38 px)
    "lightbulb_hd": [
        ".....oooooo.....",
        "...ooYYYYYYoo...",
        "..oYYyyWWyyYYo..",
        ".oYYyWWyyYYYYYo.",
        ".oYYyWYYYYYYYYo.",
        ".oYYYYYYYYYYYYo.",
        ".oYYYYYooYYYYYo.",
        ".oYYYYoYYoYYYYo.",
        "..oYYYYooYYYYo..",
        "..oYYYYYYYYYYo..",
        "...ooYYYYYYoo...",
        "....oYYYYYYo....",
        "....oooooooo....",
        "....oggggggo....",
        "....oGGGGGGoo...",
        "....oggggggo....",
        ".....oGGGGoo....",
        "......oooo......",
    ],
    "lightbulb_rays_hd": [
        "..........Y..........",
        "..........Y..........",
        "..Y...............Y..",
        "...Y.............Y...",
        ".....................",
        "YY.................YY",
        ".....................",
        "...Y.............Y...",
        "..Y...............Y..",
    ],
    # Detailed Wire-Mesh Shopping Cart (30 x 22 at P=2 -> 60 x 44 px)
    "shopping_cart_hd": [
        "ttt...........................",
        "tttm..........................",
        "...mm.........................",
        "....mmmmmmmmmmmmmmmmmmmmmmmmmm",
        "....mll.....................lm",
        ".....m....l....l....l....l..m.",
        ".....m....l....l....l....l..m.",
        ".....mllllllllllllllllllllllm.",
        "......m...l....l....l....l.m..",
        "......m...l....l....l....l.m..",
        "......mmmmmmmmmmmmmmmmmmmmm...",
        ".......m.................m....",
        ".......m.................m....",
        "......m..................m....",
        ".....mmmmmmmmmmmmmmmmmmmmmm...",
        "......l..................l....",
        ".......www............www.....",
        "......wwlww..........wwlww....",
        "......wwlww..........wwlww....",
        ".......www............www.....",
    ],
    # Detailed POS Cash Register with Receipt & Screen (26 x 24 at P=2 -> 52 x 48 px)
    "cash_register_hd": [
        "............wwwwww........",
        "............w.gg.w........",
        "............wwwwww........",
        ".......gggggggggggg.......",
        "......gddddddddddddg......",
        "......gdssssssssssdg......",
        "......gdssssssssssdg......",
        "......gddddddddddddg......",
        "......gggggggggggggg......",
        "........oo......oo........",
        "....oooooooooooooooooo....",
        "...obBBBBBBBBBBBBBBBBbo...",
        "..obbbbbbbbbbbbbbbbbbbbo..",
        "..obb.ww.ww.ww.ww.ww.bbo..",
        "..obbbbbbbbbbbbbbbbbbbbo..",
        "..obb.ww.ww.ww.ww.ss.bbo..",
        "..obbbbbbbbbbbbbbbbbbbbo..",
        ".oooooooooooooooooooooooo.",
        ".obbbbbbbboooooobbbbbbbbo.",
        ".obbbbbbbboGGGGobbbbbbbbo.",
        ".obbbbbbbboooooobbbbbbbbo.",
        ".oooooooooooooooooooooooo.",
    ],
    # Detailed Dollar Bill (22 x 12 at P=2 -> 44 x 24 px)
    "dollar_bill_hd": [
        "gggggggggggggggggggggg",
        "gllllllllllllllllllllg",
        "glggddddddddddddddgglg",
        "glgdlggggggggggggldglg",
        "glgdgddddddddddddgdglg",
        "glgdgddddddddddddgdglg",
        "glgdgddddddddddddgdglg",
        "glgdgddddddddddddgdglg",
        "glgdlggggggggggggldglg",
        "glggddddddddddddddgglg",
        "gllllllllllllllllllllg",
        "gggggggggggggggggggggg",
    ],
    # Detailed Dollar-Bill Surfboard (44 x 12 at P=2 -> 88 x 24 px)
    "dollar_surfboard_hd": [
        "........gggggggggggggggggggggggggggg........",
        ".....gggllllllllllllllllllllllllllllggg.....",
        "...ggllggddddddddddddddddddddddddddggllgg...",
        "..gllggddllggggggggggggggggggggggllddggllg..",
        ".glggddgtttddddddddddddddddddddddtttgddgglg.",
        "gttggddgttttddddddddddddddddddddttttgddggttg",
        "gttggddgttttddddddddddddddddddddttttgddggttg",
        ".glggddgtttddddddddddddddddddddddtttgddgglg.",
        "..gllggddllggggggggggggggggggggggllddggllg..",
        "...ggllggddddddddddddddddddddddddddggllgg...",
        ".....gggllllllllllllllllllllllllllllggg.....",
        "........gggggggggggggggggggggggggggg........",
    ],
    # Fine P=2 Surf Spray (14 x 8 at P=2 -> 28 x 16 px)
    "surf_spray_hd_1": [
        ".........c....",
        "......c....C..",
        "....C...c.....",
        "..c...C...C..c",
        "c...C...c..C..",
        "..C...c...c...",
        "....c...C.....",
    ],
    "surf_spray_hd_2": [
        "......c.......",
        "...c.....C....",
        "c....C....c...",
        "..C....c....C.",
        "....c....C..c.",
        ".C....c....C..",
        "...c....C.....",
    ],
}


def compile_sprite_to_paths(
    grid: List[str],
    palette: Dict[str, str],
    ox: int,
    oy: int,
    p: int,
) -> str:
    """Compile an ASCII sprite grid into compact horizontal-RLE SVG <path> elements (one per color)."""
    runs_by_color: Dict[str, List[Tuple[int, int, int]]] = {}
    for row_idx, row in enumerate(grid):
        col = 0
        n = len(row)
        while col < n:
            ch = row[col]
            if ch in palette:
                start = col
                while col < n and row[col] == ch:
                    col += 1
                color = palette[ch]
                runs_by_color.setdefault(color, []).append((row_idx, start, col))
            else:
                col += 1
    return "".join(
        f'<path d="{_runs_to_merged_path(runs, ox, oy, p)}" fill="{color}"/>'
        for color, runs in runs_by_color.items()
    )


def get_char_palette(theme: Dict[str, str]) -> Dict[str, str]:
    return {
        "o": theme["char_outline"],
        "h": theme["char_hair"],
        "H": theme["char_hair_hi"],
        "s": theme["char_skin"],
        "S": theme["char_skin_sh"],
        "e": theme["char_outline"],
        "b": theme["char_suit"],
        "B": theme["char_suit_hi"],
        "w": theme["char_shirt"],
        "t": theme["char_tie"],
        "p": theme["char_pants"],
        "d": theme["char_shoe"],
        "y": theme["warning"],
    }


# =============================================================================
# BULLISH STOCK-MARKET CURVE (P=2 PRECISION) & SYNCHRONIZED SURFER GENERATOR
# =============================================================================


def _stock_offset(x: float) -> float:
    L = float(CONFIG["width"])
    N = len(STOCK_CHART_OFFSETS)
    x_ref = float(CONFIG["surfer_x"])
    rel = (x - x_ref) % L
    seg_w = L / N
    pos = rel / seg_w
    idx = int(math.floor(pos)) % N
    frac = pos - math.floor(pos)
    g0 = STOCK_CHART_OFFSETS[idx]
    g1 = STOCK_CHART_OFFSETS[(idx + 1) % N]
    return g0 + (g1 - g0) * frac


def stock_y(x: float) -> float:
    L = float(CONFIG["width"])
    left_y = float(CONFIG["wave_left_y"])
    rise = float(CONFIG["wave_rise_px"])
    return left_y - (rise / L) * x + _stock_offset(x)


def stock_chord_slope(x: float, half_board: float = 26.0) -> float:
    return (stock_y(x + half_board) - stock_y(x - half_board)) / (2.0 * half_board)


def build_bullish_stock_period(theme: Dict[str, str]) -> str:
    """
    Build ONE crisp P=2 period (width L=900) of the ascending bullish stock chart.
    Instantiated twice via <use href="#s5-wv"/> + <use href="#s5-wv" x="900" y="-72"/>
    for 2x sharper detail AND smaller SVG byte footprint!
    """
    L = CONFIG["width"]
    H = CONFIG["height"]
    PF = CONFIG["fine_pixel"]  # P = 2!
    step = CONFIG["wave_step_px"]
    rise = int(CONFIG["wave_rise_px"])
    fill_bottom = H + rise + 24

    # Sample 1 period (0 .. L) quantized to P=2 vertical grid
    num_one = L // step
    ys_one: List[int] = [int(round(stock_y(i * step) / PF) * PF) for i in range(num_one)]

    # Merge contiguous horizontal runs of identical Y into segments: (x0, x1, y)
    segments: List[Tuple[int, int, int]] = []
    i = 0
    n = len(ys_one)
    while i < n:
        y_val = ys_one[i]
        start = i
        while i < n and ys_one[i] == y_val:
            i += 1
        segments.append((start * step, i * step, y_val))

    # 1. Semi-transparent turquoise area under the stock chart
    area_cmds = [f"M0 {fill_bottom}V{segments[0][2]}"]
    for idx, (x0, x1, y_val) in enumerate(segments):
        if idx > 0:
            area_cmds.append(f"V{y_val}")
        area_cmds.append(f"H{x1}")
    area_cmds.append(f"V{fill_bottom}Z")

    # 2. Upper glow band (14px below curve)
    band_cmds = [f"M0 {segments[0][2]}"]
    for idx, (x0, x1, y_val) in enumerate(segments):
        if idx > 0:
            band_cmds.append(f"V{y_val}")
        band_cmds.append(f"H{x1}")
    band_cmds.append(f"V{segments[-1][2] + 14}")
    for idx in range(len(segments) - 1, -1, -1):
        x0, x1, y_val = segments[idx]
        if idx < len(segments) - 1:
            band_cmds.append(f"V{y_val + 14}")
        band_cmds.append(f"H{x0}")
    band_cmds.append("Z")

    # 3. Fine P=2 dashed bullish moving-average trendline (+18px below main trendline)
    ma_cmds: List[str] = []
    left_y = float(CONFIG["wave_left_y"])
    for mx in range(0, L, 18):
        my = int(round((left_y + 18.0 - (rise / L) * mx) / PF) * PF)
        ma_cmds.append(f"M{mx} {my}h10v2h-10z")

    # 4. Sleek P=2 stepped stock price line (4px turquoise stroke + 2px bright top highlight)
    line_runs: List[str] = []
    hi_runs: List[str] = []
    for idx, (x0, x1, y_val) in enumerate(segments):
        w = x1 - x0
        if idx > 0:
            y_prev = segments[idx - 1][2]
            y_top = min(y_prev, y_val)
            h_conn = abs(y_prev - y_val) + PF
            line_runs.append(f"M{x0 - 1} {y_top}h2v{h_conn}h-2z")
        line_runs.append(f"M{x0} {y_val}h{w}v4h-{w}z")
        hi_runs.append(f"M{x0} {y_val}h{w}v2h-{w}z")

    # 5. Crisp 6x6 pixel swing-high / swing-low data nodes
    node_runs: List[str] = []
    N = len(STOCK_CHART_OFFSETS)
    x_ref = float(CONFIG["surfer_x"])
    seg_w = L / N
    for k in range(N):
        prev_g = STOCK_CHART_OFFSETS[(k - 1) % N]
        cur_g = STOCK_CHART_OFFSETS[k]
        next_g = STOCK_CHART_OFFSETS[(k + 1) % N]
        if (cur_g < prev_g and cur_g < next_g) or (cur_g > prev_g and cur_g > next_g):
            px_raw = (x_ref + k * seg_w) % L
            px = int(round(px_raw / PF) * PF)
            py = int(round(stock_y(px_raw) / PF) * PF)
            node_runs.append(f"M{px - 3} {py - 2}h6v6h-6z")

    parts = [
        f'<path d="{"".join(area_cmds)}" fill="{theme["secondary"]}" fill-opacity="{theme["wave_fill_opacity"]}"/>',
        f'<path d="{"".join(band_cmds)}" fill="{theme["secondary"]}" fill-opacity="{theme["wave_band_opacity"]}"/>',
        f'<path d="{"".join(ma_cmds)}" fill="{theme["ma_line"]}" fill-opacity="0.48"/>',
        f'<path d="{"".join(line_runs)}" fill="{theme["secondary"]}"/>',
        f'<path d="{"".join(hi_runs)}" fill="{theme["secondary_light"]}"/>',
    ]
    if node_runs:
        parts.append(
            f'<path d="{"".join(node_runs)}" fill="{theme["panel"]}" stroke="{theme["secondary"]}" stroke-width="2"/>'
        )
    return "".join(parts)


def build_volume_bars(theme: Dict[str, str]) -> str:
    """Build fine P=2 pixel volume histogram bars with bright 2px top caps (2x width)."""
    L = CONFIG["width"]
    H = CONFIG["height"]
    heights = [
        10, 16, 12, 22, 14, 26, 18, 12, 20, 14,
        24, 16, 28, 14, 12, 18, 22, 14, 20, 16,
        24, 12, 18, 14, 16,
    ]
    bar_cmds: List[str] = []
    cap_cmds: List[str] = []
    for period in (0, 1):
        for i, bh in enumerate(heights):
            bx = period * L + i * 36 + 12
            by = H - bh
            bar_cmds.append(f"M{bx} {by}h10v{bh}h-10z")
            cap_cmds.append(f"M{bx} {by}h10v2h-10z")
    return (
        f'<path d="{"".join(bar_cmds)}" fill="{theme["vol_bar"]}" fill-opacity="0.18"/>'
        f'<path d="{"".join(cap_cmds)}" fill="{theme["vol_bar_cap"]}" fill-opacity="0.35"/>'
    )


def compute_surfer_keyframes() -> Tuple[str, float, float]:
    L = float(CONFIG["width"])
    rise = float(CONFIG["wave_rise_px"])
    steps = int(CONFIG["surf_keyframe_steps"])
    x_surfer = float(CONFIG["surfer_x"])
    max_tilt = float(CONFIG["max_tilt_deg"])

    lines: List[str] = []
    init_y = 0.0
    init_angle = 0.0

    for k in range(steps + 1):
        u = k / steps
        pct = u * 100.0
        x_curve = x_surfer + u * L
        y_val = stock_y(x_curve) + u * rise
        slope = stock_chord_slope(x_curve, half_board=26.0)
        angle = math.degrees(math.atan(slope))
        angle = max(-max_tilt, min(max_tilt, angle))
        if k == 0:
            init_y = y_val
            init_angle = angle
        pct_str = f"{pct:.2f}".rstrip("0").rstrip(".")
        lines.append(
            f"  {pct_str}% {{ transform: translateY({y_val:.1f}px) rotate({angle:.1f}deg); }}"
        )

    css = "@keyframes surfer-ride {\n" + "\n".join(lines) + "\n}"
    return css, init_y, init_angle


# =============================================================================
# WORLD STRIP SCENES (HD P=2 PROPS & DECORS)
# =============================================================================


def build_continuous_floor(theme: Dict[str, str]) -> str:
    """Crisp P=2 retro tiled floor running across all 4 intro scenes (x=0..3600)."""
    tile_cmds = [f"M{tx} 196h2v24h-2z" for tx in range(48, 3600, 72)]
    return (
        f'<rect x="0" y="192" width="3600" height="2" fill="{theme["floor_hi"]}"/>'
        f'<rect x="0" y="194" width="3600" height="2" fill="{theme["floor"]}"/>'
        f'<rect x="0" y="196" width="3600" height="24" fill="{theme["floor_sub"]}"/>'
        f'<path d="{"".join(tile_cmds)}" fill="{theme["floor_tile"]}" fill-opacity="0.6"/>'
    )


def build_scene_1_env(theme: Dict[str, str]) -> Tuple[str, str, int]:
    """
    Scene 1 (world x=0..900): HD trading monitors, LED ticker (reused via <use>), P=2 lightbulb.
    Returns (scene_svg, ticker_def_svg, ticker_period).
    """
    PF = CONFIG["fine_pixel"]

    ticker_items = [
        ("SPY ", "ticker_text"),
        ("^", "success_light"),
        ("+0.8%   ", "success_light"),
        ("QQQ ", "ticker_text"),
        ("^", "success_light"),
        ("+1.4%   ", "success_light"),
        ("GLD ", "ticker_text"),
        ("^", "success_light"),
        ("+0.6%   ", "success_light"),
        ("TLT ", "ticker_text"),
        ("v", "error"),
        ("-0.3%     ", "error"),
    ]
    ticker_scale = 2
    cursor_x = 0
    ticker_single_parts: List[str] = []
    for txt, col_key in ticker_items:
        ticker_single_parts.append(
            render_text_path(txt, cursor_x, 15, ticker_scale, theme[col_key])
        )
        cursor_x += measure_text(txt, ticker_scale) + ticker_scale
    ticker_period = cursor_x
    ticker_copies = math.ceil(852 / ticker_period) + 1
    ticker_def = f'<g id="tk">{"".join(ticker_single_parts)}</g>'
    ticker_uses = "".join(
        f'<use href="#tk" x="{k * ticker_period}"/>' for k in range(ticker_copies)
    )

    # HD Monitors with 2px bevel highlight, inner subtle screen grid, fine 2px candle wicks & power LED
    mon_l_x, mon_l_y, mon_l_w, mon_l_h = 88, 56, 240, 100
    mon_r_x, mon_r_y, mon_r_w, mon_r_h = 572, 56, 240, 100

    mon_grid_l = "".join(
        f"M{mon_l_x + 12} {mon_l_y + 20 + gy}h216v2h-216z" for gy in (0, 20, 40, 60)
    )
    mon_grid_r = "".join(
        f"M{mon_r_x + 12} {mon_r_y + 20 + gy}h216v2h-216z" for gy in (0, 20, 40, 60)
    )

    candles_g = []
    candle_data = [
        (0, 56, 20, True),
        (1, 48, 24, True),
        (2, 52, 16, False),
        (3, 40, 28, True),
        (4, 36, 20, True),
        (5, 44, 18, False),
        (6, 30, 26, True),
        (7, 22, 24, True),
        (8, 26, 16, False),
        (9, 16, 24, True),
    ]
    for idx, top_off, h_bar, is_up in candle_data:
        cx = mon_l_x + 22 + idx * 20
        cy = mon_l_y + 12 + top_off
        col = theme["success_light"] if is_up else theme["error"]
        candles_g.append(
            f'<rect x="{cx + 4}" y="{cy - 6}" width="2" height="{h_bar + 12}" fill="{col}"/>'
            f'<rect x="{cx}" y="{cy}" width="10" height="{h_bar}" fill="{col}"/>'
            f'<rect x="{cx}" y="{cy}" width="10" height="2" fill="#ffffff" fill-opacity="0.35"/>'
        )

    # Right monitor sleek P=2 chart + allocation bar
    mon_r_chart = (
        f'<path d="M{mon_r_x + 20} {mon_r_y + 72}h22v-6h22v-8h22v6h22v-14h22v-12h22v-8h46v4h-42v8h-22v12h-22v14h-26v-6h-22v8h-22v6h-22z" fill="{theme["secondary"]}"/>'
        f'<path d="M{mon_r_x + 20} {mon_r_y + 72}h22v-6h22v-8h22v6h22v-14h22v-12h22v-8h46v2h-44v8h-22v12h-22v14h-26v-6h-22v8h-22v6h-20z" fill="{theme["secondary_light"]}"/>'
        f'<rect x="{mon_r_x + 20}" y="{mon_r_y + 16}" width="56" height="6" fill="{theme["info"]}"/>'
        f'<rect x="{mon_r_x + 82}" y="{mon_r_y + 16}" width="40" height="6" fill="{theme["warning"]}"/>'
        f'<rect x="{mon_r_x + 128}" y="{mon_r_y + 16}" width="32" height="6" fill="{theme["secondary"]}"/>'
    )

    # Detailed P=2 Lightbulb
    bulb_pal = {
        "o": theme["char_outline"],
        "Y": theme["warning"],
        "y": theme["warning_light"],
        "W": "#ffffff",
        "g": theme["text_muted"],
        "G": theme["cart_metal"],
    }
    bulb_svg = compile_sprite_to_paths(SPRITES["lightbulb_hd"], bulb_pal, 434, 62, PF)
    rays_svg = compile_sprite_to_paths(
        SPRITES["lightbulb_rays_hd"], {"Y": theme["warning"]}, 429, 54, PF
    )

    svg = f"""
  <g id="scene-1">
    <rect x="20" y="8" width="860" height="28" fill="{theme["ticker_bg"]}"/>
    <rect x="20" y="8" width="860" height="2" fill="{theme["ticker_border"]}"/>
    <rect x="20" y="34" width="860" height="2" fill="{theme["ticker_border"]}"/>
    <g clip-path="url(#ticker-clip)"><g class="ticker-track">{ticker_uses}</g></g>

    <rect x="{mon_l_x}" y="{mon_l_y}" width="{mon_l_w}" height="{mon_l_h}" fill="{theme["monitor_bezel"]}"/>
    <rect x="{mon_l_x}" y="{mon_l_y}" width="{mon_l_w}" height="2" fill="{theme["monitor_bezel_hi"]}"/>
    <rect x="{mon_l_x + 8}" y="{mon_l_y + 8}" width="{mon_l_w - 16}" height="{mon_l_h - 16}" fill="{theme["monitor_screen"]}"/>
    <path d="{mon_grid_l}" fill="{theme["monitor_grid"]}"/>
    <rect x="{mon_l_x + 106}" y="{mon_l_y + mon_l_h}" width="28" height="24" fill="{theme["monitor_bezel"]}"/>
    <rect x="{mon_l_x + 80}" y="{mon_l_y + mon_l_h + 24}" width="80" height="12" fill="{theme["monitor_bezel"]}"/>
    <rect x="{mon_l_x + 80}" y="{mon_l_y + mon_l_h + 24}" width="80" height="2" fill="{theme["monitor_bezel_hi"]}"/>
    <rect x="{mon_l_x + mon_l_w - 16}" y="{mon_l_y + mon_l_h - 6}" width="6" height="2" fill="{theme["success_light"]}"/>
    <g class="screen-blink-1">{"".join(candles_g)}<rect x="{mon_l_x + 16}" y="{mon_l_y + 14}" width="8" height="4" fill="{theme["success_light"]}"/></g>

    <rect x="{mon_r_x}" y="{mon_r_y}" width="{mon_r_w}" height="{mon_r_h}" fill="{theme["monitor_bezel"]}"/>
    <rect x="{mon_r_x}" y="{mon_r_y}" width="{mon_r_w}" height="2" fill="{theme["monitor_bezel_hi"]}"/>
    <rect x="{mon_r_x + 8}" y="{mon_r_y + 8}" width="{mon_r_w - 16}" height="{mon_r_h - 16}" fill="{theme["monitor_screen"]}"/>
    <path d="{mon_grid_r}" fill="{theme["monitor_grid"]}"/>
    <rect x="{mon_r_x + 106}" y="{mon_r_y + mon_r_h}" width="28" height="24" fill="{theme["monitor_bezel"]}"/>
    <rect x="{mon_r_x + 80}" y="{mon_r_y + mon_r_h + 24}" width="80" height="12" fill="{theme["monitor_bezel"]}"/>
    <rect x="{mon_r_x + 80}" y="{mon_r_y + mon_r_h + 24}" width="80" height="2" fill="{theme["monitor_bezel_hi"]}"/>
    <rect x="{mon_r_x + mon_r_w - 16}" y="{mon_r_y + mon_r_h - 6}" width="6" height="2" fill="{theme["secondary"]}"/>
    <g class="screen-blink-2">{mon_r_chart}<rect x="{mon_r_x + 210}" y="{mon_r_y + 16}" width="6" height="6" fill="{theme["warning"]}"/></g>

    <g class="s1-bulb">{bulb_svg}<g class="s1-bulb-rays">{rays_svg}</g></g>
  </g>"""
    return svg, ticker_def, ticker_period


def build_scene_2_env(theme: Dict[str, str]) -> str:
    """Scene 2 (world x=900..1800): Detailed P=2 architect drafting table & blueprint."""
    bx, by, bw, bh = 324, 28, 456, 136
    grid_lines: List[str] = []
    for gx in range(bx + 24, bx + bw - 8, 24):
        grid_lines.append(f"M{gx} {by + 8}v{bh - 16}h2v-{bh - 16}z")
    for gy in range(by + 24, by + bh - 8, 24):
        grid_lines.append(f"M{bx + 8} {gy}h{bw - 16}v2h-{bw - 16}z")

    bp_header = render_text_path("STRATEGY PLAN", bx + 20, by + 16, 2, theme["blueprint_line"])

    def bp_block(x: int, y: int, label: str, accent: str, icon_svg: str) -> str:
        tw = measure_text(label, 2)
        tx = x + (104 - tw) // 2
        return (
            f'<rect x="{x}" y="{y}" width="104" height="60" fill="{theme["primary_dark"]}" fill-opacity="0.48"/>'
            f'<rect x="{x}" y="{y}" width="104" height="2" fill="{accent}"/>'
            f'<rect x="{x}" y="{y + 58}" width="104" height="2" fill="{accent}"/>'
            f'<rect x="{x}" y="{y}" width="2" height="60" fill="{accent}"/>'
            f'<rect x="{x + 102}" y="{y}" width="2" height="60" fill="{accent}"/>'
            f'<rect x="{x + 4}" y="{y + 4}" width="4" height="2" fill="{accent}"/>'
            f'<rect x="{x + 96}" y="{y + 4}" width="4" height="2" fill="{accent}"/>'
            f'{render_text_path(label, tx, y + 12, 2, "#ffffff")}'
            f"{icon_svg}"
        )

    def bp_arrow(x: int, y: int) -> str:
        return (
            f'<rect x="{x}" y="{y + 4}" width="20" height="2" fill="{theme["blueprint_line"]}"/>'
            f'<rect x="{x + 16}" y="{y}" width="2" height="10" fill="{theme["blueprint_line"]}"/>'
            f'<rect x="{x + 18}" y="{y + 2}" width="2" height="6" fill="{theme["blueprint_line"]}"/>'
            f'<rect x="{x + 20}" y="{y + 4}" width="2" height="2" fill="{theme["blueprint_line"]}"/>'
        )

    icon1 = (
        f'<rect x="372" y="106" width="38" height="4" fill="{theme["info"]}"/>'
        f'<rect x="372" y="114" width="60" height="2" fill="{theme["blueprint_line"]}"/>'
        f'<rect x="372" y="120" width="46" height="2" fill="{theme["blueprint_line"]}" fill-opacity="0.6"/>'
    )
    icon2 = (
        f'<rect x="520" y="110" width="12" height="14" fill="{theme["info"]}"/>'
        f'<rect x="520" y="110" width="12" height="2" fill="#ffffff" fill-opacity="0.4"/>'
        f'<rect x="540" y="102" width="12" height="22" fill="{theme["secondary"]}"/>'
        f'<rect x="540" y="102" width="12" height="2" fill="#ffffff" fill-opacity="0.4"/>'
        f'<rect x="560" y="112" width="12" height="12" fill="{theme["warning"]}"/>'
        f'<rect x="560" y="112" width="12" height="2" fill="#ffffff" fill-opacity="0.4"/>'
    )
    icon3 = (
        f'<path d="M660 120h14v-4h14v-6h14v-6h16v4h-12v6h-14v6h-14v4h-18z" fill="{theme["success_light"]}"/>'
        f'<rect x="716" y="102" width="4" height="4" fill="{theme["warning"]}"/>'
    )

    wall_decor = (
        f'<rect x="76" y="44" width="112" height="84" fill="{theme["panel"]}"/>'
        f'<rect x="76" y="44" width="112" height="2" fill="{theme["border"]}"/>'
        f'<rect x="76" y="126" width="112" height="2" fill="{theme["border"]}"/>'
        f'<rect x="76" y="44" width="2" height="84" fill="{theme["border"]}"/>'
        f'<rect x="186" y="44" width="2" height="84" fill="{theme["border"]}"/>'
        f'<rect x="130" y="48" width="4" height="4" fill="{theme["error"]}"/>'
        f'<rect x="92" y="60" width="80" height="4" fill="{theme["secondary"]}"/>'
        f'<rect x="92" y="72" width="56" height="2" fill="{theme["text_muted"]}"/>'
        f'<rect x="92" y="82" width="68" height="2" fill="{theme["text_muted"]}"/>'
        f'<rect x="92" y="94" width="44" height="4" fill="{theme["info"]}"/>'
        f'<rect x="92" y="106" width="60" height="2" fill="{theme["text_muted"]}"/>'
    )

    return f"""
  <g id="scene-2" transform="translate(900,0)">
    {wall_decor}
    <rect x="{bx + 44}" y="{by + bh + 8}" width="12" height="20" fill="{theme["desk_leg"]}"/>
    <rect x="{bx + bw - 56}" y="{by + bh + 8}" width="12" height="20" fill="{theme["desk_leg"]}"/>
    <rect x="{bx + 36}" y="{by + bh + 16}" width="{bw - 72}" height="6" fill="{theme["desk_leg"]}"/>
    <rect x="{bx - 8}" y="{by - 6}" width="{bw + 16}" height="{bh + 16}" fill="{theme["desk_wood"]}"/>
    <rect x="{bx - 8}" y="{by - 6}" width="{bw + 16}" height="2" fill="{theme["desk_wood_light"]}"/>
    <rect x="{bx - 12}" y="{by + bh + 4}" width="{bw + 24}" height="8" fill="{theme["desk_wood_light"]}"/>
    <rect x="{bx - 12}" y="{by + bh + 10}" width="{bw + 24}" height="2" fill="{theme["desk_wood_dark"]}"/>
    <rect x="{bx + 26}" y="{by + bh + 2}" width="36" height="4" fill="{theme["warning"]}"/>
    <rect x="{bx + 62}" y="{by + bh + 2}" width="6" height="4" fill="{theme["char_skin"]}"/>
    <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{theme["blueprint_bg"]}"/>
    <path d="{"".join(grid_lines)}" fill="{theme["blueprint_grid"]}" fill-opacity="0.5"/>
    <rect x="{bx + 8}" y="{by + 8}" width="{bw - 16}" height="2" fill="{theme["blueprint_line"]}"/>
    <rect x="{bx + 8}" y="{by + bh - 10}" width="{bw - 16}" height="2" fill="{theme["blueprint_line"]}"/>
    <rect x="{bx + 8}" y="{by + 8}" width="2" height="{bh - 16}" fill="{theme["blueprint_line"]}"/>
    <rect x="{bx + bw - 10}" y="{by + 8}" width="2" height="{bh - 16}" fill="{theme["blueprint_line"]}"/>
    <rect x="{bx + bw - 62}" y="{by + bh - 20}" width="48" height="6" fill="{theme["blueprint_line"]}" fill-opacity="0.35"/>
    {bp_header}
    <g class="s2-block-1">{bp_block(352, 72, "PLAN", theme["info"], icon1)}</g>
    <g class="s2-arrow-1">{bp_arrow(464, 98)}</g>
    <g class="s2-block-2">{bp_block(496, 72, "PICK", theme["secondary"], icon2)}</g>
    <g class="s2-arrow-2">{bp_arrow(608, 98)}</g>
    <g class="s2-block-3">{bp_block(640, 72, "RIDE", theme["warning"], icon3)}</g>
  </g>"""


def build_scene_3_env(theme: Dict[str, str]) -> str:
    """Scene 3 (world x=1800..2700): Detailed P=2 asset shelves & shaded bricks."""
    shelves_spec = [
        (256, "ETF", theme["info"], theme["primary_light"]),
        (396, "EQ", theme["secondary"], theme["secondary_light"]),
        (536, "GLD", theme["warning"], theme["warning_light"]),
        (676, "BND", theme["success"], theme["success_light"]),
    ]

    shelves_svg: List[str] = []
    for shelf_idx, (cx, label, brick_col, brick_hi) in enumerate(shelves_spec):
        sx = cx - 62
        shelves_svg.append(
            f'<rect x="{sx}" y="20" width="124" height="76" fill="{theme["shelf_bg"]}"/>'
            f'<rect x="{sx}" y="20" width="124" height="24" fill="{theme["shelf_label_bg"]}"/>'
            f'<rect x="{sx}" y="44" width="124" height="2" fill="{theme["shelf_bar_hi"]}"/>'
            f'<rect x="{sx}" y="92" width="124" height="6" fill="{theme["shelf_bar"]}"/>'
            f'<rect x="{sx}" y="92" width="124" height="2" fill="{theme["shelf_bar_hi"]}"/>'
            f'<rect x="{sx + 10}" y="98" width="6" height="8" fill="{theme["shelf_bar"]}"/>'
            f'<rect x="{sx + 108}" y="98" width="6" height="8" fill="{theme["shelf_bar"]}"/>'
        )
        tw = measure_text(label, 2)
        shelves_svg.append(
            render_text_path(label, cx - tw // 2, 25, 2, theme["shelf_label_fg"])
        )
        for bi in range(3):
            bx = sx + 12 + bi * 36
            by = 68
            brick_el = (
                f'<rect x="{bx}" y="{by}" width="28" height="20" fill="{brick_col}"/>'
                f'<rect x="{bx}" y="{by}" width="28" height="2" fill="{brick_hi}"/>'
                f'<rect x="{bx}" y="{by + 18}" width="28" height="2" fill="#000000" fill-opacity="0.18"/>'
                f'<rect x="{bx + 6}" y="{by + 8}" width="16" height="4" fill="{theme["panel"]}" fill-opacity="0.4"/>'
            )
            if bi == 1 and shelf_idx < 3:
                shelves_svg.append(f'<g class="s3-taken-{shelf_idx + 1}">{brick_el}</g>')
            else:
                shelves_svg.append(brick_el)

    def brick_graphic(x: int, y: int, col: str, hi: str) -> str:
        return (
            f'<rect x="{x}" y="{y}" width="24" height="16" fill="{col}"/>'
            f'<rect x="{x}" y="{y}" width="24" height="2" fill="{hi}"/>'
            f'<rect x="{x + 4}" y="{y + 6}" width="16" height="2" fill="#ffffff" fill-opacity="0.35"/>'
        )

    drop_1 = brick_graphic(244, 70, theme["info"], theme["primary_light"])
    drop_2 = brick_graphic(384, 70, theme["secondary"], theme["secondary_light"])
    drop_3 = brick_graphic(524, 70, theme["warning"], theme["warning_light"])

    return f"""
  <g id="scene-3" transform="translate(1800,0)">
    {"".join(shelves_svg)}
    <g class="s3-drop-1">{drop_1}</g>
    <g class="s3-drop-2">{drop_2}</g>
    <g class="s3-drop-3">{drop_3}</g>
  </g>"""


def build_scene_4_env(theme: Dict[str, str]) -> str:
    """Scene 4 (world x=2700..3600): Detailed P=2 checkout counter, POS register & dollar bill."""
    PF = CONFIG["fine_pixel"]
    reg_pal = {
        "o": theme["char_outline"],
        "b": theme["primary"],
        "B": theme["primary_light"],
        "w": theme["panel"],
        "g": theme["cart_metal"],
        "G": theme["cart_light"],
        "d": theme["monitor_screen"],
        "s": theme["success_light"],
    }
    bill_pal = {
        "g": theme["success_dark"],
        "l": theme["success_light"],
        "d": theme["success"],
        "t": theme["secondary"],
    }

    counter_svg = (
        f'<rect x="624" y="136" width="208" height="56" fill="{theme["counter_body"]}"/>'
        f'<rect x="620" y="128" width="216" height="10" fill="{theme["counter_top"]}"/>'
        f'<rect x="620" y="128" width="216" height="2" fill="{theme["counter_top_hi"]}"/>'
        f'<rect x="628" y="132" width="56" height="4" fill="{theme["char_outline"]}" fill-opacity="0.35"/>'
        f'<rect x="640" y="152" width="176" height="24" fill="{theme["counter_accent"]}"/>'
        f'<rect x="640" y="152" width="176" height="2" fill="{theme["secondary"]}"/>'
        f'{render_text_path("CHECKOUT", 666, 157, 2, "#ffffff")}'
    )
    register_svg = compile_sprite_to_paths(SPRITES["cash_register_hd"], reg_pal, 704, 84, PF)

    bill_svg = compile_sprite_to_paths(SPRITES["dollar_bill_hd"], bill_pal, -22, -12, PF)
    bill_sign = render_text_path("$", -5, -7, 2, "#ffffff")

    burst_pixels = (
        f'<rect x="-44" y="-20" width="6" height="6" fill="{theme["secondary"]}"/>'
        f'<rect x="-24" y="-32" width="4" height="4" fill="{theme["secondary_light"]}"/>'
        f'<rect x="28" y="-28" width="6" height="6" fill="{theme["secondary"]}"/>'
        f'<rect x="44" y="-12" width="4" height="4" fill="{theme["secondary_light"]}"/>'
        f'<rect x="-36" y="16" width="6" height="6" fill="{theme["secondary_light"]}"/>'
        f'<rect x="32" y="14" width="6" height="6" fill="{theme["secondary"]}"/>'
        f'<rect x="0" y="-36" width="4" height="4" fill="{theme["secondary"]}"/>'
        f'<rect x="-8" y="24" width="4" height="4" fill="{theme["secondary"]}"/>'
        f'<rect x="-14" y="-18" width="4" height="4" fill="#ffffff"/>'
        f'<rect x="18" y="-16" width="4" height="4" fill="#ffffff"/>'
    )

    return f"""
  <g id="scene-4" transform="translate(2700,0)">
    {counter_svg}
    {register_svg}
    <g transform="translate(428,152)"><g class="s4-bill-morph">{bill_svg}{bill_sign}</g></g>
    <g transform="translate(536,150)"><g class="s4-burst">{burst_pixels}</g></g>
  </g>"""


def build_shared_cart_and_hero(theme: Dict[str, str]) -> str:
    """Shared P=2 wire-mesh shopping cart + continuous Hero character across Scenes 1-4."""
    P = CONFIG["pixel_size"]
    PF = CONFIG["fine_pixel"]
    char_pal = get_char_palette(theme)
    cart_pal = {
        "m": theme["cart_metal"],
        "l": theme["cart_light"],
        "w": theme["cart_wheel"],
        "t": theme["cart_grip"],
    }

    cart_svg = compile_sprite_to_paths(SPRITES["shopping_cart_hd"], cart_pal, 0, 2, PF)

    def brick(x: int, y: int, col: str, hi: str) -> str:
        return (
            f'<rect x="{x}" y="{y}" width="24" height="16" fill="{col}"/>'
            f'<rect x="{x}" y="{y}" width="24" height="2" fill="{hi}"/>'
            f'<rect x="{x + 4}" y="{y + 6}" width="16" height="2" fill="#ffffff" fill-opacity="0.35"/>'
        )

    in_1 = brick(10, 4, theme["info"], theme["primary_light"])
    in_2 = brick(32, 4, theme["secondary"], theme["secondary_light"])
    in_3 = brick(20, -10, theme["warning"], theme["warning_light"])

    obs1 = compile_sprite_to_paths(SPRITES["char_observe_1"], char_pal, 0, 0, P)
    obs2 = compile_sprite_to_paths(SPRITES["char_observe_2"], char_pal, 0, 0, P)
    jog1 = compile_sprite_to_paths(SPRITES["char_jog_1"], char_pal, 0, 0, P)
    jog2 = compile_sprite_to_paths(SPRITES["char_jog_2"], char_pal, 0, 0, P)
    drw1 = compile_sprite_to_paths(SPRITES["char_draw_1"], char_pal, 0, 0, P)
    drw2 = compile_sprite_to_paths(SPRITES["char_draw_2"], char_pal, 0, 0, P)
    psh1 = compile_sprite_to_paths(SPRITES["char_walk_1"], char_pal, 0, 0, P)
    psh2 = compile_sprite_to_paths(SPRITES["char_walk_2"], char_pal, 0, 0, P)
    pay1 = compile_sprite_to_paths(SPRITES["char_pay_1"], char_pal, 0, 0, P)
    pay2 = compile_sprite_to_paths(SPRITES["char_pay_2"], char_pal, 0, 0, P)
    jmp = compile_sprite_to_paths(SPRITES["char_jump"], char_pal, 0, 0, P)

    return f"""
  <g transform="translate(1928,148)">
    <g class="shared-cart">
      <g class="s3-in-1">{in_1}</g>
      <g class="s3-in-2">{in_2}</g>
      <g class="s3-in-3">{in_3}</g>
      {cart_svg}
    </g>
  </g>
  <g transform="translate(0,112)">
    <g class="hero-mover">
      <g class="pose-obs"><g class="anim-obs-1">{obs1}</g><g class="anim-obs-2">{obs2}</g></g>
      <g class="pose-jog"><g class="anim-jog-1">{jog1}</g><g class="anim-jog-2">{jog2}</g></g>
      <g class="pose-drw"><g class="anim-drw-1">{drw1}</g><g class="anim-drw-2">{drw2}</g></g>
      <g class="pose-psh"><g class="anim-psh-1">{psh1}</g><g class="anim-psh-2">{psh2}</g></g>
      <g class="pose-pay"><g class="anim-pay-1">{pay1}</g><g class="anim-pay-2">{pay2}</g></g>
      <g class="pose-jmp">{jmp}</g>
    </g>
  </g>"""


def build_scene_5(theme: Dict[str, str]) -> Tuple[str, str]:
    """
    Scene 5 (11.2s slide-in -> infinite P=2 bullish market surf loop + HD official logo).
    Returns (scene5_svg, wave_def_svg).
    """
    P = CONFIG["pixel_size"]
    PF = CONFIG["fine_pixel"]
    L = CONFIG["width"]
    H = CONFIG["height"]
    gs = CONFIG["grid_size_px"]
    rise = int(CONFIG["wave_rise_px"])
    surfer_x = CONFIG["surfer_x"]
    char_pal = get_char_palette(theme)

    # 1. Diagonal seamless parallax financial grid (x: 0..1800, y: -72..H)
    grid_cmds: List[str] = []
    for gx in range(0, L * 2, gs):
        grid_cmds.append(f"M{gx} {-rise}v{H + rise}h2v-{H + rise}z")
    for gy in range(-rise, H + gs, gs):
        grid_cmds.append(f"M0 {gy}h{L * 2}v2h-{L * 2}z")
    grid_svg = f'<path d="{"".join(grid_cmds)}" fill="{theme["grid"]}" fill-opacity="0.5"/>'

    # 2. Bottom volume histogram bars
    volume_svg = build_volume_bars(theme)

    # 3. Single period bullish stock chart in <defs>, stamped twice via <use>
    wave_def = f'<g id="wv">{build_bullish_stock_period(theme)}</g>'
    wave_uses = f'<use href="#wv"/><use href="#wv" x="{L}" y="-{rise}"/>'

    # 4. Surfer + P=2 Dollar-Bill Surfboard + P=2 Spray
    board_pal = {
        "g": theme["success_dark"],
        "l": theme["success_light"],
        "d": theme["success"],
        "t": theme["secondary"],
    }
    board_svg = compile_sprite_to_paths(SPRITES["dollar_surfboard_hd"], board_pal, -44, -20, PF)
    board_sign = render_text_path("$", -5, -15, 2, "#ffffff")

    surf_f1 = compile_sprite_to_paths(SPRITES["char_surf_1"], char_pal, -32, -92, P)
    surf_f2 = compile_sprite_to_paths(SPRITES["char_surf_2"], char_pal, -32, -92, P)

    spray_pal = {"c": theme["secondary"], "C": theme["secondary_light"]}
    spray_f1 = compile_sprite_to_paths(SPRITES["surf_spray_hd_1"], spray_pal, -74, -18, PF)
    spray_f2 = compile_sprite_to_paths(SPRITES["surf_spray_hd_2"], spray_pal, -74, -18, PF)

    # 5. High-Resolution P=2 Official Investminder Logo (IM Icon + Bold Invest + Regular minder)
    icon_grid = build_logo_icon_grid()
    icon_pal = {str(i): theme[f"logo_g{i}"] for i in range(6)}
    icon_shadow_pal = {str(i): theme["logo_shadow"] for i in range(6)}

    icon_shadow = compile_sprite_to_paths(icon_grid, icon_shadow_pal, 42, 24, PF)
    icon_main = compile_sprite_to_paths(icon_grid, icon_pal, 40, 22, PF)

    word_x = 114
    word_y = 26
    invest_shadow, invest_w = render_wordmark_part(
        "Invest", LOGO_BOLD_GLYPHS, 2, word_x + 2, word_y + 2, PF, theme["logo_shadow"]
    )
    invest_main, _ = render_wordmark_part(
        "Invest", LOGO_BOLD_GLYPHS, 2, word_x, word_y, PF, theme["logo_invest"]
    )

    minder_x = word_x + invest_w + 6
    minder_shadow, _ = render_wordmark_part(
        "minder", LOGO_REG_GLYPHS, 3, minder_x + 2, word_y + 2, PF, theme["logo_shadow"]
    )
    minder_main, _ = render_wordmark_part(
        "minder", LOGO_REG_GLYPHS, 3, minder_x, word_y, PF, theme["logo_minder"]
    )

    # Sleek P=2 6-stop gradient accent underline
    accent_bar = (
        f'<rect x="40" y="78" width="60" height="2" fill="{theme["logo_g0"]}"/>'
        f'<rect x="102" y="78" width="56" height="2" fill="{theme["logo_g1"]}"/>'
        f'<rect x="160" y="78" width="52" height="2" fill="{theme["logo_g2"]}"/>'
        f'<rect x="214" y="78" width="44" height="2" fill="{theme["logo_g3"]}"/>'
        f'<rect x="260" y="78" width="34" height="2" fill="{theme["logo_g4"]}"/>'
        f'<rect x="296" y="78" width="24" height="2" fill="{theme["logo_g5"]}"/>'
    )
    slogan_svg = render_text_path(CONFIG["slogan"], 40, 88, 2, theme["slogan_color"])

    scene5_svg = f"""
  <g id="scene-5" shape-rendering="crispEdges">
    <g class="s5-grid">{grid_svg}</g>
    <g class="s5-vol">{volume_svg}</g>
    <g class="s5-wave">{wave_uses}</g>
    <g transform="translate({surfer_x},0)">
      <g class="s5-surfer-rig">
        <g class="s5-spray-f1">{spray_f1}</g>
        <g class="s5-spray-f2">{spray_f2}</g>
        {board_svg}
        {board_sign}
        <g class="s5-char-f1">{surf_f1}</g>
        <g class="s5-char-f2">{surf_f2}</g>
      </g>
    </g>
    <g class="s5-branding">
      {icon_shadow}
      {invest_shadow}
      {minder_shadow}
      {icon_main}
      {invest_main}
      {minder_main}
      {accent_bar}
      {slogan_svg}
    </g>
  </g>"""
    return scene5_svg, wave_def


# =============================================================================
# CSS STYLES & KEYFRAMES BUILDER
# =============================================================================


def _pct(t: float) -> str:
    val = (t / float(CONFIG["intro_duration"])) * 100.0
    return f"{val:.2f}".rstrip("0").rstrip(".") + "%"


def build_styles(
    ticker_period: int,
    surfer_kf_css: str,
    init_y: float,
    init_angle: float,
) -> str:
    L = CONFIG["width"]
    rise = int(CONFIG["wave_rise_px"])
    T = float(CONFIG["intro_duration"])
    surf_dur = float(CONFIG["surf_loop_duration"])
    grid_dur = surf_dur * 2.0
    s5_loop_start = 11.2

    return f"""
    #world-strip {{ animation: camera-pan {T:.2f}s linear 0s forwards; }}
    @keyframes camera-pan {{
      0% {{ transform: translateX(0px); }}
      {_pct(2.35)} {{ transform: translateX(0px); animation-timing-function: ease-in-out; }}
      {_pct(3.15)} {{ transform: translateX(-900px); }}
      {_pct(5.25)} {{ transform: translateX(-900px); animation-timing-function: ease-in-out; }}
      {_pct(6.05)} {{ transform: translateX(-1800px); }}
      {_pct(8.35)} {{ transform: translateX(-1800px); animation-timing-function: ease-in-out; }}
      {_pct(9.15)} {{ transform: translateX(-2700px); }}
      {_pct(11.20)} {{ transform: translateX(-2700px); animation-timing-function: ease-in-out; }}
      100% {{ transform: translateX(-3600px); }}
    }}

    #scene-5 {{
      opacity: 0;
      transform: translateX(900px);
      animation: scene5-enter 0.6s ease-in-out 11.20s forwards;
    }}
    @keyframes scene5-enter {{
      0% {{ opacity: 1; transform: translateX(900px); }}
      100% {{ opacity: 1; transform: translateX(0px); }}
    }}

    .hero-mover {{ animation: hero-move {T:.2f}s linear 0s forwards; }}
    @keyframes hero-move {{
      0% {{ transform: translate(418px,0px); }}
      {_pct(2.25)} {{ transform: translate(418px,0px); }}
      {_pct(3.15)} {{ transform: translate(1144px,0px); }}
      {_pct(5.20)} {{ transform: translate(1144px,0px); }}
      {_pct(6.05)} {{ transform: translate(1872px,0px); }}
      {_pct(8.35)} {{ transform: translate(2392px,0px); }}
      {_pct(9.05)} {{ transform: translate(2828px,0px); }}
      {_pct(9.35)} {{ transform: translate(3040px,0px); }}
      {_pct(10.50)} {{ transform: translate(3040px,0px); }}
      {_pct(10.65)} {{ transform: translate(3082px,-38px); }}
      {_pct(10.85)} {{ transform: translate(3134px,-56px); }}
      {_pct(11.05)} {{ transform: translate(3182px,-42px); }}
      {_pct(11.20)} {{ transform: translate(3210px,-34px); }}
      100% {{ transform: translate(3276px,-34px); }}
    }}

    .pose-obs {{ animation: vis-obs {T:.2f}s steps(1) 0s forwards; }}
    .pose-jog {{ opacity: 0; animation: vis-jog {T:.2f}s steps(1) 0s forwards; }}
    .pose-drw {{ opacity: 0; animation: vis-drw {T:.2f}s steps(1) 0s forwards; }}
    .pose-psh {{ opacity: 0; animation: vis-psh {T:.2f}s steps(1) 0s forwards; }}
    .pose-pay {{ opacity: 0; animation: vis-pay {T:.2f}s steps(1) 0s forwards; }}
    .pose-jmp {{ opacity: 0; animation: vis-jmp {T:.2f}s steps(1) 0s forwards; }}

    @keyframes vis-obs {{ 0% {{ opacity: 1; }} {_pct(2.25)} {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
    @keyframes vis-jog {{ 0% {{ opacity: 0; }} {_pct(2.25)} {{ opacity: 1; }} {_pct(3.15)} {{ opacity: 0; }} {_pct(5.20)} {{ opacity: 1; }} {_pct(6.05)} {{ opacity: 0; }} {_pct(9.05)} {{ opacity: 1; }} {_pct(9.35)} {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
    @keyframes vis-drw {{ 0% {{ opacity: 0; }} {_pct(3.15)} {{ opacity: 1; }} {_pct(5.20)} {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
    @keyframes vis-psh {{ 0% {{ opacity: 0; }} {_pct(6.05)} {{ opacity: 1; }} {_pct(9.05)} {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
    @keyframes vis-pay {{ 0% {{ opacity: 0; }} {_pct(9.35)} {{ opacity: 1; }} {_pct(10.50)} {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
    @keyframes vis-jmp {{ 0% {{ opacity: 0; }} {_pct(10.50)} {{ opacity: 1; }} 100% {{ opacity: 1; }} }}

    @keyframes frame-a {{ 0%, 49.9% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes frame-b {{ 0%, 49.9% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}

    .anim-obs-1 {{ animation: frame-a 0.85s steps(1) 0s infinite; }}
    .anim-obs-2 {{ animation: frame-b 0.85s steps(1) 0s infinite; }}
    .anim-jog-1 {{ animation: frame-a 0.22s steps(1) 0s infinite; }}
    .anim-jog-2 {{ animation: frame-b 0.22s steps(1) 0s infinite; }}
    .anim-drw-1 {{ animation: frame-a 0.42s steps(1) 0s infinite; }}
    .anim-drw-2 {{ animation: frame-b 0.42s steps(1) 0s infinite; }}
    .anim-psh-1 {{ animation: frame-a 0.26s steps(1) 0s infinite; }}
    .anim-psh-2 {{ animation: frame-b 0.26s steps(1) 0s infinite; }}
    .anim-pay-1 {{ animation: frame-a 0.45s steps(1) 0s infinite; }}
    .anim-pay-2 {{ animation: frame-b 0.45s steps(1) 0s infinite; }}

    .ticker-track {{ animation: ticker-scroll 6s linear 0s infinite; }}
    @keyframes ticker-scroll {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-{ticker_period}px); }} }}
    .screen-blink-1 {{ animation: screen-pulse 1.1s steps(2) 0s infinite; }}
    .screen-blink-2 {{ animation: screen-pulse 1.4s steps(2) 0.35s infinite; }}
    @keyframes screen-pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.72; }} }}

    .s1-bulb {{ opacity: 0; transform-origin: 450px 80px; animation: bulb-pop 0.35s ease-out 1.65s forwards; }}
    .s1-bulb-rays {{ transform-origin: 450px 76px; animation: rays-pulse 0.55s ease-in-out 1.8s infinite; }}
    @keyframes bulb-pop {{ 0% {{ opacity: 0; transform: translateY(8px) scale(0.4); }} 70% {{ opacity: 1; transform: translateY(-2px) scale(1.12); }} 100% {{ opacity: 1; transform: translateY(0px) scale(1); }} }}
    @keyframes rays-pulse {{ 0%, 100% {{ opacity: 0.65; transform: scale(0.95); }} 50% {{ opacity: 1; transform: scale(1.12); }} }}

    .s2-block-1 {{ opacity: 0; animation: bp-appear 0.32s ease-out 3.30s forwards; }}
    .s2-arrow-1 {{ opacity: 0; animation: bp-appear 0.22s ease-out 3.70s forwards; }}
    .s2-block-2 {{ opacity: 0; animation: bp-appear 0.32s ease-out 3.95s forwards; }}
    .s2-arrow-2 {{ opacity: 0; animation: bp-appear 0.22s ease-out 4.35s forwards; }}
    .s2-block-3 {{ opacity: 0; animation: bp-appear 0.32s ease-out 4.60s forwards; }}
    @keyframes bp-appear {{ 0% {{ opacity: 0; transform: translateY(10px); }} 100% {{ opacity: 1; transform: translateY(0px); }} }}

    .shared-cart {{ animation: cart-journey {T:.2f}s linear 0s forwards; }}
    @keyframes cart-journey {{
      0% {{ transform: translateX(0px); }}
      {_pct(6.05)} {{ transform: translateX(0px); }}
      {_pct(8.35)} {{ transform: translateX(520px); }}
      {_pct(9.05)} {{ transform: translateX(956px); }}
      100% {{ transform: translateX(956px); }}
    }}

    .s3-taken-1 {{ animation: instant-hide 0.08s linear 6.15s forwards; }}
    .s3-taken-2 {{ animation: instant-hide 0.08s linear 6.77s forwards; }}
    .s3-taken-3 {{ animation: instant-hide 0.08s linear 7.39s forwards; }}
    @keyframes instant-hide {{ 0% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}

    .s3-drop-1 {{ opacity: 0; animation: brick-fall 0.34s ease-in 6.15s forwards; }}
    .s3-drop-2 {{ opacity: 0; animation: brick-fall 0.34s ease-in 6.77s forwards; }}
    .s3-drop-3 {{ opacity: 0; animation: brick-fall 0.34s ease-in 7.39s forwards; }}
    @keyframes brick-fall {{
      0% {{ opacity: 0; transform: translate(0px,0px); }}
      10% {{ opacity: 1; transform: translate(2px,6px); }}
      90% {{ opacity: 1; transform: translate(12px,80px); }}
      100% {{ opacity: 0; transform: translate(14px,84px); }}
    }}

    .s3-in-1 {{ opacity: 0; animation: instant-show 0.08s linear 6.49s forwards; }}
    .s3-in-2 {{ opacity: 0; animation: instant-show 0.08s linear 7.11s forwards; }}
    .s3-in-3 {{ opacity: 0; animation: instant-show 0.08s linear 7.73s forwards; }}
    @keyframes instant-show {{ 0% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}

    .s4-bill-morph {{ opacity: 0; transform-origin: 0px 0px; animation: bill-to-board 2.45s ease-in-out 9.35s forwards; }}
    @keyframes bill-to-board {{
      0% {{ opacity: 1; transform: translate(0px,0px) scale(1) rotate(0deg); }}
      24% {{ opacity: 1; transform: translate(0px,0px) scale(1) rotate(0deg); }}
      48% {{ opacity: 1; transform: translate(92px,-10px) scale(1.75) rotate(-14deg); }}
      72% {{ opacity: 1; transform: translate(108px,-2px) scale(2.05) rotate(-8deg); }}
      100% {{ opacity: 1; transform: translate(180px,-2px) scale(2.05) rotate(-6deg); }}
    }}

    .s4-burst {{ opacity: 0; transform-origin: 0px 0px; animation: pixel-burst 0.55s ease-out 10.60s forwards; }}
    @keyframes pixel-burst {{ 0% {{ opacity: 0; transform: scale(0.3); }} 25% {{ opacity: 1; transform: scale(1.0); }} 100% {{ opacity: 0; transform: scale(1.55); }} }}

    .s5-grid {{ animation: grid-climb {grid_dur:.1f}s linear {s5_loop_start:.1f}s infinite; }}
    @keyframes grid-climb {{ 0% {{ transform: translate(0px,0px); }} 100% {{ transform: translate(-{L}px,{rise}px); }} }}

    .s5-vol {{ animation: vol-scroll {surf_dur:.1f}s linear {s5_loop_start:.1f}s infinite; }}
    @keyframes vol-scroll {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-{L}px); }} }}

    .s5-wave {{ animation: wave-climb {surf_dur:.1f}s linear {s5_loop_start:.1f}s infinite; }}
    @keyframes wave-climb {{ 0% {{ transform: translate(0px,0px); }} 100% {{ transform: translate(-{L}px,{rise}px); }} }}

    .s5-surfer-rig {{
      transform-origin: 0px 0px;
      transform: translateY({init_y:.1f}px) rotate({init_angle:.1f}deg);
      animation: surfer-ride {surf_dur:.1f}s linear {s5_loop_start:.1f}s infinite;
    }}
    {surfer_kf_css}

    .s5-char-f1 {{ animation: frame-a 0.36s steps(1) {s5_loop_start:.1f}s infinite; }}
    .s5-char-f2 {{ animation: frame-b 0.36s steps(1) {s5_loop_start:.1f}s infinite; }}
    .s5-spray-f1 {{ animation: frame-a 0.24s steps(1) {s5_loop_start:.1f}s infinite; }}
    .s5-spray-f2 {{ animation: frame-b 0.24s steps(1) {s5_loop_start:.1f}s infinite; }}

    .s5-branding {{ opacity: 0; animation: brand-in 0.55s ease-out 11.65s forwards; }}
    @keyframes brand-in {{ 0% {{ opacity: 0; transform: translateY(-8px); }} 100% {{ opacity: 1; transform: translateY(0px); }} }}

    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{ animation: none !important; }}
      #world-strip {{ opacity: 0 !important; }}
      #scene-5 {{ opacity: 1 !important; transform: translateX(0px) !important; }}
      .s5-branding {{ opacity: 1 !important; transform: none !important; }}
      .s5-surfer-rig {{ transform: translateY({init_y:.1f}px) rotate({init_angle:.1f}deg) !important; }}
      .s5-char-f1, .s5-spray-f1 {{ opacity: 1 !important; }}
      .s5-char-f2, .s5-spray-f2 {{ opacity: 0 !important; }}
    }}
"""


def _minify_css(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css).strip()
    css = re.sub(r"\s*([{}:;,])\s*", r"\1", css)
    return css


# =============================================================================
# SVG ASSEMBLER
# =============================================================================


def build_svg(theme_name: str) -> str:
    if theme_name not in THEMES:
        raise ValueError(f"Unknown theme: {theme_name}")
    theme = THEMES[theme_name]
    W = CONFIG["width"]
    H = CONFIG["height"]
    R = CONFIG["radius"]

    floor_svg = build_continuous_floor(theme)
    scene1_svg, ticker_def, ticker_period = build_scene_1_env(theme)
    scene2_svg = build_scene_2_env(theme)
    scene3_svg = build_scene_3_env(theme)
    scene4_svg = build_scene_4_env(theme)
    actors_svg = build_shared_cart_and_hero(theme)
    scene5_svg, wave_def = build_scene_5(theme)

    surfer_kf_css, init_y, init_angle = compute_surfer_keyframes()
    styles = _minify_css(
        build_styles(ticker_period, surfer_kf_css, init_y, init_angle)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" role="img" aria-label="{CONFIG['title']} - {CONFIG['slogan']}">
<title>{CONFIG['title']} - {CONFIG['slogan']}</title>
<defs>
<clipPath id="banner-clip"><rect x="0" y="0" width="{W}" height="{H}" rx="{R}" ry="{R}"/></clipPath>
<clipPath id="ticker-clip"><rect x="24" y="10" width="852" height="24"/></clipPath>
{ticker_def}
{wave_def}
</defs>
<style>{styles}</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{R}" ry="{R}" fill="{theme["bg"]}"/>
<g clip-path="url(#banner-clip)">
<g id="world-strip" shape-rendering="crispEdges">{floor_svg}{scene1_svg}{scene2_svg}{scene3_svg}{scene4_svg}{actors_svg}</g>
{scene5_svg}
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="{R}" ry="{R}" fill="none" stroke="{theme["border"]}" stroke-width="1"/>
</svg>
"""


def verify_svg(svg_text: str, path: Path) -> None:
    """Validate GitHub SVG constraints: well-formed XML, < 80 KB, no <script>, no external fonts."""
    ET.fromstring(svg_text)
    size_bytes = len(svg_text.encode("utf-8"))
    size_kb = size_bytes / 1024.0
    lower = svg_text.lower()
    if "<script" in lower:
        raise ValueError(f"{path.name} contains <script>!")
    if "@import" in lower or "fonts.googleapis" in lower or "@font-face" in lower:
        raise ValueError(f"{path.name} contains external font references!")
    if size_bytes >= 80 * 1024:
        raise ValueError(f"{path.name} exceeds 80 KB ({size_kb:.2f} KB)!")


def build_preview_html() -> str:
    return """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Investminder — Aperçu des bannières GitHub</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 32px 24px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
      background: #e2e8f0;
      color: #0f172a;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 28px;
    }
    .toolbar {
      display: flex;
      align-items: center;
      gap: 16px;
      background: #ffffff;
      padding: 12px 20px;
      border-radius: 10px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08);
      font-size: 14px;
    }
    .toolbar button {
      background: #113589;
      color: #ffffff;
      border: none;
      padding: 8px 14px;
      border-radius: 6px;
      font-weight: 600;
      cursor: pointer;
    }
    .toolbar button:hover { background: #1a4ec9; }
    .timer {
      font-variant-numeric: tabular-nums;
      font-weight: 700;
      color: #113589;
      min-width: 110px;
    }
    .gh-card {
      width: 964px;
      max-width: 100%;
      border-radius: 12px;
      padding: 28px 32px;
      box-shadow: 0 4px 16px rgba(15, 23, 42, 0.10);
    }
    .gh-light {
      background: #ffffff;
      border: 1px solid #d0d7de;
      color: #1f2328;
    }
    .gh-dark {
      background: #0d1117;
      border: 1px solid #30363d;
      color: #e6edf3;
    }
    .gh-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      font-size: 13px;
      font-weight: 600;
      opacity: 0.85;
    }
    .banner-wrap {
      display: flex;
      justify-content: center;
    }
    .banner-wrap img {
      display: block;
      width: 900px;
      max-width: 100%;
      height: auto;
    }
  </style>
</head>
<body>
  <div class="toolbar">
    <span><strong>Investminder</strong> — Prévisualisation GitHub README</span>
    <span class="timer" id="clock">t = 0.0s</span>
    <span id="scene-label">Scène 1 : Salle de marché</span>
    <button id="replay-btn" type="button">Rejouer l'animation</button>
  </div>

  <section class="gh-card gh-light">
    <div class="gh-header">
      <span>GitHub Light Theme (#ffffff)</span>
      <code>assets/investminder-banner-light.svg</code>
    </div>
    <div class="banner-wrap">
      <img id="img-light" src="assets/investminder-banner-light.svg" alt="Investminder Banner Light" width="900" height="220" />
    </div>
  </section>

  <section class="gh-card gh-dark">
    <div class="gh-header">
      <span>GitHub Dark Theme (#0d1117)</span>
      <code>assets/investminder-banner-dark.svg</code>
    </div>
    <div class="banner-wrap">
      <img id="img-dark" src="assets/investminder-banner-dark.svg" alt="Investminder Banner Dark" width="900" height="220" />
    </div>
  </section>

  <script>
    let startTime = performance.now();
    const clockEl = document.getElementById("clock");
    const sceneEl = document.getElementById("scene-label");
    const imgLight = document.getElementById("img-light");
    const imgDark = document.getElementById("img-dark");

    function sceneName(t) {
      if (t < 2.35) return "Scène 1 : Salle de marché";
      if (t < 3.15) return "Transition -> Bureau d'architecte";
      if (t < 5.25) return "Scène 2 : Bureau d'architecte";
      if (t < 6.05) return "Transition -> Courses d'actifs";
      if (t < 8.35) return "Scène 3 : Courses d'actifs";
      if (t < 9.15) return "Transition -> Caisse";
      if (t < 11.20) return "Scène 4 : Caisse & décollage";
      if (t < 11.80) return "Transition -> Surf boursier";
      return "Scène 5 : Surf boursier haussier (boucle infinie)";
    }

    function tick() {
      const elapsed = (performance.now() - startTime) / 1000;
      clockEl.textContent = "t = " + elapsed.toFixed(1) + "s";
      sceneEl.textContent = sceneName(elapsed);
      requestAnimationFrame(tick);
    }

    document.getElementById("replay-btn").addEventListener("click", () => {
      const q = "?t=" + Date.now();
      imgLight.src = "assets/investminder-banner-light.svg" + q;
      imgDark.src = "assets/investminder-banner-dark.svg" + q;
      startTime = performance.now();
    });

    requestAnimationFrame(tick);
  </script>
</body>
</html>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets_dir = root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    for theme_name in ("light", "dark"):
        svg_content = build_svg(theme_name)
        out_path = assets_dir / f"investminder-banner-{theme_name}.svg"
        verify_svg(svg_content, out_path)
        out_path.write_text(svg_content, encoding="utf-8")
        size_kb = out_path.stat().st_size / 1024.0
        print(f"Generated {out_path.relative_to(root)} ({size_kb:.2f} KB) [OK]")

    preview_path = root / "preview.html"
    preview_path.write_text(build_preview_html(), encoding="utf-8")
    print(f"Generated {preview_path.relative_to(root)}")


if __name__ == "__main__":
    main()
