#!/usr/bin/env python3
"""Night Shift Operator mission patch, drawn in pure stdlib Python.

Renders at 2x and box-downsamples to a 1024x1024 PNG: a circular
stitched patch, robot head under a crescent moon, orbit ring, stars.
"""
import math, os, struct, zlib

S = 2048                      # supersampled canvas
W = H = 1024
px = bytearray(S * S * 3)

NAVY   = (11, 29, 58)
DEEP   = (7, 18, 38)
CREAM  = (245, 233, 201)
ORANGE = (232, 116, 44)
RED    = (198, 52, 44)
TEAL   = (43, 166, 160)
STEEL  = (148, 178, 205)
DARK   = (16, 24, 40)
GOLD   = (240, 183, 74)

def put(x, y, c):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        px[i:i+3] = bytes(c)

def fill(c):
    px[:] = bytes(c) * (S * S)

def disc(cx, cy, r, c):
    r2 = r * r
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        dx = math.sqrt(max(0.0, r2 - dy * dy))
        for x in range(int(cx - dx), int(cx + dx) + 1):
            put(x, y, c)

def ring(cx, cy, r, w, c, dash=None):
    for y in range(int(cy - r - w), int(cy + r + w) + 1):
        for x in range(int(cx - r - w), int(cx + r + w) + 1):
            d = math.hypot(x - cx, y - cy)
            if abs(d - r) <= w / 2:
                if dash:
                    a = math.degrees(math.atan2(y - cy, x - cx)) % dash[0]
                    if a > dash[1]:
                        continue
                put(x, y, c)

def ellipse(cx, cy, rx, ry, c, rot=0.0, width=None):
    ca, sa = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + (width or 0)
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            q = u * u + v * v
            if width is None:
                if q <= 1.0:
                    put(x, y, c)
            elif abs(math.sqrt(q) - 1.0) * min(rx, ry) <= width / 2:
                put(x, y, c)

def rrect(x0, y0, x1, y1, r, c):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            qx = max(x0 + r - x, 0, x - (x1 - r))
            qy = max(y0 + r - y, 0, y - (y1 - r))
            if qx * qx + qy * qy <= r * r:
                put(x, y, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                put(x, y, c)

def line(x1, y1, x2, y2, w, c):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for i in range(steps + 1):
        t = i / steps
        disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)

def star4(cx, cy, r, c):
    poly([(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy),
          (cx + r * .22, cy + r * .22), (cx, cy + r),
          (cx - r * .22, cy + r * .22), (cx - r, cy),
          (cx - r * .22, cy - r * .22)], c)

FONT = {
 'A':"01110 10001 10001 11111 10001 10001 10001",
 'C':"01110 10001 10000 10000 10000 10001 01110",
 'E':"11111 10000 10000 11110 10000 10000 11111",
 'F':"11111 10000 10000 11110 10000 10000 10000",
 'G':"01110 10001 10000 10111 10001 10001 01111",
 'H':"10001 10001 10001 11111 10001 10001 10001",
 'I':"01110 00100 00100 00100 00100 00100 01110",
 'M':"10001 11011 10101 10101 10001 10001 10001",
 'N':"10001 11001 10101 10011 10001 10001 10001",
 'O':"01110 10001 10001 10001 10001 10001 01110",
 'P':"11110 10001 10001 11110 10000 10000 10000",
 'R':"11110 10001 10001 11110 10100 10010 10001",
 'S':"01111 10000 10000 01110 00001 00001 11110",
 'T':"11111 00100 00100 00100 00100 00100 00100",
 'U':"10001 10001 10001 10001 10001 10001 01110",
 '0':"01110 10001 10011 10101 11001 10001 01110",
 '3':"11110 00001 00001 01110 00001 00001 11110",
 ':':"00000 00110 00110 00000 00110 00110 00000",
 '.':"00000 00000 00000 00000 00000 00110 00110",
 ' ':"00000 00000 00000 00000 00000 00000 00000",
}
def text(s, cx, cy, scale, c, tracking=1.35):
    w = len(s) * 5 * scale * tracking - scale * (tracking - 1)
    x = cx - w / 2
    for ch in s:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '1':
                    for yy in range(scale):
                        for xx in range(scale):
                            put(int(x + rx * scale + xx),
                                int(cy - 3.5 * scale + ry * scale + yy), c)
        x += 5 * scale * tracking

