"""Children's pavement chalk on grey asphalt: grainy pastel strokes, hopscotch fields that carry the charts and the pages, and real-looking holes that break the street open down to the old brick."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, font

WHITE, PINK, YELLOW, BLUE, GREEN, ORANGE, LILAC, ROAD = "#F6F2E8", "#F99BBF", "#FBE36B", "#86CDF4", "#9FE096", "#FFAE6E", "#C9A8F0", "#515357"
SEVEN = [PINK, YELLOW, BLUE, GREEN, ORANGE, LILAC, WHITE]
CELL, X0 = 72, 1122                                                    # the hopscotch at the right edge: 1 | 2 3 | 4 | 5 6 | 7
ROW = [606, 504, 402, 300, 198]
FIELD = [(X0 + 36, ROW[0]), (X0, ROW[1]), (X0 + CELL, ROW[1]), (X0 + 36, ROW[2]), (X0, ROW[3]), (X0 + CELL, ROW[3]), (X0 + 36, ROW[4])]
STYLE = dict(tab_boxes=[[x + 2, y + 66, CELL - 4, 26] for x, y in FIELD], tab_size=11, body=[56, 124, 1016, 560], font="Trebuchet MS", NAVY="#2B2D31", TEAL=BLUE, ACCENT=PINK, INK=WHITE, MUTED="#E2DED3", BG=ROAD, CARD="#33353A", EDGE="#6B6E74",
             nav_text=WHITE, nav_active_text="#25262A", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#2B2D31", "#7C5A68", "#C2587F"), heat_text="ink", donut_bottom=True, series=[YELLOW, PINK, BLUE, GREEN, ORANGE, LILAC, WHITE, "#7FD9CC"])
FAT, HAND = "ARLRDBD.TTF", "segoeprb.ttf"
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def noise(gen, a, b, w, h):
    return np.asarray(Image.fromarray((gen.random((max(2, a), max(2, b))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255


@lru_cache(None)
def grain():
    """How high the stones of the street stand: chalk stays on the high ones."""
    gen = np.random.default_rng(4); w, h = W * S, H * S
    return noise(gen, h // 4, w // 4, w, h) * .55 + noise(gen, h // 9, w // 9, w, h) * .3 + gen.random((h, w)) * .15


def street(im):
    gen = np.random.default_rng(8); w, h = W * S, H * S; g = grain()
    v = (g - .5) * .46 + (noise(gen, 4, 7, w, h) - .5) * .16 + (noise(gen, 30, 50, w, h) - .5) * .06
    px = rgb(ROAD)[None, None] * (1 + v)[..., None]
    im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")))
    d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(2600):                                              # single light and dark stones
        x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(1.5, 4.5); c = r.choice(["#74777C", "#686B70", "#3B3D41", "#424448", "#7C7871"])
        d.polygon([(x + q * math.cos(a) * r.uniform(.6, 1.2), y + q * math.sin(a) * r.uniform(.6, 1.2)) for a in (0, 1.2, 2.4, 3.6, 5)], fill=c)


class Chalk:
    """Everything of one colour is drawn on a mask first and then rubbed onto the stones."""
    def __init__(self, im, colour, force=.62, dust=.30):
        self.im, self.colour, self.force, self.dust = im, colour, force, dust
        self.m = Image.new("L", im.size); self.d = ImageDraw.Draw(self.m)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        b = self.m.getbbox()
        if not b:
            return
        b = (max(0, b[0] - 60), max(0, b[1] - 60), min(W * S, b[2] + 60), min(H * S, b[3] + 60)); m = self.m.crop(b)
        a = np.asarray(m.filter(ImageFilter.GaussianBlur(1.8)), float) / 255; g = grain()[b[1]:b[3], b[0]:b[2]]
        a = a * np.clip((g - (.80 - self.force)) * 7, .10, 1)
        halo = np.asarray(m.filter(ImageFilter.GaussianBlur(17)), float) / 255 * self.dust * np.clip((g - .36) * 4, 0, 1)
        self.im.paste(Image.new("RGB", m.size, self.colour), b[:2], Image.fromarray((np.clip(np.maximum(a, halo), 0, .96) * 255).astype("uint8")))

    def line(self, pts, width=5, seed=1, wob=1.2, twice=True):
        """A hand-drawn line; most go over it twice."""
        r = random.Random(seed)
        for k in range(2 if twice else 1):
            out = []
            for (a, b), (c, e) in zip(pts, pts[1:]):
                n = max(2, int(math.hypot(c - a, e - b) / 14))
                out += [(a + (c - a) * i / n + r.gauss(0, wob * .5), b + (e - b) * i / n + r.gauss(0, wob * .5)) for i in range(n + 1)]
            ox, oy = (r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6)) if k else (0, 0)
            q = [((x + ox) * S, (y + oy) * S) for x, y in out]; wd = width * (.6 if k else 1)
            self.d.line(q, fill=255, width=round(wd * S), joint="curve")
            for x, y in (q[0], q[-1]):
                e = wd * S / 2; self.d.ellipse((x - e, y - e, x + e, y + e), fill=255)

    def rect(self, x, y, w, h, width=5, seed=1):
        o = 5; r = random.Random(seed); j = lambda: r.uniform(-2, 2)
        for i, (a, b, c, e) in enumerate(((x - o, y, x + w + o, y), (x + w, y - o, x + w, y + h + o), (x + w + o, y + h, x - o, y + h), (x, y + h + o, x, y - o))):
            self.line([(a + j(), b + j()), (c + j(), e + j())], width, seed * 7 + i)

    def rub(self, x, y, w, h, seed=1, step=7, width=6, slope=.55):
        """Fill a field with slanted strokes."""
        r = random.Random(seed); t = -h * slope
        while t < w:
            a, b = (x + t + h * slope, y), (x + t, y + h)
            if a[0] > x + w:
                k = (a[0] - x - w) / (h * slope); a = (x + w, y + h * k)
            if b[0] < x:
                k = (x - b[0]) / (h * slope); b = (x, y + h - h * k)
            self.line([(a[0] + r.uniform(-2, 1), a[1] + r.uniform(-1, 3)), (b[0] + r.uniform(-1, 2), b[1] + r.uniform(-3, 1))], width, seed + int(t * 9), .7, False); t += step * r.uniform(.8, 1.2)

    def text(self, x, y, text, size, anchor="lm", fnt=HAND, width=None):
        f = font(fnt, size)
        while width and self.d.textlength(text, font=f) > width * S:
            size -= 1; f = font(fnt, size)
        self.d.text((x * S, y * S), text, font=f, fill=255, anchor=anchor); return self.d.textlength(text, font=f) / S

    def ring(self, cx, cy, rx, ry=None, width=5, seed=1, a=0, b=360):
        ry = ry or rx; n = 40
        self.line([(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)], width, seed, .9)


def fat(im, x, y, text, size, colours, width=None, seed=1):
    """Big block letters: each one outlined, rubbed full with slanted strokes and a little crooked. Returns the right end."""
    f = font(FAT, size); d = ImageDraw.Draw(im); gap = 3
    total = lambda: sum(d.textlength(c, font=f) / S + gap for c in text)
    while width and total() > width:
        size -= 1; f = font(FAT, size)
    r = random.Random(seed); masks = {}
    k = 0
    for c in text:
        w = d.textlength(c, font=f) / S
        if c != " ":
            col = colours[k % len(colours)]; k += c.isalnum(); p = 40; q = Image.new("L", (round(w * S) + 2 * p, round(size * S * 1.3) + 2 * p))
            ImageDraw.Draw(q).text((p, q.height / 2), c, font=f, fill=255, anchor="lm")
            solid = np.asarray(q, float); inner = np.asarray(q.filter(ImageFilter.MinFilter(2 * round(size * S / 60) + 3)), float)
            yy, xx = np.mgrid[0:q.height, 0:q.width]; t = size * S / 13
            wave = (np.sin((xx + yy * .55 + 5 * np.sin(yy / 31)) * 2 * math.pi / t) > -.55) * 1.0
            q = Image.fromarray(np.clip(solid - inner + inner * (.5 + .5 * wave), 0, 255).astype("uint8")).rotate(r.uniform(-3.2, 3.2), Image.BICUBIC)
            m = masks.setdefault(col, Image.new("L", im.size)); at = (round(x * S) - p, round((y + r.uniform(-2, 2)) * S) - q.height // 2)
            m.paste(255, (at[0], at[1], at[0] + q.width, at[1] + q.height), q)
        x += w + gap
    for col, m in masks.items():
        with Chalk(im, col, .60, .34) as c:
            c.m = m
    return x


def hole(im, cx, cy, rx, ry, seed=1, ring=.70, cracks=7):
    """A hole in the street: broken asphalt, a course of old brick, dark earth in the middle (inside `ring` of the size)."""
    gen = np.random.default_rng(seed); r = random.Random(seed); d = ImageDraw.Draw(im)
    for i in range(cracks):                                            # cracks run out from the edge
        a = 2 * math.pi * (i + r.random() * .7) / cracks; p = [(cx + rx * .93 * math.cos(a), cy + ry * .93 * math.sin(a))]
        for _ in range(r.randrange(4, 9)):
            a += r.uniform(-.55, .55) * .8; q = r.uniform(9, 22); p.append((p[-1][0] + q * math.cos(a), p[-1][1] + q * math.sin(a)))
        for j, (u, v) in enumerate(zip(p, p[1:])):
            wd = max(3, 11 - j * 1.6); d.line((u[0] * S + 3, u[1] * S + 4, v[0] * S + 3, v[1] * S + 4), fill="#5B5E63", width=round(wd * .7)); d.line((u[0] * S, u[1] * S, v[0] * S, v[1] * S), fill="#17181A", width=round(wd))
    x0, y0, x1, y1 = (round(v * S) for v in (max(0, cx - rx * 1.3), max(0, cy - ry * 1.3), min(W, cx + rx * 1.3), min(H, cy + ry * 1.3)))
    w, h = x1 - x0, y1 - y0; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = (xx + x0) / S, (yy + y0) / S
    rad = (np.abs((X - cx) / rx) ** 2.5 + np.abs((Y - cy) / ry) ** 2.5) ** .4
    big, mid, fine = noise(gen, 5, 7, w, h) - .5, noise(gen, h // 60 + 2, w // 60 + 2, w, h) - .5, noise(gen, h // 14, w // 14, w, h) - .5
    f = rad + big * .16 + mid * .09 + fine * .025
    k = min(rx, ry); step = 13 / k                                     # the wall of asphalt is as thick on every hole
    px = np.asarray(im.crop((x0, y0, x1, y1)), float).copy()
    rim = (f > 1) & (f < 1 + 4 / k); px[rim] *= 1.45                    # a light, broken edge
    stones = noise(gen, h // 8, w // 8, w, h); inside = f <= 1
    lit = np.clip(((X - cx) / rx + (Y - cy) / ry) * .5 + .5, 0, 1)       # light comes from the top left
    wall = rgb("#6A6B6D")[None, None] * ((.42 + .75 * lit) * (.72 + .56 * stones))[..., None]
    bw, bh, mort = 46, 20, 2.6; row = np.floor((Y + X * .06) / bh); Xb = X - Y * .06 + (row % 2) * bw / 2; col = np.floor(Xb / bw)
    u, v = Xb - col * bw, (Y + X * .06) - row * bh; e = np.minimum(np.minimum(u, bw - u), np.minimum(v, bh - v)) + fine * 2.4
    tone = ((np.sin(row * 12.9 + col * 78.2) * 43758.5) % 1); tint = ((np.sin(row * 39.3 + col * 11.1) * 24634.6) % 1)
    brick = (rgb("#B4553A")[None, None] * (1 - tint[..., None]) + rgb("#8E3B2E")[None, None] * tint[..., None]) * ((.78 + .42 * tone) * (.80 + .40 * stones) * np.clip(.7 + (e - mort) / 7, .7, 1.05))[..., None]
    brick = np.where((e < mort)[..., None], rgb("#A79A86")[None, None] * (.55 + .5 * stones)[..., None], brick)
    earth = rgb("#231C19")[None, None] * (.86 + .30 * noise(gen, h // 10, w // 10, w, h) + .2 * (mid))[..., None]
    g = f + ((tone - .5) * .10)                                         # whole bricks are missing at the inner edge
    low = g < ring
    body = np.where((f > 1 - step)[..., None], wall, np.where(low[..., None], earth, brick))

    def shade(mask, dx, dy, blur):
        q = Image.fromarray((mask * 255).astype("uint8")); z = Image.new("L", q.size, 255); z.paste(q, (dx * S, dy * S))
        z = np.asarray(z.filter(ImageFilter.GaussianBlur(blur)), float) / 255; return z
    s = shade(f > 1 - step * .2, 9, 13, 14); body = body * np.where((f > 1 - step), 1, 1 - .72 * s)[..., None]
    s = shade((g >= ring), 5, 7, 7); body = body * np.where(low, 1 - .6 * s, 1)[..., None]
    lip = (g >= ring) & (g < ring + 2.2 / k) & (f <= 1 - step); body[lip] *= .62
    px = np.where(inside[..., None], body, px)
    im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")), (x0, y0)); d = ImageDraw.Draw(im)
    for _ in range(26 if cracks else 0):                                                # loose crumbs around the edge
        a, q, z = r.uniform(0, 6.28), r.uniform(1.05, 1.22), r.uniform(1.5, 5); x, y = cx + rx * q * math.cos(a), cy + ry * q * math.sin(a)
        p = [(x + z * math.cos(t) * r.uniform(.7, 1.2), y + z * math.sin(t) * r.uniform(.6, 1)) for t in (0, 1, 2, 3.2, 4.3, 5.4)]
        d.polygon([((i + 1.6) * S, (j + 2.2) * S) for i, j in p], fill="#1C1D1F"); d.polygon([(i * S, j * S) for i, j in p], fill=r.choice(["#6C6E72", "#5A5C60", "#A0523C"]))


def stick(im, x, y, length, deg, colour, r=6):
    """A real piece of chalk that lies on the street."""
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); P = lambda u, v: ((x + u * c - v * s) * S, (y + u * s + v * c) * S); d = ImageDraw.Draw(im)
    sh = Image.new("L", im.size); ImageDraw.Draw(sh).line([(x * S + 9, y * S + 13), (P(length, 0)[0] + 9, P(length, 0)[1] + 13)], fill=170, width=2 * r * S); im.paste(Image.new("RGB", im.size, "#121314"), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
    for k in range(-r, r):
        t = 1 - ((k + 2.4) / (r + 2.6)) ** 2 * .42; d.line([P(0, k), P(length, k)], fill=tuple(int(min(255, v * t)) for v in rgb(colour)), width=S + 2)
    e = P(length, 0); d.ellipse((e[0] - 2.4 * S, e[1] - r * S, e[0] + 2.4 * S, e[1] + r * S), fill=tuple(int(v * .86) for v in rgb(colour)))


def hopscotch(im, keys, active):
    for i, (x, y) in enumerate(FIELD[:len(keys)]):
        on = keys[i] == active
        if on:
            with Chalk(im, SEVEN[i], .86, .25) as c:
                c.rub(x + 3, y + 3, CELL - 6, 96, i + 3, 6, 8); c.d.rounded_rectangle(((x + 5) * S, (y + 67) * S, (x + CELL - 5) * S, (y + 95) * S), 20, fill=255)
        with Chalk(im, WHITE) as c:
            c.rect(x, y, CELL, 102, 4, i + 11)
        if on:
            with Chalk(im, "#25262A", .9, 0) as c:
                c.text(x + CELL / 2, y + 36, str(i + 1), 44, "mm", FAT)
        else:
            fat(im, x + CELL / 2 - 14, y + 36, str(i + 1), 44, [SEVEN[i]], None, i)
    with Chalk(im, WHITE) as c:
        c.ring(X0 + CELL, ROW[4], 72, 62, 4, 9, 180, 360); c.line([(X0, ROW[4]), (X0 + 36, ROW[4])], 4, 3); c.line([(X0 + 108, ROW[4]), (X0 + 144, ROW[4])], 4, 4)
        c.text(X0 + CELL, ROW[4] - 26, "home", 19, "mm")
    if active in keys:                                                 # the marker stone
        x, y = FIELD[keys.index(active)]; d = ImageDraw.Draw(im); q = [(x + 60 + 9 * math.cos(t) * k, y + 14 + 7 * math.sin(t) * k) for t, k in ((0, 1), (.9, 1.1), (1.8, .95), (2.8, 1.1), (3.8, 1), (4.7, .9), (5.5, 1.1))]
        d.polygon([((a + 2) * S, (b + 3) * S) for a, b in q], fill="#17181A"); d.polygon([(a * S, b * S) for a, b in q], fill="#C96A4C"); d.line([((a) * S, (b) * S) for a, b in q[3:6]], fill="#EBA184", width=5)


def flake(c, x, y, r, seed):
    for i in range(3):
        a = math.pi * i / 3 + .2; c.line([(x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))], 3.4, seed + i, .5, False)
        for s in (-1, 1):
            u, v = x + s * r * .6 * math.cos(a), y + s * r * .6 * math.sin(a)
            for t in (-.8, .8):
                c.line([(u, v), (u + s * r * .36 * math.cos(a + t), v + s * r * .36 * math.sin(a + t))], 2.8, seed, .3, False)


def snail(im, x, y, k):
    P = lambda *p: [(x + a * k, y + b * k) for a, b in p]
    spiral = [(x + (6 + t * 6.1) * k * math.cos(t), y - 44 * k + (6 + t * 6.1) * k * math.sin(t)) for t in np.arange(0, 6.6 * math.pi / 2.2, .14)]
    with Chalk(im, ORANGE, .60) as c:
        c.d.ellipse([(x - 70 * k) * S, (y - 114 * k) * S, (x + 70 * k) * S, (y + 24 * k) * S], fill=120)
    with Chalk(im, GREEN, .66) as c:
        body = P((-120, 40), (-84, 22), (-30, 26), (40, 28), (86, 16), (104, -18), (112, -58), (134, -66), (152, -48), (148, -14), (128, 22), (98, 42), (30, 48), (-60, 47), (-120, 40))
        c.d.polygon([(a * S, b * S) for a, b in body], fill=235)
        c.line(P((122, -60), (116, -104)), 5, 3); c.line(P((140, -60), (152, -100)), 5, 4)
        for a, b in P((116, -108), (153, -104)):
            c.d.ellipse(((a - 7) * S, (b - 7) * S, (a + 7) * S, (b + 7) * S), fill=255)
    with Chalk(im, PINK, .74) as c:
        c.line(spiral, 7 * k, 2, .6)
    with Chalk(im, "#25262A", .9, 0) as c:
        c.ring(x + 134 * k, y - 38 * k, 8, 7, 2.6, 3, 20, 160)


def scene(im, d, st, keys, active, title, data):
    street(im)
    if active == "city":
        hole(im, 312, 474, 300, 232, 7, .74)
        x = fat(im, 28, 80, "2,824,299", 112, [YELLOW, PINK, BLUE, GREEN, ORANGE], 690, 4)
        with Chalk(im, WHITE) as c:
            c.text(34, 172, "potholes filled in Chicago, in all, since 2019", 25, width=640)
        with Chalk(im, BLUE, .55, .2) as c:                             # the lake beside the city
            for i, (x, y) in enumerate(((968, 150), (1010, 196), (986, 250), (1040, 292), (1064, 236))):
                c.line([(x + t, y + 5 * math.sin(t / 7)) for t in range(0, 50, 4)], 3.4, i, .3, False)
            c.text(1022, 112, "the lake", 17, "mm")
        stick(im, 556, 236, 48, 24, PINK); stick(im, 604, 224, 30, 118, YELLOW)
    elif active == "march":
        fat(im, 28, 62, "March", 84, [PINK, YELLOW, BLUE, GREEN, ORANGE], None, 5)
        with Chalk(im, WHITE) as c:
            c.text(330, 46, "is the month of the pothole:", 24, width=390); c.text(330, 84, "over four times as many as in September", 24, width=390)
        a, b = MONTHS; w = (b - a) / 12
        cols = [BLUE, BLUE, GREEN, GREEN, GREEN, YELLOW, YELLOW, YELLOW, ORANGE, ORANGE, ORANGE, BLUE]
        with Chalk(im, WHITE) as c:
            c.rect(a, 486, b - a, 54, 4, 3)
            for i in range(1, 12):
                c.line([(a + i * w, 484), (a + i * w, 542)], 4, i)
        for i in range(12):
            with Chalk(im, cols[i], .78, .2) as c:
                c.rub(a + i * w + 3, 489, w - 6, 48, i + 5, 6, 8)
            with Chalk(im, "#25262A", .92, 0) as c:
                c.text(a + (i + .5) * w, 505, str(i + 1), 24, "mm", FAT); c.text(a + (i + .5) * w, 528, "Jan,Feb,Mar,Apr,May,Jun,Jul,Aug,Sep,Oct,Nov,Dec".split(",")[i], 11.5, "mm")
        with Chalk(im, BLUE) as c:
            c.rect(748, 196, 352, 398, 4, 6)
            for i, (x, y, r) in enumerate(((772, 60, 20), (1070, 46, 26), (1090, 134, 14))):
                flake(c, x, y, r, i)
        fat(im, 806, 66, "After the frost", 40, [BLUE, WHITE], 240, 8)
        with Chalk(im, WHITE) as c:
            c.text(764, 120, "Each dot is a winter. 2024/25 had the", 15, width=310); c.text(764, 146, "fewest such days and the fewest potholes.", 15, width=310)
    elif active == "areas":
        fat(im, 28, 58, "Rogers Park", 66, [YELLOW, ORANGE, PINK], 520, 6)
        with Chalk(im, WHITE) as c:
            c.text(32, 114, "has 21 times as many as O'Hare, for its size.", 21, width=520)
        for x, n, name, num, col in ((604, 21, "Rogers Park", "9,180", YELLOW), (862, 1, "O'Hare", "441", BLUE)):
            with Chalk(im, col) as c:
                c.rect(x, 34, 150, 150, 5, x)
            with Chalk(im, WHITE) as c:
                c.text(x + 160, 62, name, 14, width=92); c.text(x + 160, 118, "potholes", 13); c.text(x + 160, 138, "in one", 13); c.text(x + 160, 158, "square km", 13)
            with Chalk(im, col, .72) as c:
                c.text(x + 160, 90, num, 27, fnt=FAT)
            for i in range(n):
                p, q = (x + 21 + i % 5 * 27, 34 + 21 + i // 5 * 27) if n > 1 else (x + 75, 109)
                hole(im, p, q, 9.5, 8.5, 40 + i, .1, 0)
        with Chalk(im, WHITE, .8, .15) as c:
            c.text(604, 210, "one hole = 441 potholes", 15)
        with Chalk(im, GREEN) as c:
            c.rect(596, 232, 500, 464, 5, 4)
    elif active == "streets":
        r = random.Random(3)
        fat(im, 28, 60, "Western Avenue", 70, [WHITE, YELLOW], 620, 7)
        with Chalk(im, WHITE) as c:
            c.text(32, 116, "42,507 potholes, north and south together", 21, width=600)
        with Chalk(im, YELLOW, .60, .2) as c:                           # the centre line of a street
            for i in range(9):
                c.line([(664, 26 + i * 78), (664, 70 + i * 78)], 8, i)
        hole(im, 886, 512, 204, 194, 19, .84)
        with Chalk(im, PINK) as c:
            c.text(690, 42, "One job in seven", 27, width=400); c.text(690, 82, "fills nearly half of the holes.", 23, width=400)
        stick(im, 1052, 290, 42, 64, GREEN)
    elif active == "waiting":
        fat(im, 28, 62, "27 days", 96, [GREEN, PINK, ORANGE], None, 9)
        with Chalk(im, WHITE) as c:
            c.text(420, 44, "Half of the jobs in November", 21, width=330); c.text(420, 78, "had waited longer than that.", 21, width=330)
        snail(im, 560, 278, 1.08)
        with Chalk(im, WHITE, .5, .2) as c:                             # its trail
            c.line([(t, 326 + 4 * math.sin(t / 23)) for t in range(40, 430, 8)], 5, 5, .5); c.line([(t, 338 + 3 * math.sin(t / 19)) for t in range(90, 420, 8)], 3, 6, .5)
        with Chalk(im, LILAC) as c:
            c.line([(772, 34), (772, 690)], 5, 4)
    else:
        x, y, w, h = st["body"]
        q = Image.new("L", im.size); ImageDraw.Draw(q).rounded_rectangle(((x - 22) * S, (y - 14) * S, (x + w + 22) * S, (y + h + 20) * S), 24, fill=255)
        im.paste(Image.new("RGB", im.size, "#15161A"), (0, 0), q.filter(ImageFilter.GaussianBlur(9)).point(lambda v: v * 8 // 10)); im.paste(Image.new("RGB", im.size, "#2B2D31"), (0, 0), q)   # a fresh patch of asphalt
        fat(im, 40, 58, "Every repair" if active == "details" else "How it was counted", 58, [BLUE, GREEN, YELLOW, PINK], 900, 3)
        stick(im, 980, 62, 60, 14 if active == "details" else -18, ORANGE)
    hopscotch(im, keys, active)


MONTHS = (34, 726)                                                     # left and right end of the plot of the two month charts
