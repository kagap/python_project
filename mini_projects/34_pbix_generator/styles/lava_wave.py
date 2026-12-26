"""A risograph print in two inks, fluorescent orange and deep blue: waves and volcanoes as huge plain shapes that meet on the page and print over each other, coarse halftone, a slightly shifted second plate.
Every page is made of two plates (one for each ink) that are multiplied on paper. The pages are halftone dots that grow."""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw

from pbiart_scenes import H, S, W, font

PAPER, BLUE, ORANGE = "#F6F0E1", "#1C2B93", "#FF5C2B"
R = [27, 30, 33, 36, 39, 42, 45]
CX = 1222
CY = [86 + sum(2 * r + 6 for r in R[:i]) + R[i] for i in range(7)]
STYLE = dict(tab_boxes=[[CX - r - 6, y - 12, 2 * r + 12, 24] for r, y in zip(R, CY)], tab_size=11, body=[44, 150, 1100, 520], font="Trebuchet MS", NAVY=BLUE, TEAL=BLUE, ACCENT=ORANGE, INK=BLUE, MUTED=BLUE, BG=PAPER, CARD=PAPER, EDGE=PAPER,
             nav_text=PAPER, nav_active_text=BLUE, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(PAPER, "#FFC9AE", "#FF9A70"), heat_text="ink", donut_bottom=True, series=[BLUE, ORANGE, "#8C95C9", "#FFAE95", "#1B1023", "#5D68B4", "#D9441A", "#C9CDE6"])

BIG = "TCCEB.TTF,impact.ttf"
MID = "TCCB____.TTF,bahnschrift.ttf"


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


class Plate:
    """One ink: 0 = paper, 255 = full ink."""

    def __init__(self):
        self.im = Image.new("L", (W * S, H * S), 0)
        self.d = ImageDraw.Draw(self.im)

    def disc(self, x, y, r, v=255):
        self.d.ellipse([q * S for q in (x - r, y - r, x + r, y + r)], fill=v)

    def poly(self, pts, v=255):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=v)

    def box(self, x, y, w, h, v=255):
        self.d.rectangle((x * S, y * S, (x + w) * S, (y + h) * S), fill=v)

    def text(self, x, y, t, size, v=255, names=BIG, anchor="ls"):
        self.d.text((x * S, y * S), t, font=font(names, size), fill=v, anchor=anchor)

    def ring(self, x, y, r, width, v=255):
        self.d.ellipse([q * S for q in (x - r, y - r, x + r, y + r)], outline=v, width=round(width * S))

    def add(self, mask):
        self.im = ImageChops.lighter(self.im, mask)
        self.d = ImageDraw.Draw(self.im)

    def cut(self, mask):
        self.im = ImageChops.subtract(self.im, mask)
        self.d = ImageDraw.Draw(self.im)


def shape(draw):
    p = Plate()
    draw(p)
    return p.im


def halftone(mask, tone, cell=11, angle=45):
    """The mask filled with dots; tone(x, y) = the share of ink, 0 to 1, on the 1280 x 720 grid."""
    y, x = np.mgrid[0:H * S, 0:W * S].astype(np.float32) / S
    a = math.radians(angle)
    u, v = (x * math.cos(a) + y * math.sin(a)) * 2 * math.pi / cell, (-x * math.sin(a) + y * math.cos(a)) * 2 * math.pi / cell
    dots = (np.cos(u) + np.cos(v)) / 4 + .5
    t = np.clip(tone(x, y), 0, 1)
    ink = np.where(dots > 1 - t, 255, 0) * (t > .02)
    return ImageChops.multiply(Image.fromarray(ink.astype(np.uint8)), mask)


def shifted(im, dx, dy):
    out = Image.new("L", im.size, 0)
    out.paste(im.resize((im.width + 12, im.height + 12)), (dx - 6, dy - 6))
    return out


def press(im, blue, orange):
    """Print both plates: the orange one is a little out of register, and the ink has tiny holes."""
    rng = np.random.default_rng(7)
    out = np.ones((H * S, W * S, 3), np.float32) * rgb(PAPER).astype(np.float32)
    for plate, ink, dx, dy in ((shifted(orange.im, 5, -4), ORANGE, 5, -4), (blue.im, BLUE, 0, 0)):
        a = np.asarray(plate, np.float32) / 255
        speck = np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype(np.uint8)).resize((W * S, H * S), Image.BICUBIC), np.float32) / 255
        a = a * np.where(speck > .985, .72, 1)
        c = rgb(ink).astype(np.float32)
        out *= 1 - a[..., None] * (1 - np.minimum(1, c / rgb(PAPER).astype(np.float32)))
    im.paste(Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)))


def cone(p, x, y, half, left, right, base=730, v=255):
    """A volcano: a flat, slightly notched top and two slopes that open out."""
    a, b = [], []
    for i in range(41):
        t = i / 40
        k = t ** 1.25
        a.append((x - half - (x - half - left) * k, y + (base - y) * t))
        b.append((x + half + (right - x - half) * k, y + (base - y) * t))
    p.poly(a[::-1] + [(x - half * .4, y + half * .3), (x + half * .3, y + half * .2)] + b, v)


def dots(blue, orange, keys, active):
    for i, k in enumerate(keys):
        x, y, r = CX, CY[i], R[i]
        for p in (blue, orange):
            p.disc(x, y, r + 5, 0)
        if k == active:
            orange.disc(x, y, r + 2)
        else:
            blue.disc(x, y, r)


