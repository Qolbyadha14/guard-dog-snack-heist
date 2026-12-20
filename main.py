#!/usr/bin/env python3
"""Dumbwaiter Express -- wordless 1024x1024 PNG, pure stdlib, deterministic.

A proud golden guard dog works the kitchen dumbwaiter rope, lowering a
car heaped with looted snacks while a cheek-stuffed squirrel rides on
top waving. No words anywhere in the frame.
"""
import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    r = max(rx, ry)
    cosr, sinr = math.cos(rot), math.sin(rot)
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cosr + dy * sinr) / rx
            v = (-dx * sinr + dy * cosr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(pts, c):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                put(x, y, c)


def line(x1, y1, x2, y2, w, c):
    n = int(max(abs(x2 - x1), abs(y2 - y1)) * S) + 1
    for i in range(n + 1):
        t = i / n
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, r, a0, a1, w, c):
    n = max(8, int(abs(a1 - a0) * r * S / 4))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, c)


# palette
CREAM = (250, 238, 214)
TILE = (196, 224, 216)
TILE2 = (178, 210, 202)
FLOOR = (176, 124, 78)
FLOOR2 = (158, 108, 64)
WOOD = (122, 78, 44)
WOOD2 = (96, 58, 32)
SHAFT = (38, 62, 66)
SHAFT2 = (28, 46, 50)
BRASS = (212, 160, 52)
ROPE = (150, 112, 66)
DOG = (232, 170, 84)
DOG2 = (214, 146, 62)
DOG3 = (246, 205, 140)
EAR = (190, 118, 48)
RED = (204, 48, 52)
DARK = (52, 36, 28)
PINK = (242, 140, 150)
SQ = (166, 104, 62)
SQ2 = (140, 82, 44)
SQ3 = (236, 204, 168)
COOKIE = (216, 154, 84)
CHIP = (96, 54, 30)
CAKE = (246, 214, 226)
CAKE2 = (232, 120, 150)
WHITE = (255, 252, 246)
TEAL = (44, 128, 128)


def background():
    rect(0, 0, 1024, 1024, CREAM)
    # tile backsplash band
    rect(0, 560, 1024, 800, TILE)
    for x in range(0, 1024, 86):
        rect(x, 560, x + 4, 800, TILE2)
    for y in range(560, 800, 60):
        rect(0, y, 1024, y + 4, TILE2)
    # floor
    rect(0, 800, 1024, 1024, FLOOR)
    for x in range(-200, 1200, 170):
        line(x, 1024, x + 120, 800, 5, FLOOR2)
    rect(0, 796, 1024, 806, WOOD2)
    # hanging lamp right
    line(880, 0, 880, 92, 6, DARK)
    poly([(824, 150), (936, 150), (902, 92), (858, 92)], TEAL)
    circle(880, 158, 17, (255, 224, 130))
    # counter right, empty tipped cookie jar + crumbs
    rect(640, 640, 1024, 668, WOOD)
    rect(660, 668, 700, 800, WOOD2)
    rect(960, 668, 1000, 800, WOOD2)
    ellipse(958, 606, 54, 36, (210, 230, 232))
    arc(958, 606, 54, math.pi * 0.95, math.pi * 1.95, 7, (150, 190, 196))
    circle(896, 624, 14, RED)          # jar lid rolled away
    for cx, cy, r in [(820, 650, 6), (780, 656, 5), (735, 648, 6),
                      (700, 658, 4), (655, 650, 5)]:
        circle(cx, cy, r, COOKIE)


