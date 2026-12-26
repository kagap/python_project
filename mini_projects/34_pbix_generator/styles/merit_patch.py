"""Embroidered scout badges on green canvas cloth: every chart sits in a large patch (round, arch, shield, oval) with a border of thread, the drawings and the letters are satin stitches,
and the pages are small patches on a sash that hangs over the right side."""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, font

CREAM, INK, PINE, RUST, GOLD, NAVY, SKY, BROWN = "#F4E9CE", "#26301F", "#1F5A3F", "#C2482A", "#EBAA2D", "#22365A", "#86B9BC", "#6A4227"
CANVAS, SASH = "#5C7348", "#A8321F"
TAB = [(1062 + i * 25.7, 48 + i * 104) for i in range(7)]
STYLE = dict(tab_boxes=[[x - 46, y - 12, 92, 24] for x, y in TAB], tab_size=11, body=[42, 112, 924, 566], font="Segoe UI Semibold", NAVY=NAVY, TEAL=PINE, ACCENT=RUST, INK=INK, MUTED="#4A4632", BG=CANVAS, CARD=CREAM, EDGE=CREAM,
             nav_text=INK, nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(CREAM, "#F1C25E", "#E0703A"), heat_text="ink", donut_bottom=True, series=["#3F7FB0", RUST, "#3C9A5F", "#C24A7C", "#2F9C9C", GOLD, "#7E5AB0", BROWN])
SLAB = "ROCKEB.TTF,ROCKB.TTF"
SMALL = "ROCKB.TTF,georgiab.ttf"


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def disc(x, y, rx, ry=None, n=220, power=2.0):
    ry = ry or rx
    f = lambda v: math.copysign(abs(v) ** (2 / power), v)
    return [(x + rx * f(math.cos(2 * math.pi * i / n)), y + ry * f(math.sin(2 * math.pi * i / n))) for i in range(n)]


def slab(x, y, w, h, r=26):
    out = []
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        out += [(cx + r * math.cos(math.radians(a + t)), cy + r * math.sin(math.radians(a + t))) for t in range(0, 91, 9)]
    return out


def shield(x, y, w, h, up=False, straight=.6):
    """A shield with its point at the bottom (or at the top)."""
    q = [(0, .035), (.25, .02), (.5, 0), (.75, .02), (1, .035), (1, straight)]
    q += [(.5 + .5 * math.cos(t * math.pi / 2) ** .9, straight + (1 - straight) * math.sin(t * math.pi / 2)) for t in np.linspace(.05, 1, 24)]
    q += [(.5 - .5 * math.cos(t * math.pi / 2) ** .9, straight + (1 - straight) * math.sin(t * math.pi / 2)) for t in np.linspace(.97, .05, 24)] + [(0, straight)]
    return [(x + a * w, y + ((1 - b) if up else b) * h) for a, b in q]


def arch(x, y, w, h, r=26):
    """A window: a flat half oval on top of straight sides."""
    top = [(x + w / 2 - w / 2 * math.cos(t), y + h * .46 - h * .46 * math.sin(t)) for t in np.linspace(0, math.pi, 80)]
    return top + [(x + w, y + h - r), (x + w - r * .3, y + h - r * .3), (x + w - r, y + h), (x + r, y + h), (x + r * .3, y + h - r * .3), (x, y + h - r)]


def ngon(x, y, r, n=6, turn=0):
    return [(x + r * math.cos(math.radians(turn + 360 * i / n)), y + r * math.sin(math.radians(turn + 360 * i / n))) for i in range(n)]


def even(pts, step):
    """Points at equal distances round a closed line."""
    out, need = [], 0.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n = math.dist(a, b)
        t = need
        while t < n:
            out.append((a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n))
            t += step
        need = t - n
    return out


