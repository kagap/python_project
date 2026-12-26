"""An embroidered wall hanging: wool on linen, small people point at a comet with seven tails, captions in uneven stitched capitals; one long tail runs through all pages and the pages are shields on the lower border."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, font, write

LINEN, PANEL, INK = "#E7DBBF", "#F0E7D1", "#33271D"
MADDER, WOAD, NAVY, GOLD, GREEN, ROSE, TEAL, BROWN, BUFF, SKIN = "#A3352A", "#2F567C", "#22384F", "#C8922B", "#66793A", "#B9637A", "#4B8E8E", "#7B5231", "#D9BC85", "#E2BC94"
FAM = {"1 Kreutz sungrazers": MADDER, "2 Meyer group": GOLD, "3 Marsden and Kracht": ROSE, "4 Jupiter family": WOAD, "5 Halley type": GREEN, "6 Long journeys": TEAL, "7 Other short orbits": BROWN}
SX = [94 + i * 182 for i in range(7)]                     # the middles of the seven shields
STYLE = dict(tab_boxes=[[x - 56, 651, 112, 28] for x in SX], tab_size=12, body=[48, 112, 1184, 496], font="Trebuchet MS", NAVY=NAVY, TEAL=TEAL, ACCENT=MADDER, INK=INK, MUTED="#46382B", BG=LINEN, CARD=PANEL, EDGE=BUFF,
             nav_text="#FFFFFF", nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(PANEL, "#EBCF97", "#DDA94A"), heat_text="ink", donut_bottom=True, series=list(FAM.values()))

# capitals as single lines on a grid of 0 to 9 ("xy"); ~ = a round line
GLYPH = {"A": (8, "09 40 89", "26 66"), "B": (6, "00 09", "~00 40 52 34 04", "~04 44 66 48 09"), "C": (7, "~71 50 20 02 05 17 39 59 78"), "D": (7, "00 09", "~00 30 62 75 67 39 09"), "E": (5, "50 00 09 59", "04 44"), "F": (5, "50 00 09", "04 44"),
         "G": (7, "~71 50 20 02 05 17 39 59 78", "45 75 79"), "H": (7, "00 09", "70 79", "04 74"), "I": (0, "00 09"), "J": (4, "~40 46 38 19 07"), "K": (6, "00 09", "60 04 69"), "L": (5, "00 09 59"), "M": (8, "09 00 46 80 89"), "N": (7, "09 00 79 70"),
         "O": (8, "~40 11 04 17 49 77 84 71 40"), "P": (6, "00 09", "~00 40 62 44 05"), "Q": (8, "~40 11 04 17 49 77 84 71 40", "56 89"), "R": (6, "00 09", "~00 40 62 44 05", "25 69"), "S": (6, "~61 40 11 03 34 55 67 48 19 07"), "T": (6, "00 60", "30 39"),
         "U": (7, "~00 06 18 39 58 76 70"), "V": (8, "00 49 80"), "W": (9, "00 29 42 69 90"), "X": (7, "00 79", "70 09"), "Y": (7, "00 34 70", "34 39"), "Z": (6, "00 60 09 69"),
         "0": (6, "~30 11 04 17 39 57 64 51 30"), "1": (2, "02 20 29"), "2": (6, "~02 10 30 51 43 26 09", "09 69"), "3": (6, "~01 20 40 52 34 14", "~14 44 66 48 19 07"), "4": (6, "49 40 06 66"), "5": (6, "50 00 04", "~04 33 54 66 48 19 07"),
         "6": (6, "~50 21 05 17 39 58 56 35 15 06"), "7": (6, "00 60 29"), "8": (6, "~30 11 12 34 57 48 39 18 07 34 52 41 30"), "9": (6, "~19 48 64 52 30 11 13 34 54 63"), ",": (1, "18 09"), ":": (0, "02 03", "07 08"), " ": (4,)}


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def shade(c, k):
    return tuple(int(min(255, max(0, v * k))) for v in rgb(c))


def smooth(p, n=8):
    """A round line through the points (Catmull and Rom)."""
    p, out = [p[0], *p, p[-1]], []
    for a, b, c, e in zip(p, p[1:], p[2:], p[3:]):
        for t in (i / n for i in range(n)):
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out + [p[-1]]


def linen(im, seed):
    """The ground: threads over and under, some thicker, a few old folds."""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    a = .012 * np.sin(x * 2 * np.pi / 7) * np.sign(np.sin(y * 2 * np.pi / 14)) + .012 * np.sin(y * 2 * np.pi / 7)
    a += np.repeat(r.normal(0, .010, (H * S // 4 + 1, 1)), 4, 0)[:H * S].astype(np.float32) + np.repeat(r.normal(0, .010, (1, W * S // 4 + 1)), 4, 1)[:, :W * S].astype(np.float32)
    big = Image.fromarray((r.random((7, 12)) * 255).astype(np.uint8)).resize((W * S, H * S), Image.BICUBIC)
    a += (np.asarray(big, np.float32) / 255 - .5) * .07
    im.paste(Image.fromarray((rgb(LINEN)[None, None] * (1 + a[..., None])).clip(0, 255).astype(np.uint8)))


def laid(im, pts, color, angle=0, seed=1, thread=2.3, couch=15, deep=1.0):
    """Fill a shape with wool: long threads side by side, held down by cross threads."""
    p = [(x * S, y * S) for x, y in pts]
    x0, y0 = max(0, int(min(q[0] for q in p))), max(0, int(min(q[1] for q in p)))
    x1, y1 = min(W * S, int(max(q[0] for q in p)) + 2), min(H * S, int(max(q[1] for q in p)) + 2)
    if x1 <= x0 or y1 <= y0:
        return
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in p], fill=255)
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32) / S
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    along, across = x * c + y * s, -x * s + y * c + .5 * np.sin((x + y) / 9)
    n = np.floor(across / thread).astype(int)
    r = np.random.default_rng(seed)
    tone, phase = r.normal(0, .05, 997), r.random(997) * 40
    k = 1 + deep * (-.20 + .30 * np.sin(np.pi * (across / thread - n)) + tone[n % 997])
    k -= deep * .22 * (((along + phase[n % 997]) % 38) < .8)
    if couch:
        k += deep * (.13 * ((along % couch) < 1.5) - .20 * (((along - 1.5) % couch) < .7))
    im.paste(Image.fromarray((rgb(color)[None, None] * k[..., None]).clip(0, 255).astype(np.uint8)), (x0, y0), m)


def stem(d, pts, color, w=2.4, step=6.5, close=False, wob=0.0, rnd=None):
    """An outline in stem stitch: short threads that overlap like a rope."""
    pts = list(pts) + ([pts[0]] if close else [])
    q, left = [pts[0]], step
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        at = left
        while at <= L:
            q.append((a[0] + (b[0] - a[0]) * at / L, a[1] + (b[1] - a[1]) * at / L)); at += step
        left = at - L
    if math.dist(q[-1], pts[-1]) > .8:
        q.append(pts[-1])
    rnd = rnd or random.Random(3)
    dark, lite = shade(color, .62), shade(color, 1.28)
    cuts = []
    for a, b in zip(q, q[1:]):
        L = math.dist(a, b) or 1
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        o, j = w * .24, rnd.uniform(-wob, wob)
        cuts.append(((a[0] - ux * 1.4 - uy * (o + j), a[1] - uy * 1.4 + ux * (o + j)), (b[0] + ux * 1.4 + uy * (o - j), b[1] + uy * 1.4 - ux * (o - j))))
    for a, b in cuts:
        for ww, col, off in ((w, dark, .35), (w * .8, shade(color, 1), 0), (w * .22, lite, -w * .14)):
            A, B, R = ((a[0] + off) * S, (a[1] + off) * S), ((b[0] + off) * S, (b[1] + off) * S), ww * S / 2
            d.line([A, B], fill=col, width=max(1, round(ww * S)))
            if ww > w * .5:
                for X, Y in (A, B):
                    d.ellipse((X - R, Y - R, X + R, Y + R), fill=col)


def patch(im, d, pts, color, angle=0, line=INK, w=1.8, **k):
    laid(im, pts, color, angle, **k)
    if line:
        stem(d, pts, line, w, 5, close=True)


def ring(cx, cy, r, n=40, ry=None, a=0, b=360):
    return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + (ry or r) * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + (b - a < 360))]


def letters(d, x, y, text, size, color, w=None, colors=None, seed=4):
    """Stitched capitals with the top at y; returns the right end. colors = one wool for each word."""
    u, r, word = size / 9, random.Random(seed + len(text)), 0
    for ch in text.upper():
        g = GLYPH[ch]
        word += ch == " "
        dy, lean, k = r.uniform(-.035, .035) * size, r.uniform(-.035, .035), r.uniform(.97, 1.04)
        for s in g[1:]:
            p = [(int(q[0]), int(q[1])) for q in s.lstrip("~").split()]
            p = smooth(p) if s[0] == "~" else p
            p = [(x + a * u * .9 + (9 - b) * u * lean, y + dy + size - (9 - b) * u * k) for a, b in p]
            stem(d, p, colors[word % len(colors)] if colors else color, w or size * .105, max(4, size * .15), wob=.25, rnd=r)
        x += (g[0] * .9 + 2.9) * u
    return x


def width(text, size):
    return sum((GLYPH[c][0] * .9 + 2.9) * size / 9 for c in text.upper())


def person(im, d, x, y, h, tunic, legs, flip=1, pose="point", hair=BROWN, cloak=None, seed=1):
    """One small person of height h that stands on y; flip = 1 looks to the right."""
    P = lambda *q: [(x + flip * a * h, y - b * h) for a, b in q]
    for a, b in ((-.07, -.10), (.06, .10)):
        patch(im, d, P((a - .035, .36), (a + .045, .36), (b + .03, .03), (b + .11, .0), (b - .035, .0)), legs, 80, w=1.3, seed=seed)
    if cloak:
        patch(im, d, P((-.06, .80), (-.17, .62), (-.25, .24), (-.10, .28), (.02, .78)), cloak, 70, w=1.4, seed=seed + 1)
    patch(im, d, P((-.09, .80), (.09, .80), (.12, .56), (.20, .30), (.06, .27), (-.07, .29), (-.19, .31), (-.11, .56)), tunic, 90, w=1.5, seed=seed + 2)
    stem(d, P((-.12, .54), (.0, .52), (.12, .54)), GOLD, 1.8, 4)
    arms = dict(point=[((.05, .77), (.24, .86), (.40, 1.0)), ((-.06, .74), (-.17, .60), (-.03, .56))], both=[((.05, .77), (.25, .84), (.38, 1.02)), ((-.04, .77), (.18, .90), (.27, 1.06))], shade=[((.05, .77), (.23, .80), (.11, .93)), ((-.07, .74), (-.20, .62), (-.12, .50))])[pose]
    for arm in arms:
        a, b, c = P(*arm)
        stem(d, [a, b, c], INK, h * .085, 4)
        stem(d, [a, b, c], tunic, h * .062, 4)
        d.ellipse([v * S for v in (c[0] - h * .032, c[1] - h * .032, c[0] + h * .032, c[1] + h * .032)], fill=SKIN, outline=INK, width=S)
    stem(d, [P((*a[-1],))[0] for a in arms[:1]] + P((arms[0][-1][0] + .07, arms[0][-1][1] + .06)), INK, 1.4, 4)
    hx, hy = P((.015, .895))[0]
    patch(im, d, ring(hx, hy, h * .075, 18, h * .09), SKIN, 90, w=1.3, couch=0, deep=.45, seed=seed)
    patch(im, d, [(hx - flip * h * .085, hy + h * .05), *[(hx + flip * h * a, hy - h * b) for a, b in ((-.095, .03), (-.06, .095), (.02, .115), (.075, .07), (.0, .05), (-.035, .0))]], hair, 20, w=1.1, couch=0, seed=seed)
    d.ellipse([v * S for v in (hx + flip * h * .035 - 1, hy - 2, hx + flip * h * .035 + 1, hy)], fill=INK)


def bird(im, d, x, y, k, c1, c2, flip=1):
    P = lambda *q: [(x + flip * a * k, y + b * k) for a, b in q]
    patch(im, d, smooth(P((-22, 6), (-8, -3), (4, -9), (9, -17), (17, -15), (14, -6), (10, 5), (-4, 9), (-22, 6)), 4), c1, 15, w=1.3)
    patch(im, d, P((-12, 1), (4, -5), (6, 3), (-6, 7), (-20, 14)), c2, 35, w=1.1, couch=0)
    stem(d, P((17, -14), (24, -11)), GOLD, 1.8, 3); stem(d, P((-2, 9), (-3, 17), (2, 17)), INK, 1.2, 3); stem(d, P((4, 8), (4, 17), (9, 17)), INK, 1.2, 3)
    d.ellipse([v * S for v in (*P((12, -12))[0], P((12, -12))[0][0] + 1.6, P((12, -12))[0][1] + 1.6)], fill=INK)


def beast(im, d, x, y, k, c, flip=1):
    """A small hound with a curled tail."""
    P = lambda *q: [(x + flip * a * k, y + b * k) for a, b in q]
    patch(im, d, P((-18, -2), (-8, -6), (8, -5), (13, -14), (18, -19), (20, -13), (29, -10), (27, -6), (19, -5), (15, 3), (17, 17), (12, 17), (9, 6), (-6, 5), (-9, 17), (-14, 17), (-13, 6), (-18, 3)), c, 0, w=1.3)
    stem(d, smooth(P((-18, -1), (-25, -6), (-24, -15), (-17, -14)), 5), c, 2.6, 3)
    d.ellipse([v * S for v in (*P((21, -12))[0], P((21, -12))[0][0] + 1.6, P((21, -12))[0][1] + 1.6)], fill=INK)


def ship(im, d, x, y, k, sail, hull, flip=1):
    P = lambda *q: [(x + flip * a * k, y + b * k) for a, b in q]
    stem(d, P((0, 14), (0, -52)), BROWN, 3, 5)
    s = P((-28, -46), (30, -46), (38, -28), (34, -6), (-22, -6), (-16, -26))
    patch(im, d, s, sail, 90, w=1.6)
    for a in (-10, 10):
        patch(im, d, P((a - 5, -46), (a + 5, -46), (a + 13, -27), (a + 9, -6), (a - 1, -6), (a + 3, -27)), BUFF, 90, w=1.1)
    h = P((-62, -10), (-52, 8), (-30, 14), (34, 14), (54, 6), (64, -18), (68, -4), (56, 24), (34, 32), (-34, 32), (-56, 22))
    patch(im, d, h, hull, 0, w=1.8)
    stem(d, smooth(P((-52, 14), (-30, 22), (34, 22), (56, 12)), 6), GOLD, 2.2, 4)
    stem(d, smooth(P((64, -18), (70, -28), (62, -33), (59, -26)), 5), hull, 3, 3)


# ---- the long tail: middle and half width on every page ----
PATH = [None, [(0, 84), (300, 78), (460, 96), (1280, 84)], [(0, 84), (330, 72), (640, 88), (830, 110), (1010, 420), (1280, 588)], [(0, 588), (420, 604), (800, 590), (1280, 588)], [(0, 588), (180, 560), (600, 330), (900, 120), (1190, 62)]]
WOOLS = [MADDER, GOLD, WOAD, BUFF, TEAL, ROSE, GREEN]


def middle(i, x):
    if i == 0:
        return 84 + 170 * math.exp(-max(0, x - 170) / 105)
    p = PATH[i]
    for (a, b), (c, e) in zip(p, p[1:]):
        if x <= c:
            t = (x - a) / (c - a)
            return b + (e - b) * t * t * (3 - 2 * t)
    return p[-1][1]


def tail(im, d, i):
    a, b = (180, 1284) if i == 0 else (-4, 1284 if i < 4 else 1200)
    xs, n = list(range(a, b + 1, 12)), len(WOOLS)
    if xs[-1] < b:
        xs.append(b)
    def edge(j, x):
        hw = 22 + 4 * (i + x / W) if i < 4 else 38
        near = min(1, .3 + (x - 170) / 420) if i == 0 else 1
        fray = max(0, (x - 880) / 320) if i == 4 else 0
        wave = 2.6 * math.sin((x + i * W) / 95 + j * .8)
        return middle(i, x) + (2 * j / n - 1) * hw * (near + fray * .15) + wave
    for j, c in enumerate(WOOLS):
        stop = [x for x in xs if i < 4 or x < 930 + (j * 97) % 230]
        up, lo = [(x, edge(j, x)) for x in stop], [(x, edge(j + 1, x)) for x in stop]
        laid(im, up + lo[::-1], c, 0, seed=j + 1, couch=19)
        stem(d, up, INK, 1.5, 6)
        if j == n - 1 or i == 4:
            stem(d, lo, INK, 1.5, 6)
        if i == 4:                                        # the wool ends in loose threads
            r = random.Random(j)
            for _ in range(5):
                x, y = stop[-1], r.uniform(up[-1][1], lo[-1][1])
                stem(d, smooth([(x - 6, y), (x + r.uniform(18, 34), y + r.uniform(-7, 7)), (x + r.uniform(44, 86), y + r.uniform(-15, 15))], 6), c, 1.6, 5)


def borders(im, d, st, active, keys):
    for y in (31, 634):
        stem(d, [(0, y), (W, y)], NAVY, 3, 8); stem(d, [(0, y + (-5 if y < 99 else 5)), (W, y + (-5 if y < 99 else 5))], MADDER, 2, 7)
    for i in range(33):                                   # slanting bars above
        x = i * 40 - 10
        stem(d, [(x, 25), (x + 14, 0)], WOOLS[i % 3], 3, 6)
        if i % 2:
            stem(d, smooth([(x + 18, 20), (x + 25, 8), (x + 33, 8), (x + 34, 18), (x + 26, 19)], 4), GREEN, 1.8, 4)
    for i in range(6):
        x = (SX[i] + SX[i + 1]) / 2
        if i % 3 == 0:
            bird(im, d, x, 686, 1.15, [TEAL, GOLD][i // 3], MADDER)
        elif i % 3 == 1:
            beast(im, d, x, 688, 1.0, [BROWN, GOLD][i // 3])
        else:
            bird(im, d, x, 686, 1.15, ROSE, WOAD, -1)
    for i, x in enumerate(SX):
        on = keys[i] == active
        c, t = (GOLD if on else [WOAD, MADDER][i % 2]), 642
        body = [(x - 60, t), (x + 60, t), (x + 60, t + 34)] + smooth([(x + 60, t + 34), (x + 44, t + 58), (x, t + 76), (x - 44, t + 58), (x - 60, t + 34)], 6)
        laid(im, body, c if on else shade_hex(c, .86), 0, couch=0, deep=.45, seed=i)
        stem(d, body, MADDER if on else INK, 3.6 if on else 2.4, 6, close=True)
        for q in (-13, 0, 13) if on else (0,):
            d.ellipse([v * S for v in (x + q - 4, t + 47, x + q + 4, t + 55)], fill=MADDER if on else BUFF, outline=INK, width=S)


def shade_hex(c, k):
    return "#%02X%02X%02X" % shade(c, k)


def panel(im, d, x, y, w, h, line=WOAD):
    """A calm piece of plain linen, sewn on."""
    laid(im, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], PANEL, 0, couch=0, deep=.05)
    stem(d, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], line, 3, 7, close=True)
    r = random.Random(5)
    for i in range(int((w + h) / 14)):                    # small running stitches inside the edge
        for a, b, hor in ((x + 9 + i * 28, y + 7, 1), (x + 9 + i * 28, y + h - 7, 1), (x + 7, y + 9 + i * 28, 0), (x + w - 7, y + 9 + i * 28, 0)):
            if (hor and a < x + w - 16) or (not hor and b < y + h - 16):
                stem(d, [(a, b), (a + 9 * hor, b + 9 * (1 - hor))], BUFF, 1.6, 12, rnd=r)


def star(im, d, cx, cy, r):
    """The head of the comet: rays of wool round a gold disc."""
    for i in range(16):
        a, rr = 360 * i / 16, r * (1.0 if i % 2 else 1.22)
        p = [(cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)))] + [(cx + r * .60 * math.cos(math.radians(a + q)), cy + r * .60 * math.sin(math.radians(a + q))) for q in (11, -11)]
        patch(im, d, p, [GOLD, MADDER][i % 2], a, w=1.8, couch=0, seed=i)
    patch(im, d, ring(cx, cy, r * .66), MADDER, 45, w=2.4)
    patch(im, d, ring(cx, cy, r * .50), GOLD, -45, w=2.0, seed=4)
    patch(im, d, ring(cx, cy, r * .27), PANEL, 0, w=2.0, couch=0, deep=.6)
    for i in range(8):
        q = ring(cx, cy, r * .385, 8)[i]
        d.ellipse([v * S for v in (q[0] - 3.4, q[1] - 3.4, q[0] + 3.4, q[1] + 3.4)], fill=MADDER, outline=INK, width=S)


def ground(im, d, a, b, y, c=GREEN):
    p = smooth([(x, y + 5 * math.sin(x / 47) - 2) for x in range(a, b + 1, 40)], 4)
    laid(im, p + [(p[-1][0], 632), (a, 632)], c, 0, couch=0)
    stem(d, p, INK, 1.8, 6)


def roof(im, d, x, y, w, h, c, flag=None):
    """A roof of sewn tiles with a flag."""
    patch(im, d, [(x - 10, y), (x + w * .16, y - h), (x + w * .84, y - h), (x + w + 10, y)], c, 0, w=2.4, couch=0)
    for j in range(1, int(h / 11)):
        yy = y - j * 11
        k = (w * .16 + 10) * (j * 11) / h
        stem(d, [(x - 10 + k, yy), (x + w + 10 - k, yy)], shade_hex(c, .55), 1.4, 11)
    if flag:
        stem(d, [(x + w / 2, y - h), (x + w / 2, y - h - 30)], INK, 1.8, 4)
        patch(im, d, [(x + w / 2, y - h - 30), (x + w / 2 + 30, y - h - 24), (x + w / 2 + 18, y - h - 20), (x + w / 2 + 30, y - h - 14), (x + w / 2, y - h - 13)], flag, 0, w=1.2, couch=0)


def knots(d, x, y, items, size=13):
    """The key of the wools: one French knot and a name each."""
    f = font("georgiab.ttf", size)
    for name, c in items:
        for r, col in ((6, shade(c, .6)), (5, shade(c, 1)), (2.2, shade(c, 1.3))):
            d.ellipse([v * S for v in (x - r, y - r, x + r, y + r)], fill=col)
        write(d, x + 12, y, name, f, INK)
        x += 12 + d.textlength(name, font=f) / S + 22


def scene(im, d, st, keys, active, title, data):
    n = keys.index(active)
    linen(im, n + 1)
    if active == "star":
        tail(im, d, 0)
        star(im, d, 160, 318, 118)
        ground(im, d, 0, 1280, 618)
        for i, (x, h, c, l, f, pose, cl) in enumerate([(52, 104, WOAD, MADDER, 1, "point", None), (112, 112, GOLD, NAVY, 1, "both", MADDER), (330, 116, GREEN, MADDER, -1, "point", None), (398, 104, MADDER, WOAD, -1, "both", None), (458, 110, TEAL, BROWN, -1, "point", GOLD)]):
            person(im, d, x, 621, h, c, l, f, pose, [BROWN, NAVY, GOLD][i % 3], cl, seed=i * 5 + 1)
        beast(im, d, 218, 604, 1.0, BROWN)
        letters(d, 530, 508, "3,944 comets", 54, MADDER, colors=[MADDER, NAVY])
        letters(d, 532, 580, "in all, with seven tails", 24, INK)
    elif active == "paths":
        tail(im, d, 1)
        for i, t in enumerate(("More than", "half go", "against", "the planets")):
            letters(d, 34, 134 + i * 44, t, 32, [NAVY, NAVY, MADDER, NAVY][i])
        letters(d, 35, 315, "2,173 of 3,944, in all", 19, INK)
        for y in (430, 439):
            stem(d, smooth([(x, y + 4 * math.sin(x / 11)) for x in range(0, 452, 12)], 3), [WOAD, TEAL][y == 439], 2.4, 6)
        ship(im, d, 104, 398, .92, MADDER, BROWN, -1)
        ship(im, d, 330, 398, .92, WOAD, GOLD, 1)
        panel(im, d, 462, 46, 790, 576)
        it = list(FAM.items())
        knots(d, 500, 72, [(k[2:], c) for k, c in it[:4]]); knots(d, 500, 95, [(k[2:], c) for k, c in it[4:]])
        write(d, 857, 603, "Across: direction of the orbit. Up: its tilt; over 90 goes against the planets. Both in degrees.", font("trebucbd.ttf", 12.5), INK, "mm")
    elif active == "finders":
        tail(im, d, 2)
        letters(d, 34, 132, "1,463 bear the name", 32, NAVY, colors=[MADDER, NAVY, NAVY, NAVY])
        letters(d, 34, 180, "of the spacecraft Soho", 24, INK)
        x, y = 690, 178                                    # the spacecraft, as a needle might tell it
        for q in (-1, 1):
            patch(im, d, [(x + q * 18, y - 9), (x + q * 66, y - 15), (x + q * 66, y + 11), (x + q * 18, y + 9)], WOAD, 90, w=1.6)
            for k in (34, 50):
                stem(d, [(x + q * k, y - 11), (x + q * k, y + 10)], GOLD, 1.5, 4)
        patch(im, d, [(x - 17, y - 22), (x + 17, y - 22), (x + 17, y + 22), (x - 17, y + 22)], GOLD, 0, w=2)
        patch(im, d, ring(x, y - 4, 9, 16), PANEL, 0, w=1.6, couch=0)
        tx, ty, tw = 906, 168, 330                         # the watch tower
        patch(im, d, [(tx, ty), *[(tx + a, b) for i in range(6) for a, b in ((i * 60, ty - 22), (i * 60 + 30, ty - 22), (i * 60 + 30, ty), (min(tw, i * 60 + 60), ty))][:-1], (tx + tw, ty), (tx + tw, 632), (tx, 632)], BUFF, 0, w=2.6)
        for i, (q, f, c, p) in enumerate(((46, -1, MADDER, "point"), (128, -1, WOAD, "shade"), (222, -1, GREEN, "both"))):
            person(im, d, tx + q, ty - 21, 94, c, [NAVY, GOLD, MADDER][i], f, p, [BROWN, GOLD, NAVY][i], seed=i + 9)
        panel(im, d, tx + 14, ty + 16, tw - 28, 434, MADDER)
    elif active == "sun":
        cx, cy, r = 196, 332, 150
        for i in range(20):
            a = 360 * i / 20
            if i % 2:
                p = [(cx + r * k * math.cos(math.radians(a + q)), cy + r * k * math.sin(math.radians(a + q))) for k, q in ((1.0, -8), (1.34, 0), (1.0, 8))]
                patch(im, d, p, MADDER, a, couch=0, w=1.8)
            else:
                s = lambda o: smooth([(cx + r * k * math.cos(math.radians(a + q + o)), cy + r * k * math.sin(math.radians(a + q + o))) for k, q in ((.98, 0), (1.12, 5), (1.24, -4), (1.36, 2))], 5)
                patch(im, d, s(-5) + s(5)[::-1], GOLD, a, couch=0, w=1.6)
        patch(im, d, ring(cx, cy, r, 60), GOLD, 0, w=4, thread=2.6)
        stem(d, ring(cx, cy, r - 12, 60), MADDER, 3, 7, close=True)
        for q in (-1, 1):                                  # a sleepy face
            stem(d, smooth([(cx + q * 26, cy - 34), (cx + q * 48, cy - 44), (cx + q * 72, cy - 32)], 6), INK, 3.4, 6)
            patch(im, d, ring(cx + q * 50, cy - 16, 17, 20, 9), PANEL, 0, w=2, couch=0, deep=.5)
            d.ellipse([v * S for v in (cx + q * 50 - 6, cy - 22, cx + q * 50 + 6, cy - 10)], fill=NAVY)
            laid(im, ring(cx + q * 78, cy + 24, 17), MADDER, 45, couch=0)
        stem(d, smooth([(cx + 4, cy - 26), (cx - 4, cy + 10), (cx - 14, cy + 24), (cx + 8, cy + 28)], 6), INK, 2.8, 6)
        stem(d, smooth([(cx - 42, cy + 52), (cx - 16, cy + 64), (cx + 16, cy + 64), (cx + 44, cy + 50)], 6), MADDER, 6, 7)
        tail(im, d, 3)
        letters(d, 432, 56, "1,302 come closer to the sun", 31, NAVY, colors=[MADDER, NAVY, NAVY, NAVY, NAVY, MADDER])
        letters(d, 433, 104, "than three million km, in all", 21, INK)
    elif active == "wonders":
        tail(im, d, 4)
        letters(d, 34, 52, "Two in all came from other stars", 27, NAVY, colors=[MADDER, NAVY, NAVY, NAVY, NAVY, NAVY, MADDER])
        ground(im, d, 0, 1280, 620)
        for (x, w, top), c, line, fl in zip(((34, 500, 196), (566, 316, 206), (914, 334, 200)), (WOAD, MADDER, GREEN), (WOAD, MADDER, GREEN), (None, GOLD, MADDER)):
            roof(im, d, x, top, w, 58, c, fl)
            panel(im, d, x, top, w, 622 - top, line)
        bird(im, d, 170, 120, 1.0, TEAL, GOLD); bird(im, d, 360, 120, 1.0, GOLD, WOAD, -1)
    else:
        letters(d, 48, 56, title, min(29, 29 * 1140 / width(title, 29)), NAVY)
        x, y, w, h = st["body"]
        panel(im, d, x - 14, y - 12, w + 28, h + 24)
    borders(im, d, st, active, keys)
