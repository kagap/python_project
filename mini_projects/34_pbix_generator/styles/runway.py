"""An airfield seen straight from above: grass, grey concrete and bold ground markings. A runway cuts every page at another angle and carries its headline as the runway number; birds cross with their shadows; the pages are taxiway signs."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from pbiart_scenes import FONTS, H, S, W, box, fit, font, tabs, write

GRASS, CONCRETE, TAR, WHITE, YELLOW, BLACK = "#2F6A3C", "#8E9290", "#565A5C", "#FFFFFF", "#FFC91F", "#15181A"
SIGN = [106, 118, 118, 106, 118, 118, 106]
STYLE = dict(tab_boxes=[[30 + sum(SIGN[:i]) + 4 * i + 3, 680, SIGN[i] - 6, 26] for i in range(7)], tab_size=11, body=[40, 92, 1200, 556], font="Bahnschrift", NAVY=BLACK, TEAL="#9FD0A8", ACCENT=YELLOW, INK=WHITE, MUTED="#E3ECE4", BG="#565A5C", CARD="#44494B", EDGE="#44494B",
             nav_text=BLACK, nav_active_text=YELLOW, radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#565A5C", "#7A6738", "#A56A00"), heat_text="ink", donut_bottom=True, series=[YELLOW, WHITE, "#9FD0A8", "#F08A4B", "#B9C4CC", "#7FB3D9", "#D9D27A", "#E3ECE4"])


def smooth(pts, n=7):
    """A closed line through the points."""
    p, out = np.array(pts, float), []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return out


def bold(size, wide=False):
    f = ImageFont.truetype(str(FONTS / "bahnschrift.ttf"), round(size * S))
    f.set_variation_by_name("Bold" if wide else "Bold SemiCondensed")
    return f


class Field:
    def __init__(self, im, d, seed):
        self.im, self.d, self.r = im, d, np.random.default_rng(seed)

    def noise(self, n):
        a = Image.fromarray((self.r.random((max(2, n * 9 // 16), n)) * 255).astype("uint8"))
        return np.asarray(a.resize((W * S, H * S), Image.BICUBIC), "float32") / 255 - .5

    def grass(self, turn):
        """Mown in stripes, like the edge of a real airfield."""
        y, x = np.mgrid[0:H * S, 0:W * S].astype("float32") / S
        t = math.radians(turn); k = np.floor((x * math.sin(t) - y * math.cos(t)) / 46) % 2
        light = 1 + .035 * (k - .5) * 2 + self.noise(14) * .10 + self.noise(420) * .13
        base = np.array([int(GRASS[i:i + 2], 16) for i in (1, 3, 5)], "float32")
        self.im.paste(Image.fromarray(np.clip(base * light[..., None], 0, 255).astype("uint8")))
        self.grain = self.noise(500) * 16 + self.noise(24) * 14

    def strip(self, cx, cy, turn, length, width):
        return Strip(self, cx, cy, turn, length, width)

    def bird(self, x, y, size, turn, kind="goose", tone="#F4F1E8", lift=26):
        """A bird from above and its shadow on the ground. size = the span of the wings."""
        wing = dict(goose=[(0, -.16), (.16, -.13), (.33, -.02), (.5, .16), (.42, .13), (.24, .09), (.07, .12)], hawk=[(0, -.17), (.16, -.20), (.36, -.17), (.5, -.03), (.45, .06), (.36, .07), (.2, .10), (.07, .12)],
                    dove=[(0, -.14), (.2, -.19), (.36, -.06), (.46, .14), (.36, .11), (.22, .07), (.07, .13)])[kind]
        neck, tail = dict(goose=(-.44, .28), hawk=(-.24, .38), dove=(-.24, .46))[kind]
        thin, fan = dict(goose=(.028, .05), hawk=(.05, .11), dove=(.045, .04))[kind]
        head = [(0, neck - .05), (thin * 1.3, neck), (thin, neck + .06), (thin * 1.1, -.17)]
        half = head + wing[1:] + [(.05, tail - .1), (fan, tail)]
        out = half + [(0, tail + (.03 if kind != "dove" else .06))] + [(-a, b) for a, b in half[::-1]]
        out = smooth(out)
        t = math.radians(turn); c, s = math.cos(t), math.sin(t)
        P = lambda ox, oy, q: [((x + ox + (a * c - b * s) * size) * S, (y + oy + (a * s + b * c) * size) * S) for a, b in q]
        self.shadow(P(lift * .75, lift, out), 3 + lift / 12)
        self.d.polygon(P(0, 0, out), fill=tone)
        if kind == "goose":
            self.d.polygon(P(0, 0, [(-.03, neck - .04), (0, neck - .055), (.03, neck - .04), (.028, -.2), (-.028, -.2)]), fill=BLACK)
        for sgn in (-1, 1):                                                    # dark tips of the wings
            tip = [(sgn * a, b) for a, b in wing[2:5]]
            self.d.polygon(P(0, 0, tip), fill="#5B5348" if tone != BLACK else "#33383B")

    def shadow(self, pts, blur, dark=.42):
        a = np.array(pts); p = int(blur * S * 3)
        x0, y0 = np.maximum(np.floor(a.min(0) - p).astype(int), 0); x1, y1 = np.minimum(np.ceil(a.max(0) + p).astype(int), (W * S, H * S))
        if x1 <= x0 or y1 <= y0:
            return
        m = Image.new("L", (int(x1 - x0), int(y1 - y0))); ImageDraw.Draw(m).polygon([(u - x0, v - y0) for u, v in pts], fill=round(255 * dark))
        self.im.paste(Image.new("RGB", m.size, "#0A130C"), (int(x0), int(y0)), m.filter(ImageFilter.GaussianBlur(blur * S / 2)))

    def plane(self, x, y, size, turn, body="#F7F8F8", tail="#C7352B", lift=16):
        t = math.radians(turn); c, s = math.cos(t), math.sin(t)
        P = lambda ox, oy, q: [((x + ox + (a * c - b * s) * size) * S, (y + oy + (a * s + b * c) * size) * S) for a, b in q]
        both = lambda half: half + [(-a, b) for a, b in half[::-1]]
        hull = both([(0, -.5), (.025, -.47), (.045, -.41), (.05, -.3), (.05, .28), (.03, .42), (.012, .5)])
        wings = both([(0, -.14), (.05, -.13), (.46, .13), (.47, .18), (.05, .09)]); stab = both([(0, .34), (.17, .44), (.17, .48), (0, .46)])
        for q in (hull, wings, stab):
            self.shadow(P(lift * .75, lift, q), 3, .3)
        self.d.polygon(P(0, 0, stab), fill="#D5DADC")
        for sgn in (-1, 1):
            self.d.polygon(P(0, 0, [(sgn * .155, -.10), (sgn * .205, -.10), (sgn * .2, .03), (sgn * .16, .03)]), fill="#7C858A")
        self.d.polygon(P(0, 0, wings), fill="#DDE2E4"); self.d.polygon(P(0, 0, hull), fill=body)
        self.d.polygon(P(0, 0, [(-.03, -.45), (.03, -.45), (.036, -.42), (-.036, -.42)]), fill="#2B3A44")
        self.d.polygon(P(0, 0, [(-.012, .28), (.012, .28), (.012, .5), (-.012, .5)]), fill=tail)

    def text(self, x, y, lines, size=16, fill=WHITE, gap=1.38, wide=True):
        f = bold(size, wide) if size > 24 else font("bahnschrift.ttf", size)
        for i, line in enumerate(lines.split("\n")):
            write(self.d, x, y + i * size * gap, line, f, fill)


class Strip:
    """A runway or a taxiway: a turned band with its own length axis u and width axis v (from its middle)."""

    def __init__(self, f, cx, cy, turn, length, width):
        self.f, self.c, self.t, self.l, self.w = f, (cx, cy), math.radians(turn), length, width

    def at(self, u, v):
        return ((self.c[0] + u * math.cos(self.t) - v * math.sin(self.t)) * S, (self.c[1] + u * math.sin(self.t) + v * math.cos(self.t)) * S)

    def bar(self, u, v, lu, lv, fill):
        self.f.d.polygon([self.at(u, v), self.at(u + lu, v), self.at(u + lu, v + lv), self.at(u, v + lv)], fill=fill)

    def slab(self, colour=CONCRETE, joints=64, edge=True):
        """Concrete with its grain, the joints of the slabs and a pale shoulder."""
        l, w = self.l, self.w
        self.bar(-l / 2 - 8, -w / 2 - 8, l + 16, w + 16, "#3F5B3E")
        m = Image.new("L", (W * S, H * S)); ImageDraw.Draw(m).polygon([self.at(-l / 2, -w / 2), self.at(l / 2, -w / 2), self.at(l / 2, w / 2), self.at(-l / 2, w / 2)], fill=255)
        base = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], "float32")
        self.f.im.paste(Image.fromarray(np.clip(base + self.f.grain[..., None], 0, 255).astype("uint8")), (0, 0), m)
        line = "#%02X%02X%02X" % tuple(round(int(colour[i:i + 2], 16) * .88) for i in (1, 3, 5))
        for k in range(1, int(l / joints) + 1):
            self.bar(-l / 2 + k * joints, -w / 2, 1.2, w, line)
        self.bar(-l / 2, -.6, l, 1.2, line)
        if edge:
            for v in (-w / 2 + 7, w / 2 - 12):
                self.bar(-l / 2, v, l, 5, WHITE)

    def keys(self, u, n=12, length=74):
        """The piano keys at the threshold."""
        a = (self.w - 40) / n
        for k in range(n):
            self.bar(u, -self.w / 2 + 20 + a * k + a * .19, length, a * .62, WHITE)

    def dashes(self, u0, u1, fill=WHITE, on=56, off=36, w=6):
        u = u0
        while u < u1:
            self.bar(u, -w / 2, min(on, u1 - u), w, fill); u += on + off

    def rubber(self, u0, u1):
        for v in (-24, -17, 15, 23):
            q = [self.at(u0 + self.f.r.uniform(-30, 30), v), self.at(u1 + self.f.r.uniform(-60, 60), v + 1), self.at(u1, v + 5), self.at(u0, v + 6)]
            self.f.shadow(q, 2, .28)

    def number(self, text, u, size, v=0, fill=WHITE, face=None, turn=0):
        """Letters painted on the ground along the strip."""
        f = face or bold(size); b = f.getbbox(text); x, y = self.at(u, v)
        for edge, ink in ((6, BLACK), (0, fill)) if fill == YELLOW else ((0, fill),):          # yellow on concrete has a black edge, as on a real airfield
            im = Image.new("L", (b[2] - b[0] + 20, b[3] - b[1] + 20)); ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), text, font=f, fill=255, stroke_width=edge)
            im = im.rotate(-math.degrees(self.t) - turn, Image.BICUBIC, expand=True)
            self.f.im.paste(Image.new("RGB", im.size, ink), (round(x - im.width / 2), round(y - im.height / 2)), im)

    def lights(self, colour="#FFF3B0", step=92):
        for k in range(int(self.l / step)):
            for v in (-self.w / 2 - 5, self.w / 2 + 5):
                x, y = self.at(-self.l / 2 + 20 + k * step, v); r = 3 * S
                self.f.d.ellipse((x - r, y - r, x + r, y + r), fill=colour)

    def taxi(self, colour=TAR):
        self.slab(colour, 48, False)
        self.bar(-self.l / 2, -1.8, self.l, 3.6, YELLOW)
        for v in (-self.w / 2 + 4, self.w / 2 - 6):
            self.bar(-self.l / 2, v, self.l, 2, YELLOW)

    def hold(self, u):
        """The line where a plane waits: two full lines and two broken ones."""
        for k in (0, 7):
            self.bar(u + k, -self.w / 2 + 6, 3.4, self.w - 12, YELLOW)
        for k in (14, 21):
            v = -self.w / 2 + 6
            while v < self.w / 2 - 8:
                self.bar(u + k, v, 3.4, 6, YELLOW); v += 11


def apron(f, x, y, w, h):
    """Dark tarmac where a table stands."""
    f.strip(x + w / 2, y + h / 2, 0, w, h).slab(TAR, 90, False)
    box(f.d, x + 5, y + 5, w - 10, h - 10, None, 0, YELLOW, 2)


def signs(f, st, keys, active):
    """The row of signs beside the taxiway: black = here you are, yellow = the way to the others."""
    q = tabs(st, len(keys)); x0, x1 = q[0][0] - 3, q[-1][0] + q[-1][2] + 3
    f.shadow([(a * S, b * S) for a, b in ((x0 - 5, 672), (x1 + 13, 672), (x1 + 13, 718), (x0 - 5, 718))], 5, .6)
    box(f.d, x0 - 7, 669, x1 - x0 + 14, 46, BLACK, 3)
    for k, (x, y, w, h) in zip(keys, q):
        if k == active:
            box(f.d, x - 3, 673, w + 6, 38, BLACK, 0, YELLOW, 3)
        else:
            box(f.d, x - 3, 673, w + 6, 38, YELLOW)


def scene(im, d, st, keys, active, title, data):
    f = Field(im, d, 3 + keys.index(active))
    globals().get("page_" + active, page_plain)(f, active)
    signs(f, st, keys, active)


def page_strikes(f, active):
    f.grass(34)
    f.strip(120, 470, 58, 900, 58).taxi()
    r = f.strip(640, 282, -14, 1500, 208); r.slab(); r.rubber(-250, 560); r.lights()
    r.keys(-640, 12, 84); r.number("363,477", -140, 188); r.dashes(250, 700)
    r.bar(-520, -70, 30, 140, "#A0A4A2")
    f.text(40, 52, "Birds against", 46); f.text(40, 100, "aeroplanes", 46, YELLOW)
    f.text(42, 146, "Collisions with animals reported to the\nFAA, 1990 to 2026. The number on the\nrunway is the total of all reports.", 15)
    f.plane(1106, 178, 250, 76)
    for x, y, s in ((760, 96, 92), (838, 62, 80), (846, 128, 82), (918, 34, 70), (690, 60, 76)):
        f.bird(x, y, s, 104, "goose", "#D8CFBD", 34)


def page_species(f, active):
    f.grass(100)
    f.strip(1010, 640, 0, 700, 44).taxi()
    r = f.strip(620, 330, 98, 900, 216); r.slab(); r.rubber(-430, -120); r.lights()
    r.keys(268, 12, 70); r.dashes(-450, -190)
    r.number("46%", 40, 128, turn=-90, face=bold(118)); r.number("GOOSE", -92, 52, turn=-90, fill=YELLOW)
    r.number("OF ALL STRIKES WITH A", 126, 14, turn=-90, face=bold(14, True)); r.number("CANADA GOOSE DO DAMAGE", 148, 14, turn=-90, face=bold(14, True)); r.number("1990 TO 2026", 170, 14, turn=-90, face=bold(14, True))
    f.text(40, 50, "Many doves,", 40); f.text(40, 94, "few heavy geese", 40, YELLOW)
    for k, (x, y) in enumerate(((604, 74), (664, 116), (548, 112), (722, 164), (496, 156))):
        f.bird(x, y, 112 - 6 * (k // 2), 4, "goose", "#C9BBA2", 30)


def page_airports(f, active):
    f.grass(-20)
    f.strip(300, 640, -35, 1500, 44)
    f.strip(196, 560, 62, 700, 50).taxi()
    r = f.strip(218, 196, -35, 1100, 176); r.slab(); r.rubber(-200, 250); r.lights()
    r.keys(-300, 10, 60); r.number("12,150", -28, 138); r.dashes(190, 400, on=40, off=26)
    apron(f, 452, 120, 800, 536)
    f.text(640, 40, "Denver has the most reports", 34); f.text(640, 80, "The runway number: 12,150 strikes at Denver in all, 1990 to 2026", 15, YELLOW)
    f.bird(92, 520, 130, 42, "hawk", "#B98B5E", 36); f.bird(212, 606, 96, 60, "hawk", "#B98B5E", 30)


def page_height(f, active):
    f.grass(60)
    f.strip(170, 60, -57, 700, 50).taxi()
    r = f.strip(600, 322, 31, 1700, 190); r.slab(); r.rubber(-300, 420); r.lights()
    r.keys(-655, 11, 70); r.number("71%", -330, 172); r.dashes(300, 800)
    r.number("OF ALL STRIKES WITH A KNOWN HEIGHT", 20, 22, -26, face=bold(23, True)); r.number("WERE ON THE GROUND OR UP TO 500 FEET", 20, 22, 14, YELLOW, bold(23, True))
    f.plane(1050, 566, 190, 121)
    for x, y, s, k in ((432, 78, 96, "dove"), (512, 120, 78, "dove"), (478, 34, 70, "dove")):
        f.bird(x, y, s, 122, k, "#E8DCC8", 26)


def page_damage(f, active):
    f.grass(0)
    f.strip(1130, 200, 90, 700, 54).taxi()
    r = f.strip(640, 540, 0, 1400, 200); r.slab(); r.rubber(-300, 500); r.lights()
    r.keys(-628, 12, 88); r.number("$65 MILLION", -146, 150, -10); r.dashes(470, 640, on=40)
    r.number("A CANADA GOOSE, JANUARY 2026: THE HIGHEST REPORTED COST OF ALL STRIKES", -146, 15, 72, YELLOW, bold(15, True))
    apron(f, 30, 80, 712, 336); apron(f, 766, 80, 486, 336)
    f.text(34, 42, "What one strike can cost", 42)
    f.plane(1040, 548, 230, 90)
    for x, y, s in ((1198, 470, 84), (1236, 520, 76), (1214, 590, 80), (1158, 444, 70)):
        f.bird(x, y, s, -90, "goose", "#D8CFBD", 24)


def page_plain(f, active):
    f.grass(18)
    r = f.strip(640, 370, 0, 1500, 600); r.slab(TAR, 90, False)
    for v in (-292, 288):
        r.bar(-740, v, 1480, 4, YELLOW)
    f.text(44, 40, "The strikes, row by row" if active == "details" else "About this airfield", 34)
    f.bird(1190, 44, 92, 80, "dove", "#E8DCC8", 18)
