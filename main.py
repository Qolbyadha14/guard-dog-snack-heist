#!/usr/bin/env python3
"""Wordless sight gag: a proud guard dog pushes a wheelbarrow heaped
with snacks while a cheek-stuffed squirrel rides on top of the loot.
Deterministic, standard library only. Writes /output/entry.png
(1024x1024) when /output exists, else ./entry.png.
"""
import math
import os
import struct
import zlib

SS = 2                 # supersample factor
W = H = 1024
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)


def put(x, y, rgb):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = rgb


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * SS), int(y1 * SS)):
        base = y * SW * 3
        for x in range(int(x0 * SS), int(x1 * SS)):
            i = base + x * 3
            buf[i], buf[i + 1], buf[i + 2] = rgb


def ellipse(cx, cy, rx, ry, rgb, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = max(rx, ry) + 2
    for yy in range(int((cy - ext) * SS), int((cy + ext) * SS)):
        y = yy / SS - cy
        for xx in range(int((cx - ext) * SS), int((cx + ext) * SS)):
            x = xx / SS - cx
            u = (x * cr + y * sr) / rx
            v = (-x * sr + y * cr) / ry
            if u * u + v * v <= 1.0:
                put(xx, yy, rgb)


def ring(cx, cy, rx, ry, width, rgb, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = max(rx, ry) + width + 2
    for yy in range(int((cy - ext) * SS), int((cy + ext) * SS)):
        y = yy / SS - cy
        for xx in range(int((cx - ext) * SS), int((cx + ext) * SS)):
            x = xx / SS - cx
            u = (x * cr + y * sr) / rx
            v = (-x * sr + y * cr) / ry
            d = math.sqrt(u * u + v * v)
            if abs(d - 1.0) * min(rx, ry) <= width / 2:
                put(xx, yy, rgb)


def poly(points, rgb):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    n = len(points)
    for yy in range(int(min(ys) * SS), int(max(ys) * SS)):
        y = yy / SS
        nodes = []
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for xx in range(int(nodes[i] * SS), int(nodes[i + 1] * SS)):
                put(xx, yy, rgb)


def line(x0, y0, x1, y1, width, rgb):
    ext = width / 2 + 2
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(int((min(y0, y1) - ext) * SS),
                    int((max(y0, y1) + ext) * SS)):
        y = yy / SS
        for xx in range(int((min(x0, x1) - ext) * SS),
                        int((max(x0, x1) + ext) * SS)):
            x = xx / SS
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            px, py = x0 + t * dx, y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= (width / 2) ** 2:
                put(xx, yy, rgb)


def arc(cx, cy, r, a0, a1, width, rgb, squash=1.0):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * squash * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, rgb)
        prev = p


# palette
WALL = (250, 231, 196)
WALL2 = (244, 214, 168)
FLOOR = (176, 116, 72)
FLOOR2 = (158, 100, 60)
CABINET = (96, 140, 150)
CABINET_D = (72, 112, 122)
COUNTER = (120, 78, 48)
GOLD = (238, 178, 84)
GOLD_D = (205, 138, 52)
CREAM = (255, 240, 210)
BROWN = (110, 68, 34)
DARK = (52, 36, 24)
PINK = (244, 130, 140)
RED = (204, 62, 58)
TEAL = (38, 150, 150)
TEAL_D = (26, 112, 116)
COOKIE = (216, 154, 84)
CHIP = (92, 54, 28)
SQUIR = (150, 104, 72)
SQUIR_D = (116, 76, 48)
WHITE = (255, 252, 246)
GREY = (150, 150, 156)


def kitchen():
    rect(0, 0, W, 760, WALL)
    for x in range(0, W, 128):                      # tile seams
        rect(x, 0, x + 3, 560, WALL2)
    for y in range(0, 560, 128):
        rect(0, y, W, y + 3, WALL2)
    rect(0, 760, W, H, FLOOR)                       # floor
    for i in range(9):
        line(-80 + i * 150, H, 260 + i * 150, 760, 4, FLOOR2)
    rect(0, 752, W, 766, FLOOR2)
    # cabinets + counter along the back, kept simple
    rect(36, 470, 560, 756, CABINET)
    for x in (150, 290, 430):
        rect(x, 486, x + 6, 740, CABINET_D)
    rect(20, 438, 586, 476, COUNTER)
    rect(60, 120, 300, 330, CABINET)                # wall cupboard
    rect(72, 132, 288, 318, CABINET_D)
    rect(84, 144, 276, 306, CABINET)
    ellipse(180, 225, 16, 16, GOLD)
    # abandoned jar lid on the counter: the jar itself is empty now
    ellipse(120, 430, 40, 13, RED)
    ellipse(120, 422, 14, 9, (170, 44, 42))
    for cx, cy in ((540, 452), (566, 462), (516, 466), (590, 448)):
        ellipse(cx, cy, 7, 5, COOKIE)
    # hanging lamp
    line(820, 0, 820, 92, 6, DARK)
    poly([(752, 168), (888, 168), (848, 92), (792, 92)], RED)
    ellipse(820, 178, 26, 14, (255, 226, 140))


def cookie(cx, cy, r, rot=0.0):
    ellipse(cx, cy, r, r * 0.92, COOKIE, rot=rot)
    ring(cx, cy, r, r * 0.92, 5, (188, 122, 60), rot=rot)
    for dx, dy in ((-0.4, -0.3), (0.25, -0.45), (0.45, 0.2),
                   (-0.15, 0.35), (0.05, -0.05)):
        ellipse(cx + dx * r, cy + dy * r, r * 0.16, r * 0.16, CHIP)


def loot():
    # snack mound heaped in the barrow: exactly twelve cookies on show
    spots = [(520, 560, 52), (600, 540, 58), (682, 556, 54),
             (756, 536, 50), (556, 492, 50), (640, 478, 56),
             (722, 490, 50), (792, 496, 44), (596, 428, 46),
             (676, 420, 48), (748, 434, 42), (640, 372, 44)]
    # baguette poking out of the heap
    ellipse(806, 420, 96, 30, (232, 176, 96), rot=-0.62)
    for t in (-0.55, -0.2, 0.15, 0.5):
        ellipse(806 + t * 150, 420 - t * 104, 16, 8, (250, 214, 150),
                rot=-0.62)
    # pretzel
    ring(492, 470, 42, 38, 17, (196, 124, 58))
    line(462, 446, 522, 496, 15, (196, 124, 58))
    line(522, 446, 462, 496, 15, (180, 110, 50))
    for cx, cy, r in spots:
        cookie(cx, cy, r)
    # a cake slice crowning the pile, clear of the squirrel
    poly([(496, 356), (604, 356), (604, 418), (496, 418)], (250, 214, 226))
    poly([(496, 356), (604, 356), (604, 378), (496, 378)], WHITE)
    ellipse(550, 342, 20, 20, RED)
    arc(550, 326, 16, -1.9, -0.4, 6, (70, 140, 70))


def barrow():
    # handles reaching back to the dog's paws
    line(470, 640, 352, 596, 17, BROWN)
    line(486, 690, 366, 660, 17, BROWN)
    # tray
    poly([(452, 566), (884, 566), (812, 742), (520, 742)], TEAL)
    poly([(452, 566), (884, 566), (862, 622), (476, 622)], TEAL_D)
    rect(444, 548, 892, 572, TEAL_D)
    # legs and the one proud wheel
    line(560, 742, 548, 836, 16, GREY)
    line(612, 742, 626, 836, 16, GREY)
    line(780, 742, 842, 822, 15, GREY)
    ellipse(862, 838, 62, 62, DARK)
    ellipse(862, 838, 40, 40, GREY)
    ellipse(862, 838, 15, 15, RED)
    for a in range(6):
        ang = a * math.pi / 3
        line(862, 838, 862 + 38 * math.cos(ang), 838 + 38 * math.sin(ang),
             8, DARK)
    # crumb trail behind the wheel
    for cx, cy, r in ((760, 912, 9), (692, 926, 7), (620, 914, 8),
                      (548, 928, 6), (930, 906, 7)):
        ellipse(cx, cy, r, r * 0.7, COOKIE)


def squirrel():
    # riding on top of the heap, cheeks stuffed, waving the dog on
    arc(742, 330, 92, -2.6, 0.6, 52, SQUIR_D)       # huge curled tail
    arc(742, 330, 92, -2.6, 0.6, 30, SQUIR)
    ellipse(664, 402, 58, 66, SQUIR)                # body
    ellipse(664, 428, 36, 44, CREAM)                # belly
    ellipse(620, 470, 34, 16, SQUIR_D, rot=0.4)     # feet in the loot
    ellipse(712, 470, 34, 16, SQUIR_D, rot=-0.4)
    line(706, 386, 772, 316, 26, SQUIR)             # waving arm
    ellipse(778, 308, 20, 20, SQUIR)
    for dx in (-14, 0, 14):                          # fingers
        line(778 + dx, 300, 778 + dx * 1.6, 272, 9, SQUIR)
    line(624, 392, 566, 440, 26, SQUIR)             # arm hugging a cookie
    cookie(548, 452, 40)
    ellipse(664, 308, 62, 58, SQUIR)                # head
    poly([(618, 268), (606, 208), (646, 246)], SQUIR)   # ears + tufts
    poly([(710, 268), (722, 208), (682, 246)], SQUIR)
    line(612, 214, 600, 184, 8, SQUIR_D)
    line(716, 214, 728, 184, 8, SQUIR_D)
    ellipse(616, 338, 34, 30, (196, 150, 104))       # stuffed cheeks
    ellipse(712, 338, 34, 30, (196, 150, 104))
    ellipse(664, 346, 30, 24, CREAM)                # muzzle
    ellipse(664, 332, 11, 8, DARK)                  # nose
    arc(664, 338, 22, 0.25, math.pi - 0.25, 7, DARK, squash=0.8)
    poly([(652, 362), (676, 362), (664, 386)], WHITE)   # buck tooth
    ellipse(632, 300, 10, 13, DARK)                 # one bright eye
    ellipse(636, 295, 4, 5, WHITE)
    arc(700, 302, 13, math.pi * 1.08, math.pi * 1.92, 8, DARK)  # wink
    arc(628, 276, 15, math.pi * 1.1, math.pi * 1.8, 7, SQUIR_D)
    arc(702, 276, 15, math.pi * 1.2, math.pi * 1.9, 7, SQUIR_D)


def dog():
    # big golden guard dog, upright and beaming, pushing the barrow
    arc(120, 560, 78, 2.4, 4.4, 34, GOLD_D)         # wagging tail
    for r in (104, 132):                             # wag motion arcs
        arc(150, 540, r, 2.7, 4.1, 9, (214, 170, 110))
    ellipse(268, 640, 118, 168, GOLD, rot=0.22)     # body leaning in
    ellipse(300, 676, 74, 122, CREAM, rot=0.22)     # belly
    # hind legs mid-stride, big paws
    line(238, 772, 196, 884, 52, GOLD)
    ellipse(188, 900, 52, 24, GOLD)
    line(330, 782, 392, 872, 52, GOLD_D)
    ellipse(406, 886, 52, 24, GOLD_D)
    for px in (168, 196, 224):
        line(px, 884, px, 906, 6, GOLD_D)
    # front legs stretched to the barrow handles
    line(330, 560, 452, 612, 46, GOLD)
    ellipse(458, 616, 34, 26, GOLD, rot=0.5)
    line(318, 630, 448, 682, 46, GOLD_D)
    ellipse(454, 686, 34, 26, GOLD_D, rot=0.5)
    # head: huge, eyes squeezed shut with pride, tongue out
    ellipse(196, 420, 66, 128, GOLD_D, rot=0.35)     # floppy ears
    ellipse(372, 404, 60, 118, GOLD_D, rot=-0.3)
    ellipse(284, 392, 128, 116, GOLD)
    ellipse(330, 452, 84, 58, CREAM)                # muzzle
    ellipse(398, 428, 30, 23, DARK)                 # nose
    ellipse(388, 420, 10, 7, (120, 100, 92))
    arc(330, 452, 52, 0.15, math.pi - 0.5, 10, DARK, squash=0.75)
    ellipse(336, 512, 30, 44, PINK)                 # tongue lolling
    line(336, 482, 336, 540, 6, (222, 102, 116))
    arc(238, 372, 30, math.pi * 1.05, math.pi * 1.95, 12, DARK)
    arc(332, 360, 30, math.pi * 1.05, math.pi * 1.95, 12, DARK)
    arc(238, 330, 34, math.pi * 1.15, math.pi * 1.85, 10, GOLD_D)
    arc(332, 318, 34, math.pi * 1.15, math.pi * 1.85, 10, GOLD_D)
    ellipse(196, 452, 30, 20, (246, 170, 130))       # blush
    # guard collar with a blank round tag (wordless)
    arc(284, 470, 104, 0.35, math.pi - 0.35, 30, RED, squash=0.72)
    ellipse(330, 548, 24, 24, (244, 196, 64))
    ring(330, 548, 24, 24, 6, (204, 152, 40))
    ellipse(330, 548, 8, 8, (204, 152, 40))
    # barrow handles gripped in both paws, drawn over the arms
    line(392, 590, 470, 622, 15, BROWN)
    line(386, 664, 466, 692, 15, BROWN)
    ellipse(458, 616, 30, 23, GOLD, rot=0.5)
    ellipse(454, 686, 30, 23, GOLD_D, rot=0.5)
    # effort / pride sparkles
    for cx, cy in ((128, 250), (452, 268), (96, 372)):
        line(cx - 22, cy, cx + 22, cy, 9, (244, 196, 64))
        line(cx, cy - 22, cx, cy + 22, 9, (244, 196, 64))


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            o = (y * W + x) * 3
            n = SS * SS
            out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    kitchen()
    loot()
    barrow()
    squirrel()
    dog()
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, downsample())
    print(f"wrote {path} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
