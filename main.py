#!/usr/bin/env python3
"""news-image-20261203: draw a newspaper front page summing up the world news
of Thursday 3 December 2026. Python stdlib only; writes one deterministic
1024x1024 PNG to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)."""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (18, 18, 18)
NAVY = (18, 40, 75)
NAVY_LT = (38, 68, 112)
RED = (178, 34, 34)
CREAM = (247, 243, 234)
SEA = (46, 111, 160)
SEA_DK = (28, 74, 110)
ORANGE = (232, 116, 30)
YELLOW = (245, 196, 66)
GREY = (110, 110, 105)
PANEL = (255, 255, 255)
SKY = (186, 214, 235)
GREEN = (46, 125, 70)
BODY = (60, 60, 60)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '1' = pixel on.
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
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    """Draw uppercase text (unknown chars become space)."""
    cx = x
    for ch in text.upper():
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == '1':
                    for dy in range(scale):
                        for dx in range(scale):
                            px[cx + c * scale + dx, y + r * scale + dy] = color
        cx += 6 * scale
    return cx


def wrap(text, scale, max_w):
    words = text.split(' ')
    lines, cur = [], ''
    for w_ in words:
        trial = (cur + ' ' + w_).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_para(px, x, y, text, scale, color, max_w, leading=None):
    """Draw wrapped text; returns the y just below the last line."""
    lh = leading if leading is not None else 9 * scale
    for line in wrap(text, scale, max_w):
        draw_text(px, x, y, line, scale, color)
        y += lh
    return y


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.pix = bytearray(w * h * 3)
        for i in range(w * h):
            self.pix[i * 3:i * 3 + 3] = bytes(bg)

    def __setitem__(self, pos, color):
        x, y = pos
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                self.pix[base:base + 3] = bytes(color)
                base += 3

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self[xx, yy] = color

    def triangle(self, x1, y1, x2, y2, x3, y3, color):
        minx, maxx = min(x1, x2, x3), max(x1, x2, x3)
        miny, maxy = min(y1, y2, y3), max(y1, y2, y3)
        d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y2 - y3) * (xx - x3) + (x3 - x2) * (yy - y3)) / d
                b = ((y3 - y1) * (xx - x3) + (x1 - x3) * (yy - y3)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self[xx, yy] = color

    def starburst(self, cx, cy, r, color):
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + int(rr * math.cos(ang)), cy + int(rr * math.sin(ang))))
        for i in range(16):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % 16]
            self.triangle(cx, cy, x1, y1, x2, y2, color)

    def to_png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.pix[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(typ, data):
            c = struct.pack('>I', len(data)) + typ + data
            c += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
            return c

        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- panels
def panel(c, x, y, w, h, kicker, kicker_color=RED):
    """White panel with black top rule and red kicker; returns (text_x, content_y)."""
    c.rect(x, y, w, h, PANEL)
    c.rect(x, y, w, 3, INK)
    draw_text(c, x + 14, y + 12, kicker, 2, kicker_color)
    return x + 14, y + 38


def small_story(c, x, y, w, h, kicker, headline, body, icon):
    """One small panel: kicker, icon strip, headline, body. All positions
    flow from the previous element so nothing overlaps or spills."""
    px, cy = panel(c, x, y, w, h, kicker)
    icon_h = 40
    icon(c, px, cy, w - 28, icon_h)
    hy = cy + icon_h + 8
    hy = draw_para(c, px, hy, headline, 3, INK, w - 28, leading=26)
    draw_para(c, px, hy + 4, body, 2, BODY, w - 28, leading=18)


# ---------------------------------------------------------------- icons
def icon_tanker(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    sea_y = y + h - 34
    c.rect(x, sea_y, w, h - (sea_y - y), SEA)
    c.rect(x, sea_y, w, 4, SEA_DK)
    # tanker hull + containers
    c.rect(x + 90, sea_y + 8, 300, 20, (40, 40, 44))
    c.triangle(x + 390, sea_y + 8, x + 440, sea_y + 8, x + 390, sea_y + 28, (40, 40, 44))
    for i, col in enumerate((RED, YELLOW, GREEN, (200, 200, 200))):
        c.rect(x + 110 + i * 62, sea_y - 18, 54, 26, col)
    c.rect(x + 102, sea_y - 26, 18, 34, (30, 30, 34))
    # explosion above the bow
    ex, ey = x + 440, y + 34
    c.starburst(ex, ey, 44, YELLOW)
    c.starburst(ex, ey, 26, ORANGE)
    c.circle(ex, ey, 8, RED)


def icon_kyiv(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    bx, by = x + 10, y + h - 36
    c.rect(bx, by, 120, 36, (120, 120, 118))
    c.triangle(bx, by, bx + 60, by - 10, bx + 120, by, (90, 90, 88))
    c.starburst(bx + 60, by - 4, 20, ORANGE)
    c.circle(bx + 170, y + 12, 9, GREY)
    c.circle(bx + 196, y + 22, 13, GREY)
    c.circle(bx + 228, y + 10, 8, GREY)


def icon_nepal(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    c.triangle(x + 10, y + h, x + 80, y + 4, x + 150, y + h, (90, 110, 140))
    c.triangle(x + 90, y + h, x + 170, y + 2, x + 250, y + h, (70, 95, 125))
    c.rect(x, y + h - 4, w, 4, SEA)


def icon_chip(c, x, y, w, h):
    c.rect(x, y, w, h, (255, 236, 180))
    cx, cy = x + 20, y + 8
    c.rect(cx, cy, 130, 36, NAVY_LT)
    c.rect(cx + 30, cy + 10, 70, 16, (20, 20, 26))
    for i in range(5):
        c.rect(cx + 14 + i * 24, cy - 6, 7, 6, INK)
        c.rect(cx + 14 + i * 24, cy + 36, 7, 6, INK)


def icon_tower(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    tx, ty = x + 30, y + 6
    c.rect(tx, ty, 44, h - 6, (90, 95, 100))
    c.rect(tx, ty, 44, 8, RED)
    c.circle(tx + 90, y + 14, 8, ORANGE)
    c.circle(tx + 104, y + 28, 5, YELLOW)
    c.circle(tx + 78, y + 32, 4, ORANGE)


def icon_capitol(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    dx, dy = x + 20, y + 8
    c.rect(dx, dy + 26, 110, 20, PANEL)
    c.rect(dx, dy + 26, 110, 3, INK)
    c.circle(dx + 55, dy + 26, 20, (200, 200, 200))
    c.rect(dx + 10, dy + 42, 90, 4, INK)


def icon_boat(c, x, y, w, h):
    c.rect(x, y, w, h, SEA)
    hx, hy = x + 25, y + 18
    c.rect(hx, hy, 100, 14, (60, 45, 30))
    c.triangle(hx, hy, hx + 34, y - 2, hx + 34, hy, (90, 70, 50))
    c.rect(x, y + 40, w, 3, (255, 255, 255))


def icon_sun(c, x, y, w, h):
    c.rect(x, y, w, h, (255, 236, 180))
    cx, cy = x + w // 2, y + h // 2
    c.circle(cx, cy, 16, ORANGE)
    for a in range(8):
        ang = math.pi * a / 4
        x1 = cx + int(22 * math.cos(ang))
        y1 = cy + int(22 * math.sin(ang))
        x2 = cx + int(28 * math.cos(ang))
        y2 = cy + int(28 * math.sin(ang))
        c.rect(min(x1, x2), min(y1, y2), abs(x2 - x1) + 3, abs(y2 - y1) + 3, ORANGE)


def icon_tents(c, x, y, w, h):
    c.rect(x, y, w, h, (150, 170, 200))
    c.triangle(x + 10, y + h, x + 45, y + 8, x + 80, y + h, (240, 235, 220))
    c.triangle(x + 70, y + h, x + 105, y + 14, x + 140, y + h, (225, 218, 200))
    c.rect(x, y + h - 6, w, 6, SEA)


# ---------------------------------------------------------------- build
def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.rect(0, 0, W, 148, NAVY)
    c.rect(0, 148, W, 6, RED)
    title = "THE WORLD TODAY"
    tw = text_width(title, 8)
    draw_text(c, (W - tw) // 2, 30, title, 8, CREAM)
    sub = "THURSDAY 3 DECEMBER 2026  -  THE WORLD'S NEWS IN ONE PAGE"
    sw = text_width(sub, 2)
    draw_text(c, (W - sw) // 2, 112, sub, 2, (200, 205, 220))

    # ---- LEAD: Iran war / tanker mine (left, big)  170..538
    lx, ly, lw, lh = 24, 170, 596, 368
    px, py = panel(c, lx, ly, lw, lh, "IRAN WAR  -  LEAD STORY")
    icon_tanker(c, px, py, lw - 28, 140)
    hy = draw_para(c, px, py + 154, "TANKER HITS MINE IN STRAIT OF HORMUZ",
                   4, INK, lw - 28, leading=40)
    draw_para(c, px, hy + 8,
              "Oil tanker explodes and burns after striking a sea mine leaving the strait, Iran's navy says. US warplanes were overhead. Oil and shipping on edge.",
              2, BODY, lw - 28, leading=20)

    # ---- Right column: Kyiv (170..348) + Nepal (360..538)
    small_story(c, 644, 170, 356, 178, "RUSSIA-UKRAINE WAR",
                "STRIKE HITS KYIV SHOPPING CENTRE",
                "Four killed. Germany summons Russia's envoy.",
                icon_kyiv)
    small_story(c, 644, 360, 356, 178, "NEPAL",
                "4,000 FLOOD DEAD DECLARED",
                "August floods: nearly 4,000 missing now legally dead.",
                icon_nepal)

    # ---- Middle row 554..744: Nvidia / Riyadh / Epstein
    small_story(c, 24, 554, 320, 190, "TECH  -  WASHINGTON",
                "NVIDIA CHIEF FACES SENATE",
                "Huang testifies on AI chips reaching China.",
                icon_chip)
    small_story(c, 360, 554, 320, 190, "MIDDLE EAST",
                "MISSILE DEBRIS HITS RIYADH",
                "Four hurt as missile debris hits a tower.",
                icon_tower)
    small_story(c, 696, 554, 304, 190, "UNITED STATES",
                "SENATE PASSES EPSTEIN BILL",
                "Senate passes Epstein Files bill unanimously.",
                icon_capitol)

    # ---- Bottom row 760..948: Mauritania / record heat / Gaza
    small_story(c, 24, 760, 320, 188, "MIGRATION",
                "100+ FEARED DEAD AT SEA",
                "Migrant boat sinks off Mauritania.",
                icon_boat)
    small_story(c, 360, 760, 320, 188, "CLIMATE",
                "NOVEMBER HEAT SMASHES RECORD",
                "November: 2.05C above pre-industrial.",
                icon_sun)
    small_story(c, 696, 760, 304, 188, "GAZA",
                "WINTER STORMS FLOOD GAZA",
                "Storms flood thousands of tents in Gaza.",
                icon_tents)

    # ---- footer
    c.hline(24, 964, 976, INK, 2)
    foot = "SOURCES: REUTERS, AP, BBC, AL JAZEERA  -  THURSDAY 3 DECEMBER 2026"
    fw = text_width(foot, 2)
    draw_text(c, (W - fw) // 2, 978, foot, 2, GREY)

    return c.to_png()


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    data = build()
    path = os.path.join(out_dir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == '__main__':
    main()