def both(b, o):
    f = shape(lambda p: cone(p, 905, 196, 62, 400, 1500))
    glow = lambda x, y: .78 - np.hypot(x - 905, y - 150) / 520
    o.add(halftone(shape(lambda p: p.box(0, 0, W, 330)), glow, 13, 30))
    o.cut(shape(lambda p: cone(p, 905, 196, 70, 392, 1508)))
    o.add(f)
    b.disc(262, 540, 446)
    b.box(0, 540, 640, 190)
    b.disc(440, 270, 236)
    b.disc(650, 268, 214, 0)
    for x, y, r in ((690, 172, 13), (716, 150, 8), (704, 206, 7), (738, 184, 5), (730, 128, 5)):
        b.disc(x, y, r)
    for r in (236, 258, 286):                                                       # the lines of the water follow the curl
        b.d.arc([q * S for q in (650 - r, 268 - r, 650 + r, 268 + r)], 152, 232, fill=0, width=round(3.4 * S))
    b.text(40, 246, "2,895", 138, 0)
    b.text(44, 302, "TSUNAMIS IN ALL", 30, 0, MID)
    o.text(905, 398, "903", 128, 0, anchor="ms")
    o.text(905, 432, "ERUPTIONS IN ALL", 27, 0, MID, "ms")


def waves(b, o):
    b.box(0, 0, W, H)
    b.disc(470, 392, 352, 0)
    b.disc(150, 470, 250, 0)
    b.box(-10, 470, 420, 280, 0)
    o.add(halftone(shape(lambda p: (p.disc(470, 392, 352), p.disc(150, 470, 250), p.box(-10, 470, 420, 280))), lambda x, y: (y - 600) / 190, 13, 30))
    for r, w in ((388, 9), (406, 4)):                           # the tube, printed over
        o.d.arc([q * S for q in (470 - r, 392 - r, 470 + r, 392 + r)], 196, 420, fill=255, width=round(w * S))
    for i in range(15):                                                             # foam at the lip
        a = math.radians(206 + i * 8.4)
        q = 13 + 6 * math.sin(i * 2.3)
        b.disc(470 + 352 * math.cos(a), 392 + 352 * math.sin(a), q, 0)
    for p in (b, o):
        p.text(856, 196, "524.6 m", 98, 0)
    b.text(860, 232, "THE HIGHEST RUN-UP, ALASKA 1958", 24, 0, MID)


def toll(b, o):
    edge = [(604 + 26 * math.sin(y / 46), y) for y in range(-10, 740, 6)]
    b.poly(edge + [(W + 10, 740), (W + 10, -10)])
    for i in range(100):
        x, y = 62 + (i % 10) * 53, 196 + (i // 10) * 50
        if i < 38:
            o.disc(x, y, 22)
            b.disc(x, y, 22)
        else:
            b.disc(x, y, 13)
    b.text(40, 98, "38 in 100", 104)
    b.text(42, 140, "OF ALL KNOWN TSUNAMI DEATHS: ONE WAVE, 2004", 25, 255, MID)


def fire(b, o):
    o.add(halftone(shape(lambda p: p.box(0, 0, W, H)), lambda x, y: .62 - np.hypot(x - 372, y - 60) / 480, 13, 30))
    o.cut(shape(lambda p: cone(p, 372, 128, 92, -330, 1330)))
    o.add(shape(lambda p: cone(p, 372, 128, 84, -340, 1340)))
    o.box(600, 0, 560, 118, 0)
    b.add(halftone(shape(lambda p: (p.disc(330, 40, 74), p.disc(410, 20, 86), p.disc(262, 10, 60), p.disc(492, -4, 66))), lambda x, y: .75 - (y + 20) / 260, 9, 15))
    b.text(626, 76, "Two in three", 78)
    b.text(628, 112, "ARE OF STRENGTH 2 OR 3, WHERE THE STRENGTH IS KNOWN", 24, 255, MID)


def ring(b, o):
    top = [(x, 522 + 17 * math.sin(x / 58) - 10 * math.sin(x / 131)) for x in range(-10, 1300, 6)]
    b.poly(top + [(1300, 740), (-10, 740)])
    o.add(halftone(shape(lambda p: p.poly([(x, y - 34) for x, y in top] + [(1300, 740), (-10, 740)])), lambda x, y: (y - 456) / 90, 11, 30))
    o.cut(shape(lambda p: p.poly([(x, y + 6) for x, y in top] + [(1300, 740), (-10, 740)])))
    b.text(912, 366, "The ring", 48, 255, anchor="ms")
    o.text(912, 410, "of fire", 58, 255, anchor="ms")


def details(b, o):
    b.disc(1090, -170, 330)
    b.disc(1190, -40, 150)
    o.add(halftone(shape(lambda p: p.box(0, 0, W, 140)), lambda x, y: (x - 420) / 900, 13, 30))
    b.text(44, 112, "Every event", 84)


def about(b, o):
    o.add(shape(lambda p: cone(p, 1010, 34, 40, 780, 1400, 140)))
    b.add(halftone(shape(lambda p: p.box(0, 0, W, 140)), lambda x, y: (x - 690) / 900, 13, 15))
    b.text(44, 112, "About the numbers", 84)


PAGES = dict(both=both, waves=waves, toll=toll, fire=fire, ring=ring, details=details, about=about)


def scene(im, d, st, keys, active, title, data):
    b, o = Plate(), Plate()
    PAGES[active](b, o)
    dots(b, o, keys, active)
    press(im, b, o)
