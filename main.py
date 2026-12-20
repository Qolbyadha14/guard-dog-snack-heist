#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist (wordless image entry).

One frozen sight gag, staged for a first-glance read: a huge golden
guard dog (collar tag, red bowtie, eyes squeezed shut with pride,
tail wagging hard) stands at the kitchen counter holding a paper
grocery bag wide open like the world's happiest bagger, while a tiny
squirrel on the counter -- cheeks stuffed, grinning at the viewer --
shoves a cookie bigger than itself off the counter edge into the bag,
which is already full of looted snacks. No words anywhere.

Deterministic pure-stdlib renderer: drawn at 2x, box-downsampled to a
1024x1024 PNG at /output/entry.png (falls back to ./entry.png when
/output is not writable). No network, randomness, clock or model calls.
"""
import math
import os
import struct
import zlib

SS = 2
W = H = 1024 * SS

CREAM = (255, 241, 214)
WALL = (252, 231, 196)
TILE = (186, 226, 216)
TILE_D = (150, 205, 194)
TEAL = (31, 122, 116)
TEAL_D = (22, 94, 90)
TEAL_L = (46, 148, 140)
WOOD = (196, 138, 84)
WOOD_D = (158, 104, 58)
INK = (64, 40, 26)
GOLD = (232, 170, 84)
GOLD_D = (198, 132, 56)
GOLD_L = (248, 205, 140)
BELLY = (255, 240, 210)
RED = (216, 62, 54)
RED_D = (178, 42, 38)
PINK = (248, 150, 140)
TONGUE = (244, 120, 130)
PAPER = (222, 178, 118)
PAPER_D = (192, 146, 86)
PAPER_L = (240, 202, 148)
COOKIE = (214, 154, 84)
COOKIE_D = (178, 118, 58)
CHOC = (96, 54, 30)
SQUIR = (206, 116, 54)
SQUIR_D = (168, 86, 38)
SQUIR_L = (240, 178, 120)
WHITE = (255, 255, 255)
GLASS = (205, 232, 238)
YELLOW = (250, 200, 64)

fb = bytearray(W * H * 3)


def _span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W, int(x1))
    if x1 <= x0:
        return
    i = (y * W + x0) * 3
    fb[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def rect(x, y, w, h, c):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, x * SS, (x + w) * SS, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, cx - dx, cx + dx, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def oellipse(cx, cy, rx, ry, c, o=6):
    """Ellipse with an ink outline underlay."""
    ellipse(cx, cy, rx + o, ry + o, INK)
    ellipse(cx, cy, rx, ry, c)


def poly(pts, c):
    """Filled polygon, scanline even-odd."""
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, nodes[i], nodes[i + 1], c)


def capsule(x1, y1, x2, y2, r, c):
    """Thick round-capped line segment."""
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)


def ocapsule(x1, y1, x2, y2, r, c, o=6):
    capsule(x1, y1, x2, y2, r + o, INK)
    capsule(x1, y1, x2, y2, r, c)


def arc(cx, cy, r, a0, a1, thick, c):
    """Stroked circular arc, angles in degrees (0 = east, CCW positive
    in math coords; screen y is flipped, so positive goes up)."""
    steps = max(4, int(abs(a1 - a0) / 3))
    px = py = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        x = cx + r * math.cos(a)
        y = cy - r * math.sin(a)
        if px is not None:
            capsule(px, py, x, y, thick, c)
        px, py = x, y


def sparkle(cx, cy, r, c):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], c)


def cookie(cx, cy, r):
    circle(cx, cy, r + 6, INK)
    circle(cx, cy, r, COOKIE)
    circle(cx - r * 0.25, cy - r * 0.3, r * 0.55, (226, 170, 100))
    for dx, dy, cr in ((-0.45, -0.35, 0.16), (0.3, -0.55, 0.14),
                       (0.55, 0.1, 0.17), (-0.15, 0.25, 0.15),
                       (0.25, 0.55, 0.13), (-0.6, 0.35, 0.12),
                       (0.05, -0.05, 0.12)):
        circle(cx + dx * r, cy + dy * r, cr * r, CHOC)


def kitchen():
    rect(0, 0, 1024, 1024, WALL)
    # tiled backsplash
    rect(0, 288, 1024, 272, TILE)
    for x in range(0, 1025, 128):
        rect(x - 3, 288, 6, 272, TILE_D)
    for y in (356, 424, 492):
        rect(0, y - 3, 1024, 6, TILE_D)
    # upper cabinets
    for x in (36, 724):
        rect(x - 6, 30, 276, 246, INK)
        rect(x, 36, 264, 234, TEAL)
        rect(x + 18, 54, 104, 198, TEAL_D)
        rect(x + 142, 54, 104, 198, TEAL_D)
        rect(x + 26, 62, 88, 182, TEAL_L)
        rect(x + 150, 62, 88, 182, TEAL_L)
        circle(x + 118, 156, 9, YELLOW)
        circle(x + 146, 156, 9, YELLOW)
    # hanging lamp in the middle
    capsule(512, 0, 512, 84, 5, INK)
    poly([(452, 150), (572, 150), (540, 82), (484, 82)], INK)
    poly([(460, 144), (564, 144), (536, 88), (488, 88)], RED)
    circle(512, 158, 20, YELLOW)
    # counter top and cabinets below
    rect(0, 554, 1024, 16, INK)
    rect(0, 560, 1024, 44, WOOD)
    rect(0, 560, 1024, 12, (216, 164, 108))
    rect(0, 604, 1024, 420, TEAL_D)
    for x in (40, 392, 744):
        rect(x, 640, 240, 300, TEAL)
        rect(x + 16, 656, 208, 268, TEAL_L)
        rect(x + 16, 656, 208, 268, TEAL)
        capsule(x + 80, 700, x + 160, 700, 8, YELLOW)
    # floor strip
    rect(0, 968, 1024, 56, WOOD_D)
    rect(0, 968, 1024, 8, INK)


def counter_props():
    # fruit bowl, far left
    poly([(28, 522), (168, 522), (146, 562), (50, 562)], INK)
    poly([(36, 524), (160, 524), (142, 556), (54, 556)], RED_D)
    circle(66, 508, 26, INK)
    circle(66, 508, 21, (240, 140, 44))
    circle(104, 496, 26, INK)
    circle(104, 496, 21, RED)
    circle(136, 510, 24, INK)
    circle(136, 510, 19, YELLOW)
    capsule(104, 478, 112, 462, 5, (70, 140, 70))


def squirrel():
    # huge curled tail behind, right side
    arc(852, 452, 104, -70, 210, 34, INK)
    arc(852, 452, 104, -70, 210, 26, SQUIR_D)
    arc(852, 452, 104, 60, 210, 12, SQUIR_L)
    # feet planted on the counter, leaning into the push
    oellipse(762, 548, 34, 15, SQUIR_D, 5)
    oellipse(828, 548, 34, 15, SQUIR_D, 5)
    # body leaning left toward the cookie
    oellipse(798, 478, 58, 76, SQUIR, 6)
    ellipse(782, 496, 36, 52, SQUIR_L)
    # head
    oellipse(786, 382, 62, 58, SQUIR, 6)
    # ear tufts
    poly([(744, 344), (730, 292), (766, 326)], INK)
    poly([(748, 340), (740, 306), (762, 328)], SQUIR_D)
    poly([(824, 340), (842, 290), (848, 336)], INK)
    poly([(826, 336), (838, 304), (842, 332)], SQUIR_D)
    # stuffed cheeks: two big bulges
    oellipse(738, 416, 34, 30, SQUIR_L, 5)
    oellipse(836, 416, 34, 30, SQUIR_L, 5)
    ellipse(786, 424, 34, 26, SQUIR_L)
    # sly eyes: one wink, one looking at viewer
    arc(756, 372, 13, 205, 335, 6, INK)
    circle(818, 378, 13, INK)
    circle(822, 373, 5, WHITE)
    # raised brows, tiny nose, smug grin with a tooth
    arc(756, 356, 17, 30, 150, 5, INK)
    arc(818, 354, 17, 30, 150, 5, INK)
    ellipse(786, 402, 11, 8, INK)
    arc(786, 408, 20, 225, 315, 5, INK)
    rect(779, 422, 14, 15, WHITE)
    rect(779, 422, 14, 4, INK)
    # arms shoving the cookie (drawn to its right edge)
    ocapsule(756, 462, 700, 478, 17, SQUIR, 5)
    ocapsule(762, 502, 706, 516, 17, SQUIR, 5)
    circle(698, 479, 19, INK)
    circle(698, 479, 14, SQUIR_L)
    circle(704, 517, 19, INK)
    circle(704, 517, 14, SQUIR_L)


def bag_and_loot():
    # snacks already looted, poking well out of the bag top
    capsule(536, 664, 496, 548, 20, INK)
    capsule(536, 664, 496, 548, 14, (250, 214, 92))   # baguette
    capsule(506, 592, 524, 578, 5, COOKIE_D)
    capsule(518, 618, 536, 604, 5, COOKIE_D)
    arc(678, 606, 36, 20, 340, 16, INK)               # pretzel
    arc(678, 606, 36, 20, 340, 11, COOKIE_D)
    capsule(654, 584, 702, 628, 9, COOKIE_D)
    capsule(702, 584, 654, 628, 9, COOKIE_D)
    cookie(580, 622, 42)
    # paper bag body
    poly([(496, 648), (708, 648), (684, 900), (520, 900)], INK)
    poly([(504, 656), (700, 656), (678, 892), (526, 892)], PAPER)
    poly([(504, 656), (560, 656), (548, 892), (526, 892)], PAPER_L)
    poly([(644, 656), (700, 656), (678, 892), (632, 892)], PAPER_D)
    # folded cuff + opening
    ellipse(602, 650, 108, 26, INK)
    ellipse(602, 650, 98, 19, (120, 84, 44))
    rect(496, 648, 212, 34, PAPER_D)
    rect(496, 648, 212, 8, INK)
    rect(496, 674, 212, 6, PAPER_L)
    # carry handles and paper fold lines, so it reads as a bag
    arc(540, 652, 34, 15, 165, 8, INK)
    arc(664, 652, 34, 15, 165, 8, INK)
    capsule(560, 690, 552, 884, 4, PAPER_D)
    capsule(644, 690, 652, 884, 4, PAPER_D)
    # a cookie peeking over the cuff, front
    cookie(602, 724, 34)


def dog():
    # wagging tail, left, with motion arcs
    arc(168, 752, 92, 96, 200, 30, INK)
    arc(168, 752, 92, 96, 200, 21, GOLD_D)
    arc(150, 736, 122, 112, 186, 7, INK)
    arc(136, 728, 150, 122, 178, 7, INK)
    # feet
    oellipse(222, 958, 66, 30, GOLD_D, 6)
    oellipse(402, 958, 66, 30, GOLD_D, 6)
    for fx in (196, 222, 248, 376, 402, 428):
        capsule(fx, 940, fx, 962, 5, INK)
    # body, standing tall and proud
    oellipse(312, 716, 168, 252, GOLD, 7)
    ellipse(312, 760, 104, 178, BELLY)
    # long floppy ears
    oellipse(168, 392, 52, 138, GOLD_D, 6)
    oellipse(456, 392, 52, 138, GOLD_D, 6)
    ellipse(174, 420, 30, 104, (176, 112, 46))
    ellipse(450, 420, 30, 104, (176, 112, 46))
    # head
    oellipse(312, 348, 152, 140, GOLD, 7)
    ellipse(312, 300, 108, 74, GOLD_L)
    # muzzle
    oellipse(312, 424, 88, 64, BELLY, 5)
    ellipse(312, 392, 34, 24, INK)
    ellipse(300, 384, 12, 8, (120, 96, 84))
    # huge open grin with tongue lolling out
    poly([(248, 436), (376, 436), (356, 500), (268, 500)], INK)
    poly([(258, 442), (366, 442), (350, 492), (274, 492)], (128, 44, 44))
    oellipse(330, 496, 34, 40, TONGUE, 5)
    capsule(330, 472, 330, 522, 5, RED_D)
    rect(282, 442, 60, 16, WHITE)
    # eyes squeezed shut with pride, brows high
    arc(240, 340, 34, 205, 335, 10, INK)
    arc(384, 340, 34, 205, 335, 10, INK)
    arc(240, 300, 38, 35, 145, 9, GOLD_D)
    arc(384, 300, 38, 35, 145, 9, GOLD_D)
    # blush
    ellipse(196, 420, 30, 18, PINK)
    ellipse(428, 420, 30, 18, PINK)
    # collar with guard tag
    arc(312, 452, 118, 205, 335, 20, INK)
    arc(312, 452, 118, 205, 335, 13, RED)
    circle(312, 578, 30, INK)
    circle(312, 578, 24, YELLOW)
    sparkle(312, 578, 15, (196, 140, 30))
    # bowtie over the collar: the helpful bagger
    poly([(312, 524), (248, 492), (248, 556)], INK)
    poly([(312, 524), (376, 492), (376, 556)], INK)
    poly([(306, 524), (258, 500), (258, 548)], RED)
    poly([(318, 524), (366, 500), (366, 548)], RED)
    oellipse(312, 524, 17, 17, RED_D, 4)
    # both paws grip the bag: one at the cuff holding it open,
    # one low on its side taking the weight of the loot
    ocapsule(430, 640, 522, 668, 34, GOLD, 6)
    ocapsule(424, 736, 522, 788, 34, GOLD, 6)
    circle(528, 670, 38, INK)
    circle(528, 670, 31, GOLD_L)
    circle(528, 792, 38, INK)
    circle(528, 792, 31, GOLD_L)
    for fx, fy in ((516, 646), (540, 650), (516, 768), (540, 772)):
        capsule(fx, fy, fx + 4, fy + 20, 5, INK)


def scene():
    kitchen()
    counter_props()
    squirrel()
    # the giant cookie, mid-shove over the counter edge
    cookie(624, 492, 84)
    # motion dashes behind it
    for x, y in ((724, 428), (742, 492), (724, 556)):
        capsule(x, y, x + 34, y, 7, INK)
    bag_and_loot()
    dog()
    # cuff paw back over the bag so the grip reads, plus crumbs
    # raining off the giant cookie into the bag
    circle(528, 670, 38, INK)
    circle(528, 670, 31, GOLD_L)
    for fx, fy in ((516, 646), (540, 650)):
        capsule(fx, fy, fx + 4, fy + 20, 5, INK)
    for cx, cy, r in ((566, 592, 7), (606, 574, 6), (646, 596, 7)):
        circle(cx, cy, r, COOKIE_D)
    sparkle(468, 300, 26, YELLOW)
    sparkle(884, 268, 22, YELLOW)
    sparkle(716, 756, 20, YELLOW)


def write_png(path):
    # box-downsample 2x -> 1024x1024
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for ch in range(3):
                out[o + 3 * x + ch] = (
                    fb[i0 + ch] + fb[i0 + 3 + ch]
                    + fb[i1 + ch] + fb[i1 + 3 + ch]) // 4
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        raw += out[y * 3072:(y + 1) * 3072]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    try:
        os.makedirs("/output", exist_ok=True)
        n = write_png("/output/entry.png")
    except OSError:
        n = write_png("entry.png")
    print("entry.png 1024x1024 %d bytes" % n)


if __name__ == "__main__":
    main()
