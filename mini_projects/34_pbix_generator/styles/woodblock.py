"""A Japanese woodblock print: paper, indigo waves in flat bands, foam that ends in claws, a red seal; every page has another wave. The pages are paper strips that hang at the right side."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import FONTS, H, S, W, box, fit, font, oval, tabs, write

INK, DEEP, MID, LIGHT, PALE, FOAM, PAPER, RED = "#14233F", "#16345F", "#2C5E8C", "#6E9DB8", "#B4CCCB", "#FBF5E4", "#F1E6CB", "#B3301E"
BANDS = [DEEP, MID, DEEP, LIGHT, MID, DEEP, PALE, MID, DEEP, LIGHT, MID, DEEP]
STYLE = dict(tab_boxes=[[1192, 34 + i * 110, 72, 98] for i in range(6)], tab_size=11, body=[60, 116, 1090, 530], font="Georgia", NAVY=INK, TEAL=MID, ACCENT=RED, INK=INK, MUTED="#4A5468", BG=PAPER, CARD=PAPER, EDGE=PAPER,
             nav_text=INK, nav_active_text="#FFF8E6", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F1E6CB", "#6E9DB8", "#16345F"), heat_text="ink", donut_bottom=True, series=[DEEP, RED, "#C98A1B", "#4C7F6B", LIGHT, "#7A4B6A", MID, "#8A7B5C"])
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def sky(im, stops):
    """A sky printed with a soft change of colour, with the grain of the wood in it."""
    y = np.linspace(0, 1, im.height)
    cols = np.stack([np.interp(y, [a for a, _ in stops], [rgb(c)[k] for _, c in stops]) for k in range(3)], 1)[:, None, :]
    g = np.random.default_rng(3).normal(0, 1, (H, 40))
    g = np.asarray(Image.fromarray(g.astype("f4")).resize(im.size, Image.BICUBIC))[..., None]
    im.paste(Image.fromarray(np.clip(cols + g * 2.1, 0, 255).astype("uint8")))


def curve(pts, n=26):
    """A smooth line through the points (Catmull-Rom)."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, e in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out + [tuple(pts[-1])]


def even(line, n):
    q = np.array(line, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], 1)


def poly(d, pts, fill, line=None, w=2):
    q = [(x * S, y * S) for x, y in pts]
    d.polygon(q, fill=fill)
    if line:
        d.line(q + q[:1], fill=line, width=round(w * S), joint="curve")


def body(d, back, front, bands=BANDS):
    """The body of a wave: flat bands of colour between its back and its hollow side."""
    a, b = even(curve(back), 160), even(curve(front), 160)
    n = len(bands)
    for i, c in enumerate(bands):
        u, v = (i / n) ** 0.9, ((i + 1) / n) ** 0.9
        poly(d, [*(a + (b - a) * u), *(a + (b - a) * v)[::-1]], c)
        d.line([(x * S, y * S) for x, y in a + (b - a) * u], fill=INK, width=round(1.3 * S), joint="curve")
    d.line([(x * S, y * S) for x, y in b], fill=INK, width=2 * S, joint="curve")