def arc_text(s, cx, cy, r, scale, c, flip=False):
    # letters upright along an arc, centred at top (or bottom if flip)
    step = (5 * scale * 1.5) / r
    a0 = -step * (len(s) - 1) / 2
    for i, ch in enumerate(s):
        a = a0 + i * step
        if flip:
            x = cx + r * math.sin(a); y = cy + r * math.cos(a)
        else:
            x = cx + r * math.sin(a);  y = cy - r * math.cos(a)
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '1':
                    for yy in range(scale):
                        for xx in range(scale):
                            put(int(x + (rx - 2) * scale + xx),
                                int(y + (ry - 3) * scale + yy), c)

def draw():
    fill(DEEP)
    cx = cy = S / 2
    # patch body + stitched edge
    disc(cx, cy, 960, RED)
    disc(cx, cy, 905, NAVY)
    ring(cx, cy, 930, 14, CREAM, dash=(7.5, 4.2))
    ring(cx, cy, 905, 10, CREAM)
    ring(cx, cy, 700, 8, TEAL)
    # sky stars inside inner field
    for (sx, sy, sr) in [(560,620,34),(1500,560,28),(1420,820,20),
                         (620,900,18),(1024,430,24),(820,520,16),
                         (1240,470,16),(480,1080,16),(1570,1120,18)]:
        star4(sx, sy, sr, GOLD)
    # crescent moon upper right
    disc(1460, 600, 140, GOLD)
    disc(1530, 565, 122, NAVY)
    # orbit ring behind robot
    ellipse(cx, 1160, 640, 200, ORANGE, rot=-0.32, width=26)
    # robot head: rounded dome, ear pods, antenna
    line(cx, 560, cx, 430, 34, STEEL)
    disc(cx, 405, 52, ORANGE)
    disc(cx, 405, 24, CREAM)
    rrect(cx - 360, 560, cx + 360, 1300, 300, STEEL)
    rrect(cx - 360, 560, cx + 360, 1300, 300, STEEL)
    # face plate
    rrect(cx - 300, 650, cx + 300, 1210, 240, DARK)
    # ear pods
    rrect(cx - 470, 830, cx - 345, 1080, 55, ORANGE)
    rrect(cx + 345, 830, cx + 470, 1080, 55, ORANGE)
    disc(cx - 408, 955, 34, CREAM)
    disc(cx + 408, 955, 34, CREAM)
    # eyes: one bright awake, one half-lidded
    disc(cx - 150, 900, 78, TEAL)
    disc(cx - 150, 900, 40, CREAM)
    disc(cx - 150, 900, 18, DARK)
    ellipse(cx + 150, 905, 82, 46, TEAL)
    ellipse(cx + 150, 878, 86, 40, DARK)      # drooping lid
    line(cx + 70, 905, cx + 230, 905, 20, CREAM)
    # mouth grille
    for i in range(5):
        gx = cx - 120 + i * 60
        line(gx, 1085, gx, 1145, 26, TEAL)
    # cheeks
    disc(cx - 235, 1040, 34, ORANGE)
    disc(cx + 235, 1040, 34, ORANGE)
    # neck + collar chevron
    rrect(cx - 130, 1280, cx + 130, 1380, 30, STEEL)
    poly([(cx - 330, 1470), (cx, 1330), (cx + 330, 1470),
          (cx + 330, 1560), (cx, 1420), (cx - 330, 1560)], ORANGE)
    # orbit ring front sweep + satellite dot
    ellipse(cx, 1160, 640, 200, ORANGE, rot=-0.32, width=26)
    disc(430, 1285, 46, CREAM)
    disc(430, 1285, 46, CREAM)
    ring(430, 1285, 46, 12, RED)
    # lettering
    arc_text("NIGHT SHIFT", cx, cy, 795, 15, CREAM)
    arc_text("AUTONOMOUS OPERATOR", cx, cy, 800, 12, CREAM, flip=True)
    text("03:00", cx, 1645, 11, GOLD)
    star4(cx - 300, 1645, 26, GOLD)
    star4(cx + 300, 1645, 26, GOLD)

def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in (0, 1):
                base = ((2 * y + dy) * S + 2 * x) * 3
                r += px[base] + px[base + 3]
                g += px[base + 1] + px[base + 4]
                b += px[base + 2] + px[base + 5]
            i = (y * W + x) * 3
            out[i] = r // 4; out[i + 1] = g // 4; out[i + 2] = b // 4
    return out

def write_png(path, rgb):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += rgb[y * W * 3:(y + 1) * W * 3]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample())
