#!/usr/bin/env python3
"""THE SUNDAY GLOBE - one-page newspaper summing up Sunday 6 December 2026.

Standard library only. Writes one 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png). Deterministic: no randomness, no timestamps,
fixed zlib level, so two runs write byte-identical output.

Stories (all reported on Sunday 6 December 2026, sources named on the page):
  1. LEAD: Attack on the Reko Diq mine, Pakistan - Reuters
  2. Nidal Hasan executed by firing squad at Fort Hood - AP
  3. Five tankers on fire in the Strait of Hormuz, Iran claims - AP
  4. Israel says it killed Hamas military chief Nafez Sabih in Gaza - IDF / AP
  5. Gambia: Barrow leads early election count - Reuters
  6. Senegal: president visits families after Bargny boat tragedy - AFP
In brief: Ukraine strikes; Australia under-16 social media ban.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (244, 238, 224)
INK = (26, 26, 26)
MUTED = (96, 90, 78)
RED = (163, 22, 33)
BLUE = (38, 74, 110)
SKY = (178, 205, 222)
SEA = (46, 96, 128)
SAND = (214, 186, 138)
OCHRE = (196, 138, 62)
GREY = (120, 116, 108)
DARKGREY = (74, 70, 64)
GREEN = (52, 110, 72)
LIGHT = (232, 226, 210)
WHITE = (250, 248, 242)
ORANGE = (214, 110, 32)
FLAME = (232, 164, 32)
BLACK = (16, 16, 16)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = pixel on.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
}

CHAR_W = 5
CHAR_H = 7


def text_width(text, scale):
    """Pixel width of text at given scale (1px gap between glyphs)."""
    if not text:
        return 0
    return len(text) * (CHAR_W * scale + scale) - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns list of lines that fit max_width px."""
    cw = CHAR_W * scale + scale
    max_chars = max(1, max_width // cw)
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                # hard-split a very long word
                while len(wd) > max_chars:
                    lines.append(wd[:max_chars])
                    wd = wd[max_chars:]
                cur = wd
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.clip = None  # (x0, y0, x1, y1) or None
        self.fill(bg)

    def set_clip(self, x, y, w, h):
        self.clip = (max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h))

    def clear_clip(self):
        self.clip = None

    def fill(self, color):
        r, g, b = color
        self.px[:] = bytes((r, g, b)) * (self.w * self.h)

    def set(self, x, y, color):
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            if not (cx0 <= x < cx1 and cy0 <= y < cy1):
                return
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            x0, y0 = max(x0, cx0), max(y0, cy0)
            x1, y1 = min(x1, cx1), min(y1, cy1)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            n = x1 - x0
            self.px[base:base + n * 3] = bytes((r, g, b)) * n

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - half, cy + dy, half * 2 + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=2):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            inner = int(max(0, (r - thick) ** 2 - dy * dy) ** 0.5) if abs(dy) < r - thick else 0
            self.rect(cx - half, cy + dy, half - inner, 1, color)
            self.rect(cx + inner + 1, cy + dy, half - inner, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # filled triangle via scanline interpolation
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        def interp(y, p, q):
            if p[1] == q[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy + 1):
            if y < by:
                xa, xb = interp(y, (ax, ay), (cx, cy)), interp(y, (ax, ay), (bx, by))
            else:
                xa, xb = interp(y, (ax, ay), (cx, cy)), interp(y, (bx, by), (cx, cy))
            self.rect(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, 1, color)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += CHAR_W * scale + scale
                continue
            for row in range(CHAR_H):
                bits = glyph[row]
                for col in range(CHAR_W):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += CHAR_W * scale + scale
        return cx

    def text_block(self, x, y, s, scale, color, max_width, line_h=None):
        if line_h is None:
            line_h = CHAR_H * scale + 4
        yy = y
        for ln in wrap_text(s, max_width, scale):
            self.text(x, yy, ln, scale, color)
            yy += line_h
        return yy


# ---------------------------------------------------------------- PNG writer
def _chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- scenes
def scene_mine(c, x, y, w, h):
    """Reko Diq copper-gold mine: ochre mountains, mine buildings, truck."""
    c.rect(x, y, w, h, SKY)
    c.circle(x + w - 52, y + 30, 20, FLAME)
    c.triangle(x, y + h, x + w * 2 // 5, y + 26, x + w * 4 // 5, y + h, OCHRE)
    c.triangle(x + w // 3, y + h, x + w * 3 // 4, y + 8, x + w, y + h, SAND)
    c.rect(x, y + h - 34, w, 34, GREY)
    # mine headframe
    bx = x + 24
    c.rect(bx, y + h - 96, 46, 62, DARKGREY)
    c.line(bx + 4, y + h - 96, bx + 23, y + h - 128, DARKGREY)
    c.line(bx + 42, y + h - 96, bx + 23, y + h - 128, DARKGREY)
    c.rect(bx + 8, y + h - 84, 10, 10, FLAME)
    c.rect(bx + 28, y + h - 84, 10, 10, FLAME)
    # conveyor + small shed sitting on the ground band
    c.line(x + 90, y + h - 40, x + w - 30, y + h - 52, INK)
    c.rect(x + w - 92, y + h - 52, 60, 18, DARKGREY)
    c.rect(x + w - 92, y + h - 58, 60, 6, INK)
    # haul truck
    tx, ty = x + w - 170, y + h - 34
    c.rect(tx, ty - 16, 74, 16, ORANGE)
    c.rect(tx + 52, ty - 30, 22, 14, ORANGE)
    c.rect(tx + 56, ty - 27, 14, 9, SKY)
    c.circle(tx + 16, ty, 9, BLACK)
    c.circle(tx + 58, ty, 9, BLACK)
    c.rect(x, y + h - 6, w, 6, DARKGREY)


def scene_fort(c, x, y, w, h):
    """Fort Hood: flag, fort building, dawn sky. Fits a short band."""
    c.rect(x, y, w, h, (224, 214, 190))
    c.circle(x + w - 34, y + 16, 11, FLAME)
    px = x + 14
    c.rect(px, y + 4, 3, h - 4, INK)
    for i in range(5):
        c.rect(px + 3, y + 4 + i * 5, 46, 3, RED if i % 2 == 0 else WHITE)
    c.rect(px + 3, y + 4, 20, 12, BLUE)
    bx, by = x + w - 128, y + h - 30
    c.rect(bx, by, 112, 30, DARKGREY)
    c.rect(bx - 5, by - 7, 122, 7, INK)
    for i in range(4):
        c.rect(bx + 9 + i * 26, by + 7, 12, 11, FLAME)
    c.rect(bx + 48, by + 18, 14, 12, INK)
    c.rect(x, y + h - 5, w, 5, GREEN)


def scene_tanker(c, x, y, w, h):
    """Strait of Hormuz: tanker on a burning sea. Fits a short band."""
    c.rect(x, y, w, h, SKY)
    c.circle(x + w - 34, y + 14, 10, FLAME)
    c.rect(x, y + h - 22, w, 22, SEA)
    for i in range(5):
        c.rect(x + 6 + i * 44, y + h - 18 + (i % 2) * 7, 30, 3, SKY)
    hx, hy = x + 16, y + h - 34
    c.rect(hx, hy, w - 32, 12, INK)
    c.rect(hx + 8, hy - 9, 30, 9, RED)
    c.rect(hx + 46, hy - 14, 10, 14, WHITE)
    for fx, fh in ((hx + 66, 15), (hx + 82, 20), (hx + 98, 13)):
        c.triangle(fx, hy, fx + 5, hy - fh, fx + 10, hy, FLAME)
    c.circle(hx + 88, hy - 26, 8, GREY)


def scene_gaza(c, x, y, w, h):
    """Gaza skyline at dusk with a smoke plume. Fits a short band."""
    c.rect(x, y, w, h, (226, 196, 158))
    c.circle(x + 26, y + 13, 9, FLAME)
    base = y + h - 8
    heights = [24, 32, 20, 38, 27, 34, 19]
    bw = w // 7
    for i, hh in enumerate(heights):
        bx = x + i * bw + 3
        c.rect(bx, base - hh, bw - 6, hh, DARKGREY)
        c.rect(bx + 4, base - hh + 5, 5, 5, FLAME)
    sx = x + w // 2 + 16
    c.circle(sx, y + 12, 7, GREY)
    c.circle(sx + 9, y + 19, 9, GREY)
    c.circle(sx + 1, y + 27, 10, (150, 146, 138))
    c.rect(x, base, w, 8, SAND)


def scene_vote(c, x, y, w, h):
    """Gambia: ballot box and glass marbles. Fits a short band."""
    c.rect(x, y, w, h, (232, 226, 208))
    c.rect(x, y, w, 4, RED)
    c.rect(x, y + 4, w, 4, BLUE)
    c.rect(x, y + 8, w, 4, GREEN)
    bx, by = x + w // 2 - 44, y + h - 34
    c.rect(bx, by, 88, 26, BLUE)
    c.rect(bx - 6, by - 7, 100, 7, INK)
    c.rect(bx + 37, by - 4, 14, 3, WHITE)
    for mx, my, col in ((bx - 22, by + 4, RED), (bx - 12, by + 14, GREEN),
                        (bx + 100, by + 3, ORANGE), (bx + 110, by + 13, BLUE)):
        c.circle(mx, my, 7, col)
        c.circle(mx - 2, my - 2, 2, WHITE)
    c.rect(bx + 26, by - 22, 18, 15, WHITE)
    c.line(bx + 29, by - 16, bx + 41, by - 16, INK)
    c.line(bx + 29, by - 11, bx + 41, by - 11, INK)


def scene_boat(c, x, y, w, h):
    """Senegal: a wooden boat on Atlantic waves under a low sun."""
    c.rect(x, y, w, h, SKY)
    c.circle(x + w - 30, y + 22, 14, FLAME)
    c.rect(x, y + h - 34, w, 34, SEA)
    for i in range(5):
        c.rect(x + 6 + i * 34, y + h - 28 + (i % 2) * 8, 26, 3, SKY)
    # boat hull
    hx, hy = x + 14, y + h - 52
    c.triangle(hx, hy, hx + 110, hy, hx + 96, hy + 18, OCHRE)
    c.rect(hx + 8, hy, 96, 6, DARKGREY)
    c.rect(hx + 52, hy - 26, 4, 26, INK)
    c.triangle(hx + 56, hy - 26, hx + 56, hy - 4, hx + 92, hy - 4, WHITE)
    c.circle(hx + 30, hy - 8, 5, RED)
    c.circle(hx + 76, hy - 8, 5, BLUE)


# ---------------------------------------------------------------- layout
MX = 26          # side margin
CW = W - 2 * MX  # content width = 972


def rule(c, y, thick=2, color=INK):
    c.hline(MX, y, CW, color, thick)


def source_line(c, x, y, source, max_w):
    c.text(x, y, "SOURCE: " + source + " - 6 DEC 2026", 2, RED)


def card(c, x, y, w, h, kicker, headline, body, source, scene):
    """Standard 2-column card: scene band, headline, body, source line."""
    c.rect(x, y, w, h, WHITE)
    c.rect(x, y, w, h, INK)  # border via outline trick: redraw inner
    c.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    pad = 12
    ih = 54
    c.set_clip(x + 1, y + 1, w - 2, ih)
    scene(c, x + 1, y + 1, w - 2, ih)
    c.clear_clip()
    ty = y + ih + 8
    c.text(x + pad, ty, kicker, 2, RED)
    ty += 18
    for ln in wrap_text(headline, w - 2 * pad, 3):
        c.text(x + pad, ty, ln, 3, INK)
        ty += 28
    ty += 2
    max_body_lines = max(1, (y + h - 24 - ty) // 17)
    lines = wrap_text(body, w - 2 * pad, 2)[:max_body_lines]
    for ln in lines:
        c.text(x + pad, ty, ln, 2, INK)
        ty += 17
    source_line(c, x + pad, y + h - 20, source, w - 2 * pad)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out, "entry.png")
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.rect(0, 0, W, 10, RED)
    c.text((W - text_width("THE SUNDAY GLOBE", 6)) // 2, 22, "THE SUNDAY GLOBE", 6, INK)
    c.text(MX, 88, "WORLD NEWS IN ONE PAGE", 2, MUTED)
    date_s = "SUNDAY, 6 DECEMBER 2026"
    c.text(W - MX - text_width(date_s, 2), 88, date_s, 2, RED)
    rule(c, 108, 3)
    rule(c, 114, 1)

    # ---- lead story
    ly = 126
    lh = 238
    c.rect(MX, ly, CW, lh, WHITE)
    c.rect(MX, ly, CW, lh, INK)
    c.rect(MX + 1, ly + 1, CW - 2, lh - 2, WHITE)
    lx = MX + 14
    lw = 640
    c.text(lx, ly + 12, "LEAD STORY  -  PAKISTAN", 2, RED)
    ty = ly + 34
    for ln in wrap_text("EIGHT HOSTAGES KILLED IN ATTACK ON REKO DIQ MINE", lw, 4):
        c.text(lx, ty, ln, 4, INK)
        ty += 38
    ty += 4
    lead_body = (
        "GUNMEN STORMED THE REKO DIQ COPPER-GOLD MINE IN BALOCHISTAN ON FRIDAY NIGHT. "
        "EIGHT HOSTAGES WERE KILLED: ONE AUSTRALIAN, TWO SOUTH AFRICANS AND FIVE PAKISTANIS. "
        "TROOPS KILLED ALL SEVEN ATTACKERS. THE SITE IS RUN BY CANADA'S BARRICK MINING."
    )
    ty = c.text_block(lx, ty, lead_body, 2, INK, lw, line_h=17)
    source_line(c, lx, ly + lh - 22, "REUTERS", lw)
    c.set_clip(MX + 668, ly + 1, CW - 669, lh - 2)
    scene_mine(c, MX + 668, ly + 1, CW - 669, lh - 2)
    c.clear_clip()

    # ---- grid rows: stories 2-5
    gy = 376
    gh = 222
    gw = (CW - 16) // 2
    card(c, MX, gy, gw, gh, "UNITED STATES",
         "FIRING SQUAD AT FORT HOOD",
         "FORMER MAJOR NIDAL HASAN WAS EXECUTED BY A 14-SOLDIER FIRING SQUAD ON SATURDAY. "
         "IT WAS THE FIRST U.S. MILITARY EXECUTION SINCE 1961.",
         "AP", scene_fort)
    card(c, MX + gw + 16, gy, gw, gh, "MIDDLE EAST",
         "FIVE TANKERS ON FIRE IN THE STRAIT OF HORMUZ",
         "IRAN SAYS FIVE TANKERS CAUGHT FIRE IN THE STRAIT. THE CLAIM IS UNVERIFIED. "
         "A U.S. F-16 ALSO WENT DOWN NEARBY.",
         "AP", scene_tanker)
    gy2 = gy + gh + 14
    card(c, MX, gy2, gw, gh, "GAZA",
         "ISRAEL SAYS IT KILLED HAMAS MILITARY CHIEF",
         "ISRAEL SAYS NAFEZ SABIH, HEAD OF HAMAS'S AL-QASSAM BRIGADES, "
         "WAS KILLED IN AN OVERNIGHT STRIKE IN GAZA.",
         "IDF / AP", scene_gaza)
    card(c, MX + gw + 16, gy2, gw, gh, "THE GAMBIA",
         "BARROW LEADS EARLY IN GAMBIA VOTE COUNT",
         "PRESIDENT BARROW LEADS WITH 49% BY 3 A.M. TODAY, AHEAD OF DARBOE ON 30%. "
         "MARBLE VOTES COUNTED.",
         "REUTERS", scene_vote)

    # ---- bottom band: Senegal
    by = gy2 + gh + 12
    bh = 108
    c.rect(MX, by, CW, bh, WHITE)
    c.rect(MX, by, CW, bh, INK)
    c.rect(MX + 1, by + 1, CW - 2, bh - 2, WHITE)
    c.set_clip(MX + 1, by + 1, 190, bh - 2)
    scene_boat(c, MX + 1, by + 1, 190, bh - 2)
    c.clear_clip()
    bx = MX + 206
    bw = CW - 220
    c.text(bx, by + 6, "SENEGAL", 2, RED)
    ty = by + 22
    for ln in wrap_text("PRESIDENT MEETS BARGNY BOAT FAMILIES", bw, 3):
        c.text(bx, ty, ln, 3, INK)
        ty += 28
    ty += 2
    c.text_block(bx, ty, "ABOUT 200 PEOPLE DIED TRYING TO REACH EUROPE BY SEA. PRESIDENT DIOMAYE FAYE MET THE FAMILIES TODAY.",
                 2, INK, bw, line_h=17)
    source_line(c, bx, by + bh - 20, "AFP", bw)

    # ---- footer: in brief
    fy = by + bh + 10
    rule(c, fy, 2)
    c.text(MX, fy + 9, "IN BRIEF", 2, RED)
    brief = ("UKRAINE: 12 DEAD IN RUSSIAN STRIKES; KANIV DAM HIT (REUTERS, 6 DEC 2026).  "
             "AUSTRALIA: 1.5M ACCOUNTS AXED UNDER UNDER-16 BAN (META, 6 DEC 2026).")
    for ln in wrap_text(brief, CW, 2)[:2]:
        c.text(MX, fy + 27, ln, 2, INK)
        fy += 17

    n = write_png(c, path)
    print("wrote %s (%d bytes)" % (path, n))


if __name__ == "__main__":
    main()
