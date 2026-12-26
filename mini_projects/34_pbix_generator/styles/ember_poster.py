"""A screen print in the manner of the park posters of the 1930s, but after the fire: flat layered ridges in smoke orange, plum and black, a dull sun, burnt trunks in front, and clouds of smoke that carry the charts.
The pages are the boards of a charred fence at the foot; the board of the open page still glows."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, font, oval, write

INK, PLUM, WINE, RUST, ORANGE, SAND, SMOKE = "#1D1016", "#4A2238", "#7A2F3D", "#B5432E", "#E27B3A", "#F0B06A", "#F7E3C0"
BROAD = "TCB_____.TTF,FRAHV.TTF"
STEP = 177
STYLE = dict(tab_boxes=[[26 + i * STEP, 679, 142, 24] for i in range(7)], tab_size=11, body=[70, 96, 1140, 520], font="Franklin Gothic Book", NAVY=INK, TEAL=PLUM, ACCENT=RUST, INK=INK, MUTED="#54333A", BG=SMOKE, CARD="#FBEFD8", EDGE="#D9A877",
             nav_text="#F3D3A6", nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F7E3C0", "#E9A05A", "#A93A2B"), heat_text="ink", donut_bottom=True, series=[PLUM, RUST, ORANGE, WINE, "#8C5A6E", "#C98A4B", INK, "#A8755A"])


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def bands(d, colours, top=0, bottom=H, wave=9, seed=1):
    """The sky: flat colours with a softly waved edge, as one screen for each ink."""
    rnd = random.Random(seed)
    h = (bottom - top) / len(colours)
    for i, c in enumerate(colours):
        a, b = rnd.uniform(0, 6), rnd.uniform(0, 6)
        y0 = -20 if i == 0 else top + i * h
        poly(d, [(x, y0 + (wave * math.sin(x / 210 + a) + wave * 0.5 * math.sin(x / 83 + b) if i else 0)) for x in range(0, W + 11, 10)] + [(W + 10, H), (0, H)], c)


def ridge(d, base, high, fill, seed, rough=1.0, trees=0):
    """One mountain layer: a few big shapes with straight flanks and small teeth; trees = height of burnt trunks on the crest."""
    rnd = random.Random(seed)
    peaks = [(-60, rnd.uniform(0.2, 0.8))]
    while peaks[-1][0] < W + 80:
        peaks.append((peaks[-1][0] + rnd.uniform(70, 190), rnd.uniform(0, 0.42) if len(peaks) % 2 else rnd.uniform(0.55, 1)))
    top = lambda x: base - high * np.interp(x, [p[0] for p in peaks], [p[1] for p in peaks])
    line = [(x, top(x) + rnd.uniform(-1, 1) * 2.6 * rough) for x in range(-10, W + 12, 7)]
    poly(d, line + [(W + 10, H + 5), (-10, H + 5)], fill)
    if trees:
        x = 0
        while x < W:
            h = trees * rnd.uniform(0.45, 1)
            y = top(x) + 4
            poly(d, [(x - h * 0.035 - 0.5, y), (x - 0.3, y - h), (x + 0.5, y - h * 0.97), (x + h * 0.035 + 0.5, y)], fill)
            for _ in range(rnd.randint(1, 3)):
                k, s = rnd.uniform(0.4, 0.85), rnd.choice((-1, 1))
                d.line([(x * S, (y - h * k) * S), ((x + s * h * 0.13) * S, (y - h * (k + 0.05)) * S)], fill=fill, width=max(2, round(0.02 * h * S)))
            x += rnd.uniform(9, 34)


def smoke(im, x, y, w, h, fill, shade, seed, tail=None):
    """A cloud with a calm middle for a chart: a full field with round billows along its rim, the shaded side a little lower. tail = (x, y) is where it rises from."""
    rnd = random.Random(seed)
    puffs, n = [], 0
    for side, length in ((0, w), (1, h), (2, w), (3, h)):
        t = 0
        while t < length:
            r = rnd.uniform(30, 62) * (0.8 if side == 2 else 1)
            px, py = ((x + t, y), (x + w, y + t), (x + w - t, y + h), (x, y + h - t))[side]
            puffs.append((px, py, r))
            t += r * rnd.uniform(0.85, 1.25)
    d = ImageDraw.Draw(im)
    if tail:
        tx, ty = tail
        for i in range(15):
            t = i / 14
            puffs.append((tx + (x + w / 2 - tx) * t ** 1.4 + rnd.uniform(-8, 8), ty + (y + h - ty) * t, 12 + 74 * t))
    for px, py, r in puffs:
        oval(d, px + 7, py + 9, r, shade)
    for px, py, r in puffs:
        oval(d, px, py, r, fill)
    for px, py, r in puffs[::3]:                                                       # short print strokes in the billows
        d.arc(((px - r * 0.72) * S, (py - r * 0.72) * S, (px + r * 0.72) * S, (py + r * 0.72) * S), 200, 268, fill=shade, width=round(1.6 * S))
    box(d, x, y, w, h, fill)


def trunk(d, x, foot, h, w, seed, fill=INK, glow=None):
    """A burnt tree: a tapering trunk with a broken top and a few stumps of branches."""
    rnd = random.Random(seed)
    lean = rnd.uniform(-0.05, 0.05) * h
    at = lambda k: x + lean * k
    left = [(at(k) - w * (0.5 - 0.3 * k) + rnd.uniform(-1, 1) * w * 0.05, foot - h * k) for k in np.linspace(0, 1, 14)]
    right = [(at(k) + w * (0.5 - 0.3 * k) + rnd.uniform(-1, 1) * w * 0.05, foot - h * k) for k in np.linspace(1, 0, 14)]
    poly(d, [(x - w * 0.95, foot + 4)] + left + [(at(1) - w * 0.08, foot - h - w * 0.75), (at(1) + w * 0.03, foot - h - w * 0.1), (at(1) + w * 0.14, foot - h - w * 0.45)] + right + [(x + w * 0.95, foot + 4)], fill)
    for i in range(int(h / 62)):
        k, s = rnd.uniform(0.35, 0.95), 1 if (i + seed) % 2 else -1
        bw, bl = w * (0.2 - 0.1 * k), rnd.uniform(0.9, 2.1) * w ** 0.8 * 2
        px, py = at(k), foot - h * k
        poly(d, [(px, py - bw), (px + s * bl * 0.6, py - bl * 0.3 - bw * 0.6), (px + s * bl, py - bl * 0.72), (px + s * bl * 0.62, py - bl * 0.3 + bw * 0.4), (px, py + bw * 1.6)], fill)
    if glow:
        for _ in range(int(h / 34)):
            k = rnd.uniform(0.02, 0.6)
            px, py, l = at(k) + rnd.uniform(-0.2, 0.2) * w, foot - h * k, rnd.uniform(6, 17)
            d.line([(px * S, py * S), ((px + rnd.uniform(-2, 2)) * S, (py - l) * S)], fill=glow, width=round(max(1.1, w * 0.04) * S))


def pylon(d, x, foot, h, fill=INK):
    box(d, x - 3.5, foot - h, 7, h, fill)
    for k, half in ((0.03, 40), (0.13, 30)):
        box(d, x - half, foot - h * (1 - k), half * 2, 5, fill)
        for s in (-1, -0.45, 0.45, 1):
            box(d, x + s * (half - 4) - 2, foot - h * (1 - k) - 8, 4, 8, fill)


def wire(d, a, b, sag, fill=INK):
    pts = [((a[0] + (b[0] - a[0]) * t) * S, (a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)) * S) for t in np.linspace(0, 1, 40)]
    d.line(pts, fill=fill, width=round(1.3 * S))


def caps(d, x, y, text, size, fill, gap=0.03, anchor="ls"):
    f = font(BROAD, size)
    if anchor == "ms":
        x -= sum(d.textlength(c, font=f) / S + size * gap for c in text) / 2
    for c in text:
        d.text((x * S, y * S), c, font=f, fill=fill, anchor="ls")
        x += d.textlength(c, font=f) / S + size * gap
    return x


def fence(d, n, now, seed=4):
    """The foot of every page: black ground and a charred fence, one board for a page."""
    rnd = random.Random(seed)
    poly(d, [(x, 664 + 4 * math.sin(x / 57) + rnd.uniform(-1.5, 1.5)) for x in range(-10, W + 12, 9)] + [(W + 10, H + 5), (-10, H + 5)], INK)
    for i in range(n):
        x = 26 + i * STEP
        c = ORANGE if i == now else "#4B2A2C"
        poly(d, [(x - 8, 681 + rnd.uniform(-2, 2)), (x + 150, 677 + rnd.uniform(-2, 2)), (x + 149, 703 + rnd.uniform(-2, 1)), (x - 9, 706 + rnd.uniform(-2, 1))], c)
    for i in range(n + 1):
        x = 9 + i * STEP
        t = 648 + rnd.uniform(-9, 9)
        poly(d, [(x - 7, H + 5), (x - 6, t + 5), (x - 1, t - 4), (x + 2, t + 3), (x + 6, t - 1), (x + 8, H + 5)], "#0D0609")
        d.line([((x - 1) * S, (t + 20) * S), ((x + 0.5) * S, (t + 42) * S)], fill=RUST, width=round(1.4 * S))


def grain(im, seed):
    """Screen print: a little uneven ink and missing specks."""
    rng = np.random.default_rng(seed)
    a = np.asarray(im, dtype="int16")
    n = rng.integers(-5, 6, (H * S // 2, W * S // 2)).astype("int16")
    n[rng.random(n.shape) < 0.0022] = 24
    n = n.repeat(2, 0).repeat(2, 1)[: H * S, : W * S]
    im.paste(Image.fromarray(np.clip(a + n[..., None], 0, 255).astype("uint8")))


def scene(im, d, st, keys, active, title, data):
    now = keys.index(active)
    if active == "seasons":
        bands(d, [RUST, "#CF5F33", ORANGE, "#EA9550", SAND], 0, 520, 10, 3)
        oval(d, 372, 470, 84, "#F9D79B")
        ridge(d, 560, 120, "#C4633F", 11)
        smoke(im, 510, 78, 700, 450, SMOKE, "#EBC492", 5, (300, 600))
        ridge(d, 632, 96, WINE, 21, 1, 26)
        ridge(d, 664, 92, PLUM, 34, 1, 44)
        for x, h, w, s in ((24, 176, 17, 3), (128, 150, 13, 8), (438, 160, 12, 12), (1254, 420, 24, 5)):
            trunk(d, x, 676, h, w, s, glow=ORANGE)
        for y, t, size in ((98, "SIX", 104), (170, "SEASONS", 82), (236, "BEAT EVERY", 60), (294, "DECADE", 60), (326, "BEFORE THEM", 30)):
            caps(d, 40, y, t, size, SMOKE if y < 200 else INK)
    elif active == "map":
        bands(d, ["#1F1019", "#2A1522", "#36192B", "#451F33", "#5A2838"], 0, 640, 8, 9)
        oval(d, 905, 330, 300, "#3A1A2C")
        oval(d, 905, 330, 288, "#29131F")
        ridge(d, 664, 60, "#7A2F3D", 5, 1, 14)
        ridge(d, 676, 42, INK, 9, 1, 30)
        trunk(d, 1256, 680, 360, 22, 15, glow=ORANGE)
        caps(d, 44, 96, "WHERE IT", 78, SMOKE)
        caps(d, 44, 166, "BURNED", 78, ORANGE)
    elif active == "causes":
        bands(d, ["#D9A06A", "#E8B983", "#F0CB9A", SMOKE], 0, 560, 9, 14)
        smoke(im, 66, 172, 700, 400, "#FBEFD8", "#DDA873", 23, (800, 620))
        ridge(d, 648, 66, "#C98A5E", 40)
        ridge(d, 674, 50, RUST, 44, 1, 20)
        poles = [(806, 300), (962, 372), (1160, 470)]
        for x, h in poles:
            pylon(d, x, 676, h)
        for (x, h), (x2, h2) in zip(poles, poles[1:] + [(1420, 560)]):
            for o in (-36, 36):
                wire(d, (x + o, 676 - h * 0.97 - 8), (x2 + o, 676 - h2 * 0.97 - 8), 26)
        caps(d, 44, 88, "LIGHTNING FIRST", 82, INK)
    elif active == "giants":
        bands(d, [ORANGE, "#E88E4A", SAND, "#F5C888"], 0, 600, 12, 6)
        smoke(im, 452, 84, 760, 480, SMOKE, "#E2A25F", 31, (1100, 640))
        ridge(d, 660, 70, RUST, 61, 1, 18)
        ridge(d, 676, 46, WINE, 66, 1, 34)
        poly(d, [(-10, -10), (322, -10), (330, 90), (318, 210), (334, 330), (326, 480), (352, 580), (420, 676), (-10, 676)], INK)     # one huge trunk close to the eye
        rnd = random.Random(8)
        for _ in range(46):
            x, y, l = rnd.uniform(4, 312), rnd.uniform(-20, 640), rnd.uniform(30, 150)
            d.line([(x * S, y * S), ((x + rnd.uniform(-5, 5)) * S, (y + l) * S)], fill="#33202A", width=round(rnd.uniform(1, 3) * S))
        for _ in range(26):
            x, y, l = rnd.uniform(8, 330), rnd.uniform(500, 640), rnd.uniform(8, 34)
            d.line([(x * S, y * S), ((x + rnd.uniform(-3, 3)) * S, (y + l) * S)], fill=RUST, width=round(rnd.uniform(1, 2.4) * S))
        poly(d, [(326, 120), (392, 84), (424, 30), (404, 100), (330, 176)], INK)
        caps(d, 30, 210, "47", 220, ORANGE, -0.02)
        caps(d, 38, 268, "GIANTS", 62, SMOKE)
    elif active == "season":
        bands(d, ["#8E3A44", "#B2524A", "#CE7350", "#E3985F"], 0, 560, 10, 17)
        smoke(im, 70, 142, 1140, 256, SMOKE, "#DDA070", 41)
        smoke(im, 90, 452, 1100, 158, SMOKE, "#DDA070", 47)
        ridge(d, 684, 44, PLUM, 71, 1, 22)
        for x, h, w, s in ((16, 330, 18, 23), (1264, 400, 22, 29)):
            trunk(d, x, 676, h, w, s, glow=ORANGE)
        caps(d, 44, 62, "THREE MONTHS, MOST OF THE LAND", 56, SMOKE)
    else:
        bands(d, [ORANGE, SAND], 0, 500, 9, 2)
        ridge(d, 640, 120, RUST, 81)
        ridge(d, 672, 80, PLUM, 84, 1, 30)
        box(d, 44, 80, 1192, 552, SMOKE)
        caps(d, 44, 60, title.upper(), 40, INK)
    fence(d, len(keys), now)
    grain(im, 5 + now)