def dumbwaiter():
    # shaft opening in the wall, left
    rect(84, 96, 452, 828, WOOD2)
    rect(104, 116, 432, 808, SHAFT)
    rect(104, 116, 150, 808, SHAFT2)
    rect(386, 116, 432, 808, SHAFT2)
    # guide rails
    rect(128, 116, 138, 808, WOOD)
    rect(398, 116, 408, 808, WOOD)
    # pulley wheel at top
    circle(268, 168, 46, BRASS)
    circle(268, 168, 34, SHAFT)
    for a in range(0, 360, 60):
        r = math.radians(a)
        line(268, 168, 268 + 40 * math.cos(r), 168 + 40 * math.sin(r), 9, BRASS)
    circle(268, 168, 11, WOOD2)
    # rope: car up over pulley, then diagonally out to the dog's paw
    line(268, 470, 268, 168, 7, ROPE)
    line(268, 140, 548, 560, 7, ROPE)
    # descending motion ticks
    for x, y in [(168, 300), (368, 300), (168, 380), (368, 380)]:
        line(x, y, x, y + 44, 8, (120, 170, 170))
        poly([(x - 13, y + 44), (x + 13, y + 44), (x, y + 70)], (120, 170, 170))
    # the car: platform + rails, heaped with loot
    rect(140, 640, 396, 668, WOOD)
    rect(140, 640, 396, 650, WOOD2)
    for x in range(152, 392, 34):
        rect(x, 560, x + 8, 640, BRASS)
    rect(140, 552, 396, 564, BRASS)
    # loot heap: cake, cookies, baguette, pretzel
    rect(196, 520, 330, 642, CAKE)
    rect(196, 520, 330, 552, CAKE2)
    rect(196, 584, 330, 600, CAKE2)
    for cx in (214, 248, 282, 314):
        circle(cx, 552, 13, CAKE2)
    for cx in (222, 263, 304):
        circle(cx, 508, 15, RED)
        line(cx, 496, cx + 8, 478, 5, (70, 130, 70))
    for cx, cy, r in [(176, 596, 34), (356, 600, 36), (330, 540, 30),
                      (196, 540, 28), (268, 470, 40)]:
        circle(cx, cy, r, COOKIE)
        for dx, dy in [(-12, -8), (10, -14), (2, 10), (16, 6), (-16, 8)]:
            circle(cx + dx * r / 34, cy + dy * r / 34, 5, CHIP)
    ellipse(150, 500, 66, 20, (226, 178, 104), rot=-0.7)   # baguette
    for t in (-30, 0, 30):
        line(150 + t * 0.76 - 8, 500 - t * 0.64 - 8,
             150 + t * 0.76 + 8, 500 - t * 0.64 + 8, 6, (196, 140, 74))
    arc(372, 500, 30, 0, math.pi * 2, 15, (206, 140, 72))  # pretzel
    line(348, 522, 396, 478, 14, (206, 140, 72))
    line(348, 478, 396, 522, 14, (196, 128, 62))
    # crumbs falling below the car
    for cx, cy, r in [(200, 700, 6), (268, 736, 5), (340, 706, 6),
                      (236, 772, 4), (312, 780, 5)]:
        circle(cx, cy, r, COOKIE)


def squirrel():
    # riding on top of the heap, waving, cheeks stuffed
    ellipse(322, 372, 44, 96, SQ2, rot=0.35)       # huge curled tail
    ellipse(330, 356, 26, 66, SQ, rot=0.35)
    arc(322, 300, 34, math.pi * 1.1, math.pi * 2.1, 22, SQ2)
    ellipse(238, 428, 46, 52, SQ)                    # body
    ellipse(238, 444, 30, 36, SQ3)                   # belly
    circle(232, 362, 42, SQ)                         # head
    poly([(204, 336), (196, 292), (226, 322)], SQ2)  # ears + tufts
    poly([(256, 330), (268, 288), (274, 326)], SQ2)
    circle(198, 402, 24, SQ3)                        # stuffed cheeks
    circle(266, 402, 24, SQ3)
    ellipse(232, 398, 22, 16, SQ3)                   # muzzle
    circle(232, 388, 7, PINK)                        # nose
    rect(224, 404, 240, 422, WHITE)                  # buck tooth
    line(232, 404, 232, 422, 3, DARK)
    arc(214, 360, 11, math.pi * 1.05, math.pi * 1.95, 6, DARK)  # happy eye
    circle(254, 356, 7, DARK)                        # wink dot
    arc(232, 410, 16, math.pi * 0.15, math.pi * 0.85, 5, DARK)  # grin
    # waving arm up
    line(272, 420, 326, 356, 20, SQ)
    circle(330, 350, 15, SQ)
    for dx, dy in [(-14, -16), (0, -20), (14, -14)]:
        line(330, 350, 330 + dx, 350 + dy, 7, SQ)
    # other paw clutching a cookie
    line(206, 440, 176, 486, 18, SQ)
    circle(168, 498, 24, COOKIE)
    for dx, dy in [(-8, -6), (8, -10), (0, 8)]:
        circle(168 + dx, 498 + dy, 4, CHIP)
    ellipse(214, 482, 26, 13, SQ2)                   # feet
    ellipse(272, 482, 26, 13, SQ2)


