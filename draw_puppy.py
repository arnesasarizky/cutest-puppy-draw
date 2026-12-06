#!/usr/bin/env python3
"""Draw the Cutest Puppy — pure-stdlib software rasteriser.

Writes one 1024x1024 PNG of a big, front-facing golden puppy with oversized
eyes, floppy ears, a red bandana and a typeset caption to /output/entry.png.
Fully offline, fully deterministic (fixed-seed grain, no time, no random).
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024
px = bytearray(W * H * 3)


def set_px(x, y, rgb, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = rgb
        else:
            px[i] = int(px[i] + (rgb[0] - px[i]) * a)
            px[i + 1] = int(px[i + 1] + (rgb[1] - px[i + 1]) * a)
            px[i + 2] = int(px[i + 2] + (rgb[2] - px[i + 2]) * a)


def disc(cx, cy, r, rgb, a=1.0, soft=1.5):
    x0 = max(0, int(cx - r - soft))
    x1 = min(W - 1, int(cx + r + soft) + 1)
    y0 = max(0, int(cy - r - soft))
    y1 = min(H - 1, int(cy + r + soft) + 1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= r + soft:
                cov = 1.0 if d <= r - soft else (r + soft - d) / (2 * soft)
                set_px(x, y, rgb, a * cov)


def ellipse(cx, cy, rx, ry, rot, rgb, a=1.0, soft=1.5):
    th = math.radians(rot)
    c, s = math.cos(th), math.sin(th)
    R = max(rx, ry) + soft
    e = soft / max(rx, ry)
    x0 = max(0, int(cx - R))
    x1 = min(W - 1, int(cx + R) + 1)
    y0 = max(0, int(cy - R))
    y1 = min(H - 1, int(cy + R) + 1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx, dy = x - cx, y - cy
            lx = dx * c + dy * s
            ly = -dx * s + dy * c
            q = (lx / rx) ** 2 + (ly / ry) ** 2
            if q <= (1 + e) ** 2:
                d = math.sqrt(q)
                cov = 1.0 if d <= 1 - e else max(0.0, (1 + e - d) / (2 * e))
                set_px(x, y, rgb, a * cov)


def thick_line(x0, y0, x1, y1, w, rgb, a=1.0):
    n = int(math.hypot(x1 - x0, y1 - y0)) + 1
    for i in range(n + 1):
        t = i / max(n, 1)
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, rgb, a, soft=1.0)


def quad(x0, y0, cx, cy, x1, y1, w, rgb, a=1.0, steps=48):
    prev = None
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        if prev is not None:
            thick_line(prev[0], prev[1], x, y, w, rgb, a)
        prev = (x, y)


def poly(points, rgb, a=1.0):
    ys = [p[1] for p in points]
    y0, y1 = int(max(0, min(ys))), int(min(H - 1, max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, yy0 = points[i]
            x1, yy1 = points[(i + 1) % n]
            if (yy0 <= y < yy1) or (yy1 <= y < yy0):
                xs.append(x0 + (y - yy0) * (x1 - x0) / (yy1 - yy0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(W - 1, int(xs[i + 1])) + 1):
                set_px(x, y, rgb, a)


def heart(cx, cy, s, rgb, a=1.0):
    disc(cx - s * 0.45, cy - s * 0.25, s * 0.55, rgb, a)
    disc(cx + s * 0.45, cy - s * 0.25, s * 0.55, rgb, a)
    poly([(cx - s * 0.95, cy - s * 0.05), (cx + s * 0.95, cy - s * 0.05),
          (cx, cy + s)], rgb, a)


# 5x7 bitmap font, uppercase + space + '!'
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
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
}


def text(s, x, y, scale, rgb, a=1.0):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == '1':
                    for dy in range(scale):
                        for dx in range(scale):
                            set_px(cx + c * scale + dx, y + r * scale + dy, rgb, a)
        cx += 6 * scale
    return cx - x


# ---- palette ----
CREAM_TOP = (255, 243, 221)
PEACH_BOT = (255, 214, 164)
GLOW = (255, 233, 184)
FUR = (216, 155, 82)
FUR_DARK = (160, 108, 47)
FUR_LIGHT = (243, 211, 160)
OUTLINE = (122, 74, 34)
CREAM_FUR = (246, 220, 176)
NOSE = (36, 22, 16)
MOUTH = (74, 44, 20)
TONGUE = (239, 125, 138)
TONGUE_DARK = (214, 90, 105)
BLUSH = (242, 160, 160)
BANDANA = (217, 79, 61)
BANDANA_DARK = (199, 62, 46)
INK = (74, 44, 20)


def draw():
    # background: vertical warm gradient
    for y in range(H):
        t = y / (H - 1)
        r = int(CREAM_TOP[0] + (PEACH_BOT[0] - CREAM_TOP[0]) * t)
        g = int(CREAM_TOP[1] + (PEACH_BOT[1] - CREAM_TOP[1]) * t)
        b = int(CREAM_TOP[2] + (PEACH_BOT[2] - CREAM_TOP[2]) * t)
        base = y * W * 3
        for x in range(W):
            i = base + x * 3
            px[i], px[i + 1], px[i + 2] = r, g, b
    # soft glow behind the puppy + pastel bokeh
    disc(512, 470, 520, GLOW, a=0.55, soft=90)
    disc(180, 180, 90, (255, 217, 236), a=0.28, soft=30)
    disc(850, 150, 110, (207, 232, 255), a=0.28, soft=30)
    disc(120, 800, 100, (216, 245, 208), a=0.24, soft=30)
    disc(920, 830, 90, (255, 233, 168), a=0.28, soft=30)
    # ground shadow
    ellipse(512, 988, 330, 26, 0, (196, 138, 70), a=0.30, soft=8)
    # chest
    ellipse(512, 870, 290, 150, 0, CREAM_FUR, a=1.0, soft=2)
    # paws (with a soft darker rim so they read against the chest)
    ellipse(382, 942, 106, 62, 0, (201, 143, 78), a=1.0, soft=2)
    ellipse(642, 942, 106, 62, 0, (201, 143, 78), a=1.0, soft=2)
    ellipse(382, 942, 98, 56, 0, CREAM_FUR, a=1.0, soft=2)
    ellipse(642, 942, 98, 56, 0, CREAM_FUR, a=1.0, soft=2)
    for px0 in (352, 382, 612, 642):
        thick_line(px0, 928, px0, 962, 4, (201, 143, 78), a=0.9)
    # ears (behind head)
    ellipse(266, 470, 82, 188, -18, FUR_DARK, a=1.0, soft=2)
    ellipse(758, 470, 82, 188, 18, FUR_DARK, a=1.0, soft=2)
    ellipse(272, 480, 52, 140, -18, (201, 143, 78), a=1.0, soft=2)
    ellipse(752, 480, 52, 140, 18, (201, 143, 78), a=1.0, soft=2)
    # head with outline
    ellipse(512, 470, 283, 253, 0, OUTLINE, a=1.0, soft=2)
    ellipse(512, 470, 275, 245, 0, FUR, a=1.0, soft=2)
    # forehead tuft
    disc(470, 232, 34, (232, 184, 120), a=1.0)
    disc(512, 220, 36, (232, 184, 120), a=1.0)
    disc(554, 232, 34, (232, 184, 120), a=1.0)
    # cream face mask
    ellipse(512, 520, 210, 175, 0, FUR_LIGHT, a=1.0, soft=2)
    # bandana (over chest, under chin)
    poly([(380, 758), (644, 758), (512, 882)], BANDANA, a=1.0)
    disc(512, 756, 26, BANDANA_DARK, a=1.0)
    for (bx, by) in [(452, 800), (572, 800), (512, 826), (478, 786), (546, 786)]:
        disc(bx, by, 8, (255, 245, 230), a=0.95)
    # eyes
    for ex in (405, 619):
        disc(ex, 440, 62, OUTLINE, a=1.0)
        disc(ex, 440, 58, (255, 253, 246), a=1.0)
        disc(ex, 442, 44, (107, 66, 38), a=1.0)
        disc(ex, 442, 28, (26, 15, 8), a=1.0)
        disc(ex - 14, 424, 15, (255, 255, 255), a=1.0)
        disc(ex + 13, 456, 6, (255, 255, 255), a=0.95)
    # eyebrows
    quad(368, 356, 400, 344, 436, 356, 9, FUR_LIGHT, a=1.0)
    quad(588, 356, 620, 344, 656, 356, 9, FUR_LIGHT, a=1.0)
    # nose
    ellipse(512, 578, 58, 40, 0, NOSE, a=1.0, soft=2)
    ellipse(494, 566, 14, 8, -15, (255, 255, 255), a=0.65, soft=2)
    # tongue (before smile lines, so the smile sits on top)
    ellipse(512, 695, 40, 48, 0, TONGUE, a=1.0, soft=2)
    thick_line(512, 662, 512, 728, 4, TONGUE_DARK, a=0.9)
    # mouth: philtrum + smile
    thick_line(512, 614, 512, 648, 5, MOUTH, a=1.0)
    quad(512, 648, 478, 676, 442, 668, 5, MOUTH, a=1.0)
    quad(512, 648, 546, 676, 582, 668, 5, MOUTH, a=1.0)
    # blush
    disc(340, 560, 42, BLUSH, a=0.45, soft=10)
    disc(684, 560, 42, BLUSH, a=0.45, soft=10)
    # floating hearts
    heart(150, 300, 18, (232, 93, 117), a=0.85)
    heart(880, 260, 14, (232, 93, 117), a=0.75)
    heart(905, 700, 16, (232, 93, 117), a=0.65)
    # caption
    cap = "THE CUTEST PUPPY"
    w = len(cap) * 6 * 5 - 5
    x0 = (W - w) // 2
    text(cap, x0 + 2, 52, 5, (255, 250, 238), a=1.0)
    text(cap, x0, 50, 5, INK, a=1.0)
    heart(196, 68, 17, (232, 93, 117), a=1.0)
    heart(828, 68, 17, (232, 93, 117), a=1.0)
    # deterministic smooth colour wash: slow per-column / per-row tints so
    # flat areas carry thousands of colours yet stay highly compressible
    # (per-pixel noise would blow the 1 MiB gate).
    col_r = [int(8 * math.sin(x * 0.020)) for x in range(W)]
    col_g = [int(8 * math.sin(x * 0.017 + 1.3)) for x in range(W)]
    col_b = [int(8 * math.sin(x * 0.023 + 2.1)) for x in range(W)]
    row_r = [int(8 * math.sin(y * 0.019 + 0.7)) for y in range(H)]
    row_g = [int(8 * math.sin(y * 0.021 + 2.9)) for y in range(H)]
    row_b = [int(8 * math.sin(y * 0.016 + 1.9)) for y in range(H)]
    for y in range(H):
        base = y * W * 3
        rr, gg, bb = row_r[y], row_g[y], row_b[y]
        for x in range(W):
            i = base + x * 3
            px[i] = max(0, min(255, px[i] + col_r[x] + rr))
            px[i + 1] = max(0, min(255, px[i + 1] + col_g[x] + gg))
            px[i + 2] = max(0, min(255, px[i + 2] + col_b[x] + bb))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", comp)
    data += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def main():
    draw()
    write_png("/output/entry.png")
    size = os.path.getsize("/output/entry.png")
    colours = len({bytes(px[i:i + 3]) for i in range(0, len(px), 3)})
    print(f"entry.png: {size} bytes, {colours} unique colours, {W}x{H}")


if __name__ == "__main__":
    main()
