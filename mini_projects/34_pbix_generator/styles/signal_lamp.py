"""An American highway at dusk: the big round railroad warning sign, red lamps, rails that cross the road at an angle, a freight train across the night; charts on sign plates, the pages are mile markers at the roadside."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

INK, CREAM, YEL, RED, GREEN, WHITE = "#17161F", "#FBF1DC", "#FFC629", "#E0312B", "#0B6B4B", "#F6F5EF"
MARKS = [[592 + i * 95, 634, 88, 54] for i in range(7)]
DEMI, HEAVY, COND = "FRADM.TTF,framd.ttf", "FRAHV.TTF,framd.ttf", "FRADMCN.TTF,framd.ttf"
STYLE = dict(tab_boxes=[[x, y + 20, w, 30] for x, y, w, h in MARKS], tab_size=12, body=[70, 92, 1140, 510], font="Bahnschrift", NAVY=INK, TEAL=GREEN, ACCENT=RED, INK=INK, MUTED="#4A4650", BG="#1B1D3A", CARD=WHITE, EDGE="#C9C6BA",
             nav_text="#FFFFFF", nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(WHITE, "#FFD873", "#F0703F"), heat_text="ink", donut_bottom=True, series=[YEL, RED, GREEN, "#2B4C7E", "#E8743B", "#7FA6D9", "#8A6B4F", INK])
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
P = lambda *q: [(a * S, b * S) for a, b in q]


def sky(im, stops):
    """Many colours from top to bottom: [(y, colour), ...]."""
    ys = [y * S for y, _ in stops]; cs = np.array([rgb(c) for _, c in stops]); y = np.arange(H * S)
    col = np.stack([np.interp(y, ys, cs[:, i]) for i in range(3)], 1)[:, None] + np.random.default_rng(1).normal(0, 1.3, (H * S, W * S, 1))
    im.paste(Image.fromarray(np.clip(col, 0, 255).astype("uint8")))


def glow(im, cx, cy, r, colour, a=.8, flat=1.0):
    """Light in the air round a lamp."""
    n = round(r * S); m = round(r * S * flat); yy, xx = np.mgrid[-m:m, -n:n].astype(float)
    q = np.clip(1 - np.hypot(xx / n, yy / m), 0, 1) ** 2.2 * a * 255
    im.paste(Image.new("RGB", (2 * n, 2 * m), colour), (round(cx * S) - n, round(cy * S) - m), Image.fromarray(q.astype("uint8")))


def shadow(im, shape, dx=6, dy=9, blur=12, a=130):
    """shape(draw) draws the outline in white on a mask."""
    m = Image.new("L", im.size); shape(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * a // 255)
    im.paste(Image.new("RGB", im.size, "#07070D"), (dx * S // 2, dy * S // 2), m)


def stars(d, n, bottom, seed=4):
    g = np.random.default_rng(seed)
    for x, y, r in zip(g.uniform(0, W, n), g.uniform(0, 1, n) ** 1.5 * bottom, g.uniform(.4, 1.1, n)):
        oval(d, x, y, r, "#8E92B8")


def hills(d, y, colour, seed, high=26):
    g = np.random.default_rng(seed); a, b, c = g.uniform(0, 6, 3)
    d.polygon(P((0, y + 8), *[(x, y - high * (.45 + .3 * math.sin(x / 190 + a) + .2 * math.sin(x / 83 + b) + .06 * math.sin(x / 21 + c))) for x in range(0, W + 9, 8)], (W, y + 8)), fill=colour)


def ground(im, y, top="#2A2130", bottom="#100E17"):
    a, b = rgb(top), rgb(bottom); n = (H - y) * S; t = np.linspace(0, 1, n)[:, None, None]
    px = a + (b - a) * t + np.random.default_rng(2).normal(0, 3.5, (n, W * S, 1)) * (.4 + t)
    im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")), (0, y * S))


def road(d, vx, vy, left, right):
    """One-point perspective: everything runs to (vx, vy)."""
    at = lambda x, t: (vx + (x - vx) * t, vy + (H + 40 - vy) * t)
    d.polygon(P(at(vx - 4, 0), at(vx + 4, 0), at(right, 1), at(left, 1)), fill="#34313C")
    for e, s in ((left, 1), (right, -1)):
        d.polygon(P((vx, vy), at(e + s * 22, 1), at(e + s * 34, 1)), fill="#D8D2C4")
    m = (left + right) / 2
    for o in (-15, 6):
        d.polygon(P((vx, vy), at(m + o, 1), at(m + o + 10, 1)), fill="#E2A81F")


def track(im, far, near, vx, vy, glint="#F2A36B"):
    """Rails from the left edge (heights far and near at x = 0) to a vanishing point beyond the right edge."""
    d = ImageDraw.Draw(im); y = lambda y0, x: y0 + (vy - y0) * x / vx; mid = near - far
    d.polygon(P((-10, far - 12), (W + 10, y(far - 12, W)), (W + 10, y(near + 20, W)), (-10, near + 20)), fill="#3A333A")
    k = 0; t = 0.0
    while t < .97:                                                     # sleepers, closer and closer
        x = vx * t; s = 1 - t
        if x < W + 60:
            wd, sl = 17 * s, 46 * s
            d.polygon(P((x + sl, y(far - 8, x)), (x + sl + wd, y(far - 8, x)), (x + wd, y(near + 15, x)), (x, y(near + 15, x))), fill="#1E191D" if k % 3 else "#292125")
        t += .021 * s + .0016; k += 1
    for y0, th in ((far, 5), (near, 8)):
        q = lambda o: P((-10, y0 + o), (W + 10, y(y0 + o, W)))
        a, b = q(-th / 2), q(th / 2); f = P((-10, y0 + th * .5), (W + 10, y(y0 + th * .5, W)), (W + 10, y(y0 + th * 1.4, W)), (-10, y0 + th * 1.4))
        d.polygon(f, fill="#0E0C11"); d.polygon([a[0], a[1], b[1], b[0]], fill="#8B8792")
        c = P((-10, y0 - th / 2), (W + 10, y(y0 - th / 2, W))); d.line(c, fill=glint, width=6)


def bolt(d, x, y, r=5):
    oval(d, x + 1, y + 1.5, r, "#4B463F"); oval(d, x, y, r, "#A9A69C"); oval(d, x - r * .2, y - r * .25, r * .62, "#DEDBD0")


def sheen(im, m, x, y, light=.10):
    """A soft light from the upper left over a painted plate; m = mask of the plate."""
    w, h = m.size; b = im.crop((x, y, x + w, y + h)); a = np.asarray(b, float); yy, xx = np.mgrid[0:h, 0:w]
    k = 1 + light * (1 - 2 * (xx / w * .45 + yy / h * .55)) + np.random.default_rng(3).normal(0, .008, (h, w))
    im.paste(Image.fromarray(np.clip(a * k[..., None], 0, 255).astype("uint8")), (x, y), m)


def plate(im, x, y, w, h, fill=WHITE, line=INK, r=16, posts=(), edge=4, inset=6, bolts=True):
    """A flat road sign with its border line; posts = x of the posts, down to the ground."""
    d = ImageDraw.Draw(im)
    for p in posts:
        box(d, p - 5, y + 10, 10, H, "#5E5B60"); box(d, p - 5, y + 10, 3.5, H, "#8E8B8C")
    shadow(im, lambda q: box(q, x, y, w, h, 255, r)); d = ImageDraw.Draw(im)
    box(d, x, y, w, h, fill, r); box(d, x + inset, y + inset, w - 2 * inset, h - 2 * inset, None, max(2, r - inset * .6), line, edge)
    m = Image.new("L", (round(w * S), round(h * S))); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=255)
    sheen(im, m, round(x * S), round(y * S)); d = ImageDraw.Draw(im)
    if bolts:
        for p in (posts or (x + w / 2,)):
            bolt(d, p, y + inset + edge + 7, 3.6); bolt(d, p, y + h - inset - edge - 7, 3.6)


def warning(im, cx, cy, r):
    """The round yellow sign before every American crossing: a black cross and two letters R."""
    d = ImageDraw.Draw(im); box(d, cx - 11, cy, 22, H, "#5E5B60"); box(d, cx - 11, cy, 8, H, "#928F8F")
    shadow(im, lambda q: oval(q, cx, cy, r, 255), 10, 16, 26, 170); d = ImageDraw.Draw(im)
    oval(d, cx, cy, r, YEL); oval(d, cx, cy, r * .965, INK); oval(d, cx, cy, r * .905, YEL)
    a, e, t = math.pi / 4, r * .93, r * .098
    for s in (1, -1):
        ux, uy = math.cos(a), s * math.sin(a); nx, ny = -uy, ux
        d.polygon(P((cx - ux * e + nx * t, cy - uy * e + ny * t), (cx + ux * e + nx * t, cy + uy * e + ny * t), (cx + ux * e - nx * t, cy + uy * e - ny * t), (cx - ux * e - nx * t, cy - uy * e - ny * t)), fill=INK)
    for s in (-1, 1):
        write(d, cx + s * r * .575, cy, "R", font(HEAVY, r * .60), INK, "mm")
    m = Image.new("L", (round(2 * r * S),) * 2); ImageDraw.Draw(m).ellipse((0, 0, 2 * r * S - 1, 2 * r * S - 1), fill=255)
    x, y = round((cx - r) * S), round((cy - r) * S); q = (max(0, -x), max(0, -y)); m = m.crop((q[0], q[1], *m.size)); sheen(im, m, max(0, x), max(0, y), .17)
    d = ImageDraw.Draw(im); bolt(d, cx, cy - r * .80, 8); bolt(d, cx, cy + r * .80, 8)


def lamp(im, cx, cy, r, on=True):
    """One round signal lamp on its black disc."""
    d = ImageDraw.Draw(im); oval(d, cx, cy, r * 1.75, "#0C0B10"); oval(d, cx, cy, r * 1.66, "#1C1A22")
    if on:
        glow(im, cx, cy, r * 5.2, "#FF3A22", .62); d = ImageDraw.Draw(im)
    oval(d, cx, cy, r, "#FF2E1F" if on else "#5A1512"); oval(d, cx, cy, r * .72, "#FF6A4A" if on else "#701C17"); oval(d, cx - r * .1, cy - r * .1, r * .36, "#FFD9C4" if on else "#8A2A22")
    d.arc(((cx - r * 1.22) * S, (cy - r * 1.22) * S, (cx + r * 1.22) * S, (cy + r * 1.22) * S), 195, 345, fill="#050507", width=round(r * .3 * S))


def gate(im, x1, y1, x2, y2, t1, t2, n=13):
    """The arm of the barrier with red and white stripes, thinner to its end, with small lamps."""
    d = ImageDraw.Draw(im); L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L; nx, ny = -uy, ux
    at = lambda t, s: (x1 + ux * L * t + nx * s * (t1 + (t2 - t1) * t) / 2, y1 + uy * L * t + ny * s * (t1 + (t2 - t1) * t) / 2)
    shadow(im, lambda q: q.polygon(P(at(0, -1), at(1, -1), at(1, 1), at(0, 1)), fill=255), 4, 14, 14, 110); d = ImageDraw.Draw(im)
    for i in range(n):
        a, b = i / n, (i + 1) / n; k = .5 * t1 / L
        d.polygon(P(at(max(0, a + (k if i else 0)), -1), at(min(1, b + (k if i < n - 1 else 0)), -1), at(b - (k if i < n - 1 else 0), 1), at(a - (k if i else 0), 1)), fill=RED if i % 2 else "#FFFFFF")
    d.line(P(at(0, -1), at(1, -1)), fill="#FFFFFF", width=3); d.line(P(at(0, 1), at(1, 1)), fill="#7C1712", width=5)
    for t in (.24, .60, .97):
        a, b = at(t, -1); oval(d, a, b - 7, 8.5, "#141219"); glow(im, a, b - 8, 42, "#FF3A22", .55); d = ImageDraw.Draw(im); oval(d, a, b - 8, 6, "#FF3A26"); oval(d, a - 1, b - 9, 2.6, "#FFD9C4")


def car(im, x, y, w, h, paint, panel):
    """A box car from the side: steel ribs, a smooth panel for the chart, wheels below."""
    d = ImageDraw.Draw(im); c = rgb(paint); dark = tuple(int(v * .55) for v in c); lite = tuple(int(min(255, v * 1.22)) for v in c)
    for bx in (x + 92, x + w - 92):                                      # the bogies
        box(d, bx - 62, y + h + 9, 124, 15, "#17141A", 5)
        for s in (-37, 37):
            oval(d, bx + s, y + h + 24, 21, "#0B0A0E"); oval(d, bx + s, y + h + 24, 18.5, "#3A363C"); oval(d, bx + s, y + h + 24, 13, "#1F1C22"); oval(d, bx + s, y + h + 24, 4.5, "#6B656A")
    box(d, x - 16, y + h - 4, w + 32, 9, "#0F0D12"); box(d, x + 20, y + h, w - 40, 11, "#1B181E")
    box(d, x, y, w, h, tuple(int(v) for v in c), 3)
    i = x + 10
    while i < x + w - 8:
        box(d, i, y + 12, 3.2, h - 24, lite); box(d, i + 3.2, y + 12, 3.4, h - 24, dark); i += 21
    box(d, x, y, w, 10, dark); box(d, x, y + 1.5, w, 3, lite); box(d, x, y + h - 11, w, 11, dark)
    a, b, q, r = panel; box(d, a - 3, b - 3, q + 6, r + 6, dark); box(d, a, b, q, r, tuple(int(v) for v in c))
    for e in (x + 4, x + w - 16):                                        # ladders
        box(d, e, y + 16, 2, h - 30, lite); box(d, e + 10, y + 16, 2, h - 30, lite)
        for j in range(int((h - 40) / 20)):
            box(d, e, y + 26 + j * 20, 12, 2.4, lite)


def markers(im, keys, active):
    """Mile markers: small green plates on posts."""
    d = ImageDraw.Draw(im)
    for i, ((x, y, w, h), k) in enumerate(zip(MARKS, keys)):
        on = k == active; c = INK if on else "#FFFFFF"
        box(d, x + w / 2 - 4, y + 8, 8, H - y, "#6D6A6C"); box(d, x + w / 2 - 4, y + 8, 3, H - y, "#A09D9B")
        box(d, x + 2, y + 3, w, h, "#08080D", 6); box(d, x, y, w, h, YEL if on else GREEN, 6); box(d, x + 2.5, y + 2.5, w - 5, h - 5, None, 4, c, 1.3)
        write(d, x + w / 2, y + 14, f"MILE {i + 1}", font(DEMI, 10.5), c, "mm")


def scene(im, d, st, keys, active, title, data):
    if active == "crossing":
        sky(im, [(0, "#0F1430"), (250, "#262650"), (410, "#452C60"), (466, "#7E3A5C"), (497, "#F39A52"), (720, "#F39A52")]); d = ImageDraw.Draw(im); stars(d, 120, 300)
        glow(im, 640, 496, 420, "#FFD98A", .6, .12); d = ImageDraw.Draw(im); hills(d, 498, "#241C31", 3)
        ground(im, 496); d = ImageDraw.Draw(im); road(d, 640, 494, 40, 830); track(im, 634, 704, 1700, 478)
        d = ImageDraw.Draw(im); box(d, 1262, 14, 9, 540, "#4B4850"); box(d, 1262, 14, 3, 540, "#85818A")      # signal on an arm over the road
        box(d, 1080, 20, 190, 8, "#4B4850"); box(d, 1080, 20, 190, 2.5, "#85818A")
        for x in (1118, 1204):
            box(d, x - 3, 24, 6, 40, "#4B4850")
        lamp(im, 1118, 84, 23); lamp(im, 1204, 84, 23, False)
        warning(im, 268, 318, 292); d = ImageDraw.Draw(im)
        write(d, 588, 78, "251,926", fit(d, "251,926", HEAVY, 124, 440), YEL)
        write(d, 592, 150, "accidents in all where road meets rail,", font(DEMI, 23), CREAM); write(d, 592, 178, "January 1975 to September 2026", font(DEMI, 23), CREAM)
    elif active == "map":
        sky(im, [(0, "#070A1C"), (420, "#101637"), (590, "#2A2350"), (622, "#7A3B5C"), (720, "#7A3B5C")]); d = ImageDraw.Draw(im)
        hills(d, 624, "#120F1E", 8, 18); ground(im, 622, "#17131F", "#0B0A11"); d = ImageDraw.Draw(im); road(d, 470, 620, 60, 620)
        plate(im, 22, 24, 318, 344, GREEN, "#FFFFFF", 18, (72, 290), 3.5); plate(im, 22, 384, 318, 220, GREEN, "#FFFFFF", 18, (72, 290), 3.5); d = ImageDraw.Draw(im)
        write(d, 181, 66, "TEXAS", font(HEAVY, 46), "#FFFFFF", "mm"); write(d, 181, 100, "has the most accidents", font(DEMI, 19), "#FFFFFF", "mm")
        write(d, 181, 420, "ARIZONA", font(HEAVY, 30), "#FFFFFF", "mm"); write(d, 181, 445, "has the most per crossing", font(DEMI, 17), "#FFFFFF", "mm")
    elif active == "speed":
        sky(im, [(0, "#E9743A"), (300, "#F39A4B"), (600, "#FBD283"), (720, "#FBD283")]); d = ImageDraw.Draw(im); glow(im, 210, 606, 330, "#FFF6D0", .9); d = ImageDraw.Draw(im)
        hills(d, 612, "#8C3E34", 12, 24); ground(im, 610, "#3A2229", "#160F17"); track(im, 648, 700, 2300, 600, "#FFC98A"); d = ImageDraw.Draw(im)
        plate(im, 40, 28, 330, 340, WHITE, INK, 20, (205,), 6, 8); plate(im, 40, 384, 330, 222, YEL, INK, 18, (205,), 4, 7, False); d = ImageDraw.Draw(im)
        write(d, 205, 78, "TRAIN SPEED", fit(d, "TRAIN SPEED", DEMI, 46, 276), INK, "mm"); write(d, 205, 178, "70+", font(HEAVY, 158), INK, "mm")
        write(d, 205, 270, "miles an hour: 38 killed", font(DEMI, 21), INK, "mm"); write(d, 205, 295, "per 100 accidents in all.", font(DEMI, 21), INK, "mm"); write(d, 205, 324, "Under 10: fewer than 2.", font(DEMI, 21), "#B3201B", "mm")
    elif active == "night":
        sky(im, [(0, "#05060F"), (300, "#0D1128"), (720, "#1A1A33")]); d = ImageDraw.Draw(im); stars(d, 170, 130, 9)
        write(d, 40, 40, "35 in 100 accidents happened in the dark.", fit(d, "35 in 100 accidents happened in the dark.", HEAVY, 44, 1000), CREAM)
        write(d, 41, 80, "Shares of all accidents, January 1975 to September 2026", font(DEMI, 18), "#C9C6DA")
        ground(im, 586, "#26232B", "#0F0E14"); d = ImageDraw.Draw(im); road(d, 640, 380, -260, 1540)
        for y, c in ((586, "#2B262B"), (612, "#1C181D")):
            box(d, 0, y, W, 22, c)
        car(im, -330, 118, 300, 440, "#33485E", (-300, 150, 10, 10))
        car(im, 24, 112, 756, 446, "#54231D", (52, 134, 700, 402)); car(im, 812, 112, 520, 446, "#D9C79B", (840, 134, 440, 402)); d = ImageDraw.Draw(im)
        box(d, 0, 602, W, 5, "#A7A3A6"); box(d, 0, 607, W, 5, "#3B363B")
        for x in (240, 1010):                                             # the headlights of a car that waits
            glow(im, x, 640, 380, "#FFE9A8", .26, .20)
        d = ImageDraw.Draw(im)
        write(d, 1056, 188, "1 in 3", fit(d, "1 in 3", HEAVY, 110, 400), "#8E1F17", "mm")
        write(d, 1056, 252, "of the accidents in the dark:", font(DEMI, 21), INK, "mm"); write(d, 1056, 278, "the road user ran into the train", font(DEMI, 21), INK, "mm")
    elif active == "gates":
        im.paste(Image.new("RGB", im.size, YEL)); d = ImageDraw.Draw(im)
        for a, b in (((-60, 40), (1340, 640)), ((-60, 640), (1340, 40))):       # the cross of the sign, only a shade
            d.line(P(a, b), fill="#FFD04D", width=130 * S)
        m = Image.new("L", im.size, 255); sheen(im, m, 0, 0, .07); d = ImageDraw.Draw(im)
        box(d, 14, 14, W - 28, 604, None, 34, INK, 9); ground(im, 632, "#2A2130", "#100E17"); d = ImageDraw.Draw(im)
        for x in (40, 1240):
            bolt(d, x, 40, 6); bolt(d, x, 592, 6)
        write(d, 66, 72, "Half of today's accidents happen at a gate", fit(d, "Half of today's accidents happen at a gate", HEAVY, 62, 1130), INK)
        write(d, 68, 122, "Gates were the main warning at 11 in 100 accidents of 1975 to 1984, and at 49 in 100 since 2015.", fit(d, "Gates were the main warning at 11 in 100 accidents of 1975 to 1984, and at 49 in 100 since 2015.", DEMI, 23, 1120), INK)
        gate(im, 1262, 176, 60, 198, 30, 18)
        d = ImageDraw.Draw(im); box(d, 1222, 150, 58, 56, "#26232B", 6); box(d, 1228, 156, 46, 44, "#6D6A6C", 5); bolt(d, 1251, 178, 9)
    else:
        sky(im, [(0, "#0F1430"), (300, "#33295A"), (500, "#A2475C"), (612, "#F39A52"), (720, "#F39A52")]); d = ImageDraw.Draw(im); stars(d, 90, 200, 6)
        hills(d, 616, "#241C31", 5); ground(im, 614); d = ImageDraw.Draw(im); road(d, 330, 612, 0, 560)
        x, y, w, h = st["body"]; plate(im, x - 22, y - 16, w + 44, h + 32, WHITE, INK, 20, (190, 1090), 4, 7, False); d = ImageDraw.Draw(im)
        write(d, 50, 42, {"details": "The numbers behind the signs"}.get(active, "How the accidents were counted"), font(HEAVY, 38), CREAM)
    markers(im, keys, active)