def dog():
    # tail wagging hard, motion arcs
    ellipse(872, 700, 96, 34, DOG2, rot=-0.65)
    for r in (132, 166):
        arc(806, 786, r, math.radians(-52), math.radians(-24), 8, (196, 140, 84))
    # body standing proud, chest out
    ellipse(712, 668, 128, 168, DOG)
    ellipse(676, 700, 84, 128, DOG3)
    ellipse(648, 842, 58, 30, DOG2)                  # feet
    ellipse(792, 842, 58, 30, DOG2)
    rect(620, 760, 676, 850, DOG)
    rect(764, 760, 820, 850, DOG)
    # arm pulling the rope down, paw clear of the ear
    line(640, 620, 548, 560, 44, DOG)
    circle(548, 560, 31, DOG3)
    for dx in (-16, 0, 16):
        line(548 + dx, 540, 548 + dx, 518, 8, DOG2)
    # other arm raised, open paw presenting the lift
    line(800, 610, 884, 528, 44, DOG)
    circle(892, 520, 32, DOG3)
    for dx, dy in [(-24, -26), (-8, -34), (10, -34), (26, -24)]:
        line(892, 520, 892 + dx, 520 + dy, 13, DOG3)
        circle(892 + dx, 520 + dy, 9, DOG3)
    # head, eyes squeezed shut with pride, tongue out
    ellipse(700, 402, 118, 104, DOG)
    ellipse(596, 420, 40, 92, EAR, rot=0.25)          # floppy ears
    ellipse(806, 414, 40, 92, EAR, rot=-0.25)
    ellipse(700, 452, 72, 54, DOG3)                  # muzzle
    ellipse(700, 424, 26, 18, DARK)                   # nose
    arc(700, 452, 44, math.pi * 0.1, math.pi * 0.9, 8, DARK)   # grin
    ellipse(700, 506, 30, 40, PINK)                   # tongue
    line(700, 478, 700, 532, 5, (214, 104, 118))
    arc(646, 392, 24, math.pi * 1.08, math.pi * 1.92, 10, DARK)  # shut eyes
    arc(756, 392, 24, math.pi * 1.08, math.pi * 1.92, 10, DARK)
    arc(646, 352, 26, math.pi * 1.15, math.pi * 1.85, 9, EAR)    # brows
    arc(756, 352, 26, math.pi * 1.15, math.pi * 1.85, 9, EAR)
    circle(618, 448, 20, (244, 176, 150))             # blush
    circle(784, 448, 20, (244, 176, 150))
    # guard collar + blank tag + red bowtie
    arc(700, 492, 96, math.pi * 0.12, math.pi * 0.88, 26, RED)
    circle(700, 592, 24, BRASS)
    circle(700, 592, 24, BRASS)
    arc(700, 592, 17, 0, math.pi * 2, 5, (168, 120, 32))
    poly([(700, 548), (652, 524), (652, 572)], RED)
    poly([(700, 548), (748, 524), (748, 572)], RED)
    circle(700, 548, 13, (168, 32, 40))


def render():
    background()
    dumbwaiter()
    squirrel()
    dog()


def write_png(path):
    out = bytearray()
    for y in range(1024):
        out.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += px[i]; g += px[i + 1]; b += px[i + 2]
            n = S * S
            out += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(out), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        size = write_png(path)
    except OSError:
        path = "entry.png"
        size = write_png(path)
    assert 0 < size <= 1024 * 1024, size
    print(path, size)


if __name__ == "__main__":
    main()
