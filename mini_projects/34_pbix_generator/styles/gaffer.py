"""A film set at night: hard lamps, wet asphalt with the reflections of everything above it, a diffusion cloth, a gold reflector and yellow notices that carry the charts; the pages are strips of gaffer tape with marker writing.
The words on the tape are drawn in the picture; the real text boxes over them have the colour of the tape and only carry the click."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, tabs, write

NIGHT, AMBER, GEL, NOTICE, BLACK, WHITE, RED = "#0A0E16", "#FFB347", "#4CC3D9", "#FFD21F", "#14161B", "#F6F3EA", "#E2432B"
TAPE = ["#F28C28", "#35B8A6", "#E8508A", "#8FC63F", "#5AA9E6", "#B9BDC4", "#B9BDC4"]
WIDE = [96, 112, 92, 100, 118, 96, 90]
STYLE = dict(tab_boxes=[[34 + sum(WIDE[:i]) + 16 * i, 678 + (0, 5, -2, 4, 0, 6, 1)[i], WIDE[i], 26] for i in range(7)], tab_size=1, body=[60, 104, 1160, 540], font="Bahnschrift", NAVY=BLACK, TEAL=GEL, ACCENT=AMBER, INK="#F1EEE4", MUTED="#C3C8D2", BG="#10141D", CARD="#171C27", EDGE="#2A3140",
             nav_text=TAPE[0], nav_texts=TAPE, nav_active_text=WHITE, radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#171C27", "#6B4A1E", "#B9701A"), heat_text="ink", donut_bottom=True, series=[AMBER, GEL, "#F1EEE4", RED, "#8FC63F", "#E8508A", "#5AA9E6", "#9AA3B2"])
MARK, HARD, TYPE = "segoeprb.ttf", "impact.ttf", "bahnschrift.ttf"
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], "float32")


class Set:
    def __init__(self, im, d, seed=4):
        self.im, self.d, self.r = im, d, np.random.default_rng(seed)
        self.y, self.x = np.mgrid[0:H, 0:W].astype("float32")

    # light -------------------------------------------------------------
    def add(self, k, colour):
        """Light on top of the picture (screen), k = 0..1 on the 1280 x 720 grid."""
        k = np.asarray(Image.fromarray(np.clip(k, 0, 1).astype("float32"), "F").resize((W * S, H * S), Image.BICUBIC))[..., None]
        a = np.asarray(self.im, "float32")
        n = self.r.random((H * S, W * S, 1), "float32") * 2 - 1                 # no bands in the dark
        self.im.paste(Image.fromarray(np.clip(255 - (255 - a) * (1 - np.clip(k, 0, 1) * rgb(colour) / 255) + n, 0, 255).astype("uint8")))

    def beam(self, x, y, turn, half, far, colour=AMBER, power=.5, edge=.05):
        """A hard cone of light in the haze; turn = direction in degrees (90 = down), half = half of its angle."""
        a = np.arctan2(self.y - y, self.x - x) - math.radians(turn); a = np.abs((a + math.pi) % (2 * math.pi) - math.pi)
        r = np.hypot(self.x - x, self.y - y); h = math.radians(half)
        k = np.clip((h - a) / edge + .5, 0, 1); k = k * k * (3 - 2 * k)
        self.add(k * power * np.exp(-r / far) * np.clip(r / 14, 0, 1) * (.8 + .2 * np.cos(a / h * 1.4)), colour)

    def glow(self, x, y, rad, colour=AMBER, power=.6):
        self.add(power * np.exp(-((self.x - x) ** 2 + (self.y - y) ** 2) / (2 * rad * rad)), colour)

    def pool(self, x, y, rx, ry, colour=AMBER, power=.6, soft=.1):
        q = np.hypot((self.x - x) / rx, (self.y - y) / ry); self.add(power * np.clip((1 - q) / soft, 0, 1) * (1 - .35 * np.clip(q, 0, 1)), colour)

    # ground and town -----------------------------------------------------
    def noise(self, n, hh=None):
        return np.asarray(Image.fromarray((self.r.random((hh or max(2, n * 9 // 16), n)) * 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC), "float32") / 255 - .5

    def town(self, hz, top="#0A0E16", low="#1B2233", lit=.16, wall=("#0F131C", "#0C1018", "#121723"), windows="#C98A3C"):
        a, b = rgb(top), rgb(low); t = np.clip(np.arange(H * S) / (hz * S), 0, 1)[:, None, None]
        self.im.paste(Image.fromarray(np.broadcast_to(a + (b - a) * t, (H * S, W * S, 3)).astype("uint8")))
        x = -20
        while x < W:
            w = int(self.r.integers(90, 190)); h = int(self.r.integers(int(hz * .45), int(hz * .93))); box(self.d, x, hz - h, w, h + 4, wall[int(self.r.integers(len(wall)))])
            if self.r.random() < .4:                                              # a water tank on the roof
                tx = x + w * .6; box(self.d, tx, hz - h - 26, 22, 18, wall[0]); self.d.polygon([(q * S, u * S) for q, u in ((tx - 2, hz - h - 26), (tx + 24, hz - h - 26), (tx + 11, hz - h - 37))], fill=wall[0])
                for k in (2, 18):
                    box(self.d, tx + k, hz - h - 8, 2, 9, wall[0])
            cols = w // 24
            for i in range(cols):
                for j in range(h // 34 - 1):
                    on = self.r.random() < lit
                    box(self.d, x + (w - cols * 24) / 2 + i * 24 + 6, hz - h + 16 + j * 34, 11, 18, windows if on else "#080B11")
            x += w + int(self.r.integers(0, 14))

    def wet(self, hz, dark="#0D1118", mirror=.62, stretch=1.0):
        """Wet asphalt under the line hz: the picture above, upside down, pulled long and broken by the grain."""
        a = np.asarray(self.im, "float32"); hh = (H - hz) * S; up = self.im.crop((0, max(0, round((hz - (H - hz) / stretch) * S)), W * S, hz * S)).transpose(Image.FLIP_TOP_BOTTOM)
        up = up.resize((W, 26), Image.BOX).filter(ImageFilter.GaussianBlur(1.2)).resize((W * S, hh), Image.BICUBIC)
        m = np.asarray(up, "float32"); grain = (self.noise(900) * .5 + self.noise(260) * .5)[-hh:, :, None]; pud = np.clip(self.noise(9, 7)[-hh:, :, None] * 1.7 + .62, .18, 1)
        fade = np.linspace(1, .45, hh)[:, None, None]
        g = rgb(dark) * (1 + grain * .9) + m * mirror * fade * pud * (1 + grain * 1.1)
        out = a.copy(); out[hz * S:] = g; self.im.paste(Image.fromarray(np.clip(out, 0, 255).astype("uint8")))

    # things ----------------------------------------------------------------
    def shade(self, pts, dx=5, dy=8, blur=7, dark=.6):
        m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon([(x + dx, y + dy) for x, y in pts], fill=round(255 * dark))
        self.im.paste(Image.new("RGB", self.im.size, "#030407"), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)).resize(self.im.size, Image.BICUBIC))

    def line(self, pts, fill, w=2):
        p = [(x * S, y * S) for x, y in pts]; self.d.line(p, fill=fill, width=round(w * S), joint="curve")

    def stand(self, x, top, foot, spread=46, colour="#3A404C"):
        """A light stand: a tube in three parts and three legs."""
        self.line([(x, top), (x, foot - 10)], colour, 4); self.line([(x, top + (foot - top) * .45), (x, foot - 10)], colour, 6.5)
        for q in (.45, .75):
            box(self.d, x - 6, top + (foot - top) * q, 12, 9, "#5A6170", 2); box(self.d, x + 5, top + (foot - top) * q + 2, 7, 4, RED, 1)
        for dx in (-spread, spread * .25, spread):
            self.line([(x, foot - 64), (x + dx, foot)], colour, 3.6)
        self.line([(x - spread * .5, foot - 32), (x + spread * .5, foot - 32)], colour, 2)

    def lamp(self, x, y, size, turn, colour=AMBER, body="#2A2F3A"):
        """A Fresnel lamp with barn doors, its lens at (x, y), looking along `turn`."""
        t = math.radians(turn); P = lambda q: [((x + (a * math.cos(t) - b * math.sin(t)) * size) * S, (y + (a * math.sin(t) + b * math.cos(t)) * size) * S) for a, b in q]
        self.d.polygon(P([(-.95, -.34), (-.8, -.46), (-.05, -.46), (0, -.4), (0, .4), (-.05, .46), (-.8, .46), (-.95, .34)]), fill=body)
        for k in (-.72, -.58, -.44, -.3):
            self.d.polygon(P([(k, -.46), (k + .05, -.46), (k + .05, .46), (k, .46)]), fill="#1A1E27")
        self.d.polygon(P([(0, -.42), (.5, -.74), (.52, -.71), (.03, -.36)]), fill="#1D212B"); self.d.polygon(P([(0, .42), (.5, .74), (.52, .71), (.03, .36)]), fill="#1D212B")
        self.d.polygon(P([(-.02, -.38), (.05, -.24), (.07, 0), (.05, .24), (-.02, .38)]), fill="#FFF6DF")

    def cable(self, pts, colour="#05070B", w=5):
        p = np.array(pts, float); out = []
        for i in range(len(p) - 1):
            a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
            out += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)) for t in np.linspace(0, 1, 24)]
        self.line([(x + 1, y + 2) for x, y in out], "#04060A", w + 2); self.line(out, colour, w); self.line([(x - .6, y - 1.2) for x, y in out], "#3B4250", 1)

    def tape(self, x, y, w, h, colour, turn=0, text="", ink=BLACK, size=13):
        """A torn strip of cloth tape, with marker writing."""
        pad = 14; m = Image.new("RGBA", (round((w + 2 * pad) * S), round((h + 2 * pad) * S))); q = ImageDraw.Draw(m); n = 9
        rag = lambda x0, s: [((x0 + s * self.r.uniform(0, 5)) * S, (pad + h * j / n) * S) for j in range(n + 1)]
        q.polygon(rag(pad, 1) + rag(pad + w, -1)[::-1], fill=colour)
        lum = np.asarray(m, "float32").copy(); weave = 1 + .035 * np.sign(np.sin(np.arange(m.width) / S * 5.2))[None, :, None]; edge = np.ones((m.height, 1, 1), "float32"); edge[:(pad + 2) * S] = 1.12; edge[(pad + h - 2) * S:] = .84
        lum[..., :3] = np.clip(lum[..., :3] * weave * edge, 0, 255); m = Image.fromarray(lum.astype("uint8"), "RGBA")
        if text:
            f = fit(q, text, MARK, size, w - 12); ImageDraw.Draw(m).text((m.width / 2, m.height / 2), text, font=f, fill=ink, anchor="mm")
        m = m.rotate(-turn, Image.BICUBIC, expand=True); cx, cy = round((x + w / 2) * S - m.width / 2), round((y + h / 2) * S - m.height / 2)
        self.im.paste(Image.new("RGB", m.size, "#030407"), (cx + 5, cy + 7), m.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * .55)); self.im.paste(m, (cx, cy), m)

    def sheet(self, x, y, w, h, colour=NOTICE, turn=0, taped=True, tape="#D9D6CC"):
        """A sheet of card with soft folds; returns nothing, its front stays calm."""
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); mx, my = x + w / 2, y + h / 2
        P = [(mx + a * c - b * s, my + a * s + b * c) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
        self.shade(P); m = Image.new("L", self.im.size); ImageDraw.Draw(m).polygon([(a * S, b * S) for a, b in P], fill=255)
        light = 1 + self.noise(7) * .07 + self.noise(300) * .035 - .10 * np.clip((np.mgrid[0:H * S, 0:W * S][0] / S - y) / h, 0, 1)
        self.im.paste(Image.fromarray(np.clip(rgb(colour) * light[..., None], 0, 255).astype("uint8")), (0, 0), m)
        if taped:
            for (a, b), t in zip((P[0], P[1]), (-38, 38)):
                self.tape(a - 27, b - 9, 54, 18, tape, t + turn)

    def words(self, x, y, lines, size=15, fill=WHITE, gap=1.36, face=TYPE):
        for i, line in enumerate(lines.split("\n")):
            write(self.d, x, y + i * size * gap, line, font(face, size), fill)

    def bricks(self, tone="#3A2A2A", gap="#1B1517"):
        box(self.d, 0, 0, W, H, gap)
        for j in range(0, H // 17 + 1):
            for i in range(-1, W // 46 + 1):
                k = self.r.uniform(.78, 1.16); box(self.d, i * 46 + (j % 2) * 23, j * 17, 44, 15, "#%02X%02X%02X" % tuple(int(min(255, v * k)) for v in rgb(tone)), 1)
        a = np.asarray(self.im, "float32"); self.im.paste(Image.fromarray(np.clip(a * (1 + self.noise(400)[..., None] * .35), 0, 255).astype("uint8")))

    def director(self, x, foot, size, colour="#090B10", cloth="#5C2A22"):
        """An empty folding chair, seen from the front."""
        s = size; L = lambda *p: self.line([(x + a * s, foot - b * s) for a, b in p], colour, s * .045)
        for q in (-1, 1):
            L((q * .34, 0), (-q * .3, .48)); L((q * .36, .46), (q * .36, 1.12)); L((q * .42, .70), (q * .3, .70))
        L((-.36, .02), (.36, .02)); box(self.d, x - .37 * s, foot - .53 * s, .74 * s, .08 * s, cloth); box(self.d, x - .4 * s, foot - 1.14 * s, .8 * s, .24 * s, cloth)


def scene(im, d, st, keys, active, title, data):
    p = Set(im, d); num = next(iter(st["pages"].values())).get("num", {})
    if active == "set":
        p.town(452); p.glow(900, 260, 300, "#5B4A78", .16)
        p.stand(560, 60, 500, 40); p.stand(1244, 60, 500, 30)
        p.beam(330, 380, -24, 27, 900, AMBER, .5)
        q = [(566, 34), (1238, 34), (1238, 466), (566, 466)]
        p.line(q + q[:1], "#8A919E", 6); box(d, 582, 50, 640, 400, "#F3EEE1")
        for x in np.linspace(592, 1212, 15):                              # the cloth is laced to its frame
            p.line([(x, 34), (x + 3, 52)], "#D8D3C4", 1.2); p.line([(x, 448), (x + 3, 466)], "#D8D3C4", 1.2)
        for y in np.linspace(62, 438, 10):
            p.line([(566, y), (584, y + 2)], "#D8D3C4", 1.2); p.line([(1220, y), (1238, y + 2)], "#D8D3C4", 1.2)
        k = np.clip(1 - np.hypot((p.x - 660) / 560, (p.y - 250) / 420), 0, 1) * ((p.x > 582) & (p.x < 1222) & (p.y > 50) & (p.y < 450)); p.add(k * .8, "#FFE9BF")
        p.wet(498, mirror=.34, stretch=.62)
        p.stand(330, 400, 640, 58); p.lamp(352, 380, 88, -24); p.glow(362, 376, 26, "#FFE0A0", .9)
        p.cable([(330, 636), (420, 664), (520, 640), (640, 662), (900, 652), (1290, 668)])
        box(d, 48, 0, 16, 652, "#2B3039"); box(d, 51, 0, 4, 652, "#464D5A")          # the pole of the street lamp with its notice
        p.sheet(26, 44, 312, 296, NOTICE, -2.2)
        write(d, 44, 86, "NO PARKING", font(HARD, 50), BLACK); box(d, 44, 116, 268, 4, BLACK)
        write(d, 44, 174, num["all"], font(HARD, 90), RED)
        p.words(46, 236, "permits to film here, 2023 to\n23 September 2026, in all.\nMove your car. Thank you.", 16.5, BLACK)
    elif active == "strike":
        box(d, 0, 0, W, H, "#07090E"); a = np.asarray(im, "float32"); im.paste(Image.fromarray(np.clip(a + p.noise(500)[..., None] * 7, 0, 255).astype("uint8")))
        p.beam(250, -40, 90, 28, 420, "#FFD9A0", .7); p.beam(930, -40, 90, 7, 520, "#7FA6C9", .34)
        p.lamp(250, 12, 60, 90); p.lamp(930, 12, 60, 90)
        write(d, 250, 150, num["march"], font(HARD, 150), WHITE, "mm"); write(d, 930, 128, num["september"], font(HARD, 92), "#8FA9BF", "mm")
        write(d, 250, 246, "television permits in March 2023", font(TYPE, 17), "#FFE9C4", "mm")
        p.pool(930, 268, 72, 15, "#7FA6C9", .4); p.director(930, 268, 74, "#050609")
        write(d, 1014, 104, "in September 2023,", font(TYPE, 17), "#C9D6E2"); write(d, 1014, 127, "the writers on strike", font(TYPE, 17), "#C9D6E2"); write(d, 1014, 150, "since 2 May, the actors", font(TYPE, 17), "#C9D6E2"); write(d, 1014, 173, "since 14 July.", font(TYPE, 17), "#C9D6E2")
        write(d, 590, 130, "CUT.", font(HARD, 120), "#2A323E", "mm")
    elif active == "places":
        p.town(560, lit=.10, windows="#5A4426"); p.wet(560, mirror=.5); p.beam(1290, 30, 162, 17, 1100, "#FFD9A0", .42)
        p.stand(98, 330, 668, 50)
        p.shade([(414 + 334 * math.cos(t), 344 + 334 * math.sin(t)) for t in np.linspace(0, 6.28, 60)], 12, 16, 16)
        for r, c in ((334, "#15171C"), (326, "#C99A3E")):
            d.ellipse(((414 - r) * S, (344 - r) * S, (414 + r) * S, (344 + r) * S), fill=c)
        q = np.hypot(p.x - 414, p.y - 344); an = np.arctan2(p.y - 344, p.x - 414)      # the gold reflector with its soft folds
        p.add((q < 322) * (.40 + .10 * np.sin(an * 9 + np.sin(an * 4) * 1.6) * np.clip(q / 320, 0, 1) ** 2 + .22 * np.clip((p.x - 200 - p.y * .5) / 500, 0, 1)), "#FFE6A6")
        write(d, 414, 74, "HOT SPOTS", font(HARD, 46), BLACK, "mm")
        p.lamp(1262, 36, 72, 162); p.glow(1254, 38, 26, "#FFE0A0", .8)
        write(d, 786, 104, num["green"], font(HARD, 92), AMBER)
        p.words(788, 172, "permits in Greenpoint and Williamsburg.\nMidtown Manhattan has " + num["midtown"] + ".", 18)
    elif active == "streets":
        p.bricks(); a = np.asarray(im, "float32"); im.paste(Image.fromarray((a * .34).astype("uint8")))
        p.beam(1330, -60, 150, 24, 1500, "#FFD9A0", .5, .03)
        for x, y, w, h, t in ((14, 60, 200, 260, -9), (690, 420, 220, 270, 7), (560, -60, 220, 200, 5)):
            p.sheet(x, y, w, h, "#D9AE1B", t)
        p.sheet(66, 22, 650, 634, NOTICE, 0)
        write(d, 92, 72, "NO PARKING ON", font(HARD, 58), BLACK); write(d, 92, 122, "THESE STREETS", font(HARD, 38), RED); box(d, 92, 148, 598, 4, BLACK)
        p.sheet(790, 92, 446, 528, "#F2EEE2", 0, tape="#5AA9E6")
        write(d, 812, 126, "CALL SHEET", font(HARD, 30), BLACK)
    elif active == "clock":
        p.town(600, "#1B2A4A", "#F08A4B", lit=.0, wall=("#131A2C", "#0F1524", "#182034")); p.glow(300, 610, 210, "#FFC46B", .75); p.wet(600, "#141824", .72)
        a = np.asarray(im, "float32").copy(); a[:600 * S] = a[:600 * S] * .88; im.paste(Image.fromarray(a.astype("uint8")))
        box(d, 30, 60, 752, 596, "#0F1524"); p.line([(30, 60), (782, 60), (782, 656), (30, 656), (30, 60)], "#59606E", 5)
        p.stand(812, 40, 668, 40); p.lamp(832, 44, 66, 18); p.beam(838, 46, 18, 20, 700, "#FFE0A8", .5); p.glow(840, 46, 22, "#FFE0A0", .9)
        write(d, 884, 156, "6 AM", font(HARD, 132), WHITE)
        p.words(888, 250, num["six"] + " of all " + num["shoots"] + " permits to\nshoot start from six to seven.", 18)
        box(d, 868, 326, 384, 320, "#0F1524")
    else:
        box(d, 0, 0, W, H, "#0C1017"); a = np.asarray(im, "float32"); im.paste(Image.fromarray(np.clip(a * (1 + p.noise(700)[..., None] * .5 + p.noise(16)[..., None] * .4), 0, 255).astype("uint8")))
        p.beam(-20, -30, 38, 16, 700, AMBER, .5); p.lamp(18, 6, 66, 38)
        write(d, 118, 56, {"details": "THE PERMITS", "about": "ABOUT THIS SET"}[active], font(HARD, 46), WHITE)
        x, y, w, h = st["body"]; box(d, x - 14, y - 12, w + 28, h + 24, "#171C27"); box(d, x - 14, y - 12, w + 28, 3, AMBER)
        p.cable([(-10, 664), (200, 656), (500, 668), (820, 654), (1290, 662)])
    names = {k: q["tab"] for k, q in st["pages"].items()}
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        if on:
            p.pool(x + w / 2, y + h / 2, w * .78, 30, "#FFE6B8", .55, .3)
        p.tape(x - 4, y - 2, w + 8, h + 4, WHITE if on else TAPE[i], 0, names.get(k, k.title()), BLACK, 14)
