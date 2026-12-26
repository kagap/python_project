"""A children's picture book: wobbly ink lines, loose watercolour that does not fill them exactly, warm paper. Every page is one scene with an animal in trouble and the same firefighter; the pages are paw prints that walk along the foot."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font, tabs, write

INK, PAPER, RED = "#2E2A33", "#FBF4E2", "#C4492F"
BRICK, OCHRE, BLUE, GREEN, WOOD, GINGER = "#C9583C", "#E9B44C", "#6E9BB5", "#94AE62", "#B98450", "#E8923A"
HEAD, HAND = "ITCKRIST.TTF,segoeprb.ttf", "segoepr.ttf"
STYLE = dict(tab_boxes=[[52 + i * 172, 688 - 8 * (i % 2), 120, 24] for i in range(7)], tab_size=11, body=[60, 120, 1160, 516], font="Trebuchet MS", NAVY=INK, TEAL=BLUE, ACCENT=RED, INK=INK, MUTED="#4E4850", BG=PAPER, CARD="#FFFBF0", EDGE="#E5D9BE",
             nav_text=INK, nav_active_text=RED, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFAEC", "#BFD9DF", "#6FA6BF"), heat_text="ink", donut_bottom=True, series=[BRICK, "#6E9BB5", OCHRE, "#7E9A4C", "#8D6A9F", "#B98450", "#D98A93", "#4F6B7E"])
SPOTS = {}                                     # places measured in Power BI Desktop: where the columns stand


class Book:
    def __init__(self, im, d, seed):
        self.im, self.d, self.r = im, d, np.random.default_rng(seed)
        self.noise = self.field(9) * .55 + self.field(34) * .3 + self.field(150) * .15          # clouds of pigment

    def field(self, n):
        a = Image.fromarray((self.r.random((max(2, n * 9 // 16), n)) * 255).astype("uint8"))
        return np.asarray(a.resize((W, H), Image.BICUBIC), float) / 255

    def wash(self, pts, colour, strength=.9, loose=5, under=None, edge=.5):
        """Watercolour inside the points: moved a little, uneven, darker at its edge. under = the colour that hides what lies below."""
        p = np.array(pts, float)
        if under:
            self.d.polygon([(x * S, y * S) for x, y in p], fill=under)
        c = p.mean(0)
        p = (p - c) * (1 + self.r.uniform(-.015, .02)) + c + self.r.uniform(-loose, loose, 2) * .6
        x0, y0 = np.floor(p.min(0) - 12).astype(int); x1, y1 = np.ceil(p.max(0) + 12).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0:
            return
        m = Image.new("L", (x1 - x0, y1 - y0)); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in p], fill=255)
        n = self.noise[y0:y1, x0:x1]
        soft = np.asarray(m.filter(ImageFilter.GaussianBlur(2.2)), float) / 255 + (n - .5) * .5
        a = np.clip((soft - .42) * 5, 0, 1)
        wide = np.asarray(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(5)), float) / 255
        a = np.clip(a * (.5 + .75 * n + edge * np.clip(1 - wide, 0, 1)) * strength, 0, 1)
        big = np.asarray(Image.fromarray((a * 255).astype("uint8")).resize(((x1 - x0) * S, (y1 - y0) * S), Image.BICUBIC), float)[..., None] / 255
        area = (x0 * S, y0 * S, x1 * S, y1 * S)
        base = np.asarray(self.im.crop(area), float)
        col = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
        self.im.paste(Image.fromarray((base * (1 - big * (1 - col))).astype("uint8")), area[:2])

    def ink(self, pts, w=2.0, closed=False, fill=INK, shake=.9):
        """A pen line that trembles and changes its width."""
        p = np.array(pts, float)
        if closed:
            p = np.vstack([p, p[:1]])
        seg = np.hypot(*np.diff(p, axis=0).T); run = np.r_[0, np.cumsum(seg)]
        n = max(3, int(run[-1] / .55)); t = np.linspace(0, run[-1], n)
        x, y = np.interp(t, run, p[:, 0]), np.interp(t, run, p[:, 1])
        f = self.r.uniform(0, 6.3, 6)
        x = x + shake * (np.sin(t / 17 + f[0]) + .6 * np.sin(t / 7.3 + f[1])) * .6; y = y + shake * (np.sin(t / 19 + f[2]) + .6 * np.sin(t / 6.1 + f[3])) * .6
        q = w * (.85 + .3 * np.sin(t / 23 + f[4]) + .15 * np.sin(t / 5 + f[5])) / 2
        for a, b, c in zip(x * S, y * S, q * S):
            self.d.ellipse((a - c, b - c, a + c, b + c), fill=fill)

    def shape(self, pts, colour=None, w=2.0, curve=True, under=PAPER, strength=.9, loose=5):
        p = smooth(pts) if curve else np.array(pts, float)
        if colour:
            self.wash(p, colour, strength, loose, under)
        elif under:
            self.d.polygon([(x * S, y * S) for x, y in p], fill=under)
        if w:
            self.ink(p, w, True)

    def tube(self, pts, w, colour, line=2.0, end=None):
        """A limb, a tail or a pole along the points."""
        p = smooth(pts, 8, False); g = np.gradient(p, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9
        q = np.linspace(w, end or w, len(p))[:, None] / 2; nrm = np.c_[-g[:, 1], g[:, 0]] * q
        self.shape(np.vstack([p + nrm, (p - nrm)[::-1]]), colour, line, False, loose=3)

    def dot(self, x, y, r, colour=INK, ry=None):
        ry = ry or r
        self.d.ellipse(((x - r) * S, (y - ry) * S, (x + r) * S, (y + ry) * S), fill=colour)

    def text(self, x, y, lines, size=17, fill=INK, face=HAND, gap=1.5, width=None):
        for i, line in enumerate(lines.split("\n")):
            write(self.d, x, y + i * size * gap, line, fit(self.d, line, face, size, width or 1200), fill)

    def title(self, x, y, lines, size, colour=RED, width=900, gap=1.12):
        """Big letters with a splash of colour that misses them a little."""
        for i, line in enumerate(lines.split("\n")):
            f, yy = fit(self.d, line, HEAD, size, width), y + i * size * gap
            write(self.d, x + 2.5, yy + 2.5, line, f, "#F0C9A8"); write(self.d, x, yy, line, f, colour)


def smooth(pts, n=9, closed=True):
    """A line through the points; a point given twice is a corner."""
    p, out, k = np.array(pts, float), [], len(pts)
    at = (lambda i: p[i % k]) if closed else (lambda i: p[min(max(i, 0), k - 1)])
    for i in range(k if closed else k - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + ([] if closed else [p[-1]]))


def place(pts, x, y, s=1.0, flip=0):
    """Local points to the page; flip = the width at which the drawing is mirrored."""
    return [((flip - a if flip else a) * s + x, b * s + y) for a, b in pts]


def ring(cx, cy, rx, ry=None, n=14):
    ry = ry or rx
    return [(cx + rx * math.cos(k * 2 * math.pi / n), cy + ry * math.sin(k * 2 * math.pi / n)) for k in range(n)]


def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def eyes(b, a, c, r, look=(0, 0)):
    for x, y in (a, c):
        b.dot(x, y, r + 1.3); b.dot(x, y, r, "#FFFFFF"); b.dot(x + look[0] * r * .4, y + look[1] * r * .4, r * .55); b.dot(x + look[0] * r * .4 - r * .15, y + look[1] * r * .4 - r * .2, r * .16, "#FFFFFF")


def cat(b, x, y, s):
    P = lambda q: place(q, x, y, s)
    b.tube(P([(72, 122), (96, 126), (112, 108), (102, 88), (112, 72)]), 13 * s, GINGER, end=9 * s)
    b.shape(P([(38, 50), (27, 70), (20, 96), (18, 120), (28, 130), (50, 132), (72, 130), (82, 120), (80, 96), (73, 70), (62, 50)]), GINGER, 2.3)
    b.shape(P([(40, 72), (50, 66), (60, 72), (62, 96), (50, 104), (38, 96)]), None, 0, under="#FFF6E4")
    for q in ([(41, 100), (39, 114), (40, 129)], [(59, 100), (61, 114), (60, 129)], [(24, 88), (32, 90)], [(22, 98), (31, 100)], [(76, 88), (68, 90)], [(78, 98), (69, 100)]):
        b.ink(P(q), 1.8)
    b.shape(P([(22, 30), (20, 2), (20, 2), (38, 15), (50, 13), (62, 15), (80, 2), (80, 2), (78, 30), (74, 46), (62, 55), (50, 57), (38, 55), (26, 46)]), GINGER, 2.3)
    for q in ([(44, 14), (45, 22)], [(50, 13), (50, 23)], [(56, 14), (55, 22)], [(30, 43), (12, 40)], [(30, 46), (13, 49)], [(70, 43), (88, 40)], [(70, 46), (87, 49)]):
        b.ink(P(q), 1.5)
    eyes(b, *P([(38, 32), (62, 32)]), 7 * s, (-.8, 1))
    b.shape(P([(46, 41), (54, 41), (50, 45)]), "#D9707A", 1.2)
    b.shape(P([(46, 48), (50, 47), (54, 48), (53, 53), (47, 53)]), "#8A3B3B", 1.3)


def fox_head(b, x, y, s):
    P = lambda q: place(q, x, y, s)
    b.shape(P([(12, 0), (12, 0), (34, 20), (50, 17), (66, 20), (88, 0), (88, 0), (90, 34), (96, 52), (74, 66), (50, 84), (26, 66), (4, 52), (10, 34)]), "#DD6B2F", 2.3)
    for m in (0, 100):
        Q = lambda q: place(q, x, y, s, m)
        b.shape(Q([(6, 52), (24, 46), (40, 56), (47, 80), (26, 67)]), None, 0, under="#FFF8E8")
        b.shape(Q([(17, 9), (17, 9), (29, 22), (18, 30)]), "#5A3A3A", 1.2)
    eyes(b, *P([(34, 42), (66, 42)]), 6.2 * s, (.9, -.4))
    b.dot(*P([(50, 79)])[0], 6 * s, INK, 4.6 * s)
    b.ink(P([(24, 34), (32, 31), (40, 33)]), 1.9); b.ink(P([(76, 34), (68, 31), (60, 33)]), 1.9)


def pigeon(b, x, y, s):
    P = lambda q: place(q, x, y, s)
    b.shape(P([(58, 36), (62, 8), (84, -22), (84, -22), (90, -8), (104, -14), (102, 0), (114, 0), (106, 14), (112, 20), (88, 42)]), "#8FA3B5", 2)
    b.shape(P([(12, 12), (20, 2), (32, 5), (38, 20), (54, 30), (86, 38), (128, 44), (128, 44), (126, 58), (96, 60), (70, 72), (46, 70), (28, 56), (22, 38), (14, 24)]), "#9DB0C0", 2.2)
    b.shape(P([(19, 26), (34, 20), (42, 32), (38, 44), (25, 42)]), "#6B9A86", 0, under=None)
    b.shape(P([(46, 38), (60, 20), (70, -6), (70, -6), (80, 6), (90, 2), (92, 16), (100, 18), (92, 40), (70, 54)]), "#B9C7D2", 2)
    b.shape(P([(12, 13), (0, 18), (0, 18), (13, 21)]), OCHRE, 1.6)
    q = P([(23, 13)])[0]
    b.dot(*q, 6 * s); b.dot(*q, 4.8 * s, "#FFFFFF"); b.dot(q[0] - s, q[1] + s, 2.4 * s)
    for a in ([(56, 70), (54, 84), (46, 88)], [(54, 84), (60, 89)], [(68, 70), (69, 84), (62, 89)], [(69, 84), (76, 88)]):
        b.ink(P(a), 2, fill="#B4513C")


def dog_head(b, x, y, s):
    P = lambda q: place(q, x, y, s)
    b.shape(P([(28, 60), (30, 84), (28, 104), (72, 104), (70, 84), (72, 60)]), "#C79A66", 2.2)
    b.shape(P([(30, 12), (50, 6), (70, 12), (79, 32), (76, 52), (64, 66), (50, 70), (36, 66), (24, 52), (21, 32)]), "#C79A66", 2.3)
    b.shape(P([(34, 46), (50, 38), (66, 46), (66, 60), (50, 68), (34, 60)]), None, 1.4, under="#FFF6E4")
    for m in (0, 100):
        b.shape(place([(31, 10), (14, 14), (2, 36), (4, 56), (16, 60), (24, 44), (27, 26)], x, y, s, m), "#8A5B36", 2.2)
    eyes(b, *P([(38, 30), (62, 30)]), 6.4 * s, (.8, -.8))
    b.dot(*P([(50, 45)])[0], 7 * s, INK, 5 * s); b.ink(P([(50, 49), (50, 56), (42, 59)]), 1.8); b.ink(P([(50, 56), (58, 59)]), 1.8)
    b.shape(P([(46, 58), (54, 58), (55, 68), (50, 72), (45, 68)]), "#E08A8F", 1.4)
    b.ink(P([(30, 21), (37, 17)]), 2); b.ink(P([(70, 21), (63, 17)]), 2)


def horse(b, x, y, s):
    P, brown = (lambda q: place(q, x, y, s)), "#A9704A"
    b.tube(P([(27, 58), (8, 72), (4, 96), (12, 122)]), 13 * s, "#4B3730", end=5 * s)
    for q in ([(56, 98), (62, 126), (54, 150)], [(130, 98), (140, 124), (132, 148)], [(38, 92), (34, 124), (44, 154)], [(146, 90), (162, 114), (154, 140)]):
        b.tube(P(q), 15 * s, brown, end=9 * s); a = P(q[-1:])[0]
        b.shape(rect(a[0] - 7 * s, a[1] - 3 * s, 14 * s, 10 * s), "#4B3730", 1.8, False)
    b.shape(P([(199, 50), (194, 63), (178, 62), (166, 54), (160, 70), (151, 90), (138, 104), (100, 112), (62, 106), (38, 102), (22, 84), (23, 62), (40, 51), (80, 57), (108, 54), (126, 36), (144, 14), (152, 1), (152, 1), (160, 14), (180, 27)]), brown, 2.4)
    for k in range(9):
        a = P([(148 - k * 4.6, 12 + k * 5)])[0]
        b.ink([a, (a[0] - 9 * s, a[1] + 1 * s), (a[0] - 13 * s, a[1] + 12 * s)], 2.8, fill="#4B3730")
    a = P([(166, 31)])[0]
    b.dot(*a, 6 * s); b.dot(*a, 4.8 * s, "#FFFFFF"); b.dot(a[0] + s, a[1] + 1.6 * s, 2.5 * s)
    b.dot(*P([(192, 50)])[0], 1.8 * s); b.ink(P([(194, 57), (184, 56)]), 1.6)


def man(b, x, y, s, hands, feet, look=1, face=True):
    """The firefighter: head at x, y; hands and feet are given from there. The same one on every page."""
    P, coat = (lambda q: place(q, x, y, s)), "#4C5D7A"
    for i, (fx, fy) in enumerate(feet):
        hip = -9 if i == 0 else 9
        b.tube(P([(hip, 72), ((hip + fx) / 2 + 6 * look, (72 + fy) / 2 - 3), (fx, fy)]), 17 * s, coat, end=14 * s)
        q = P([(fx, fy)])[0]
        b.shape([(q[0] - 9 * s, q[1] - 5 * s), (q[0] + 8 * s, q[1] - 5 * s), (q[0] + (15 if look > 0 else 9) * s, q[1] + 9 * s), (q[0] - (9 if look > 0 else 15) * s, q[1] + 9 * s)], "#3A3540", 2, False)
    b.shape(P([(-14, 20), (0, 16), (14, 20), (22, 40), (21, 80), (0, 84), (-21, 80), (-22, 40)]), coat, 2.3)
    b.shape(P([(-21, 58), (0, 62), (21, 58), (21, 67), (0, 71), (-21, 67)]), "#F2D544", 1.6, under="#FFF3A6")
    for i, (hx, hy) in enumerate(hands):
        sh = -17 if i == 0 else 17
        b.tube(P([(sh, 29), ((sh + hx) / 2 + (-5 if i == 0 else 5), (29 + hy) / 2 + 5), (hx, hy)]), 14 * s, coat, end=12 * s)
        q = P([(hx, hy)])[0]
        b.shape(ring(*q, 7 * s, n=8), "#EFC09A", 1.8)
    b.shape(P(ring(0, 2, 16, 17)), "#F2C7A2", 2.2)
    if face:
        for k in (-1, 1):
            b.dot(*P([(5 * look + k * 5.5, 0)])[0], 2.1 * s)
        b.shape(P(ring(7 * look, 6, 5, 4, 8)), "#E79A7E", 1.5)
        b.shape(P([(6 * look, 10), (14 * look, 13), (6 * look, 16), (-4 * look, 14)]), "#7A4B32", 1.4, under="#B07A55")
    b.shape(P([(-20, -5), (-17, -20), (-6, -28), (6, -28), (17, -20), (20, -5)]), "#F4C430", 2.3, under="#FFE88A")
    b.shape(P([(-24, -6), (0, -9), (24, -6), (24 + 4 * look, -1), (0, -3), (-24 + 4 * look, -1)]), "#F4C430", 2, under="#FFE88A")
    b.shape(P([(-3, -33), (3, -33), (4, -9), (-4, -9)]), "#D9A520", 1.5, False, under="#FFE88A")


def ladder(b, x0, y0, x1, y1, w=34, step=22, colour=WOOD, line=2.0, pale=False):
    a = np.array([x1 - x0, y1 - y0], float); n = np.hypot(*a); u = a / n; v = np.array([-u[1], u[0]]) * w / 2; o = np.array([x0, y0], float)
    for k in np.arange(step * .7, n - 6, step):
        q = o + u * k
        b.ink([q - v, q + v], 1.4 if pale else 4.2, fill="#C9B89A" if pale else INK)
        if not pale:
            b.ink([q - v, q + v], 2.0, fill="#D9A873")
    for sgn in (-1, 1):
        q = [o + v * sgn, o + v * sgn + a]
        if pale:
            b.ink(q, 1.5, fill="#C9B89A")
        else:
            m = np.array([-u[1], u[0]]) * 3
            b.shape([q[0] - m, q[0] + m, q[1] + m, q[1] - m], colour, line, False, loose=2)


def paw(b, x, y, s, colour, turn=0):
    c, n = math.cos(turn), math.sin(turn)
    P = lambda q: [(x + (u * c - v * n) * s, y + (u * n + v * c) * s) for u, v in q]
    b.wash(smooth(P([(0, -1), (8, 4), (10, 11), (4, 13), (0, 11), (-4, 13), (-10, 11), (-8, 4)])), colour, 1.15, 1, PAPER)
    for u, v, r in ((-11, -2, 3.6), (-4.5, -9, 4), (4.5, -9, 4), (11, -2, 3.6)):
        b.wash(P(ring(u, v, r, r * 1.35, 12)), colour, 1.15, .6, PAPER)


def cloud(b, x, y, s):
    b.shape(place([(0, 20), (10, 8), (26, 10), (38, -4), (58, 0), (66, 10), (84, 10), (90, 22), (70, 28), (40, 27), (14, 29)], x, y, s), "#D7E4E6", 1.6, strength=.6)


def grass(b, y, colour=GREEN, x0=0, x1=W):
    b.wash([(x0 - 10, y + 6), ((x0 + x1) / 2, y - 6), (x1 + 10, y + 4), (x1 + 10, 662), (x0 - 10, 662)], colour, .8, 3)
    for k in range(int((x1 - x0) / 26)):
        x = x0 + 10 + k * 26 + b.r.uniform(-8, 8); q = y + b.r.uniform(4, 20)
        b.ink([(x - 4, q - 7), (x, q)], 1.2, fill="#5F7A3A"); b.ink([(x + 5, q - 8), (x + 1, q)], 1.2, fill="#5F7A3A")


def scene(im, d, st, keys, active, title, data):
    b = Book(im, d, 7 + keys.index(active))
    b.wash(rect(-20, -20, W + 40, H + 40), "#F1DDB4", .3, 0)
    globals()["page_" + active if "page_" + active in globals() else "page_plain"](b, active)
    x = np.abs(np.arange(W * S) / S - 640)                                     # the fold of the book and the edges of its pages
    shade = 1 - .13 * np.exp(-(x / 15) ** 2) - .05 * np.exp(-(x / 60) ** 2)
    im.paste(Image.fromarray((np.asarray(im, float) * shade[None, :, None]).astype("uint8")))
    for k in range(3):
        b.ink([(4 + k * 4, 0), (4 + k * 4, H)], .9, fill="#CDBB95", shake=.4); b.ink([(W - 4 - k * 4, 0), (W - 4 - k * 4, H)], .9, fill="#CDBB95", shake=.4)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on = keys[i] == active
        paw(b, x + w / 2, y - 13, 1.25 if on else 1.05, RED if on else "#8C7B6B", .35 if i % 2 else .1)
        if on:
            b.ink([(x + 26, y + h + 1), (x + w / 2, y + h + 3), (x + w - 26, y + h)], 2.2, fill=RED)


def page_cat(b, active):
    b.wash(smooth([(-60, -60), (-60, -60), (1340, -60), (1340, -60), (1300, 330), (1100, 400), (760, 320), (400, 410), (-20, 350)]), "#BBD6DC", .7, 0)
    cloud(b, 742, 62, 1.1); cloud(b, 1130, 40, 1.0)
    b.ink([(24, 606), (925, 605)], 2.4); b.wash([(20, 632), (640, 626), (930, 630), (935, 654), (20, 656)], BRICK, .6, 2)                     # the long roof under the columns
    for k in range(30):
        b.ink([(26 + k * 30, 644), (34 + k * 30, 653), (48 + k * 30, 653), (56 + k * 30, 644)], 1.2, fill="#9A4630")
    b.shape([(915, 655), (985, 452), (1262, 452), (1262, 655)], BRICK, 2.3, False)
    for r in range(7):
        y = 478 + r * 26
        for x in range(int(985 - (y - 452) * .34) + 8, 1240, 30):
            b.ink([(x, y - 8), (x + 5, y), (x + 20, y), (x + 26, y - 8)], 1.2, fill="#8E3F2B")
    b.shape(rect(1072, 262, 128, 230), "#D0694B", 2.4, False)
    for r in range(12):
        b.ink([(1074, 281 + r * 18), (1198, 281 + r * 18)], 1.1, fill="#8E3F2B")
        for x in range(1090 + 14 * (r % 2), 1196, 30):
            b.ink([(x, 281 + r * 18), (x, 297 + r * 18)], 1.1, fill="#8E3F2B")
    b.shape(rect(1060, 244, 152, 22), "#B9553A", 2.4, False)
    cat(b, 1078, 85, 1.22)
    ladder(b, 958, 655, 1052, 236, 36)
    man(b, 1000, 330, 1.12, [(12, -30), (46, -22)], [(-16, 122), (14, 96)])
    b.title(56, 62, "There is a cat\non the roof again!", 60, width=680)
    b.text(60, 196, "In 2019 the firefighters of London were called to 604 animals.\nIn 2025 they were called to 1,414. More than half of all the calls,\n53 in 100 since 2009, were for a cat.", 17)
    for x, c, t in ((60, BRICK, "Calls for a cat"), (222, "#6E9BB5", "Calls for all other animals")):
        b.wash(ring(x + 8, 292, 9), c, 1.15, 1); b.text(x + 26, 292, t, 14)


def page_fox(b, active):
    b.wash(smooth([(-60, -60), (-60, -60), (1340, -60), (1340, -60), (1300, 430), (820, 480), (300, 440), (-20, 500)]), "#F3D9A0", .55, 0)
    grass(b, 636)
    x0, x1, n, top, foot = SPOTS.get("fox", (59, 846, 12, 218, 607))
    for y in (330, 520):                                                       # the rails, then the pickets that the columns fill
        b.shape(rect(30, y, 1230, 20), WOOD, 1.8, False, strength=.55)
    step = (x1 - x0) / n
    tx = x0 + step * (n + 1.5)
    b.tube([(tx - 6, 420), (tx + 4, 330), (tx + 30, 270), (tx + 12, 222)], 40, "#DD6B2F", end=12)          # the tail behind the fence
    b.shape([(tx + 18, 262), (tx + 32, 246), (tx + 24, 224), (tx + 12, 216), (tx + 4, 234)], None, 2, under="#FFF8E8")
    for k in range(n + 1 + int((1250 - x1) / step)):
        x, w = x0 + step * (k + .5), step * .74
        if k < n:
            b.shape([(x - w / 2, foot), (x - w / 2, top + 16), (x, top - 8), (x + w / 2, top + 16), (x + w / 2, foot)], None, 1.6, False, under="#FFFAEC")
        elif x + w / 2 < 1256 and not 1 <= k - n <= 1:
            b.shape([(x - w / 2, 640), (x - w / 2, 330), (x, 306), (x + w / 2, 330), (x + w / 2, 640)], WOOD, 2.2, False, strength=.75)
    hx = x0 + step * (n + 1.5)
    fox_head(b, hx - 66, 400, 1.32)
    man(b, 1176, 408, 1.2, [(-84, 42), (-52, 74)], [(-30, 176), (26, 178)], -1)
    b.shape([(1068, 452), (1056, 440), (1036, 446), (1040, 458), (1058, 464)], "#8FA3B5", 2)
    b.title(56, 66, "A fox in the fence", 66, width=780)
    b.text(60, 128, "Some look through a gap, and then the head is stuck. The firefighters had 894 calls\nfor a fox in all: 32 in 2019, and 132 in only ten months of 2026.", 17, width=790)


def page_pigeon(b, active):
    b.wash(smooth([(-60, -60), (-60, -60), (1340, -60), (1340, -60), (1310, 560), (1000, 600), (500, 640), (-20, 610)]), "#C3DCE2", .75, 0)
    x, y, w, h = 36, 196, 866, 402                                              # the net that holds the table
    b.d.polygon([(a * S, c * S) for a, c in rect(x + 10, y + 10, w - 20, h - 20)], fill="#FFFBF0")
    for k in range(int(w / 22) + 1):
        for q in (y + 2, y + h - 12):
            b.ink([(x + k * 22, q), (x + 11 + k * 22, q + 10), (x + 22 + k * 22, q)], 1.3, fill="#7E6B52", shake=.4)
    for r in (rect(x, y, w, h), rect(x + 12, y + 12, w - 24, h - 24)):
        b.ink(r, 2.6, True, "#6B5843")
    for a, c in (((x, y), (0, 128)), ((x + w, y), (960, 40)), ((x + w, y + h), (956, 640)), ((x, y + h), (8, 640))):
        b.ink([a, c], 2.6, fill="#6B5843")
    b.shape(rect(954, -10, 14, 668), WOOD, 2, False)
    pigeon(b, 1010, 118, 1.5)
    for k in range(9):                                                         # the loose piece of net around the bird
        b.ink(smooth([(968, 50 + k * 30), (1040, 74 + k * 30), (1120, 84 + k * 26), (1215 - k * 5, 60 + k * 24)], 8, False), 1.3, fill="#6B5843")
        b.ink(smooth([(982 + k * 28, 52), (986 + k * 27, 130), (980 + k * 25, 220), (984 + k * 22, 296 - k * 5)], 8, False), 1.3, fill="#6B5843")
    ladder(b, 1210, 656, 1190, 330, 36)
    man(b, 1146, 372, 1.12, [(-46, -52), (38, -6)], [(24, 150), (54, 118)], -1)
    b.shape([(1088, 316), (1078, 288), (1084, 286), (1096, 310)], "#8FA3B5", 1.8); b.shape([(1094, 316), (1104, 288), (1098, 286), (1088, 310)], "#8FA3B5", 1.8)
    b.title(56, 60, "Pigeon in a net", 64, width=780)
    b.text(60, 124, "The firefighters had 2,813 calls for a bird in all. June is the busiest month. Two of three birds are stuck high up.", 17, width=850)


def page_dog(b, active):
    grass(b, 30)
    pond = smooth([(40, 330), (110, 190), (300, 124), (520, 128), (690, 190), (850, 300), (960, 440), (930, 590), (760, 640), (420, 646), (150, 620), (44, 500)])
    b.d.polygon([(a * S, c * S) for a, c in pond], fill="#F4F8F2"); b.wash(pond, "#9CCAD8", .75, 3); b.ink(pond, 2.6, True)
    b.wash(smooth([(20, 20), (300, 6), (760, 14), (786, 90), (400, 116), (22, 108)]), "#FBF4E2", .5, 0, PAPER)
    for q in ((716, 505, 60), (722, 600, 90), (846, 586, 70), (880, 430, 40)):
        b.ink([(q[0], q[1]), (q[0] + q[2] / 4, q[1] - 5), (q[0] + q[2] / 2, q[1]), (q[0] + q[2] * .75, q[1] - 5), (q[0] + q[2], q[1])], 1.8, fill="#4B7F92")
    dog_head(b, 752, 420, 1.32)
    b.shape([(744, 552), (780, 544), (820, 550), (860, 543), (896, 553), (890, 578), (820, 586), (750, 578)], "#9CCAD8", 0, under="#E3F0EE")
    b.ink(smooth([(738, 554), (768, 544), (796, 554), (826, 544), (856, 554), (884, 544), (906, 554)], 8, False), 2.2, fill="#4B7F92")
    b.ink(smooth([(750, 570), (790, 564), (826, 572), (866, 564), (894, 570)], 8, False), 1.6, fill="#4B7F92")
    man(b, 1140, 372, 1.3, [(-62, 34), (-34, 62)], [(-26, 168), (24, 170)], -1)
    b.ink(smooth([(1096, 452), (1040, 476), (1000, 452), (958, 512)], 10, False), 2.6, fill="#6B5843")
    b.shape(ring(946, 524, 30, 24), RED, 2.2, under="#FFFFFF"); b.shape(ring(946, 524, 14, 11), "#9CCAD8", 1.8, under="#E3F0EE")
    for k in (0, 90, 180, 270):
        a = math.radians(k + 45); b.ink([(946 + 15 * math.cos(a), 524 + 12 * math.sin(a)), (946 + 29 * math.cos(a), 524 + 23 * math.sin(a))], 5, fill="#FFFBF0")
    b.shape(rect(906, 34, 348, 274), None, 0, False, under="#FFFBF0"); b.ink(rect(906, 34, 348, 274), 2.2, True)           # the sign on the bank
    b.shape(rect(1010, 308, 12, 60), WOOD, 1.8, False); b.shape(rect(1206, 308, 12, 60), WOOD, 1.8, False)
    b.title(56, 56, "The dog in the pond", 58, width=700)


def page_horse(b, active):
    b.wash(smooth([(-60, -60), (-60, -60), (1340, -60), (1340, -60), (1310, 400), (900, 470), (400, 420), (-20, 480)]), "#F4D7B0", .6, 0)
    b.wash(smooth(ring(1180, 90, 52)), "#EDB04A", .8, 0)
    grass(b, 642)
    b.shape([(610, 28), (614, 14), (1064, 52), (1060, 74)], RED, 2.2, False)                         # the arm of the crane
    for k in range(9):
        x = 632 + k * 46; b.ink([(x, 20 + k * 3.8), (x + 23, 40 + k * 3.8), (x + 46, 24 + k * 3.8)], 1.6, fill="#8A2F1E")
    b.ink([(796, 34), (796, 86)], 2.8); b.shape(ring(796, 92, 9), "#8FA3B5", 2)
    b.ink([(796, 100), (766, 176)], 2.6); b.ink([(796, 100), (834, 174)], 2.6)
    horse(b, 662, 98, 1.38)
    b.shape([(760, 176), (838, 174), (834, 252), (762, 250)], "#F2D544", 2.2, False, under="#FFF3A6")
    b.ink(smooth([(930, 172), (990, 210), (1052, 196), (1094, 220)], 10, False), 2.4, fill="#6B5843")
    man(b, 1144, 178, 1.12, [(-46, 40), (-24, 60)], [(-24, 158), (24, 160)], -1)
    b.shape([(1030, 356), (1140, 350), (1240, 358), (1240, 372), (1040, 374)], GREEN, 0, under=None)
    x0, x1, n, top, foot = SPOTS.get("horse", (75, 586, 9, 262, 592))
    step = (x1 - x0) / n
    for k in range(n):                                                          # nine ladders, and the columns climb them
        ladder(b, x0 + step * (k + .5), foot, x0 + step * (k + .5), top, step * .72, 17, pale=True)
    b.shape(rect(622, 386, 632, 262), None, 0, False, under="#FFFBF0"); b.ink(rect(622, 386, 632, 262), 2.2, True)
    b.title(56, 62, "Up goes the horse!", 58, width=560)
    b.text(60, 124, "A horse needs more hands and more hours:\n748 pounds a call on average, against 417\nfor all animals. Nobody paid this: it is the time\nof the engines at a standard price.", 16, width=560)


def page_plain(b, active):
    b.wash([(0, 0), (1280, 0), (1280, 100), (700, 120), (0, 96)], "#C9DDE0", .6, 0)
    b.title(60, 60, "Every call, line by line" if active == "details" else "How this book was made", 46, width=900)
    if active == "details":
        b.shape(rect(40, 110, 1200, 536), None, 0, False, under="#FFFBF0"); b.ink(rect(40, 110, 1200, 536), 2.2, True)
        fox_head(b, 1090, 22, 1.0); b.shape(rect(1060, 100, 160, 16), WOOD, 2, False)
    else:
        b.shape(rect(40, 110, 1200, 536), None, 0, False, under="#FFFBF0"); b.ink(rect(40, 110, 1200, 536), 2.2, True)
        cat(b, 1092, 20, .82); b.ink([(1080, 110), (1200, 110)], 2.2)
