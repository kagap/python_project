"""Cut paper on white: big leaves of the trees of Paris in cobalt, green, coral, black and lemon run off the edges of the page; the pages are small paper leaves on a twig that crosses the page."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font, tabs, write

COBALT, GREEN, CORAL, LEMON, BLACK, STONE, WHITE = "#1F48B8", "#1E8548", "#DB4632", "#F2BC0C", "#17161A", "#BDB7A9", "#FFFFFF"
ROUND, HAND = "ARLRDBD.TTF", "trebuc.ttf"
KIND = {"Plane": COBALT, "Horse chestnut": CORAL, "Lime": LEMON, "Maple": GREEN, "Pagoda tree": BLACK}
TOTAL = {"Plane": 42564, "Horse chestnut": 24770, "Lime": 23085, "Maple": 21133, "Pagoda tree": 11301}
stem = lambda x: 669 - 14 * x / W + 6 * math.sin(x / 150)
NX = [112 + i * 176 for i in range(7)]
NY = [stem(x) + (-22 if i % 2 == 0 else 23) for i, x in enumerate(NX)]
STYLE = dict(tab_boxes=[[x - 54, round(y) - 13, 108, 26] for x, y in zip(NX, NY)], tab_size=11, body=[70, 100, 1140, 496], font="Trebuchet MS", NAVY=BLACK, TEAL=COBALT, ACCENT=CORAL, INK=BLACK, MUTED="#4A4850", BG=WHITE, CARD=WHITE, EDGE="#DAD6CC",
             nav_texts=[WHITE, WHITE, BLACK, WHITE, WHITE, WHITE, BLACK], nav_text=WHITE, nav_active_text=WHITE, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#A9BCEB", "#5C7FD8"), heat_text="ink", donut_bottom=True, series=[COBALT, CORAL, LEMON, GREEN, BLACK, STONE, "#6F8FE0", "#8FC7A3"])
NAV = [COBALT, CORAL, LEMON, GREEN, COBALT, CORAL, LEMON]

PLACES = (("Plane", 186, 344, -8, 0, 36), ("Horse chestnut", 488, 288, 10, -4, 25), ("Lime", 696, 250, 14, 6, 25), ("Maple", 376, 510, -16, -4, 23), ("Pagoda tree", 674, 492, 24, 0, 21))


# ---- leaves: lists of polygons around (0, 0), the tip up, about one unit high
def curve(pts, n=4):
    q, out = [pts[-1], *pts, pts[0], pts[1]], []
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out


def stick(pts, w0, w1):
    l, r = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        L = math.dist(a, b) or 1; w = (w0 + (w1 - w0) * i / (len(pts) - 1)) / 2
        l.append((x - (b[1] - a[1]) / L * w, y + (b[0] - a[0]) / L * w)); r.append((x + (b[1] - a[1]) / L * w, y - (b[0] - a[0]) / L * w))
    return l + r[::-1]


def polar(half, n=3):
    """(angle from the tip, radius) down one side, mirrored to the other with a small difference, as scissors do."""
    pts = [(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r) for a, r in half]
    return curve(pts + [(-x * .97, y * 1.02) for x, y in pts[::-1] if abs(x) > 1e-6], n)


def plane():
    return [polar([(0, .72), (8, .56), (15, .5), (24, .34), (36, .5), (44, .72), (54, .56), (66, .5), (76, .34), (90, .42), (103, .56), (116, .42), (138, .34), (160, .24), (180, .14)]), stick([(0, .1), (.02, .4), (.07, .62)], .035, .05)]


def maple():
    return [polar([(0, .76), (7, .54), (18, .52), (17, .4), (25, .2), (34, .44), (33, .56), (47, .72), (58, .54), (69, .52), (68, .4), (80, .2), (92, .36), (103, .5), (118, .34), (140, .26), (180, .1)], 2), stick([(0, .06), (-.02, .36), (-.07, .58)], .03, .045)]


def lime():
    return [curve([(.02, -.62), (.1, -.42), (.3, -.24), (.44, .02), (.4, .26), (.22, .38), (.07, .3), (-.02, .27), (-.16, .4), (-.36, .3), (-.44, .04), (-.32, -.22), (-.08, -.4)], 3), stick([(0, .26), (.03, .5), (.1, .7)], .03, .04)]


def turn(poly, deg, k=1, x=0, y=0):
    c, s = math.cos(math.radians(deg)) * k, math.sin(math.radians(deg)) * k
    return [(x + a * c - b * s, y + a * s + b * c) for a, b in poly]


def chestnut():
    one = curve([(0, -.06), (.05, -.2), (.105, -.42), (.09, -.54), (0, -.68), (-.09, -.54), (-.11, -.42), (-.045, -.2)], 3)
    return [turn(one, a, k) for a, k in ((0, 1), (40, .97), (-40, .97), (79, .84), (-79, .84), (117, .62), (-117, .62))] + [stick([(0, -.08), (.02, .3), (.06, .56)], .035, .05)]


def pagoda():
    one = curve([(0, 0), (.055, -.1), (.05, -.2), (0, -.28), (-.05, -.2), (-.055, -.1)], 3)
    out = [stick([(.03, .68), (0, .3), (0, -.42)], .035, .02), turn(one, 0, 1, 0, -.42)]
    for i in range(6):
        k = .78 + .3 * math.sin((i + .8) / 6 * math.pi)
        out += [turn(one, 68, k, .015, .38 - i * .148), turn(one, -66, k, -.015, .4 - i * .148)]
    return out


def oak(lobes=5):
    r = [(0, -.72), (.09, -.68)]
    for i in range(lobes):
        y, a = -.52 + i * 1.02 / lobes, .2 + .13 * math.sin((i + .8) / lobes * math.pi)
        r += [(a * .42, y - .05), (a * .95, y - .05), (a * 1.12, y + .02), (a * .8, y + .1)]
    r += [(.05, .5)]
    return [curve(r + [(-x * .96, y + .035) for x, y in r[::-1] if x > 0], 3), stick([(0, .44), (.03, .74)], .035, .05)]


def blade(w=.24):
    return [curve([(0, -.5), (w * .75, -.24), (w, .02), (w * .7, .28), (0, .5), (-w * .78, .26), (-w, -.02), (-w * .7, -.27)], 3)]


LEAF = {"Plane": plane, "Horse chestnut": chestnut, "Lime": lime, "Maple": maple, "Pagoda tree": pagoda}


def area(polys):
    m = Image.new("1", (800, 800)); d = ImageDraw.Draw(m)
    for p in polys:
        d.polygon([(400 + x * 400, 400 + y * 400) for x, y in p], fill=1)
    return float(np.asarray(m).sum()) / 160000


def cut(im, polys, x, y, size, deg, colour, shadow=True, grain=True):
    """One piece of painted paper glued to the page."""
    q = [[(a * S, b * S) for a, b in turn(p, deg, size, x, y)] for p in polys]
    xs, ys = [a for p in q for a, _ in p], [b for p in q for _, b in p]
    x0, y0, x1, y1 = max(0, int(min(xs)) - 30), max(0, int(min(ys)) - 30), min(W * S, int(max(xs)) + 30), min(H * S, int(max(ys)) + 30)
    if x1 <= x0 or y1 <= y0:
        return
    m = Image.new("L", (x1 - x0, y1 - y0)); d = ImageDraw.Draw(m)
    for p in q:
        d.polygon([(a - x0, b - y0) for a, b in p], fill=255)
    if shadow:
        im.paste(Image.new("RGB", m.size, "#5A5348"), (x0 + 4, y0 + 6), m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 70 // 255))
    c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float)
    if grain:                                                             # gouache: long strokes, a little lighter and darker
        gen = np.random.default_rng(int(x * 7 + y * 13 + size) % 9999)
        n = Image.fromarray((gen.random((max(2, m.size[1] // 9), max(2, m.size[0] // 160))) * 255).astype("uint8")).resize(m.size, Image.BICUBIC)
        px = np.clip(c + (np.asarray(n, float)[..., None] / 255 - .5) * (9 if colour == BLACK else 15), 0, 255).astype("uint8")
        im.paste(Image.fromarray(px), (x0, y0), m)
    else:
        im.paste(Image.new("RGB", m.size, colour), (x0, y0), m)


def sheet(im, x, y, w, h, colour, seed=1, shadow=True):
    """A sheet of paper, cut a little askew."""
    r = random.Random(seed); j = lambda: r.uniform(-7, 7)
    cut(im, [[(x + j(), y + j()), (x + w * .5, y + j() * .5), (x + w + j(), y + j()), (x + w + j() * .5, y + h * .55), (x + w + j(), y + h + j()), (x + w * .45, y + h + j() * .5), (x + j(), y + h + j())]], 0, 0, 1, 0, colour, shadow)


def say(d, x, y, text, size, fill=BLACK, anchor="lm", f=ROUND):
    write(d, x, y, text, font(f, size), fill, anchor)


def twig(im, d, st, keys, active):
    cut(im, [stick([(x, stem(x)) for x in range(-20, W + 31, 10)], 9, 5)], 0, 0, 1, 0, BLACK, False)
    for i, k in enumerate(keys):
        x, y, on = NX[i], NY[i], k == active
        up = i % 2 == 0
        cut(im, [stick([(x - 78, stem(x - 78)), (x - 70, (stem(x - 78) + y) / 2), (x - 52, y)], 5, 4)], 0, 0, 1, 0, BLACK, False)
        cut(im, blade(.155 if on else .14), x, y, 168 if on else 150, 90 - (3 if up else -3), BLACK if on else NAV[i], on)
        if on:                                                            # a small lemon bud marks the open page
            cut(im, blade(.3), x + 92, y - 8, 26, 50, LEMON, False)


def scene(im, d, st, keys, active, title, data):
    im.paste(WHITE, (0, 0, W * S, H * S))
    if active == "paris":
        cut(im, oak(), 1216, 92, 330, 218, COBALT)
        cut(im, plane(), 1300, 420, 300, -70, CORAL)
        cut(im, chestnut(), -26, 590, 236, 50, GREEN)
        cut(im, blade(.2), 330, 8, 150, 62, LEMON); cut(im, blade(.2), 402, 14, 120, 98, LEMON)
        say(d, 36, 70, "Paris,", 74); say(d, 36, 146, "leaf by", 54); say(d, 36, 204, "leaf", 54)
        for i, (k, c) in enumerate(KIND.items()):
            cut(im, LEAF[k](), 52, 262 + i * 34, 28, 0, c, False); say(d, 78, 262 + i * 34, k, 16)
        cut(im, blade(.3), 52, 432, 22, 0, STONE, False); say(d, 78, 432, "Another tree", 16)
    elif active == "kinds":
        cut(im, oak(), 1240, 40, 250, 235, GREEN)
        say(d, 36, 62, "One tree in five is a plane", 52)
        k = 312 / math.sqrt(TOTAL["Plane"] / area(plane()))
        for name, x, y, deg, dy, size in PLACES:
            s = k * math.sqrt(TOTAL[name] / area(LEAF[name]()))
            cut(im, LEAF[name](), x, y, s, deg, KIND[name])
        for name, x, y, deg, dy, size in PLACES:
            ink = BLACK if name == "Lime" else WHITE
            if name == "Pagoda tree":
                say(d, 762, 556, f"{TOTAL[name]:,}", 22, BLACK, "mm"); say(d, 762, 579, "pagoda trees", 14, BLACK, "mm")
            elif name == "Horse chestnut":
                say(d, x + 64, y + 122, f"{TOTAL[name]:,}", 25, BLACK, "mm"); say(d, x + 64, y + 146, "horse chestnuts", 14, BLACK, "mm")
            else:
                say(d, x, y + dy, f"{TOTAL[name]:,}", size, ink, "mm"); say(d, x, y + dy + size * .85, dict(Plane="planes", Lime="limes", Maple="maples")[name], 18, ink, "mm")
    elif active == "districts":
        sheet(im, 716, -14, 590, 316, COBALT, 3); cut(im, plane(), 884, 150, 236, 6, WHITE, False, False)
        sheet(im, 640, 306, 420, 292, CORAL, 5); cut(im, chestnut(), 816, 466, 214, -8, WHITE, False, False)
        cut(im, lime(), 1210, 470, 210, 24, LEMON)
        say(d, 886, 148, "46%", 46, COBALT, "mm")
        say(d, 1040, 96, "planes in", 28, WHITE); say(d, 1040, 134, "the 7th", 42, WHITE)
        say(d, 968, 360, "49%", 50, WHITE, "mm")
        say(d, 926, 532, "chestnuts", 24, WHITE); say(d, 926, 566, "in the 8th", 24, WHITE)
        say(d, 36, 50, "Plane or chestnut?", 36)
    elif active == "height":
        sheet(im, -16, -14, 330, 560, LEMON, 8)
        cut(im, [stick([(152, 606), (150, 300), (154, 60)], 26, 6)], 0, 0, 1, 0, BLACK)
        for i in range(17):                                               # a poplar, narrow and tall
            y, w = 80 + i * 27, 58 + 62 * math.sin(min(1, (i + 1) / 13) * math.pi / 2)
            for s in (-1, 1):
                cut(im, blade(.21), 152 + s * w * .42, y + (8 if s > 0 else 0), w * 1.12, s * 38, GREEN if (i + s) % 5 else COBALT, False)
        cut(im, blade(.2), 152, 48, 84, 0, GREEN, False)
        cut(im, maple(), 1262, 30, 240, 200, CORAL)
        say(d, 350, 58, "Poplars reach highest", 52)
    elif active == "giants":
        sheet(im, -16, -16, 520, 620, BLACK, 11, False)
        cx, cy, r = 176, 176, 138
        ring = lambda q, e: curve([(cx + math.cos(a / 9 * math.pi) * q * (1 + e * math.sin(a * 1.7)), cy + math.sin(a / 9 * math.pi) * q * (1 + e * math.sin(a * 1.7))) for a in range(18)], 3)
        for i, (q, c) in enumerate(((r, CORAL), (r - 13, "#F6D9C0"), (r - 36, CORAL), (r - 40, "#F6D9C0"), (r - 62, CORAL), (r - 65, "#F6D9C0"))):
            cut(im, [ring(q, .018)], 0, 0, 1, 0, c, i == 0)
        say(d, cx, cy - 10, "7.4 m", 42, BLACK, "mm"); say(d, cx, cy + 24, "around", 20, BLACK, "mm")
        u = 2 * r / 2.355                                                 # one metre at the scale of the trunk
        px, py, h = 402, cy + r, 1.7 * u
        cut(im, [curve([(px + math.cos(a) * h * .068, py - h * .925 + math.sin(a) * h * .075) for a in [i * math.pi / 5 for i in range(10)]], 2),
                 curve([(px - h * .11, py - h * .82), (px + h * .11, py - h * .82), (px + h * .17, py - h * .5), (px + h * .12, py - h * .46), (px + h * .085, py - h * .66), (px + h * .085, py), (px + h * .015, py), (px, py - h * .4), (px - h * .02, py), (px - h * .09, py), (px - h * .085, py - h * .66), (px - h * .13, py - h * .46), (px - h * .175, py - h * .5)], 2)], 0, 0, 1, 0, LEMON, False)
        say(d, 38, 344, "The thickest trunk, next to", 15, WHITE); say(d, 38, 364, "a person of 1.7 m, same scale", 15, WHITE)
        say(d, 540, 54, "181 trees with a title", 44)
    else:
        cut(im, oak(), 1262, 8, 210, 230, COBALT if active == "details" else GREEN)
        cut(im, plane(), -24, 560, 150, 40, CORAL if active == "details" else COBALT)
        cut(im, blade(.2), 868, 8, 130, 70, LEMON)
        say(d, 70, 58, "Tree by tree" if active == "details" else "About these trees", 48)
    twig(im, d, st, keys, active)
