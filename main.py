#!/usr/bin/env python3
"""Flour-dusted kitchen robot lifting a tilted sourdough board.

Pure Python standard library only (zlib + struct PNG encoder).
Deterministic 1024x1024 PNG, no third-party dependencies.
"""
import binascii
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def ellipse(cx, cy, rx, ry, c, angle=0.0, alpha=1.0):
    ca, sa = math.cos(angle), math.sin(angle)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                if alpha >= 1.0:
                    px(x, y, c)
                else:
                    blend(x, y, c, alpha)


def circle(cx, cy, r, c, alpha=1.0):
    ellipse(cx, cy, r, r, c, 0.0, alpha)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def line(x0, y0, x1, y1, w, c):
    ext = int(w) + 2
    lo_x, hi_x = int(min(x0, x1)) - ext, int(max(x0, x1)) + ext
    lo_y, hi_y = int(min(y0, y1)) - ext, int(max(y0, y1)) + ext
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1
    for y in range(lo_y, hi_y + 1):
        for x in range(lo_x, hi_x + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            if math.hypot(x - (x0 + t * dx), y - (y0 + t * dy)) <= w / 2:
                px(x, y, c)


def polygon(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


class Rng:
    def __init__(self, seed):
        self.s = seed

    def next(self):
        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return self.s / 0x7FFFFFFF


def draw():
    # Warm kitchen wall: vertical gradient
    for y in range(H):
        t = y / H
        c = (int(252 - 28 * t), int(238 - 34 * t), int(214 - 40 * t))
        rect(0, y, W, y + 1, c)
    # Faint wall tiles
    tile = (238, 214, 182)
    for x in range(0, W + 1, 128):
        rect(x, 0, x + 3, 800, tile)
    for y in range(0, 801, 128):
        rect(0, y, W, y + 3, tile)
    # Window glow, upper left
    ellipse(180, 170, 210, 160, (255, 250, 225), alpha=0.55)
    rrect(70, 60, 300, 300, 18, (255, 246, 205))
    rect(178, 60, 190, 300, (214, 178, 132))
    rect(70, 172, 300, 184, (214, 178, 132))
    # Hanging utensils, right
    line(860, 70, 860, 210, 10, (150, 120, 92))
    ellipse(860, 255, 42, 58, (196, 160, 116))
    line(945, 70, 945, 190, 10, (150, 120, 92))
    circle(945, 235, 46, (210, 175, 128))
    circle(945, 235, 34, (238, 214, 182))

    # Counter
    rect(0, 800, W, H, (176, 124, 82))
    rect(0, 800, W, 828, (205, 154, 102))
    for x in range(40, W, 170):
        rect(x, 850, x + 4, H, (160, 110, 70))
    ellipse(512, 905, 330, 42, (140, 94, 58), alpha=0.45)

    # Flour sack + bowl on counter
    polygon([(120, 800), (145, 690), (250, 690), (275, 800)], (240, 228, 200))
    ellipse(197, 692, 58, 20, (255, 252, 244))
    ellipse(197, 745, 34, 24, (214, 178, 132))
    polygon([(712, 762), (918, 762), (882, 812), (748, 812)], (120, 168, 164))
    ellipse(815, 762, 103, 28, (96, 148, 144))
    ellipse(815, 758, 92, 23, (255, 252, 244))
    ellipse(815, 756, 58, 14, (244, 236, 218))

    # ---- Tilted board + sourdough (drawn first, arms reach up to it) ----
    ang = math.radians(-13)
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(cx, cy, u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    bcx, bcy = 512, 300
    board = [rot(bcx, bcy, u, v) for u, v in
             ((-330, -26), (330, -26), (330, 26), (-330, 26))]
    shadow = [(x, y + 16) for x, y in board]
    polygon(shadow, (196, 150, 104))
    polygon(board, (196, 138, 84))
    top = [rot(bcx, bcy, u, v) for u, v in
           ((-330, -26), (330, -26), (330, -8), (-330, -8))]
    polygon(top, (224, 170, 110))
    for u in (-220, -70, 90, 230):  # wood grain
        x0, y0 = rot(bcx, bcy, u, 2)
        x1, y1 = rot(bcx, bcy, u + 90, 2)
        line(x0, y0, x1, y1, 5, (176, 118, 70))
    # Loaf resting on the tilted board
    lx, ly = rot(bcx, bcy, -10, -92)
    ellipse(lx, ly + 10, 235, 96, (150, 92, 46), ang)
    ellipse(lx, ly, 235, 98, (206, 140, 72), ang)
    ellipse(lx - 18, ly - 26, 185, 62, (226, 166, 94), ang)
    # Flour dusting on crust
    rng = Rng(20261214)
    for _ in range(260):
        u = (rng.next() * 2 - 1) * 205
        v = (rng.next() * 2 - 1) * 52
        if (u / 215) ** 2 + (v / 62) ** 2 <= 1:
            x, y = rot(lx, ly - 22, u, v)
            circle(int(x), int(y), 2 + rng.next() * 5, (255, 250, 238), 0.75)
    # Scoring slashes
    for u in (-130, -45, 40, 125):
        x0, y0 = rot(lx, ly - 34, u - 34, 14)
        x1, y1 = rot(lx, ly - 34, u + 34, -16)
        line(x0, y0, x1, y1, 15, (250, 232, 196))
        line(x0, y0, x1, y1, 6, (238, 208, 160))

    # ---- Robot ----
    teal, teal_dark, cream = (96, 178, 170), (62, 132, 128), (255, 248, 232)
    # Legs / feet
    rect(438, 812, 478, 880, teal_dark)
    rect(548, 812, 588, 880, teal_dark)
    rrect(408, 868, 500, 902, 16, (70, 90, 96))
    rrect(526, 868, 618, 902, 16, (70, 90, 96))
    # Arms raised to the board (behind body, hands under board)
    line(392, 640, 300, 420, 44, teal_dark)
    line(632, 640, 728, 300, 44, teal_dark)
    line(392, 640, 300, 420, 30, teal)
    line(632, 640, 728, 300, 30, teal)
    circle(300, 408, 34, (70, 90, 96))
    circle(728, 288, 34, (70, 90, 96))
    for hx, hy in ((300, 408), (728, 288)):  # floury hands
        for _ in range(14):
            circle(int(hx + (rng.next() * 2 - 1) * 26),
                   int(hy + (rng.next() * 2 - 1) * 22),
                   3 + rng.next() * 6, (255, 252, 244), 0.85)
    # Body with apron
    rrect(380, 600, 646, 838, 52, teal_dark)
    rrect(392, 612, 634, 826, 44, teal)
    polygon([(442, 648), (584, 648), (606, 826), (420, 826)], cream)
    rect(442, 648, 584, 668, (240, 226, 196))
    ellipse(513, 742, 42, 34, (255, 255, 255))  # flour handprint patch
    circle(513, 680, 13, (238, 150, 110))  # apron button badge
    # Neck + head
    rect(486, 566, 540, 616, teal_dark)
    rrect(368, 392, 658, 586, 64, teal_dark)
    rrect(380, 404, 646, 574, 56, teal)
    rrect(408, 432, 618, 548, 44, (44, 62, 72))  # face screen
    # Happy eyes + smile
    for ex in (472, 554):
        circle(ex, 482, 17, (255, 240, 190))
        circle(ex, 482, 8, (44, 62, 72))
        circle(ex + 5, 476, 4, (255, 255, 255))
    for i in range(41):  # smile arc
        a = math.radians(25 + i * 3.25)
        circle(int(513 + 34 * math.cos(a)), int(498 + 26 * math.sin(a)),
               5, (255, 240, 190))
    ellipse(438, 516, 20, 12, (244, 160, 140), alpha=0.8)
    ellipse(588, 516, 20, 12, (244, 160, 140), alpha=0.8)
    # Ears / antenna
    rrect(338, 466, 380, 524, 14, teal_dark)
    rrect(646, 466, 688, 524, 14, teal_dark)
    line(513, 404, 513, 372, 12, teal_dark)
    circle(513, 362, 17, (238, 150, 110))
    circle(507, 356, 5, (255, 220, 190))

    # Flour dust: splotches on head/body + falling specks
    for cx, cy, spread, n in ((450, 420, 60, 26), (590, 430, 55, 22),
                              (430, 640, 55, 20), (600, 700, 50, 18),
                              (513, 800, 70, 16)):
        for _ in range(n):
            circle(int(cx + (rng.next() * 2 - 1) * spread),
                   int(cy + (rng.next() * 2 - 1) * spread * 0.55),
                   3 + rng.next() * 9, (255, 252, 244), 0.8)
    for _ in range(190):  # airborne flour around board + robot
        x = 150 + rng.next() * 730
        y = 120 + rng.next() * 620
        circle(int(x), int(y), 2 + rng.next() * 4, (255, 252, 244), 0.65)
    # Flour spill on counter
    for _ in range(40):
        ellipse(int(330 + rng.next() * 380), int(838 + rng.next() * 46),
                8 + rng.next() * 22, 3 + rng.next() * 6,
                (255, 250, 240), alpha=0.7)


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))


def main():
    draw()
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)
    print(f"wrote {path} {len(png)} bytes {W}x{H}")


if __name__ == "__main__":
    main()
