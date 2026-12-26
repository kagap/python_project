"""An architect's section drawing on tracing paper: graphite and red pencil. One tower stands at the left edge of every page, from the spire on the first page down to the basement on the last; the pages are the buttons of its lift."""
import math

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, font

INK, RED, PAPER = "#33383F", "#C8321F", "#EFECE2"
STOPS = ["S", "4", "3", "2", "1", "G", "B"]
STYLE = dict(tab_boxes=[[60, 216 + 44 * i, 86, 28] for i in range(7)], tab_size=12, body=[262, 118, 990, 560], font="Trebuchet MS", NAVY=INK, TEAL="#6F7780", ACCENT=RED, INK=INK, MUTED="#4C535B", BG=PAPER, CARD="#F7F5EE", EDGE="#C9C5B8",
             nav_text=INK, nav_active_text=RED, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F7F5EE", "#E9C7BC", "#D66A58"), heat_text="ink", donut_bottom=True, series=["#4C535B", RED, "#A9AFB4", "#D98B7B", "#7B8791", "#E6B8AC", "#22262B", "#C7CBCE"])
HAND, CAPS = "segoepr.ttf", "GOTHIC.TTF"
# the plot of the first page: left edge, width of one decade, ground line and pixels for a metre (measured on a photograph of the page)
PLOT = dict(x=275.2, step=69.39, base=642.7, m=0.656)
RECORD = [("Park Row", 119), ("Met Life", 213), ("Woolworth", 241), ("Chanin", 198), ("Empire State", 455.1), ("Altino Arantes", 161.2), ("Palace of Culture", 230), ("875 N Michigan", 344), ("Willis", 442.1), ("US Bank", 310.3), ("Oriental Pearl", 468), ("World Financial", 492), ("Burj Khalifa", 828), ("Merdeka 118", 678.8)]


class Pencil:
    def __init__(self, im, seed):
        self.im, self.r = im, np.random.default_rng(seed)
        self.m = {c: Image.new("L", im.size, 0) for c in (INK, RED)}
        self.d = {c: ImageDraw.Draw(m) for c, m in self.m.items()}

    def noise(self, n):
        a = Image.fromarray((self.r.random((max(2, n * 9 // 16), n)) * 255).astype("uint8"))
        return np.asarray(a.resize(self.im.size, Image.BICUBIC), "float32") / 255

    def paper(self):
        base = np.array([int(PAPER[i:i + 2], 16) for i in (1, 3, 5)], "float32")
        t = 1 + (self.noise(9) - .5) * .02 + (self.noise(60) - .5) * .015 + (self.noise(900) - .5) * .035
        self.im.paste(Image.fromarray(np.clip(base * t[..., None], 0, 255).astype("uint8")))

    def line(self, pts, w=1.0, tone=190, c=INK, twice=True, wob=.45, over=0):
        """A hand drawn line: slightly uneven, gone over twice; over = how far it runs past its ends."""
        pts = [np.array(p, float) for p in pts]
        if over:
            u = (pts[-1] - pts[0]) / (np.linalg.norm(pts[-1] - pts[0]) or 1)
            pts[0], pts[-1] = pts[0] - u * over, pts[-1] + u * over
        for k in range(2 if twice else 1):
            q = []
            for a, b in zip(pts, pts[1:]):
                n = max(1, int(np.linalg.norm(b - a) / 26))
                q += [a + (b - a) * i / n for i in range(n)]
            q = np.array(q + [pts[-1]]) + self.r.normal(0, wob * (.55 if k == 0 else 1), (len(q) + 1, 2))
            self.d[c].line([tuple(p * S) for p in q], fill=int(tone * (1 if k == 0 else .62)), width=max(1, round(w * S * (1 if k == 0 else .7))), joint="curve")

    def rect(self, x, y, wide, high, **k):
        for a, b in (((x, y), (x + wide, y)), ((x + wide, y), (x + wide, y + high)), ((x + wide, y + high), (x, y + high)), ((x, y + high), (x, y))):
            self.line([a, b], over=k.get("over", 2), **{q: v for q, v in k.items() if q != "over"})

    def arc(self, cx, cy, r, a0=0, a1=360, ry=None, **k):
        n = max(10, int(abs(a1 - a0) / 7))
        self.line([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + (ry or r) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], wob=.22, **k)

    def poly(self, pts, **k):
        self.line(list(pts) + [pts[0]], **k)

    def clear(self, pts):
        """Rub out what is inside, so that a shape can stand in front."""
        for d in self.d.values():
            d.polygon([(x * S, y * S) for x, y in pts], fill=0)

    def hatch(self, pts, gap=5, turn=45, tone=95, w=.7, c=INK):
        a = np.array(pts, float); lo, hi = a.min(0), a.max(0)
        b = tuple(int(q) for q in (max(0, lo[0] * S), max(0, lo[1] * S), min(W * S, hi[0] * S + 1), min(H * S, hi[1] * S + 1)))
        if b[2] <= b[0] or b[3] <= b[1]:
            return
        o0, size = np.array(b[:2], float), (b[2] - b[0], b[3] - b[1])
        m = Image.new("L", size, 0); ImageDraw.Draw(m).polygon([tuple(np.array(q) * S - o0) for q in pts], fill=255)
        t = Image.new("L", size, 0); d = ImageDraw.Draw(t)
        mid, r = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2 + gap
        u, v = np.array([math.cos(math.radians(turn)), -math.sin(math.radians(turn))]), np.array([math.sin(math.radians(turn)), math.cos(math.radians(turn))])
        for i in range(int(2 * r / gap) + 1):
            o = mid + v * (i * gap - r + self.r.normal(0, gap * .08))
            d.line([tuple((o - u * r) * S - o0), tuple((o + u * r) * S - o0)], fill=int(tone * self.r.uniform(.75, 1.1)), width=max(1, round(w * S)))
        new = np.maximum(np.asarray(self.m[c].crop(b)), np.minimum(np.asarray(t), np.asarray(m)))
        self.m[c].paste(Image.fromarray(new), b[:2])

    def text(self, x, y, t, size, c=INK, tone=235, names=HAND, anchor="lm", bold=0):
        f = font(names, size)
        self.d[c].text((x * S, y * S), t, font=f, fill=tone, anchor=anchor, stroke_width=round(bold * S))
        return self.d[c].textlength(t, font=f) / S

    def caps(self, x, y, t, size, c=INK, width=990, bold=.7):
        """Big drafted letters between two guide lines; y = the middle of the letters."""
        while self.d[c].textlength(t, font=font(CAPS, size)) > width * S:
            size -= .5
        n = self.text(x, y, t, size, c, 240, CAPS, bold=bold)
        for q in (-.37, .37):
            self.line([(x - 12, y + size * q), (x + n + 22, y + size * q)], w=.5, tone=85, twice=False)
        return n

    def flush(self):
        grain = np.clip(.42 + self.noise(1500) * .95, 0, 1) * np.clip(.78 + self.noise(200) * .4, 0, 1)
        for c, m in self.m.items():
            a = np.asarray(m, "float32") * grain
            self.im.paste(Image.new("RGB", self.im.size, c), (0, 0), Image.fromarray(np.clip(a * 1.4, 0, 255).astype("uint8")))


def person(p, x, y, h=21, c=INK, arm=0):
    """A tiny figure as architects draw them."""
    p.arc(x, y - h * .9, h * .09, w=.9, tone=230, c=c, twice=False)
    p.line([(x - h * .13, y), (x - h * .04, y - h * .42), (x - h * .13, y - h * .75), (x + h * .13, y - h * .75), (x + h * .04, y - h * .42), (x + h * .15, y)], w=.9, tone=225, c=c, twice=False, wob=.15)
    if arm:
        p.line([(x + h * .12, y - h * .72), (x + arm * h * .4, y - h * .62)], w=.9, tone=225, c=c, twice=False, wob=.15)


def tree(p, x, y, h):
    p.line([(x, y), (x, y - h * .45)], w=1.3)
    for i in range(3):
        p.arc(x + (i - 1) * h * .13, y - h * (.62 + .1 * (i % 2)), h * .24, tone=140, w=.8)


def slab(p, x0, x1, y):
    p.line([(x0, y), (x1, y)], w=1.3, tone=215); p.line([(x0, y + 5), (x1, y + 5)], w=1, tone=190)
    p.hatch([(x0, y), (x1, y), (x1, y + 5), (x0, y + 5)], gap=3, tone=150)


def rooms(p, kind, y0, y1, x0=150, x1=227):
    """The floors right of the lift."""
    y, i = y0, 0
    while y < y1:
        slab(p, x0, x1, y)
        f, q = y, i % 4
        if kind == "studio" or q == 0:
            p.line([(x0 + 12, f - 13), (x0 + 36, f - 19)], w=1.3); p.line([(x0 + 24, f - 16), (x0 + 18, f)], w=.8); p.line([(x0 + 24, f - 16), (x0 + 32, f)], w=.8); person(p, x0 + 50, f, 24, RED if i % 5 == 0 else INK, -1)
        elif q == 1:
            for k in range(4):
                p.rect(x0 + 8 + k * 12, f - 26, 10, 26, w=.6, tone=130, over=0, twice=False)
            person(p, x0 + 66, f, 23)
        elif q == 2:
            p.line([(x0 + 10, f - 11), (x0 + 46, f - 11)], w=1.2); p.line([(x0 + 13, f - 11), (x0 + 13, f)], w=.8); p.line([(x0 + 43, f - 11), (x0 + 43, f)], w=.8); person(p, x0 + 60, f, 23, arm=-1); p.rect(x0 + 20, f - 22, 13, 9, w=.7, over=0, twice=False)
        else:
            p.arc(x0 + 18, f - 20, 7, tone=140, w=.7); p.line([(x0 + 18, f), (x0 + 18, f - 14)], w=1); person(p, x0 + 40, f, 23, arm=1); person(p, x0 + 58, f, 22)
        y += 46; i += 1


def tower(p, keys, active):
    k = keys.index(active); left, right = 14, 232
    spire, ground, deep = k == 0, k == len(keys) - 2, k == len(keys) - 1
    top, foot = (168 if spire else 0), (644 if ground else 560 if deep else H)
    if spire:
        for w0, y0, y1 in ((92, 118, 168), (56, 78, 118), (26, 52, 78)):
            p.rect(123 - w0, y0, 2 * w0, y1 - y0, w=1.4, tone=215); n = int(w0 // 9) * 2
            for j in range(1, n):
                x = 123 - w0 + j * 2 * w0 / n; p.line([(x, y0), (x, y1)], w=.5, tone=120, twice=False)
        p.line([(119, 52), (123, 6)], w=1.2); p.line([(127, 52), (123, 6)], w=1.2); p.line([(123, 14), (123, 0)], w=1.6, c=RED)
        for j in range(5):
            p.line([(119.5 + j * .6, 46 - j * 8), (126.5 - j * .6, 40 - j * 8)], w=.6, tone=130, twice=False)
    rooms(p, "studio" if active == "studio" else "plain", top + 46 if spire else 58 if deep else 46 if ground else 30, foot + (40 if not (ground or deep) else -4))
    for x in (left, right):
        s = 5 if x == left else -5
        p.line([(x, top), (x, foot)], w=1.9, tone=235); p.line([(x + s, top), (x + s, foot)], w=1, tone=190)
    if spire:
        p.line([(left, top), (right, top)], w=1.8)
    if ground:
        p.hatch([(0, 690), (W, 690), (W, 720), (0, 720)], gap=9, turn=52, tone=75)
        p.line([(0, 690), (W, 690)], w=2.2, tone=245)
        for x in (left, right):
            p.line([(x, foot), (x, 690)], w=1.9, tone=235)
        person(p, 192, 690, 30, RED, -1); person(p, 244, 690, 29); slab(p, 150, 227, 644)
    if deep:
        for q in ([(232, 14), (250, 14), (250, 720), (232, 720)], [(0, 14), (14, 14), (14, 720), (0, 720)], [(0, 566), (232, 566), (232, 720), (0, 720)]):
            p.hatch(q, gap=7, turn=52, tone=95)
        p.line([(0, 12), (W, 12)], w=2.2, tone=245); p.rect(4, 556, 238, 16, w=1.8, tone=235)
        for x in (34, 78, 122, 166, 210):
            q = [(x - 9, 574), (x + 9, 574), (x + 9, 706), (x, 718), (x - 9, 706)]
            p.clear(q); p.poly(q, w=1.4); p.hatch(q, gap=6, turn=-40, tone=110)
    # the lift: shaft, ropes, cabin and the plate with the buttons
    p.clear([(22, top + 4), (149, top + 4), (149, foot - 5), (22, foot - 5)])
    for x in (22, 150):
        p.line([(x, top), (x, foot)], w=1.3, tone=210)
    for x in (30, 34):
        p.line([(x, 528), (x, foot)], w=.6, tone=150, twice=False)
    p.rect(28, 196, 116, 330, w=1.6, tone=225)
    for x, y in ((34, 202), (138, 202), (34, 520), (138, 520)):
        p.arc(x, y, 2.2, w=.7, tone=200)
    if not spire:
        p.line([(86, 0), (86, 122)], w=.8, tone=160); p.rect(52, 122, 68, 62, w=1.4, tone=215); person(p, 71, 184, 36, RED); person(p, 101, 184, 33)
    for i in range(len(keys)):
        y, on = 228 + 44 * i, i == k
        c = RED if on else INK
        if on:
            p.hatch([(47 + 11 * math.cos(a / 8 * math.pi), y + 11 * math.sin(a / 8 * math.pi)) for a in range(16)], gap=3, tone=90, c=RED)
        p.arc(47, y, 12.5, w=2 if on else 1.3, c=c, tone=230)
        p.text(47, y - .5, STOPS[i], 12.5, c, 250, "GOTHICB.TTF", "mm")


def elevation(p, i, x, base, h, w):
    """The record tower of a decade, drawn from the ground up; h = its height in pixels, w = half of the place it may use."""
    P = lambda a, b: (x + a * w, base - b * h)

    def body(*q):
        p.poly([P(a, b) for a, b in q] + [P(-a, b) for a, b in q[::-1]], w=1.1, tone=225)

    def ribs(a, b0, b1, n, top=None):
        for j in range(n + 1):
            t = -1 + 2 * j / n; p.line([P(a * t, b0), P((top or a) * t, b1)], w=.45, tone=120, twice=False, wob=.15)

    def floors(a, b0, b1, n, top=None):
        for j in range(n):
            t = j / n; q = a + ((top or a) - a) * t; p.line([P(-q, b0 + (b1 - b0) * t), P(q, b0 + (b1 - b0) * t)], w=.4, tone=100, twice=False, wob=.15)

    if i == 0:
        body((.8, 0), (.8, .8)); ribs(.8, 0, .8, 9); floors(.8, .1, .8, 6)
        for s in (-1, 1):
            p.poly([P(s * .72, .8), P(s * .72, .91), P(s * .55, 1), P(s * .38, .91), P(s * .38, .8)], w=1)
    elif i == 1:
        body((.42, 0), (.42, .73), (.48, .74), (.48, .78), (.34, .79), (.1, .94), (.06, 1)); ribs(.42, 0, .7, 5); floors(.42, .05, .7, 12); p.arc(*P(0, .56), 5.5, w=1, tone=220)
    elif i == 2:
        body((.85, 0), (.85, .47), (.42, .47), (.42, .8), (.32, .81), (.28, .88), (.07, .97), (.03, 1)); ribs(.85, 0, .46, 9); ribs(.42, .47, .8, 5); floors(.4, .5, .8, 6)
    elif i == 3:
        body((.8, 0), (.8, .3), (.62, .3), (.62, .45), (.45, .45), (.45, .93), (.36, .93), (.36, 1)); ribs(.8, 0, .3, 9); ribs(.45, .3, .93, 6)
    elif i == 4:
        body((.9, 0), (.9, .07), (.66, .07), (.66, .22), (.52, .22), (.52, .62), (.42, .62), (.42, .72), (.3, .75), (.3, .83), (.12, .84), (.1, .9), (.03, .91), (.012, 1)); ribs(.5, .07, .72, 8); floors(.5, .1, .62, 16)
        p.hatch([P(.2, .22), P(.52, .22), P(.52, .62), P(.2, .62)], gap=3, tone=100)
    elif i == 5:
        body((.7, 0), (.7, .4), (.5, .4), (.5, .68), (.32, .68), (.32, .84), (.08, .86), (.03, 1)); ribs(.5, 0, .68, 6)
    elif i == 6:
        body((1, 0), (1, .19), (.6, .19), (.6, .26), (.38, .26), (.38, .66), (.28, .67), (.28, .75), (.12, .79), (.03, .84), (.01, 1)); ribs(1, 0, .19, 11); ribs(.38, .26, .66, 5); p.arc(*P(0, .7), 3.6, w=.9)
    elif i == 7:
        body((.86, 0), (.5, .96), (.5, 1)); floors(.86, .04, .96, 14, .52)
        for j in range(5):
            a, b = j / 5 * .94, (j + 1) / 5 * .94; q = lambda t: .86 - .36 * t
            p.line([P(-q(a), a), P(q(b), b)], w=1); p.line([P(q(a), a), P(-q(b), b)], w=1)
    elif i == 8:
        body((.75, 0), (.75, .45), (.5, .45), (.5, .6), (.27, .6), (.27, 1)); ribs(.75, 0, .45, 9); ribs(.5, .45, .6, 6); ribs(.27, .6, 1, 3)
        for b in (.27, .45, .6, .82):
            q = .7 if b < .5 else .25; p.hatch([P(-q, b - .025), P(q, b - .025), P(q, b), P(-q, b)], gap=2, tone=170)
    elif i == 9:
        body((.68, 0), (.68, .55), (.56, .55), (.56, .8), (.42, .8), (.42, .93), (.34, .94), (.34, 1)); ribs(.56, 0, .8, 8); ribs(.42, .8, 1, 6); floors(.62, .05, .8, 11)
    elif i == 10:
        for s in (-1, 1):
            p.line([P(s * .85, 0), P(s * .3, .2)], w=1.2); p.line([P(s * .28, 0), P(s * .13, .74)], w=1.1)
        p.line([P(0, 0), P(0, .74)], w=1)
        for b, r in ((.2, .62), (.58, .48), (.75, .17)):
            c = P(0, b); p.clear([(c[0] + r * w * math.cos(a / 12 * math.pi), c[1] + r * w * math.sin(a / 12 * math.pi)) for a in range(24)]); p.arc(*c, r * w, w=1.3, tone=230)
            for q in (.35, .7):
                p.arc(*c, r * w, ry=r * w * q, w=.45, tone=130, twice=False)
        body((.07, .78), (.05, .88), (.015, 1))
    elif i == 11:
        body((.72, 0), (.7, .3), (.46, .88), (.42, 1)); ribs(.7, 0, .86, 7, .44); floors(.72, .04, .86, 17, .47); q = [P(-.25, .89), P(.25, .89), P(.31, .965), P(-.31, .965)]; p.clear(q); p.poly(q, w=1.2, tone=235)
    elif i == 12:
        body((.92, 0), (.92, .13), (.78, .13), (.78, .24), (.66, .24), (.66, .35), (.54, .35), (.54, .46), (.43, .46), (.43, .56), (.33, .56), (.33, .65), (.23, .65), (.23, .72), (.13, .73), (.11, .8), (.05, .81), (.04, .9), (.01, 1))
        ribs(.3, 0, .64, 5); floors(.5, .02, .45, 18)
        for a, b in ((.9, .13), (.76, .24), (.64, .35), (.52, .46), (.41, .56)):
            for s in (-1, 1):
                p.line([P(s * a * .72, 0), P(s * a * .72, b)], w=.5, tone=130, twice=False)
        p.hatch([P(.2, 0), P(.9, 0), P(.76, .13), P(.52, .4), P(.3, .6), P(.2, .7)], gap=3.4, tone=95)
    else:
        body((.8, 0), (.62, .3), (.6, .52), (.42, .74), (.1, .8), (.05, .82), (.012, 1)); p.line([P(-.2, 0), P(.15, .3), P(-.12, .52), P(.05, .78)], w=1); p.line([P(.8, 0), P(.15, .3), P(.6, .52)], w=.8)
        p.line([P(-.8, 0), P(-.62, .3), P(-.12, .52)], w=.8); floors(.7, .03, .7, 20, .46); p.hatch([P(.15, .3), P(.6, .52), P(.42, .74), P(-.12, .52)], gap=3.2, tone=100)


def crane(p, x, y0, y1, jib):
    """A tower crane; the jib points to the left."""
    p.line([(x - 7, y1), (x - 7, y0)], w=1.2); p.line([(x + 7, y1), (x + 7, y0)], w=1.2)
    y, s = y1, 1
    while y - 14 > y0:
        p.line([(x - 7 * s, y), (x + 7 * s, y - 14)], w=.7, tone=150, twice=False); y -= 14; s = -s
    p.poly([(x - 9, y0), (x, y0 - 34), (x + 9, y0)], w=1.2)
    p.line([(x - jib, y0), (x + 74, y0)], w=1.4); p.line([(x - jib + 8, y0 - 10), (x - 8, y0 - 10)], w=1)
    for j in range(int((jib - 20) / 14)):
        p.line([(x - 12 - j * 14, y0), (x - 19 - j * 14, y0 - 10), (x - 26 - j * 14, y0)], w=.6, tone=150, twice=False)
    p.line([(x, y0 - 34), (x - jib * .62, y0 - 10)], w=.8); p.line([(x, y0 - 34), (x + 68, y0)], w=.8)
    p.rect(x + 46, y0, 24, 20, w=1.3); p.hatch([(x + 46, y0), (x + 70, y0), (x + 70, y0 + 20), (x + 46, y0 + 20)], gap=3)


def scene(im, d, st, keys, active, title, data):
    p = Pencil(im, 7 + keys.index(active)); p.paper()
    tower(p, keys, active)
    if active == "spire":
        g = PLOT; b = g["base"]
        p.line([(250, b), (1272, b)], w=2.2, tone=245)
        for m in (200, 400, 600, 800):
            x0 = 250 if m < 400 else 262 + g["step"] * (3.6 if m == 400 else 11.6)
            p.line([(x0, b - m * g["m"]), (1272, b - m * g["m"])], w=.5, tone=75, twice=False)
        for i, (n, m) in enumerate(RECORD):
            x = g["x"] + g["step"] * (i + .5)
            elevation(p, i, x, b, m * g["m"], 27)
            for j, q in enumerate(n.split(" ", 1) if len(n) > 9 else [n]):
                p.text(x, 682 + j * 15, q, 10, anchor="mm", tone=250)
        p.caps(262, 58, "FROM 119", 84, width=700); p.caps(262, 144, "TO 828 METRES", 84, RED, 720)
        p.text(262, 204, "The tallest tower finished in each decade, heights to scale.", 14)
    elif active == "boom":
        crane(p, 1196, 62, 706, 330)
        x = 1057.7                                                             # the column of 2017
        p.line([(x, 62), (x, 84)], w=1, tone=210); p.rect(x - 82, 84, 164, 104, w=1.8, tone=235, c=RED); p.text(x, 133, "96", 84, RED, 245, CAPS, "mm", bold=1.2)
        p.text(x, 206, "of all towers: finished in 2017", 12.5, anchor="mm"); p.line([(x, 222), (x, 272)], w=1, c=RED, tone=230); p.line([(x - 5, 263), (x, 272), (x + 5, 263)], w=1, c=RED, tone=230)
        p.caps(262, 58, "SEVENTEEN", 80, width=640); p.caps(262, 140, "QUIET YEARS", 80, width=640)
        a, b, y = 501, 613, 604                                            # 1933 to 1949
        p.line([(a, y), (b, y)], w=1.2, c=RED, tone=240)
        for q in (a, b):
            p.line([(q - 6, y + 6), (q + 6, y - 6)], w=1.8, c=RED, tone=250, twice=False); p.line([(q, y - 14), (q, y + 50)], w=.7, c=RED, tone=190, twice=False)
        p.text((a + b) / 2, 540, "26", 72, RED, 245, CAPS, "mm", bold=1); p.text((a + b) / 2, 588, "towers in 17 years", 11, anchor="mm")
    elif active == "giants":
        p.caps(262, 54, "CHINA NOW BUILDS", 58, width=800); p.caps(262, 114, "THE GIANTS", 58, RED, 800)
        cx, cy, r = 1090, 560, 112                                             # a plan with three wings
        p.arc(cx, cy, r + 12, w=.6, tone=110, twice=False)
        for a in (90, 210, 330):
            u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); v = np.array([-u[1], u[0]]); c = np.array([cx, cy])
            half = [(30, 20), (27, 60), (20, 62), (19, 86), (11, 88), (9, r)]
            p.line([c + v * i + u * j for i, j in half] + [c - v * i + u * j for i, j in half[::-1]], w=1.7, tone=235)
            for s in (-1, 1):
                p.line([c + v * 6 * s + u * 24, c + v * 6 * s + u * (r - 6)], w=.8)
                for t, n in ((40, 25), (54, 25), (70, 17), (84, 17), (98, 9)):
                    p.line([c + v * s * 6 + u * t, c + v * s * n + u * t], w=.7, tone=150, twice=False)
            p.line([c - u * 24, c + u * (r + 24)], w=.6, tone=150, c=RED, twice=False)
        q = [(cx + 20 * math.cos(a * math.pi / 3), cy + 20 * math.sin(a * math.pi / 3)) for a in range(6)]
        p.poly(q, w=1.8); p.hatch(q, gap=3)
        p.text(1264, 704, "plan of a tower with three wings", 10.5, anchor="rm")
    elif active == "site":
        p.caps(262, 50, "SITE PLAN OF THE WORLD", 54, width=760)
        cx, cy = 1222, 50                                                      # north
        p.arc(cx, cy, 28, w=1.2); q = [(cx, cy - 36), (cx + 9, cy + 20), (cx, cy + 10), (cx - 9, cy + 20)]
        p.poly(q, w=1.4, c=RED); p.hatch(q[:3], gap=2, c=RED, tone=200); p.text(cx + 26, cy - 30, "N", 15, RED, names=CAPS, anchor="mm", bold=.6)
        p.rect(252, 92, 1016, 418, w=1.3, over=10)
    elif active == "studio":
        p.caps(262, 54, "WHO HOLDS", 58, width=560); p.caps(262, 114, "THE PENCIL?", 58, RED, 560)
        p.poly([(1262, 34), (1262, 244), (900, 244)], w=1.8, tone=230); p.poly([(1222, 118), (1222, 208), (1066, 208)], w=1.4)
        for j in range(30):
            p.line([(1250 - j * 11, 244), (1250 - j * 11, 244 - (9 if j % 5 else 15))], w=.6, tone=170, twice=False)
        a, b = np.array([720., 196.]), np.array([1010., 74.]); u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]])
        s = [a, a + u * 34 + v * 9, b + v * 9, b - v * 9, a + u * 34 - v * 9]
        p.clear(s); p.poly(s, w=1.6, c=RED, tone=235); p.hatch([a + u * 34 + v * 9, b + v * 9, b + v * 1, a + u * 34 + v * 1], gap=2.4, turn=23, tone=170, c=RED)
        for t in (-3, 3):
            p.line([a + u * 34 + v * t, b + v * t], w=.8, c=RED, tone=200)
        p.line([a, a + u * 9], w=4, tone=255); e = b + u * 20; p.poly([b + v * 9, e + v * 9, e - v * 9, b - v * 9], w=1.4)
    else:
        p.caps(262, 62, "GROUND FLOOR: ALL ROWS" if active == "details" else "BASEMENT: WHAT IT STANDS ON", 40, width=980)
        x, y, w, h = st["body"]
        p.im.paste("#F7F5EE", (x * S, y * S, (x + w) * S, (y + h) * S)); p.clear([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]); p.rect(x - 4, y - 4, w + 8, h + 8, w=1.3, over=8)
    p.flush()
