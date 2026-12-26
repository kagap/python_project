"""A blanket on the loom: every page is one cloth, designed stitch by stitch on a grid of 320 x 160 and then woven, with a border of 77 rows on the left edge (one for each year, in the colour of its
average index) and a fringe below. Lettering and figures are woven too. The pages are the tassels of the fringe."""
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pbiart_scenes import FONTS, H, S, W

Q, GW, GH = 4, 320, 160                                                                                     # one stitch = 4 units of the page; the cloth ends at 640
RED, PLUM, ORANGE, GOLD, WOOL, SKY, BLUE, INDIGO, NIGHT, BROWN = "#A81E2D", "#561230", "#E0602B", "#F4B036", "#F5EAD0", "#8CC8DD", "#2A78B5", "#17315F", "#101B38", "#2B1613"
WALL = "#1A1118"
TX = [70 + i * 164 for i in range(7)]
STYLE = dict(tab_boxes=[[x, 673, 140, 26] for x in TX], tab_size=12, body=[64, 120, 1180, 500], font="Trebuchet MS", NAVY=INDIGO, TEAL=BLUE, ACCENT=RED, INK=BROWN, MUTED="#5C4034", BG=WOOL, CARD=WOOL, EDGE="#D9C294",
             nav_text=WOOL, nav_active_text=BROWN, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(WOOL, "#F6A63C", "#D9442E"), heat_text="ink", donut_bottom=True, series=[RED, INDIGO, ORANGE, BLUE, "#6E4A2F", "#0B6E6B", GOLD, PLUM])

FISH = """
......####......
#...########....
##.##########...
######.###.###..
#######.#####.##
######.###.###..
##.##########...
#...########....
......####......"""
WAVE = """
....######......
..##......##....
.##..####..##...
.##.##..#...##..
.##.##......##..
.##..######.##..
..##........##..
...##########..#
################"""
SUN = """
......#......
.#....#....#.
..#..###..#..
....#####....
...#######...
..####.####..
#####...#####
..####.####..
...#######...
....#####....
..#..###..#..
.#....#....#.
......#......"""
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


