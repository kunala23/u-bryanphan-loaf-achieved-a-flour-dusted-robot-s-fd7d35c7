#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.

Procedural, deterministic illustration rendered with Pillow only.
Writes a 1024x1024 PNG to /output/entry.png (falling back to ./output/).
"""
import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; everything below is in 1024-space


def u(v):
    return int(round(v * S))


def box(b):
    return [u(b[0]), u(b[1]), u(b[2]), u(b[3])]


def pts(p):
    return [(u(x), u(y)) for x, y in p]


class Pen:
    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def ellipse(self, b, **kw):
        if "width" in kw:
            kw["width"] = u(kw["width"])
        self.d.ellipse(box(b), **kw)

    def circle(self, cx, cy, r, **kw):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], **kw)

    def rr(self, b, radius, **kw):
        if "width" in kw:
            kw["width"] = u(kw["width"])
        self.d.rounded_rectangle(box(b), radius=u(radius), **kw)

    def rect(self, b, **kw):
        self.d.rectangle(box(b), **kw)

    def poly(self, p, **kw):
        self.d.polygon(pts(p), **kw)

    def line(self, p, width=4, **kw):
        self.d.line(pts(p), width=u(width), joint="curve", **kw)

    def arc(self, b, a0, a1, width=4, **kw):
        self.d.arc(box(b), a0, a1, width=u(width), **kw)

    def pieslice(self, b, a0, a1, **kw):
        if "width" in kw:
            kw["width"] = u(kw["width"])
        self.d.pieslice(box(b), a0, a1, **kw)


def layer(base):
    return Image.new("RGBA", base.size, (0, 0, 0, 0))


def paste_blurred(base, lay, blur):
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(u(blur))))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(img, top, bottom, y0=0, y1=1024):
    d = ImageDraw.Draw(img)
    for y in range(u(y0), u(y1)):
        t = (y - u(y0)) / max(1, u(y1) - u(y0))
        d.line([(0, y), (img.width, y)], fill=lerp(top, bottom, t) + (255,))


def blob(p, cx, cy, rx, ry, wobble, phase, **kw):
    points = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        r = 1 + wobble * math.sin(3 * a + phase) + 0.5 * wobble * math.sin(5 * a - phase)
        points.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    p.poly(points, **kw)
    return points


def flour_puff(base, cx, cy, scale, alpha=235):
    lay = layer(base)
    p = Pen(lay)
    for dx, dy, r in [(-46, 8, 34), (-18, -14, 42), (16, -18, 46), (48, 4, 34), (0, 14, 40)]:
        p.circle(cx + dx * scale, cy + dy * scale, r * scale,
                 fill=(255, 252, 244, alpha))
    paste_blurred(base, lay, 7 * scale)
    p2 = Pen(base)
    for dx, dy, r in [(-20, -8, 26), (18, -12, 30)]:
        p2.circle(cx + dx * scale, cy + dy * scale, r * scale,
                  fill=(255, 255, 250, 150))


def sparkle(p, cx, cy, r, color=(255, 214, 110, 255)):
    p.poly([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
            (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
            (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
            (cx - r * 0.22, cy - r * 0.22)], fill=color)


def draw_kitchen(img):
    vertical_gradient(img, (250, 222, 168), (232, 164, 102), 0, 800)
    p = Pen(img)
    # faint wall tiles
    for x in range(0, 1025, 128):
        p.line([(x, 0), (x, 800)], width=2, fill=(255, 240, 205, 70))
    for y in range(64, 801, 128):
        p.line([(0, y), (1024, y)], width=2, fill=(255, 240, 205, 60))
    # arched window, left, with morning light
    p.rr([58, 118, 252, 452], 92, fill=(255, 246, 205, 255),
         outline=(146, 92, 52, 255), width=10)
    p.rr([82, 142, 228, 428], 72, fill=(255, 231, 166, 255))
    p.circle(155, 235, 44, fill=(255, 205, 92, 255))
    p.ellipse([70, 330, 250, 455], fill=(244, 183, 106, 255))
    p.line([(155, 142), (155, 428)], width=8, fill=(146, 92, 52, 255))
    p.line([(82, 292), (228, 292)], width=8, fill=(146, 92, 52, 255))
    # sunbeam
    beam = layer(img)
    Pen(beam).poly([(240, 190), (560, 560), (760, 800), (250, 470)],
                   fill=(255, 238, 180, 66))
    paste_blurred(img, beam, 26)
    p = Pen(img)
    # shelf with jars, right (muted so the robot stays the focus)
    p.rr([756, 452, 976, 478], 10, fill=(146, 92, 52, 255))
    p.rr([756, 452, 976, 466], 7, fill=(180, 120, 68, 255))
    jars = [(776, 374, 826, 452, (196, 116, 78)), (842, 356, 900, 452, (112, 158, 150)),
            (914, 384, 962, 452, (222, 170, 92))]
    for x0, y0, x1, y1, col in jars:
        p.rr([x0, y0, x1, y1], 14, fill=col + (235,), outline=(110, 66, 38, 255), width=4)
        p.rr([x0 + 6, y0 - 16, x1 - 6, y0 + 8], 8, fill=(120, 74, 42, 255))
        p.rr([x0 + 10, y0 + 22, x0 + 24, y1 - 18], 7, fill=(255, 255, 255, 70))
    # counter
    p = Pen(img)
    p.rect([0, 796, 1024, 1024], fill=(158, 96, 54, 255))
    p.rect([0, 796, 1024, 838], fill=(196, 130, 74, 255))
    p.line([(0, 838), (1024, 838)], width=5, fill=(120, 70, 38, 255))
    for y in (884, 936, 986):
        p.line([(0, y), (1024, y + 8)], width=3, fill=(132, 80, 44, 160))
    for x in range(90, 1024, 210):
        p.line([(x, 850), (x - 26, 1010)], width=3, fill=(132, 80, 44, 110))


def draw_props(img):
    p = Pen(img)
    # tipped flour sack, lower left: the scene of the crime
    shadow = layer(img)
    Pen(shadow).ellipse([96, 884, 356, 952], fill=(90, 45, 20, 110))
    paste_blurred(img, shadow, 12)
    p = Pen(img)
    p.poly([(150, 806), (292, 782), (338, 892), (318, 936), (168, 936), (128, 880)],
           fill=(238, 220, 182, 255), outline=(150, 112, 66, 255), width=5)
    p.poly([(150, 806), (292, 782), (306, 824), (162, 846)],
           fill=(250, 240, 210, 255), outline=(150, 112, 66, 255), width=4)
    p.ellipse([196, 790, 292, 838], fill=(255, 253, 246, 255))
    p.rr([188, 856, 292, 904], 12, fill=(196, 116, 78, 255))
    for i, dx in enumerate((-26, 0, 26)):  # wheat mark on the sack
        p.line([(240, 896), (240 + dx, 866)], width=4, fill=(255, 238, 196, 255))
        p.circle(240 + dx, 862, 7, fill=(255, 238, 196, 255))
    # spilled flour trail toward the robot
    rng = random.Random(11)
    for _ in range(46):
        x = rng.uniform(300, 470)
        y = rng.uniform(900, 962) - (x - 300) * 0.12
        r = rng.uniform(3, 13)
        p.ellipse([x - r, y - r * 0.4, x + r, y + r * 0.4],
                  fill=(255, 252, 244, rng.randint(120, 225)))
    # bowl of eggs, lower right
    shadow = layer(img)
    Pen(shadow).ellipse([724, 892, 934, 950], fill=(90, 45, 20, 110))
    paste_blurred(img, shadow, 12)
    p = Pen(img)
    for cx, cy in [(782, 842), (830, 828), (876, 844)]:
        p.ellipse([cx - 27, cy - 34, cx + 27, cy + 30],
                   fill=(250, 238, 214, 255), outline=(196, 158, 106, 255), width=4)
        p.ellipse([cx - 16, cy - 26, cx - 2, cy - 6], fill=(255, 255, 255, 160))
    p.pieslice([728, 806, 930, 958], 0, 180, fill=(84, 140, 138, 255),
               outline=(52, 92, 92, 255), width=5)
    p.ellipse([728, 842, 930, 892], fill=(112, 172, 166, 255),
              outline=(52, 92, 92, 255), width=5)
    p.arc([756, 852, 902, 946], 15, 165, width=7, fill=(255, 255, 255, 90))
    # rolling pin behind the bowl
    p.line([(842, 954), (976, 918)], width=34, fill=(222, 176, 116, 255))
    p.line([(820, 960), (856, 950)], width=15, fill=(150, 96, 54, 255))
    p.line([(962, 922), (998, 912)], width=15, fill=(150, 96, 54, 255))


def draw_loaf_and_board(img):
    """The hero: a sagging, lopsided loaf on a tilted board, flour still falling."""
    # board, tilted so the loaf looks ready to slide
    board = layer(img)
    bp = Pen(board)
    bp.rr([238, 300, 800, 344], 22, fill=(172, 112, 62, 255),
          outline=(110, 66, 38, 255), width=6)
    bp.rr([252, 308, 786, 326], 9, fill=(204, 146, 84, 255))
    for i, y in enumerate((316, 330)):
        bp.line([(268, y), (770, y + (4 if i else -3))], width=3,
                fill=(140, 88, 46, 170))
    board = board.rotate(5.5, resample=Image.BICUBIC, center=(u(519), u(322)))
    img.alpha_composite(board)

    loaf = layer(img)
    p = Pen(loaf)
    # main body: a tall proud dome on the left, slumping away to the right
    blob(p, 486, 208, 240, 128, 0.04, 0.7,
         fill=(196, 116, 52, 255), outline=(128, 70, 30, 255))
    blob(p, 472, 188, 224, 112, 0.035, 0.7, fill=(224, 150, 78, 255))
    blob(p, 444, 156, 182, 82, 0.03, 1.2, fill=(238, 176, 102, 255))
    blob(p, 420, 132, 128, 52, 0.025, 1.6, fill=(246, 194, 122, 255))
    # the sagging lobe drooping over the board's right end, same crust
    blob(p, 688, 252, 96, 82, 0.06, 2.1, fill=(214, 136, 66, 255))
    blob(p, 682, 234, 78, 62, 0.05, 2.1, fill=(232, 162, 90, 255))
    p.ellipse([646, 296, 726, 356], fill=(202, 122, 56, 255))
    p.arc([646, 296, 726, 356], 0, 180, width=6, fill=(128, 70, 30, 255))
    p.arc([600, 176, 788, 338], -38, 96, width=6, fill=(128, 70, 30, 220))
    # dark toasted underside
    p.arc([268, 150, 724, 330], 18, 162, width=17, fill=(146, 82, 36, 200))
    # scoring slashes, opening like a grin
    for cx, cy, w in [(352, 168, 104), (482, 134, 122), (604, 160, 100)]:
        p.arc([cx - w / 2, cy - 34, cx + w / 2, cy + 40], 195, 345,
              width=15, fill=(250, 228, 178, 255))
        p.arc([cx - w / 2, cy - 26, cx + w / 2, cy + 44], 200, 340,
              width=6, fill=(255, 244, 208, 255))
    # flour dust settled on top
    rng = random.Random(7)
    for _ in range(70):
        x = rng.gauss(462, 148)
        y = rng.gauss(134, 32)
        if 280 < x < 700 and 74 < y < 214:
            r = rng.uniform(4, 17)
            p.ellipse([x - r, y - r * 0.45, x + r, y + r * 0.45],
                      fill=(255, 251, 240, rng.randint(90, 210)))
    # cracks and crumbs baked into the crust
    for x0, y0, x1, y1 in [(330, 238, 392, 258), (540, 252, 612, 240), (430, 272, 500, 286)]:
        p.line([(x0, y0), ((x0 + x1) / 2, y0 + 12), (x1, y1)], width=5,
               fill=(140, 80, 36, 190))
    loaf = loaf.rotate(6.5, resample=Image.BICUBIC, center=(u(519), u(250)))
    img.alpha_composite(loaf)

    p = Pen(img)
    # crumbs tumbling off the drooping end
    rng = random.Random(23)
    for _ in range(16):
        x = rng.uniform(700, 800)
        y = rng.uniform(330, 500)
        r = rng.uniform(3, 8)
        p.circle(x, y, r, fill=(214, 148, 84, rng.randint(170, 255)))
    for cx, cy, r in [(238, 150, 20), (806, 196, 24), (752, 92, 16), (300, 74, 15)]:
        sparkle(p, cx, cy, r)


def draw_robot(img):
    # ground shadow
    shadow = layer(img)
    Pen(shadow).ellipse([330, 892, 706, 962], fill=(90, 45, 20, 130))
    paste_blurred(img, shadow, 14)
    p = Pen(img)

    # legs and big earnest shoes, planted wide for the lift
    for cx in (442, 592):
        p.rr([cx - 30, 806, cx + 30, 892], 24, fill=(74, 120, 122, 255),
             outline=(44, 78, 82, 255), width=5)
        p.ellipse([cx - 62, 876, cx + 66, 932], fill=(196, 84, 64, 255),
                  outline=(128, 50, 38, 255), width=5)
        p.ellipse([cx - 62, 902, cx + 66, 932], fill=(240, 230, 210, 255))
        p.ellipse([cx - 44, 882, cx - 8, 902], fill=(255, 255, 255, 90))

    # arms raised high, straining under the board (drawn before the body)
    for side, hand in ((-1, (306, 366)), (1, (722, 380))):
        shoulder = (512 + side * 128, 640)
        elbow = (512 + side * 196, 500)
        p.line([shoulder, elbow, hand], width=54, fill=(84, 140, 138, 255))
        p.line([shoulder, elbow, hand], width=18, fill=(112, 172, 166, 255))
        p.circle(elbow[0], elbow[1], 30, fill=(74, 126, 126, 255),
                 outline=(44, 78, 82, 255), width=5)
        p.circle(shoulder[0], shoulder[1], 40, fill=(96, 156, 152, 255),
                 outline=(44, 78, 82, 255), width=5)
        # mitten hand gripping under the board, fingers curled over the edge
        hx, hy = hand
        p.circle(hx, hy, 34, fill=(240, 214, 170, 255),
                 outline=(150, 104, 62, 255), width=5)
        for i in range(3):
            fx = hx - 22 + i * 22
            p.rr([fx - 9, hy - 44, fx + 9, hy - 8], 9,
                 fill=(246, 224, 184, 255), outline=(150, 104, 62, 255), width=4)

    # body: round teal belly
    blob(p, 512, 722, 158, 152, 0.012, 0.4,
         fill=(96, 168, 162, 255), outline=(44, 92, 94, 255))
    p.ellipse([392, 612, 520, 730], fill=(255, 255, 255, 56))
    # belly dial, needle in the red from effort
    p.circle(512, 806, 30, fill=(250, 240, 214, 255),
             outline=(44, 92, 94, 255), width=5)
    p.arc([490, 784, 534, 828], 180, 360, width=6, fill=(196, 84, 64, 255))
    p.line([(512, 806), (532, 788)], width=5, fill=(60, 60, 60, 255))
    p.circle(512, 806, 6, fill=(60, 60, 60, 255))

    # flour-dusted apron
    p.poly([(428, 618), (596, 618), (636, 852), (388, 852)],
           fill=(252, 246, 230, 255), outline=(178, 150, 108, 255))
    p.line([(428, 618), (388, 852)], width=5, fill=(178, 150, 108, 255))
    p.line([(596, 618), (636, 852)], width=5, fill=(178, 150, 108, 255))
    p.line([(388, 852), (636, 852)], width=5, fill=(178, 150, 108, 255))
    p.rr([446, 596, 578, 640], 16, fill=(252, 246, 230, 255),
         outline=(178, 150, 108, 255), width=5)
    p.line([(462, 600), (478, 548)], width=13, fill=(252, 246, 230, 255))
    p.line([(562, 600), (546, 548)], width=13, fill=(252, 246, 230, 255))
    # apron pocket with a heart patch
    p.rr([462, 724, 562, 812], 16, fill=(244, 232, 204, 255),
         outline=(178, 150, 108, 255), width=5)
    p.line([(462, 752), (562, 752)], width=4, fill=(178, 150, 108, 200))
    hx, hy = 512, 700
    p.circle(hx - 13, hy - 6, 14, fill=(214, 96, 88, 255))
    p.circle(hx + 13, hy - 6, 14, fill=(214, 96, 88, 255))
    p.poly([(hx - 26, hy), (hx + 26, hy), (hx, hy + 34)], fill=(214, 96, 88, 255))
    # a wheat sprig tucked in the pocket
    p.line([(540, 752), (556, 700)], width=5, fill=(196, 150, 72, 255))
    for i in range(3):
        gx, gy = 556 + i * 3, 700 - i * 15
        p.ellipse([gx - 17, gy - 8, gx + 1, gy + 7], fill=(232, 184, 92, 255),
                  outline=(170, 124, 52, 255), width=3)
        p.ellipse([gx - 1, gy - 8, gx + 17, gy + 7], fill=(240, 196, 104, 255),
                  outline=(170, 124, 52, 255), width=3)
    # flour smears all over the apron
    rng = random.Random(31)
    for _ in range(60):
        x = rng.uniform(404, 622)
        y = rng.uniform(630, 846)
        r = rng.uniform(3, 15)
        p.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5],
                  fill=(255, 255, 252, rng.randint(110, 235)))
    p.ellipse([424, 776, 492, 820], fill=(255, 255, 252, 120))

    # neck and head
    p.rr([478, 548, 546, 606], 14, fill=(74, 120, 122, 255),
         outline=(44, 78, 82, 255), width=5)
    # ear dials
    for cx in (348, 676):
        p.circle(cx, 478, 34, fill=(240, 178, 92, 255),
                 outline=(150, 96, 44, 255), width=5)
        p.circle(cx, 478, 15, fill=(196, 116, 52, 255))
    # head shell
    p.rr([356, 356, 668, 578], 108, fill=(250, 238, 214, 255),
         outline=(150, 104, 62, 255), width=6)
    p.ellipse([384, 372, 540, 452], fill=(255, 255, 255, 110))
    # face screen
    p.rr([392, 392, 632, 548], 76, fill=(34, 64, 70, 255),
         outline=(24, 44, 50, 255), width=5)
    p.ellipse([408, 400, 492, 438], fill=(255, 255, 255, 34))
    # left eye: wide, glowing, hopeful
    glow = layer(img)
    Pen(glow).circle(462, 462, 40, fill=(140, 240, 220, 120))
    paste_blurred(img, glow, 14)
    p = Pen(img)
    p.circle(462, 462, 23, fill=(168, 250, 228, 255))
    p.circle(462, 462, 11, fill=(240, 255, 250, 255))
    p.circle(470, 452, 6, fill=(255, 255, 255, 255))
    # right eye: squinting with pride (a happy arc), eyebrow raised
    p.arc([522, 436, 592, 492], 195, 345, width=13, fill=(168, 250, 228, 255))
    p.arc([528, 408, 592, 448], 205, 330, width=9, fill=(168, 250, 228, 230))
    p.arc([428, 412, 496, 452], 215, 325, width=9, fill=(168, 250, 228, 230))
    # rosy cheeks and a proud open smile
    p.ellipse([408, 486, 466, 522], fill=(244, 140, 120, 170))
    p.ellipse([560, 486, 618, 522], fill=(244, 140, 120, 170))
    p.pieslice([476, 472, 552, 536], 12, 168, fill=(255, 214, 170, 255))
    p.arc([476, 472, 552, 536], 12, 168, width=7, fill=(255, 240, 210, 255))
    p.ellipse([496, 506, 534, 528], fill=(214, 110, 100, 255))
    # flour dusted across face and shell: white smear, nose print, speckles
    p.ellipse([404, 368, 548, 404], fill=(255, 255, 252, 175))
    p.ellipse([596, 522, 642, 550], fill=(255, 255, 252, 110))
    p.circle(512, 488, 10, fill=(255, 255, 252, 190))
    rng = random.Random(41)
    for _ in range(46):
        x = rng.uniform(368, 656)
        y = rng.uniform(366, 566)
        if 420 < x < 604 and 420 < y < 540:
            continue  # keep the eyes and smile readable
        r = rng.uniform(2, 6)
        p.circle(x, y, r, fill=(255, 255, 252, rng.randint(80, 190)))
    # a small flour handprint low on the shell, clear of the face
    for dx, dy in [(-11, -13), (0, -16), (11, -13), (19, -3)]:
        p.ellipse([628 + dx - 5, 532 + dy - 9, 628 + dx + 5, 532 + dy + 9],
                  fill=(255, 255, 252, 185))
    p.ellipse([614, 528, 644, 558], fill=(255, 255, 252, 185))


def main():
    img = Image.new("RGBA", (1024 * S, 1024 * S), (250, 222, 168, 255))
    draw_kitchen(img)
    draw_robot(img)
    draw_loaf_and_board(img)
    draw_props(img)
    # flour clouds: one bursting off the loaf, one at the robot's feet
    flour_puff(img, 792, 300, 0.62)
    flour_puff(img, 206, 306, 0.5)
    flour_puff(img, 372, 950, 0.66, alpha=140)
    # drifting flour motes in the warm light
    p = Pen(img)
    rng = random.Random(53)
    for _ in range(90):
        x = rng.uniform(60, 964)
        y = rng.uniform(60, 880)
        r = rng.uniform(1.6, 4.6)
        p.circle(x, y, r, fill=(255, 252, 240, rng.randint(70, 180)))
    # gentle vignette to keep the eye on the pair
    vig = layer(img)
    Pen(vig).ellipse([-260, -200, 1284, 1180], outline=(120, 60, 20, 120), width=180)
    paste_blurred(img, vig, 90)

    out_img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    target = Path("/output/entry.png")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        out_img.save(target, "PNG", optimize=True)
    except OSError:
        target = Path("output/entry.png")
        target.parent.mkdir(parents=True, exist_ok=True)
        out_img.save(target, "PNG", optimize=True)
    os.chmod(target, 0o644)
    print(f"wrote {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