class Cloth:
    def __init__(self):
        rng = np.random.default_rng(3)
        y, x = np.mgrid[0:H * S, 0:W * S]
        k = 5
        over = ((x // k + y // k) % 2).astype(np.float32)
        thread = np.where(over > 0, rng.normal(0, .035, W * S // k + 1)[x // k], rng.normal(0, .035, H * S // k + 1)[y // k]).astype(np.float32)
        round_ = np.where(over > 0, np.sin((x % k + .5) / k * math.pi), np.sin((y % k + .5) / k * math.pi)).astype(np.float32)
        light = 1 + thread + (round_ - .7) * .2 - over * .05
        light *= 1.05 - .22 * (((x / S - 500) / 1000) ** 2 + ((y / S - 300) / 640) ** 2)
        self.a = np.clip(rgb(CANVAS) * light[..., None], 0, 255)

    def mask(self, draw):
        m = Image.new("L", (W * S, H * S), 0)
        draw(ImageDraw.Draw(m))
        return m

    def area(self, pts):
        return self.mask(lambda d: d.polygon([(x * S, y * S) for x, y in pts], fill=255))

    def shadow(self, m, dx=3, dy=6, blur=7, dark=.55):
        s = Image.new("L", m.size, 0)
        s.paste(m, (dx * S, dy * S))
        s = s.resize((W, H)).filter(ImageFilter.GaussianBlur(blur)).resize((W * S, H * S), Image.BILINEAR)
        self.a *= 1 - np.asarray(s, np.float32)[..., None] / 255 * dark

    def stitch(self, m, colour, angle=20, pitch=2.0, length=15, amp=.16, lift=True):
        """Fill a mask with satin stitches that run at an angle."""
        q = m.getbbox()
        if not q:
            return
        if lift:
            b = tuple(max(0, v - 9) if i < 2 else v + 9 for i, v in enumerate(q))
            b = (b[0], b[1], min(b[2], W * S), min(b[3], H * S))
            e = np.asarray(ImageChops.offset(m, 2, 4).crop(b).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
            self.a[b[1]:b[3], b[0]:b[2]] *= 1 - e * .38
        y, x = np.mgrid[q[1]:q[3], q[0]:q[2]].astype(np.float32) / S
        t = math.radians(angle)
        v, u = -x * math.sin(t) + y * math.cos(t), x * math.cos(t) + y * math.sin(t)
        line = np.floor(v / pitch)
        rng = np.random.default_rng(5)
        n = rng.normal(0, 1, 4096).astype(np.float32)
        i = line.astype(int) % 4096
        ends = np.abs(((u + n[i] * 3 + (line % 3) * length / 3) % length) / length - .5) * 2
        light = 1 + amp * (np.sin((v / pitch % 1) * math.pi) - .62) + amp * .28 * n[i] - amp * .8 * (ends > .93)
        c = np.clip(rgb(colour) * light[..., None], 0, 255)
        k = np.asarray(m.crop(q), np.float32)[..., None] / 255
        z = self.a[q[1]:q[3], q[0]:q[2]]
        z[:] = z * (1 - k) + c * k

    def merrow(self, pts, colour, width=13):
        """The thick border of a badge: short threads side by side, across the edge."""
        im = Image.fromarray(np.clip(self.a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        line = even(pts, 1.55)
        n, rng, c = len(line), np.random.default_rng(9), rgb(colour)
        for i, (x, y) in enumerate(line):
            (x1, y1), (x2, y2) = line[i - 3], line[(i + 3) % n]
            k = math.hypot(x2 - x1, y2 - y1) or 1
            ux, uy = (x2 - x1) / k, (y2 - y1) / k
            shade = (1.0, .84, 1.1)[i % 3] + rng.normal(0, .03)
            for a, b, f in ((-.5, .5, .74), (-.36, .3, 1.0), (-.2, .08, 1.16)):
                p = [(x - uy * width * t + ux * 2.2 * (t / 1), y + ux * width * t + uy * 2.2 * (t / 1)) for t in (a, b)]
                d.line([(px * S, py * S) for px, py in p], fill=tuple(int(min(255, max(0, v))) for v in c * shade * f), width=6)
        self.a = np.asarray(im, np.float32).copy()

    def patch(self, pts, field, rim, width=13, calm=True, angle=0):
        m = self.area(pts)
        self.shadow(m)
        self.stitch(m, field, angle, 2.4, 40, .035 if calm else .15, lift=False)
        self.merrow(pts, rim, width)

    def text(self, x, y, t, size, colour, names=SLAB, anchor="ms", edge=None, angle=8):
        f = font(names, size)
        if edge:
            self.stitch(self.mask(lambda d: d.text((x * S, y * S), t, font=f, fill=255, anchor=anchor, stroke_width=round(size * .09 * S), stroke_fill=255)), edge, 60, 1.6, 9)
        self.stitch(self.mask(lambda d: d.text((x * S, y * S), t, font=f, fill=255, anchor=anchor)), colour, angle, 1.6, 30, .15, lift=not edge)

    def bow(self, cx, cy, r, t, size, colour, below=False, names=SMALL, gap=1.5):
        """Letters along a circle: over the top, or under the bottom."""
        f = font(names, size)
        m = Image.new("L", (W * S, H * S), 0)
        ws = [f.getlength(c) / S + gap for c in t]
        a = -sum(ws) / 2 / r
        for c, w in zip(t, ws):
            q = a + w / 2 / r
            n = round(size * S * 2)
            g = Image.new("L", (n, n), 0)
            ImageDraw.Draw(g).text((n / 2, n / 2), c, font=f, fill=255, anchor="mm")
            ang = math.pi / 2 - q if not below else -math.pi / 2 + q
            x, y = cx + r * math.cos(ang), cy - r * math.sin(ang)
            g = g.rotate(math.degrees(-q if not below else q), resample=Image.BICUBIC)
            m.paste(255, (round(x * S - n / 2), round(y * S - n / 2)), g)
            a += w / r
        self.stitch(m, colour, 8, 1.6, 30, .14)

    def shape(self, pts, colour, angle=30, clip=None, **k):
        m = self.area(pts)
        self.stitch(ImageChops.multiply(m, clip) if clip else m, colour, angle, **k)


def pine(c, x, y, h, colour, clip=None):
    c.shape([(x - h * .05, y), (x + h * .05, y), (x + h * .05, y - h * .2), (x - h * .05, y - h * .2)], BROWN, 90, clip)
    for i, (a, b, w) in enumerate(((.12, .55, .30), (.36, .78, .23), (.60, 1.0, .16))):
        c.shape([(x - h * w, y - h * a), (x, y - h * b), (x + h * w, y - h * a), (x, y - h * (a + .05))], colour, 62 if i % 2 else 118, clip)


def peak(c, x, y, w, h, colour, snow, clip=None):
    c.shape([(x - w / 2, y), (x - w * .08, y - h * .93), (x, y - h), (x + w * .1, y - h * .9), (x + w / 2, y)], colour, 64, clip)
    c.shape([(x - w * .17, y - h * .66), (x - w * .08, y - h * .93), (x, y - h), (x + w * .1, y - h * .9), (x + w * .19, y - h * .66), (x + w * .1, y - h * .73), (x + w * .04, y - h * .62), (x - w * .04, y - h * .74), (x - w * .1, y - h * .64)], snow, 100, clip)


def bear(c, x, y, k, colour):
    """A walking bear from the side, looking left."""
    pts = [(-62, -26), (-58, -34), (-48, -40), (-44, -47), (-37, -46), (-34, -41), (-22, -45), (-6, -52), (12, -48), (34, -49), (52, -42), (60, -28), (60, -12), (64, 0), (47, 0), (43, -14), (32, -18), (30, 0), (14, 0), (16, -17), (-4, -16), (-10, 0), (-25, 0), (-22, -18), (-29, -20), (-34, 0), (-48, 0), (-42, -22), (-48, -23), (-60, -21)]
    c.shape([(x + a * k, y + b * k) for a, b in pts], colour, 78)


def sash(c, keys, active):
    (x1, y1), (x2, y2) = TAB[0], TAB[-1]
    f = lambda y: x1 + (x2 - x1) * (y - y1) / (y2 - y1)
    band = [(f(-20) - 60, -20), (f(-20) + 60, -20), (f(740) + 60, 740), (f(740) - 60, 740)]
    m = c.area(band)
    c.shadow(m, -2, 5, 9, .5)
    c.stitch(m, SASH, 62, 3.2, 26, .13, lift=False)
    for s in (-52, 52):
        c.stitch(c.mask(lambda d: [d.line(((f(y) + s) * S, y * S, (f(y + 9) + s) * S, (y + 9) * S), fill=255, width=6) for y in range(-16, 740, 17)]), GOLD, 90, 1.6, 9)
    looks = [lambda x, y: disc(x, y, 45), lambda x, y: ngon(x, y, 48, 6, 0), lambda x, y: slab(x - 45, y - 38, 90, 76, 16), lambda x, y: ngon(x, y, 47, 8, 22.5), lambda x, y: disc(x, y, 48, 38), lambda x, y: slab(x - 45, y - 38, 90, 76, 30), lambda x, y: disc(x, y, 45)]
    for i, k in enumerate(keys):
        x, y = TAB[i]
        c.patch(looks[i](x, y), GOLD if k == active else CREAM, INK if k == active else (PINE, NAVY, BROWN, PINE, NAVY, BROWN, PINE)[i], 8)


def parks(c):
    x, y, r = 296, 362, 276
    c.patch(disc(x, y, r), NAVY, GOLD, 15, calm=False, angle=20)
    inner = disc(x, y, 212)
    m = c.area(inner)
    c.stitch(m, "#F2C77A", 0, 2, 26, .16)
    for y0, col in ((240, "#F0B05A"), (300, "#E88A45"), (352, "#DB6638")):
        c.shape([(60, y0), (560, y0), (560, 620), (60, 620)], col, 0, m)
    c.shape(disc(392, 262, 46), "#FFF0C0", 40, m)
    peak(c, 170, 470, 330, 240, "#6B5A86", CREAM, m)
    peak(c, 330, 480, 380, 200, "#4A5C8C", CREAM, m)
    c.shape([(60, 438), (190, 424), (330, 446), (560, 420), (560, 620), (60, 620)], PINE, 12, m)
    c.shape([(60, 500), (200, 486), (400, 498), (560, 482), (560, 620), (60, 620)], "#3E8FA3", 0, m)
    for a, b, h in ((104, 520, 104), (146, 536, 78), (486, 520, 110), (446, 534, 74)):
        pine(c, a, b, h, "#17452F", m)
    c.merrow(inner, GOLD, 6)
    c.text(296, 446, "94", 176, CREAM, edge=NAVY)
    c.text(296, 516, "million visits", 30, CREAM, edge=NAVY)
    c.bow(x, y, 243, "NATIONAL PARKS OF AMERICA", 27, CREAM)
    c.bow(x, y, 243, "64 PARKS IN 2025", 25, GOLD, below=True)
    c.patch(shield(592, 40, 398, 648), CREAM, RUST, 14)
    bear(c, 794, 646, 1.0, BROWN)
    c.text(791, 100, "The ten busiest", 31, RUST, anchor="ms")


def years(c):
    pts = arch(30, 34, 1000, 656)
    c.patch(pts, CREAM, NAVY, 15)
    c.shape(disc(264, 172, 30), GOLD, 45)
    for i in range(16):
        a = 2 * math.pi * i / 16
        c.shape([(264 + 37 * math.cos(a - .07), 172 + 37 * math.sin(a - .07)), (264 + 53 * math.cos(a), 172 + 53 * math.sin(a)), (264 + 37 * math.cos(a + .07), 172 + 37 * math.sin(a + .07))], RUST, 45)
    c.text(620, 142, "Back over 90 million", 40, RUST)
    c.text(620, 178, "The record is 2024: 94,358,957 visits in all", 20, INK, SMALL)
    c.patch(ngon(118, 118, 88, 6, 0), RUST, GOLD, 11, calm=False)
    c.text(118, 118, "68", 58, CREAM)
    c.text(118, 144, "million", 19, CREAM, SMALL)
    c.text(118, 166, "in 2020", 17, CREAM, SMALL)


def seasons(c):
    c.patch(slab(26, 30, 680, 662, 44), CREAM, PINE, 15)
    c.text(62, 92, "When to go", 44, PINE, anchor="ls")
    c.shape(disc(640, 78, 20), GOLD, 40)
    c.patch(shield(738, 28, 238, 258), SKY, NAVY, 12, calm=False)
    c.text(857, 128, "15%", 68, CREAM, edge=NAVY)
    c.text(857, 164, "of all visits", 21, NAVY, SMALL)
    c.text(857, 190, "in 2025 fell", 21, NAVY, SMALL)
    c.text(857, 216, "in July", 21, NAVY, SMALL)
    c.patch(disc(898, 494, 186), CREAM, RUST, 14)
    for a, h in ((812, 44), (898, 60), (984, 44)):
        pine(c, a, 660 if a == 898 else 634, h, PINE)


def change(c):
    c.patch(shield(24, 26, 476, 668, up=True, straight=.66), CREAM, PINE, 15)
    c.patch(shield(518, 26, 466, 668, straight=.66), CREAM, RUST, 15)
    c.text(262, 148, "+138%", 62, PINE)
    c.text(262, 180, "Redwood, the biggest gain", 18, INK, SMALL)
    c.text(751, 594, "\u201351%", 62, RUST)
    c.text(751, 562 - 24, "Petrified Forest, the biggest loss", 18, INK, SMALL)
    c.text(751, 98, "Lost since 2019", 36, RUST)
    c.text(262, 226, "Grew since 2019", 36, PINE)


def quiet(c):
    c.patch(disc(506, 254, 482, 228, power=3.4), "#DCE8DA", BROWN, 15)
    c.patch(slab(26, 500, 1062, 200, 40), NAVY, GOLD, 13)
    c.shape(disc(1030, 548, 22), GOLD, 40)
    c.shape(disc(1040, 541, 19), NAVY, 0, lift=False, amp=.035)
    for a, b in ((820, 536), (880, 560), (940, 532), (980, 580), (1050, 604)):
        c.shape(ngon(a, b, 5, 4, 0), CREAM, 45)


def paper(c, head):
    c.patch(slab(20, 24, 966, 672, 34), CREAM, RUST, 15)
    c.text(48, 86, head, 42, RUST, anchor="ls")


PAGES = dict(parks=parks, years=years, seasons=seasons, change=change, quiet=quiet, details=lambda c: paper(c, "The whole logbook"), about=lambda c: paper(c, "Good to know"))


def scene(im, d, st, keys, active, title, data):
    c = Cloth()
    sash(c, keys, active)
    PAGES[active](c)
    im.paste(Image.fromarray(np.clip(c.a, 0, 255).astype(np.uint8)))