class Cloth:
    """The design: a colour and a relief (1 = coarse ornament, 0.2 = calm ground for a chart) for each stitch."""

    def __init__(self, ground, relief=0.25):
        self.c = np.empty((GH, GW, 3), "float32")
        self.c[:] = rgb(ground)
        self.r = np.full((GH, GW), relief, "float32")

    def rect(self, x, y, w, h, color, relief=1.0):
        self.c[max(y, 0):y + h, max(x, 0):x + w] = rgb(color)
        self.r[max(y, 0):y + h, max(x, 0):x + w] = relief

    def mask(self, m, x, y, color, relief=0.7):
        for j, i in zip(*np.nonzero(m)):
            if 0 <= y + j < GH and 0 <= x + i < GW:
                self.c[y + j, x + i] = rgb(color)
                self.r[y + j, x + i] = relief

    def motif(self, text, x, y, color, k=1, flip=False):
        m = np.array([[q == "#" for q in r] for r in text.strip().split("\n")])
        m = m[:, ::-1] if flip else m
        self.mask(np.kron(m, np.ones((k, k), bool)), x, y, color, 1.0)

    def word(self, text, x, y, size, color, name="ROCKB.TTF", shade=None, right=False):
        """Lettering without grey steps, a stitch is on or off; x, y = left and top of the ink. Returns the end of the word."""
        f = ImageFont.truetype(str(FONTS / (name if (FONTS / name).exists() else "impact.ttf")), size)
        im = Image.new("1", (GW * 2, size * 2))
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((8, 4), text, font=f, fill=1)
        m = np.array(im)
        ys, xs = np.nonzero(m)
        m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        x = x - m.shape[1] if right else x
        if shade:
            self.mask(m, x + 1, y + 1, shade)
        self.mask(m, x, y, color)
        return x + m.shape[1]

    def steps(self, x, y, w, h, colors, period, k=2):
        """A band of stepped diamonds, one inside the other."""
        for j in range(y, y + h):
            for i in range(x, x + w):
                a = abs((i - x) % period - period // 2) // k + abs(j - y - h // 2) // k
                self.c[j, i] = rgb(colors[min(a * k * len(colors) // (period // 2 + 1), 99) % len(colors)])
        self.r[y:y + h, x:x + w] = 1

    def zigzag(self, x, y, w, h, up, down, period, k=2):
        for i in range(x, x + w):
            t = abs((i - x) % period - period // 2) // k * k * h // (period // 2)
            self.c[y:y + h, i] = rgb(down)
            self.c[y:y + min(h, t), i] = rgb(up)
        self.r[y:y + h, x:x + w] = 1

    def panel(self, x, y, w, h, color, edge=None, relief=0.2, step=3):
        """A calm ground for a chart, its corners cut in steps."""
        for grow, col, rel in ((2, edge, 1.0), (0, color, relief)):
            if col:
                for j in range(-grow, h + grow):
                    cut = max(0, step - min(j + grow, h + grow - 1 - j) // 2) * 2
                    self.rect(x - grow + cut, y + j, w + 2 * grow - 2 * cut, 1, col, rel)

    def weave(self, im):
        n = Q * S
        rng = np.random.default_rng(5)
        t = (np.arange(n) + 0.5) / n * 2 - 1
        over = 1 - 0.55 * t ** 4 - 0.16 * t ** 2 + 0.07 * np.cos(t * 9)
        a, b = np.repeat(over[:, None], n, 1), np.repeat(over[None, :], n, 0)                                # the weft lies on top, the warp lies on top
        a, b = a * (1 - 0.13 * (t[None, :] ** 6)), b * (1 - 0.13 * (t[:, None] ** 6)) * 0.93
        tile = np.block([[a, b], [b, a]])
        light = np.tile(tile, (GH // 2, GW // 2))
        big = lambda q: np.repeat(np.repeat(q, n, 0), n, 1)
        yarn = rng.normal(0, 0.045, (GH, 1)) + rng.normal(0, 0.03, (GH, GW))
        rel = big(self.r)
        light = 1 + (light - 0.97) * rel + big(yarn.astype("float32")) * (0.25 + 0.75 * rel) + rng.normal(0, 0.022, light.shape) * (0.4 + rel)
        out = np.repeat(np.repeat(self.c, n, 0), n, 1) * light[..., None]
        im.paste(Image.fromarray(np.clip(out, 0, 255).astype("uint8")), (0, 0))


def ramp(v):
    at = [-1.4, -0.9, -0.45, 0, 0.45, 0.9, 1.4]
    cols = [rgb(c) for c in ("#123C8C", "#2A78B5", "#8CC8DD", "#EBDDB8", "#F4B036", "#E0602B", "#8E0F2F")]
    return "#" + "".join(f"{round(np.interp(v, at, [c[i] for c in cols])):02x}" for i in range(3))


def fringe(d, cloth, now, n):
    rnd = random.Random(3)
    for i in range(GW * 2):                                                                                  # the loose ends of the warp
        c = tuple(int(v * rnd.uniform(0.62, 1.0)) for v in cloth.c[GH - 1, i // 2])
        x = i * 2 + 1
        d.line((x * S, 640 * S, (x + rnd.uniform(-1.5, 1.5)) * S, (652 + rnd.random() * 9) * S), fill=c, width=4)
    for i, x in enumerate(TX[:n]):
        on = i == now
        col = rgb(GOLD) if on else rgb([RED, INDIGO][i % 2])
        cx, low = x + 70, 717 if on else 708
        d.line((cx * S, 636 * S, cx * S, 660 * S), fill=rgb(GOLD), width=5 * S)
        for k in range(150):                                                                                 # the skirt: threads from the knot outwards
            u = k / 149 * 2 - 1
            f = rnd.uniform(0.9, 1.08) if on else rnd.uniform(0.86, 1.14)
            c = tuple(min(255, int(v * f)) for v in col)
            pts = [(cx + u * 24, 660), (cx + u * 62, 668), (cx + u * 69, 684), (cx + u * 70, low - rnd.random() * 7)]
            d.line([(p * S, q * S) for p, q in pts], fill=c, width=6)
        d.rounded_rectangle(((cx - 27) * S, 652 * S, (cx + 27) * S, 665 * S), radius=5 * S, fill=rgb(WOOL if on else ORANGE))
        for k in range(-24, 27, 6):
            d.line(((cx + k) * S, 653 * S, (cx + k - 3) * S, 664 * S), fill=rgb(RED if on else PLUM), width=4)


def scene(im, d, st, keys, active, title, data):
    page = st["pages"].get(active, {})
    f = page.get("facts", {})
    k = Cloth({"cloth": WOOL, "strong": RED, "race": NIGHT, "coast": GOLD, "air": PLUM}.get(active, WOOL))
    if active == "cloth":
        k.rect(12, 0, 308, 55, RED, 0.35)
        k.zigzag(12, 0, 308, 5, GOLD, RED, 10)
        k.word(f["big"], 17, 12, 44, WOOL, shade=PLUM)
        k.steps(234, 5, 86, 45, [GOLD, ORANGE, PLUM, WOOL, RED, INDIGO], 43)
        k.rect(12, 50, 308, 1, WOOL)
        k.zigzag(12, 51, 308, 6, INDIGO, GOLD, 12)
        k.rect(12, 57, 308, 1, INDIGO)
        k.rect(12, 157, 308, 3, INDIGO)
    elif active == "strong":
        for j in range(GH):                                                                                  # cold cloth from the right, joined in steps
            x = 186 + abs((j // 4 * 4 + 10) % 40 - 20) // 4 * 4
            k.rect(x, j, GW - x, 1, INDIGO, 0.25)
            for q, c in enumerate((GOLD, WOOL, SKY)):
                k.rect(x - 4 + q * 3, j, 3, 1, c)
        k.word(f["hot"], 17, 10, 24, GOLD, shade=PLUM)
        k.word(f["cold"], 215, 10, 23, SKY, shade=NIGHT)
        for i in range(5):
            k.motif(FISH, 214 + i * 20, 45, [SKY, WOOL, BLUE][i % 3])
        k.zigzag(12, 156, 172, 4, RED, GOLD, 12)
        k.zigzag(214, 156, 106, 4, INDIGO, SKY, 12)
    elif active == "race":
        k.word(f["head"], 17, 9, 29, GOLD, shade=RED)
        k.steps(12, 0, 308, 5, [RED, ORANGE, GOLD], 12)
        k.panel(222, 78, 94, 78, WOOL, ORANGE)
    elif active == "coast":
        k.rect(12, 0, 308, 38, INDIGO, 0.35)
        k.word(f["big"], 17, 6, 36, GOLD, shade=RED)
        for i in range(2):
            k.motif(WAVE, 282 + i * 18, 8, [SKY, WOOL][i])
            k.motif(WAVE, 282 + i * 18, 20, [BLUE, SKY][i])
        k.zigzag(12, 34, 308, 6, INDIGO, RED, 16)
        k.rect(12, 40, 308, 1, WOOL)
        k.panel(17, 47, 158, 109, WOOL, RED)
    elif active == "air":
        k.word("SEA UP,", 17, 11, 22, GOLD, shade=RED)
        k.word("AIR DOWN", 17, 36, 20, SKY, shade=INDIGO)
        k.panel(132, 8, 182, 144, WOOL, GOLD, step=6)
        k.motif(SUN, 109, 11, ORANGE)
    else:
        k.rect(12, 0, 308, 24, RED, 0.4)
        k.word(active.upper(), 17, 5, 19, WOOL, shade=PLUM)
        k.zigzag(12, 24, 308, 4, RED, GOLD, 12)
        k.steps(270, 0, 50, 24, [GOLD, ORANGE, PLUM, WOOL, RED], 25)
        k.zigzag(12, 157, 308, 3, WOOL, RED, 12)
    k.rect(0, 0, 12, GH, BROWN)                                                                              # the border: one row a year, 1950 on top
    for i, v in enumerate(st["pages"].get("cloth", {}).get("years", [])):
        k.rect(1, 3 + i * 2, 9, 2, ramp(v))
    im.paste(rgb(WALL), (0, 0, W * S, H * S))
    k.weave(im)
    fringe(ImageDraw.Draw(im), k, keys.index(active), len(keys))