def foam(d, line, size, claws, seed, side=1, density=1.0):
    """Foam along a line: round heads with an indigo edge, and claws that curl to one side."""
    r = random.Random(seed)
    q = even(line, 400)
    length = np.hypot(*np.diff(q, axis=0).T).sum()
    heads, hooks = [], []
    for i in range(int(length / size * 2.4 * density)):
        k = r.randrange(2, 397)
        t = q[k + 2] - q[k - 2]
        nrm = np.array([-t[1], t[0]]) / (np.hypot(*t) + 1e-6) * side
        o = r.uniform(-0.55, 1.0) * size
        heads.append((*(q[k] + nrm * o), size * r.uniform(0.32, 0.72) * (1.05 - 0.4 * max(o / size, 0))))
    for i in range(claws):
        k = 3 + int((i + 0.5) / claws * 392)
        t = q[k + 2] - q[k - 2]
        a = math.atan2(t[0] * side, -t[1] * side) + r.uniform(-0.25, 0.25)
        turn = r.choice((1, 1, 1, -1)) * r.uniform(0.09, 0.17) * side
        for finger in (-0.45, 0.05, 0.5):
            p, ang, rad, hook = q[k].copy(), a + finger, size * r.uniform(0.3, 0.42), []
            for j in range(17):
                hook.append((p[0], p[1], rad * (1 - j / 17.5)))
                p += np.array([math.cos(ang), math.sin(ang)]) * size * 0.125
                ang += turn * (0.5 + j / 11)
            hooks += hook
    for x, y, c in heads + hooks:
        oval(d, x, y, c + 1.3, INK)
    for x, y, c in heads + hooks:
        oval(d, x, y, c, FOAM)
    for x, y, c in r.sample(heads, len(heads) // 3):          # a little shade inside the foam
        oval(d, x + c * 0.2, y + c * 0.25, c * 0.33, PALE)


def spray(d, x, y, w, h, n, seed, fill=FOAM, edge=True):
    r = random.Random(seed)
    for _ in range(n):
        a, b, c = x + w * r.random(), y + h * r.random() ** 1.2, r.uniform(1.2, 3.8)
        if edge:
            oval(d, a, b, c + 1, INK)
        oval(d, a, b, c, fill)


def swell(d, y, amp, wave, colours, seed, step=14, x1=W, foam_on=True):
    """Low waves one in front of the other."""
    r = random.Random(seed)
    for i, c in enumerate(colours):
        ph, top = r.uniform(0, 6), []
        for x in range(-20, x1 + 40, 8):
            u = (x / wave + ph) % 1
            top.append((x, y + i * step - amp * (u ** 2.2 if u < 0.8 else (0.8 ** 2.2) * (1 - (u - 0.8) / 0.2))))
        poly(d, [*top, (x1 + 40, H + 10), (-20, H + 10)], c)
        d.line([(a * S, b * S) for a, b in top], fill=INK, width=round(1.4 * S), joint="curve")
        if foam_on:
            for a, b in zip(top, top[1:]):
                if a[1] < y + i * step - amp * 0.42:
                    oval(d, a[0], a[1], 4.6, INK)
                    oval(d, a[0], a[1], 3.6, FOAM)


def strip(d, x, y, w, text, fill="#E9C46A", size=19, ink=INK):
    """A paper strip with letters one under another, and the red seal below it."""
    f = font("PERTIBD.TTF", size)
    step = size * 1.2
    h = 18 + sum(step if c != " " else step * 0.55 for c in text)
    box(d, x, y, w, h, fill, 0, INK, 1.6)
    box(d, x + 3, y + 3, w - 6, h - 6, None, 0, INK, 0.7)
    q = y + 9 + step / 2
    for c in text:
        if c != " ":
            write(d, x + w / 2, q, c, f, ink, "mm")
        q += step if c != " " else step * 0.55
    seal(d, x, y + h + 10, w)


def seal(d, x, y, s):
    box(d, x, y, s, s, RED, 4)
    for i in range(3):                                      # three waves cut into the stone
        q = [((x + s * (0.16 + 0.68 * t / 20)) * S, (y + s * (0.3 + i * 0.2) + math.sin(t / 20 * 4 * math.pi) * s * 0.07) * S) for t in range(21)]
        d.line(q, fill=FOAM, width=round(s * 0.07 * S), joint="curve")


def boat(d, x, y, w):
    poly(d, curve([(x, y - w * 0.10), (x + w * 0.3, y + w * 0.05), (x + w * 0.7, y + w * 0.04), (x + w, y - w * 0.16)], 8) + [(x + w * 0.72, y + w * 0.13), (x + w * 0.25, y + w * 0.14)], "#D9B778", INK, 1.2)
    for i in range(6):
        oval(d, x + w * (0.25 + i * 0.09), y - w * 0.005, w * 0.035, INK)
        oval(d, x + w * (0.25 + i * 0.09), y - w * 0.012, w * 0.024, FOAM)


def climb(im, d):
    sky(im, [(0, "#8FB0B4"), (0.16, "#D9DDC6"), (0.5, "#F1E6CB"), (0.8, "#EBD3A6"), (1, "#DDBB87")])
    swell(d, 604, 26, 330, [PALE, LIGHT], 4, 22)
    boat(d, 700, 640, 170)
    back = [(-40, 560), (40, 400), (130, 250), (235, 140), (335, 96), (420, 118), (474, 180)]
    front = [(-40, 740), (180, 740), (330, 690), (318, 560), (300, 420), (330, 290), (405, 212), (474, 180)]
    body(d, back, front)
    q = curve([(300, 560), (292, 430), (322, 300), (396, 214), (470, 184)])
    foam(d, curve([(150, 224), (235, 138), (335, 94), (424, 116), (478, 184)]), 25, 9, 11, -1)
    foam(d, curve([(478, 184), (420, 214), (352, 268), (318, 340)]), 21, 6, 5, -1, 0.9)
    swell(d, 672, 38, 420, [MID, DEEP], 9, 24)
    boat(d, 930, 668, 150)
    spray(d, 455, 200, 80, 190, 34, 8)
    strip(d, 40, 34, 40, "SEA LEVEL")


def coasts(im, d):
    sky(im, [(0, "#C9785A"), (0.13, "#EBC79A"), (0.34, "#F4EAD2"), (1, "#EFE3C6")])
    swell(d, 650, 34, 214, [PALE, LIGHT, MID, DEEP], 21, 17)
    strip(d, 28, 124, 40, "ALL COASTS", "#F6EED8")


def shores(im, d):
    sky(im, [(0, "#F4EAD2"), (0.72, "#E6DFC6"), (1, "#A9C4C4")])
    cx, cy = 150, 560                                       # a whirlpool
    for i in range(15):
        rad = 316 - i * 21
        if rad < 8:
            break
        pts = []
        for k in range(181):
            a = k / 180 * 2 * math.pi
            q = rad * (1 + 0.05 * math.sin(5 * a + i * 0.75))
            pts.append((cx + q * math.cos(a), cy + q * 0.78 * math.sin(a)))
        poly(d, pts, [DEEP, MID, LIGHT, DEEP, PALE][i % 5], INK, 1.3)
    for arm in range(5):
        pts = [(cx + (28 + 268 * t) * math.cos(arm * 1.2566 + 3.1 * t), cy + (28 + 268 * t) * 0.78 * math.sin(arm * 1.2566 + 3.1 * t)) for t in np.linspace(0.12, 1, 50)]
        foam(d, pts, 12, 7, 30 + arm, 1, 0.8)
    oval(d, cx, cy, 15, INK)


def extremes(im, d):
    sky(im, [(0, "#0C1A36"), (0.45, "#17325A"), (0.85, "#3C6B8E"), (1, "#7FA5AF")])
    oval(d, 712, 84, 38, "#F3E3B4")
    back = [(1330, 640), (1280, 420), (1210, 250), (1110, 120), (1000, 62), (900, 78), (838, 156)]
    front = [(1330, 760), (1090, 760), (985, 690), (1010, 560), (1040, 420), (1010, 290), (930, 200), (838, 156)]
    body(d, back, front, [MID, LIGHT, MID, DEEP, PALE, MID, LIGHT, DEEP, MID, PALE, MID, DEEP])
    foam(d, curve([(836, 162), (898, 76), (1000, 58), (1112, 118), (1180, 200)]), 27, 9, 3, -1)
    foam(d, curve([(1030, 370), (1006, 290), (930, 204), (838, 166)]), 22, 6, 6, -1, 0.9)
    spray(d, 800, 180, 130, 240, 46, 2, edge=False)
    swell(d, 690, 22, 300, [LIGHT, MID], 14, 14)


def scene(im, d, st, keys, active, title, data):
    if active == "climb":
        climb(im, d)
        write(d, 520, 66, "THE OCEAN CLIMBS", fit(d, "THE OCEAN CLIMBS", "PERTIBD.TTF", 50, 630), INK)
    elif active == "coasts":
        coasts(im, d)
        write(d, 28, 50, "THE SEA RISES AT 338 OF 412 GAUGES", fit(d, "THE SEA RISES AT 338 OF 412 GAUGES", "PERTIBD.TTF", 54, 1120), INK)
    elif active == "shores":
        shores(im, d)
        for i, (a, c) in enumerate((("TWO", INK), ("SHORES", INK))):
            write(d, 40, 70 + i * 62, a, font("PERTIBD.TTF", 58), c)
    elif active == "extremes":
        extremes(im, d)
        write(d, 40, 60, "THE LAND MOVES TOO", fit(d, "THE LAND MOVES TOO", "PERTIBD.TTF", 46, 560), FOAM)
    else:
        sky(im, [(0, "#D5DDCB"), (0.12, "#F4EAD2"), (1, "#F1E6CB")])
        swell(d, 690, 20, 190, [LIGHT, MID, DEEP], 40, 11)
        write(d, 60, 70, "THE ROWS" if active == "details" else "ABOUT", font("PERTIBD.TTF", 44), INK)
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        d.line(((x + w / 2) * S, (y - 12) * S, (x + w / 2) * S, y * S), fill=INK, width=2 * S)
        box(d, x + 3, y + 3, w, h, "#0B1426")
        box(d, x, y, w, h, RED if on else "#F8EFD9", 0, INK, 1.4)
        box(d, x + 4, y + 4, w - 8, h - 8, None, 0, "#F3D9B0" if on else "#B79F72", 0.8)
        oval(d, x + w / 2, y + 13, 3, "#F3D9B0" if on else RED)
