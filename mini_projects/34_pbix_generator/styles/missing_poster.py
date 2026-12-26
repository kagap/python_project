"""Notices on a hoarding: photocopied MISSING flyers on neon paper, stapled and taped to weathered plywood, toner noise and marker pen. Every page has its own neon colour and its own heap of papers; the pages are the tear-off strips at the foot."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, write

INK, WHITE, RED = "#141414", "#F4F1E8", "#D3202B"
NEON = dict(missing="#F4F03A", where="#7DF06B", when="#FF9A2E", describe="#FF7FC0", found="#5FE3F0", details="#F4F03A", about="#7DF06B")
HEAVY, TYPE, PEN = "FRAHV.TTF,impact.ttf", "courbd.ttf", "segoeprb.ttf"
STYLE = dict(tab_boxes=[[52 + i * 169, 666, 162, 36] for i in range(7)], tab_size=13, body=[64, 92, 1152, 520], font="Consolas", NAVY=INK, TEAL="#3B3B3B", ACCENT=RED, INK=INK, MUTED="#2A2A2A", BG="#A98F6C", CARD=WHITE, EDGE="#CFC8B4",
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F4F1E8", "#BDBDBD", "#5A5A5A"), heat_text="ink", donut_bottom=True, series=[INK, RED, "#6B6B6B", "#A6A6A6", "#3B5BA5", "#E08A1E", "#4B8B3B", "#7A4B9A"])
SMALL = 2                                          # the wood and the paper grain are made at two thirds of the size


def noise(rng, w, h, n, m):
    a = Image.fromarray((rng.random((m, n)) * 255).astype("uint8"))
    return np.asarray(a.resize((w, h), Image.BICUBIC), float) / 255 - .5


def plywood(im, seed):
    """Three weathered boards with grain, knots, seams, nails and what is left of older notices."""
    rng, w, h = np.random.default_rng(seed), W * SMALL, H * SMALL
    y = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); warp = noise(rng, w, h, 7, 4) * .16
    g = np.sin((y + warp) * 210) * .35 + noise(rng, w, h, 26, 420) * 1.1 + noise(rng, w, h, 200, 700) * .6 + noise(rng, w, h, 6, 5) * .9
    base = np.array([172, 145, 108], float) + g[..., None] * np.array([30, 28, 25])
    base = base + noise(rng, w, h, 5, 3)[..., None] * np.array([26, 30, 40])
    t = Image.fromarray(np.clip(base, 0, 255).astype("uint8")).resize(im.size, Image.BICUBIC)
    im.paste(t)
    d, r = ImageDraw.Draw(im), random.Random(seed)
    for x in (427 + seed % 40, 850 + seed % 25):
        box(d, x, 0, 3, H, "#4A3A28"); box(d, x + 3, 0, 1, H, "#CDB28A")
    for x in (14, 412, 446, 838, 868, 1266):
        for yy in (12, 240, 470, 700):
            oval(d, x, yy, 3, "#5B4A38"); oval(d, x - .8, yy - .8, 1.4, "#B9A58A")
    for _ in range(26):                                                            # torn corners and old staples
        x, yy, s = r.uniform(0, W), r.uniform(0, H), r.uniform(8, 26)
        pts = [((x + s * r.uniform(.5, 1) * math.cos(a)) * S, (yy + s * r.uniform(.3, .8) * math.sin(a)) * S) for a in [i * .7 for i in range(9)]]
        d.polygon(pts, fill=r.choice(("#E4DCC8", "#D9CFB8", "#E8E3D5", "#D8C46A", "#CBA3B4")))
        staple(d, x, yy, r.uniform(-40, 40))


def staple(d, x, y, a=0, s=8):
    c, q = math.cos(math.radians(a)) * s, math.sin(math.radians(a)) * s
    d.line(((x - c) * S, (y - q + 1.2) * S, (x + c) * S, (y + q + 1.2) * S), fill="#3D3527", width=2 * S)
    d.line(((x - c) * S, (y - q) * S, (x + c) * S, (y + q) * S), fill="#C9CDD2", width=round(1.8 * S))


def rot(x, y, w, h, a):
    cx, cy, c, s = x + w / 2, y + h / 2, math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(cx + (px - cx) * c - (py - cy) * s, cy + (px - cx) * s + (py - cy) * c) for px, py in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))]


def lay(im, pts, colour, seed, soft=5, folds=True, dust=True):
    """One sheet: a shadow on the wood, uneven paper, folds and toner dust."""
    rng = np.random.default_rng(seed)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0, x1, y1 = max(0, int(min(xs)) - 16), max(0, int(min(ys)) - 12), min(W, int(max(xs)) + 22), min(H, int(max(ys)) + 24)
    w, h = (x1 - x0) * S, (y1 - y0) * S
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).polygon([((a - x0) * S, (b - y0) * S) for a, b in pts], fill=255)
    sh = Image.new("L", (w, h)); ImageDraw.Draw(sh).polygon([((a - x0 + 4) * S, (b - y0 + 6) * S) for a, b in pts], fill=135)
    im.paste("#1D1408", (x0 * S, y0 * S), sh.resize((w // 6, h // 6)).filter(ImageFilter.GaussianBlur(soft / 2)).resize((w, h), Image.BICUBIC))
    a = 1 + noise(rng, w, h, 5, 4) * .07 + noise(rng, w, h, w // 9, h // 9) * .035
    if folds:
        for e, n, ax in ((.5, w, 1), (.5, h, 0)):
            q = np.arange(n) - n * e - rng.uniform(-6, 6)
            line = -.10 * np.exp(-(q / 3.2) ** 2) + .05 * np.exp(-((q - 8) / 6) ** 2) + .022 * np.tanh(q / 260)
            a = a + (line[None, :] if ax else line[:, None])
    col = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float)
    t = np.clip(a[..., None] * col, 0, 255)
    im.paste(Image.fromarray(t.astype("uint8")), (x0 * S, y0 * S), m)
    d, r = ImageDraw.Draw(im), random.Random(seed)
    for _ in range(int((x1 - x0) * (y1 - y0) / 1500) if dust else 0):                             # dust of the photocopier, thicker near the edges
        i = r.randrange(4); u, v = r.random(), r.random() ** 2.6 * .5
        (ax, ay), (bx, by), (cx, cy) = pts[i], pts[(i + 1) % 4], pts[(i + 2) % 4]
        oval(d, ax + (bx - ax) * u + (cx - bx) * v, ay + (by - ay) * u + (cy - by) * v, r.choice((.35, .45, .6, .9)), "#3A3A34")


def tape(im, x, y, w, a, c=(232, 214, 160, 150)):
    t = Image.new("RGBA", im.size[:0] or (int((w + 60) * S), int((w + 60) * S)), (0, 0, 0, 0)); q, n = ImageDraw.Draw(t), t.size[0]
    l, k = w * S, 24 * S
    zig = lambda x0, s: [(x0 + (3 * S if i % 2 else 0) * s, n / 2 - k / 2 + i * k / 8) for i in range(9)]
    q.polygon(zig((n - l) / 2, 1) + zig((n + l) / 2, -1)[::-1], fill=c)
    q.line(((n - l) / 2, n / 2 - k * .2, (n + l) / 2, n / 2 - k * .28), fill=(255, 250, 230, 90), width=3 * S)
    t = t.rotate(-a, Image.BICUBIC)
    im.paste(t, (int(x * S - n / 2), int(y * S - n / 2)), t)


def marker(d, pts, c=RED, w=6, seed=1):
    r = random.Random(seed)
    for k in range(3):
        d.line([((x + r.uniform(-.8, .8) + k * .8) * S, (y + r.uniform(-.8, .8) + k * .5) * S) for x, y in pts], fill=c, width=round((w - k) * S), joint="curve")
    for x, y in (pts[0], pts[-1]):
        oval(d, x, y, w / 2, c)


def ring(d, cx, cy, rx, ry, c=RED, w=5, seed=1):
    marker(d, [(cx + (rx + a * .012) * math.cos(math.radians(a)), cy + (ry + a * .01) * math.sin(math.radians(a))) for a in range(-130, 265, 8)], c, w, seed)


def bike(d, x, y, u, c=INK, w=1.0, spokes=16):
    """A city bicycle seen from the side: x, y = the ground under the back wheel, u = the radius of a wheel."""
    P = lambda a, b: ((x + a * u) * S, (y - b * u) * S)
    L = lambda pts, k: d.line([P(*p) for p in pts], fill=c, width=max(1, round(k * u * w * S)), joint="curve")
    back, front, pedal, seat, head = (0, 1), (3.15, 1), (1.28, .95), (.92, 2.32), (2.62, 2.42)
    for a, b in (back, front):
        for r, k in ((1, .11), (.86, .03)):
            q, z = P(a - r, b + r), P(a + r, b - r); d.ellipse((*q, *z), outline=c, width=max(1, round(k * u * w * S)))
        for i in range(spokes):
            t = i * 2 * math.pi / spokes; L(((a, b), (a + .86 * math.cos(t), b + .86 * math.sin(t))), .014)
        for r in (.09,):
            d.ellipse((*P(a - r, b + r), *P(a + r, b - r)), fill=c)
    L((back, pedal, head), .1); L((pedal, seat), .1); L((back, seat), .07); L((seat, (2.56, 2.24)), .1)
    L((front, (2.74, 2.06), (2.5, 2.86)), .09); L(((.92, 2.3), (.82, 2.66)), .08)
    L(((2.5, 2.86), (2.86, 2.98), (3.04, 2.86), (2.94, 2.66)), .09)
    d.polygon([P(*p) for p in ((.42, 2.78), (.5, 2.66), (.9, 2.62), (1.22, 2.68), (1.22, 2.76), (.8, 2.8))], fill=c)
    d.ellipse((*P(1.28 - .24, .95 + .24), *P(1.28 + .24, .95 - .24)), outline=c, width=max(1, round(.06 * u * w * S)))
    L(((0, .9), (1.28, .72)), .03); L(((0, 1.08), (1.28, 1.18)), .03); L((pedal, (1.5, .46)), .06); L(((1.36, .44), (1.68, .46)), .07)


def photo(im, x, y, w, h, paint, seed, grey=.62):
    """A photocopied photograph: a coarse halftone behind, the thing itself in solid toner, streaks and a dark edge."""
    n = 5.2
    d = ImageDraw.Draw(im); rng = np.random.default_rng(seed); f = noise(rng, 64, 64, 5, 4)
    layer = Image.new("L", (w * S, h * S), 0); q = ImageDraw.Draw(layer)
    for j in range(int(h / n) + 2):
        for i in range(int(w / n * 1.0) + 2):
            a, b = i * n + (n / 2 if j % 2 else 0), j * n
            t = grey * (.35 + .75 * b / h) + f[min(63, int(b / h * 63)) if b < h else 63, min(63, int(a / w * 63)) if a < w else 63] * .55 + (.3 if b > h * .8 else 0)
            r = n * .62 * math.sqrt(max(0, min(1, t)))
            q.ellipse(((a - r) * S, (b - r) * S, (a + r) * S, (b + r) * S), fill=255)
    im.paste("#22221F", (x * S, y * S), layer)
    paint(d)
    d.rectangle((x * S, y * S, (x + w) * S, (y + h) * S), outline=INK, width=4 * S)
    for k in range(3):
        a = x + w * rng.uniform(.05, .95); d.line((a * S, y * S, a * S, (y + h) * S), fill="#55554E", width=1)


def halo(d, x, y, u, c):
    """A light rim, so that the black bicycle stands out from the dots."""
    bike(d, x, y, u, c, 2.7, 0)
    for a in (0, 3.15):
        oval(d, x + a * u, y - u, u * .98, c)


def stamp(d, x, y, text, size, width, c=INK, seed=3):
    """Heavy type from a worn photocopier: small gaps in the toner."""
    f = fit(d, text, HEAVY, size, width); write(d, x, y, text, f, c)
    return d.textlength(text, font=f) / S


def strips(im, d, st, keys, active, colour):
    """The notice with the tear-off strips; the strip of the open page is black."""
    lay(im, rot(40, 626, 1200, 36, 0), colour, 90, folds=False)
    d = ImageDraw.Draw(im); r = random.Random(5)
    for i, ((x, y, w, h), k) in enumerate(zip(st["tab_boxes"], keys)):
        e, on = r.uniform(-3, 3), k == active
        lay(im, [(x - 1, 660), (x + w + 2, 660), (x + w + 1 + e, 709 + (5 if on else r.uniform(-2, 2))), (x - 1 + e, 709 + (5 if on else r.uniform(-2, 2)))], INK if on else colour, 60 + i, 3, False)
    d = ImageDraw.Draw(im)
    write(d, 58, 644, "TAKE ONE", font(HEAVY, 17), INK)
    write(d, 156, 645, "bicycle thefts reported to the police, Toronto, 2014 to September 2026", font(TYPE, 13), INK)
    staple(d, 1210, 640, 12); staple(d, 660 + 380, 641, -8)
    return d


def scene(im, d, st, keys, active, title, data):
    f, c = st["pages"].get(active, {}).get("facts", {}), NEON.get(active, "#F4F03A")
    seed = 11 + keys.index(active)
    plywood(im, seed)
    if active == "missing":
        lay(im, rot(846, 26, 396, 584, 1.6), WHITE, 3, dust=False)
        lay(im, rot(40, 22, 780, 592, -.7), c, 4)
        d = ImageDraw.Draw(im)
        stamp(d, 74, 96, "MISSING", 170, 712)
        photo(im, 78, 184, 704, 270, lambda q: (halo(q, 258, 440, 74, c), bike(q, 258, 440, 74)), 5)
        write(d, 436, 494, "bicycles. That is every theft that", font(TYPE, 18), INK)
        write(d, 436, 518, "was reported in Toronto from 2014", font(TYPE, 18), INK)
        write(d, 436, 542, "to September 2026.", font(TYPE, 18), INK)
        write(d, 436, 580, f["back"], font(PEN, 27), RED)
        tape(im, 60, 36, 96, -38); tape(im, 806, 30, 96, 40); staple(d, 1044, 40, 5); staple(d, 430, 36, -4)
    elif active == "where":
        lay(im, rot(884, 40, 356, 566, 1.1), WHITE, 6, dust=False)
        lay(im, rot(40, 22, 826, 592, .5), c, 7, dust=False)          # no dust under charts: it would look like data or a decimal point
        d = ImageDraw.Draw(im)
        stamp(d, 70, 74, "LAST SEEN HERE", 72, 600)
        write(d, 676, 60, f["a"], font(PEN, 25), RED)
        write(d, 676, 92, f["b"], font(PEN, 19), RED)
        tape(im, 56, 34, 90, -40); tape(im, 852, 36, 90, 42); staple(d, 1062, 56, 3)
    elif active == "when":
        lay(im, rot(38, 60, 360, 540, -1.8), WHITE, 8)
        lay(im, rot(416, 22, 824, 592, .4), c, 9, dust=False)
        d = ImageDraw.Draw(im)
        stamp(d, 70, 134, "JULY", 116, 290)
        for i, t in enumerate(f["lines"]):
            write(d, 72, 206 + i * 25, t, font(TYPE, 17), INK)

        def lock(q):
            chain = "#F4F1E8"
            for i in range(7):                                                     # a cut chain with a padlock
                a, b = 92 + i * 41, 520 + 10 * math.sin(i * 1.3) + (26 if i > 3 else 0)
                for k, z in ((13, chain), (8, INK)):
                    q.line(((a - 14) * S, b * S, (a + 14) * S, (b + 3) * S), fill=z, width=k * S)
                    oval(q, a - 14, b, k / 2, z); oval(q, a + 14, b + 3, k / 2, z)
            for e, z in ((5, chain), (0, INK)):
                q.arc(((182 - e) * S, (352 - e) * S, (258 + e) * S, (450 + e) * S), 176, 330, fill=z, width=(15 + 2 * e) * S)
                q.line((190 * S, 398 * S, 190 * S, 432 * S), fill=z, width=(14 + 2 * e) * S)
                q.rounded_rectangle(((166 - e) * S, (420 - e) * S, (274 + e) * S, (500 + e) * S), radius=10 * S, fill=z)
            oval(q, 220, 452, 9, chain); q.polygon([(a * S, b * S) for a, b in ((216, 454), (224, 454), (228, 480), (212, 480))], fill=chain)
        photo(im, 64, 334, 308, 238, lock, 12)
        tape(im, 220, 66, 100, -4); tape(im, 432, 34, 90, -40); tape(im, 1226, 38, 90, 42)
    elif active == "describe":
        lay(im, rot(962, 62, 280, 548, 1.4), c, 13, dust=False)
        lay(im, rot(38, 30, 440, 578, -1.4), c, 14)
        lay(im, rot(492, 22, 456, 594, .3), WHITE, 15, dust=False)
        d = ImageDraw.Draw(im)
        write(d, 66, 78, "HAVE YOU SEEN A", font(HEAVY, 38), INK)
        stamp(d, 64, 148, "BLACK", 120, 380)
        write(d, 66, 218, "BICYCLE?", font(HEAVY, 52), INK)
        photo(im, 66, 262, 376, 196, lambda q: (halo(q, 146, 444, 52, c), bike(q, 146, 444, 52)), 16)
        for i, t in enumerate(f["lines"]):
            write(d, 68, 492 + i * 25, t, font(TYPE, 17), INK)
        write(d, 68, 582, "that helps a lot...", font(PEN, 25), "#8E0F1C")
        tape(im, 256, 34, 104, 3); tape(im, 506, 32, 84, -42); tape(im, 936, 32, 84, 42); staple(d, 1102, 76, 4)
    elif active == "found":
        lay(im, rot(664, 322, 576, 290, -.5), WHITE, 17, dust=False)
        lay(im, rot(660, 24, 580, 286, .6), WHITE, 18, dust=False)
        lay(im, rot(40, 22, 600, 592, -.6), c, 19)
        d = ImageDraw.Draw(im)
        stamp(d, 72, 76, "FOUND:", 74, 290)
        write(d, 372, 76, f["one"], font(PEN, 40), RED)
        for i in range(100):
            a, b = 74 + (i % 10) * 54, 172 + (i // 10) * 36
            bike(d, a + 8, b, 9.6, INK if i != 46 else RED, 1.5, 0)
        a, b = 74 + 6 * 54, 172 + 4 * 36
        ring(d, a + 23, b - 14, 31, 23, RED, 4)
        write(d, 74, 548, f["sum"], font(TYPE, 17), INK)
        write(d, 74, 574, f["rest"], font(TYPE, 17), INK)
        tape(im, 58, 34, 90, -40); tape(im, 624, 36, 90, 40); staple(d, 950, 40, -3); staple(d, 948, 334, 5)
    else:
        lay(im, rot(40, 18, 1200, 602, -.2), WHITE, 21, dust=False)
        d = ImageDraw.Draw(im)
        stamp(d, 72, 58, "THE WHOLE LIST" if active == "details" else "PLEASE READ", 52, 800)
        tape(im, 58, 30, 90, -40); tape(im, 1222, 30, 90, 40)
    strips(im, d, st, keys, active, c)
