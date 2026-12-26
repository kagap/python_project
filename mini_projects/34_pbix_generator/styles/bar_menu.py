"""A long folded bar menu: emerald velvet in zigzag folds, everything printed in copper foil, glasses drawn in elevation and filled to the level of the data; the pages are cocktail sticks with an olive, a cherry or a slice of lemon."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font, oval, write

CREAM, COPPER, GOLD, WINE, CORAL, SAGE, PALE = "#F8EBD8", "#EE9A64", "#E9B44C", "#D2536A", "#FF9466", "#7FB79F", "#CFE3D2"
FLAP = 152                                                                    # the narrow first flap holds the sticks
STICKS = [[20, 176 + i * 74, 122, 26] for i in range(7)]
STYLE = dict(tab_boxes=STICKS, tab_size=12, body=[196, 128, 1040, 548], font="Georgia", NAVY="#062B22", TEAL=SAGE, ACCENT=COPPER, INK=CREAM, MUTED="#E3CDB0", BG="#0B4537", CARD="#0B4537", EDGE="#2F7560",
             nav_text=CREAM, nav_active_text="#FFB98A", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#0D4436", "#5E5236", "#B5562B"), heat_text="ink", donut_bottom=True, series=[COPPER, CREAM, SAGE, GOLD, WINE, CORAL, PALE, "#B98A5E"])
CI, CBI, SM = "BOD_CI.TTF,georgiai.ttf", "BOD_CBI.TTF,georgiaz.ttf", "georgiai.ttf"
FOLDS = {"cans": [152, 500, 890, 1280], "glasses": [152, 540, 912, 1280], "beer": [152, 536, 908, 1280], "spirits": [152, 512, 872, 1280], "year": [152, 520, 904, 1280], "details": [152, 1280], "about": [152, 1280]}


@lru_cache(None)
def grain():
    g = np.random.default_rng(7); up = lambda a, b: np.asarray(Image.fromarray((g.random((a, b)) * 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC), float) / 255
    return (up(9, 14) - .5) * .20 + (up(60, 34) - .5) * .09 + (g.random((H * S, W * S)) - .5) * .13


@lru_cache(None)
def foil():
    """Copper foil: bands of light run diagonally over the sheet."""
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype("float32"); t = (xx * .8 + yy * 1.3) / S
    v = .5 + .30 * np.sin(t / 47) + .20 * np.sin(t / 19 + 1.7)
    a, b, c = (np.array(q, "float32") for q in ((196, 104, 58), (240, 158, 104), (255, 222, 184)))
    v = v[..., None]; px = np.where(v < .55, a + (b - a) * v / .55, b + (c - b) * (v - .55) / .45)
    return Image.fromarray(np.clip(px, 0, 255).astype("uint8"))


def edge(i, top):
    return (12 if i % 2 else 30) if top else (H - 12 if i % 2 else H - 30)


def velvet(im, folds):
    """The leporello lies open on a dark bar: every panel leans the other way, so the folds zigzag and catch the light."""
    f = [-40] + folds; w, h = W * S, H * S; light = np.zeros((h, w), "float32"); m = Image.new("L", (w, h)); q = ImageDraw.Draw(m)
    for i, (a, b) in enumerate(zip(f, f[1:])):
        lo, hi = max(0, a) * S, b * S; t = np.linspace(0, 1, hi - lo) if hi > lo else np.zeros(0)
        light[:, lo:hi] = (.80 + .34 * t if i % 2 else 1.14 - .36 * t)[None]
        q.polygon([(a * S, edge(i, True) * S), (b * S, edge(i + 1, True) * S), (b * S, edge(i + 1, False) * S), (a * S, edge(i, False) * S)], fill=255)
    px = np.array([11, 72, 57], "float32")[None, None] * (light + grain())[..., None]
    im.paste("#120D0B", (0, 0, w, h)); im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")), (0, 0), m)
    d = ImageDraw.Draw(im)
    for i, x in enumerate(folds[:-1], 1):
        y0, y1 = edge(i, True) * S, edge(i, False) * S
        d.line((x * S, y0, x * S, y1), fill="#04251D" if i % 2 == 0 else "#2C8069", width=5); d.line((x * S + 5, y0, x * S + 5, y1), fill="#2C8069" if i % 2 == 0 else "#04251D", width=3)


class Menu:
    """Colour goes straight on the page, lines go on a mask that is printed in foil at the end."""
    def __init__(self, im):
        self.im, self.d = im, ImageDraw.Draw(im); self.m = Image.new("L", im.size); self.q = ImageDraw.Draw(self.m)

    def line(self, pts, w=1.6, v=255):
        self.q.line([(x * S, y * S) for x, y in pts], fill=v, width=max(1, round(w * S)), joint="curve")

    def ring(self, x, y, r, w=1.4, a=0, b=360):
        self.q.arc(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), a, b, fill=255, width=round(w * S))

    def dot(self, x, y, r):
        oval(self.q, x, y, r, 255)

    def dash(self, x0, x1, y, w=1.2):
        x = x0
        while x < x1:
            self.line([(x, y), (min(x + 7, x1), y)], w); x += 12

    def print(self):
        self.im.paste(foil(), (0, 0), self.m)

    def word(self, x, y, text, size, width, fnt=CI, fill=None, anchor="ls"):
        """fill None = foil"""
        f = fit(self.d, text, fnt, size, width); write(self.d if fill else self.q, x, y, text, f, fill or 255, anchor)
        return self.d.textlength(text, font=f) / S

    def curl(self, x, y, k=1.0, s=1):
        """A thin scroll, the ornament of the menu."""
        p = [(x + s * k * (a * 9.2 + 0) , y - k * 9 * math.sin(a * .72) * math.exp(-a * .06)) for a in np.linspace(0, 8.7, 60)]
        self.line(p, 1.1); ex, ey = p[-1]
        self.line([(ex + s * k * (9 - t * 1.1) * math.sin(t) , ey - k * (9 - t * 1.1) * (1 - math.cos(t)) * .8) for t in np.linspace(0, 6.8, 60)], 1.1)

    def rule(self, x0, x1, y):
        c = (x0 + x1) / 2
        self.line([(x0, y), (c - 13, y)], .9); self.line([(c + 13, y), (x1, y)], .9)
        self.q.polygon([((c - 7) * S, y * S), (c * S, (y - 5) * S), ((c + 7) * S, y * S), (c * S, (y + 5) * S)], outline=255, width=4); self.dot(x0, y, 1.8); self.dot(x1, y, 1.8)

    def frame(self, folds):
        """A double thin line that follows the folds, with a small curl in the outer corners."""
        for i, (a, b) in enumerate(zip(folds, folds[1:]), 1):
            for g, w in ((9, 1.3), (13, .6)):
                for top in (True, False):
                    s = 1 if top else -1; self.line([(a, edge(i, top) + s * g), (b, edge(i + 1, top) + s * g)], w)

    def glass(self, prof, cx, base, k, level=None, colour=GOLD, foam=False, w=2.0, mark=None):
        """prof = [(half width, height)] of the bowl from the bottom to the rim; level = share of the height of the bowl."""
        hs = np.array([p[1] for p in prof], float) * k; rs = np.array([p[0] for p in prof], float) * k; lo, hi = hs[0], hs[-1]
        yy = np.linspace(lo, hi, 90); rr = np.interp(yy, hs, rs)
        if len(prof) > 3:
            rr = np.convolve(np.pad(rr, 5, "edge"), np.ones(11) / 11, "valid")
        if level is not None:
            top = lo + (hi - lo) * level; g = 3.4; z = np.linspace(lo + g, max(top, lo + g + .5), 80); r = np.maximum(np.interp(z, yy, rr) - g, 0)
            pts = [(cx - a, base - b) for a, b in zip(r, z)] + [(cx + a, base - b) for a, b in zip(r[::-1], z[::-1])]
            lay = Image.new("L", self.im.size); ImageDraw.Draw(lay).polygon([(x * S, y * S) for x, y in pts], fill=255)
            c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], "float32"); x0, y0, x1, y1 = lay.getbbox(); t = np.linspace(0, 1, x1 - x0)
            shade = 1.0 - .30 * np.abs(t - .38) + .16 * np.exp(-((t - .20) / .045) ** 2); px = np.repeat((c[None] * shade[:, None])[None], y1 - y0, 0)
            self.im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")), (x0, y0), lay.crop((x0, y0, x1, y1))); e = r[-1]
            if foam:
                for i in range(int(e * 2 / 7) + 1):
                    a = cx - e + 4 + i * (2 * e - 8) / max(1, int(e * 2 / 7)); oval(self.d, a, base - top - 1 - 2 * math.sin(i * 2.1), 6.2, "#FFF6E2")
            else:
                self.d.line(((cx - e) * S, (base - top) * S, (cx + e) * S, (base - top) * S), fill="#FFF1DC", width=5)
        out = [(cx - a, base - b) for a, b in zip(rr[::-1], yy[::-1])] + [(cx + a, base - b) for a, b in zip(rr, yy)]
        self.line(out, w)
        return base - lo, base - hi, rs[-1]

    def stem(self, cx, base, k, r, h):
        self.line([(cx - r * k, base), (cx + r * k, base)], 2.4); self.line([(cx - r * k * .8, base - 2.5), (cx - 3 * k, base - 5 * k), (cx - 1.4 * k, base - 12 * k), (cx - 1.4 * k, base - h * k)], 1.5)
        self.line([(cx + r * k * .8, base - 2.5), (cx + 3 * k, base - 5 * k), (cx + 1.4 * k, base - 12 * k), (cx + 1.4 * k, base - h * k)], 1.5)


WINEG = [(1.4, 44), (14, 47), (24, 55), (28.5, 66), (28, 80), (22, 104)]
TUMBLER = [(25, 0), (31, 62)]
PINT = [(23, 0), (25, 34), (32, 82), (31, 104)]
MARTINI = [(1.4, 46), (40, 92)]
COUPE = [(1.4, 52), (22, 56), (36, 66), (39, 80)]
FLUTE = [(1.4, 34), (10, 40), (14, 60), (13, 106)]


def lemon(d, x, y, r, a=0):
    oval(d, x, y, r, "#E8B62E"); oval(d, x, y, r * .86, "#FFF3C4")
    for i in range(8):
        t = math.radians(i * 45 + a); p = [(x + math.cos(t + q) * r * u, y + math.sin(t + q) * r * u) for q, u in ((0, .14), (-.33, .76), (.33, .76))]
        d.polygon([(u * S, v * S) for u, v in p], fill="#F7CE46")


def olive(d, x, y, r):
    d.ellipse(((x - r * 1.25) * S, (y - r) * S, (x + r * 1.25) * S, (y + r) * S), fill="#8FA63C"); d.ellipse(((x - r * .8) * S, (y - r * .75) * S, (x + r * .3) * S, (y - r * .2) * S), fill="#BCCB6B"); oval(d, x + r * .85, y, r * .36, "#D6452F")


def cherry(d, x, y, r):
    d.arc(((x - 1) * S, (y - r * 2.6) * S, (x + r * 2.6) * S, (y + r * .6) * S), 180, 270, fill="#6D8F3A", width=4)
    oval(d, x, y, r, "#C2273B"); oval(d, x - r * .35, y - r * .38, r * .27, "#F6A6A6")


def sticks(p, keys, active):
    fruit = [cherry, olive, lemon]
    for i, ((x, y, w, h), k) in enumerate(zip(STICKS, keys)):
        on = k == active; yy = y + h + 9
        p.line([(x - 6, yy), (x + w - 3, yy)], 2.0 if on else 1.2); p.ring(x + w - .5, yy, 3.2, 1.6)
        for j in range(3 if on else 1):
            fruit[(i + (j if on else 0)) % 3](p.top, x + 17 + j * 27, yy, 8.6 if on else 7)


def cans(p, art):
    x, y, w, h = art["chart"]
    p.word(180, 118, "The cocktail", 82, 306, fill=CREAM); p.word(180, 192, "moved into", 82, 306, fill=CREAM); p.word(180, 284, "a can", 104, 200, CBI)
    cx = 432                                                                  # the can
    p.line([(cx - 26, 226), (cx - 30, 235), (cx - 30, 305), (cx - 25, 314), (cx + 25, 314), (cx + 30, 305), (cx + 30, 235), (cx + 26, 226), (cx - 26, 226)], 1.8); p.line([(cx - 30, 236), (cx + 30, 236)], .9); p.line([(cx - 30, 304), (cx + 30, 304)], .9)
    p.line([(cx - 5, 226), (cx + 2, 219), (cx + 13, 219)], 1.8); lemon(p.top, cx, 270, 17, 12)
    p.rule(182, 478, 340)
    r = art["half"]
    for cx, n in zip(art["centres"], art["n"]):
        p.word(cx, 128, f"{n:,.0f}", 74 if n > 9999 else 46, 200, CBI if n > 9999 else CI, None if n > 9999 else CREAM, "ms")
    for cx, now in zip(art["centres"], (0, 0, 1)):                            # three tall straight glasses; the live columns stand in them
        b, t = art["floor"], art["rim"]
        p.line([(cx - r, t), (cx - r, b + .5), (cx + r, b + .5), (cx + r, t)], 2.8); p.line([(cx - r + 6, t), (cx - r + 6, b - 3)], .9); p.line([(cx + r - 6, b - 3), (cx + r - 6, t)], .9)
        p.line([(cx - r, t), (cx + r, t)], 1.0)
        for i in range(1, 10):
            p.line([(cx + r + 4, b - (b - t) * i / 10), (cx + r + (18 if i == 5 else 11), b - (b - t) * i / 10)], .9)
        if now:
            lemon(p.top, cx + r + 2, t + 4, 25, 8)


def mug(p, cx, base, k, level):
    p.glass([(30, 0), (30, 104)], cx, base, k, level, GOLD, True); p.line([(cx - 30 * k, base), (cx + 30 * k, base)], 3)
    for r in (17, 23):
        p.q.arc(((cx - 30 * k - r * k * .8) * S, (base - 52 * k - r * k * 1.3) * S, (cx - 30 * k + r * k * .8) * S, (base - 52 * k + r * k * 1.3) * S), 90, 270, fill=255, width=6)


def glasses(p, art):
    p.word(184, 104, "Four glasses,", 78, 420, fill=CREAM); p.word(184, 172, "none as full as in 2019", 66, 700, CBI)
    base, k = 484, 2.05
    for (name, lev), cx in zip(art["levels"], art["centres"]):
        top = base - 104 * k
        if name == "Beer":
            mug(p, cx, base, k, lev); r = 30
        elif name == "Wine":
            p.stem(cx, base, k, 20, 45); p.glass(WINEG, cx, base, k, lev, WINE); r = 22
        elif name == "Spirits":
            p.glass([(27, 0), (34, 104)], cx, base, k, lev, PALE); p.line([(cx - 27 * k, base), (cx + 27 * k, base)], 3); p.line([(cx - 25 * k, base - 5), (cx + 25 * k, base - 5)], 1); r = 34
        else:
            p.glass([(25, 0), (31, 26), (33, 52), (31, 78), (25, 104)], cx, base, k, lev, "#C98A4E"); p.line([(cx - 25 * k, base), (cx + 25 * k, base)], 3); r = 25
            for y in (20, 34, 70, 84):
                e = float(np.interp(y, [0, 26, 52, 78, 104], [25, 31, 33, 31, 25])) * k; p.line([(cx - e, base - y * k), (cx + e, base - y * k)], 1.6)
        p.dash(cx - r * k, cx + r * k, top); q = ((cx - 36) * S, (base - 62) * S, (cx + 36) * S, (base - 24) * S)
        p.q.rounded_rectangle(q, 19 * S, fill=0); p.top.rounded_rectangle(q, 19 * S, fill="#07372B")
        write(p.top, cx, base - 43, f"{lev:.0%}", font(CBI, 30), CREAM, "mm")
    p.rule(942, 1250, 372)


def beer(p, art):
    base, k = 636, 3.5
    for (name, now, was), cx, c in zip(art["pair"], (252, 436), (GOLD, "#F3D88E")):
        lo, hi, r = p.glass(PINT, cx, base, k * .74, now / art["full"], c, True, 2.4); p.line([(cx - 23 * k * .74, base), (cx + 23 * k * .74, base)], 3.4)
        y = lo - (lo - hi) * was / art["full"]; p.top.line([((cx - 78) * S, y * S), ((cx + 78) * S, y * S)], fill=CREAM, width=5)
        write(p.top, cx + 78, y - 9, "2019", font(SM, 13), "#3A2208" if was < now else CREAM, "rm")
        write(p.top, cx, base - 48, f"{now:,.0f}", font(CBI, 34), "#3A2208", "mm"); p.word(cx, base + 34, name, 34, 160, CI, CREAM, "ms")
    p.word(180, 112, "Modelo", 100, 330, CBI); p.word(180, 178, "pours past", 58, 330, fill=CREAM); p.word(180, 252, "Corona", 84, 330, fill=CREAM)
    p.rule(566, 1250, 486)


def bottle(p, cx, base, h, r, colour):
    n = r * .34; q = [(cx - n, base - h), (cx - n, base - h * .72), (cx - r, base - h * .56), (cx - r, base), (cx + r, base), (cx + r, base - h * .56), (cx + n, base - h * .72), (cx + n, base - h), (cx - n, base - h)]
    a, b = base - h * .42, base - h * .12
    p.d.rectangle(((cx - r + 2) * S, a * S, (cx + r - 2) * S, b * S), fill=colour); p.line(q, 1.8); p.line([(cx - r, a), (cx + r, a)], .9); p.line([(cx - r, b), (cx + r, b)], .9); p.line([(cx - n, base - h * .9), (cx + n, base - h * .9)], 1)


def spirits(p, art):
    for cx, (h, r), c in zip(art["centres"], ((42, 9), (66, 13), (92, 17), (122, 22), (136, 25), (160, 31)), art["tone"]):
        bottle(p, cx, 604, h, r, c)
    p.line([(184, 606), (846, 606)], 2.4); p.line([(184, 610), (846, 610)], .8)
    p.word(184, 666, "Big bottles leave,", 54, 270, fill=CREAM); p.word(470, 666, "the mini almost doubles", 54, 376, CBI)
    p.word(1066, 122, art["tequila"], 116, 340, CBI, None, "ms"); p.word(1066, 164, "more tequila and mezcal", 34, 340, CI, CREAM, "ms"); p.rule(900, 1236, 192)


def year(p, art):
    p.word(934, 108, "Rosé", 92, 240, CBI); p.word(934, 154, "blooms in", 52, 240, fill=CREAM); p.word(934, 214, art["month"], 66, 240, fill=CREAM)
    p.stem(1196, 388, 1.75, 21, 45); p.glass(WINEG, 1196, 388, 1.75, .62, "#F08C95")
    p.rule(186, 1250, 406)


def details(p, art):
    p.word(196, 98, "The whole cellar", 70, 520, fill=CREAM); p.curl(1010, 84, 1.3); p.curl(990, 84, 1.3, -1)


def about(p, art):
    p.word(196, 98, "The small print", 70, 520, fill=CREAM); p.curl(1010, 84, 1.3); p.curl(990, 84, 1.3, -1)


def scene(im, d, st, keys, active, title, data):
    velvet(im, FOLDS[active]); p = Menu(im); over = Image.new("RGBA", im.size); p.top = ImageDraw.Draw(over)
    p.frame([-40] + FOLDS[active])
    p.stem(76, 140, .86, 22, 46); p.glass(MARTINI, 76, 140, .86, .7, CORAL); p.line([(60, 40), (92, 92)], 1.4); olive(p.top, 73, 62, 6)
    art = st["pages"].get(active, {}).get("art", {})
    globals()[active](p, art); sticks(p, keys, active)
    p.print(); im.paste(over.convert("RGB"), (0, 0), over.getchannel("A"))
