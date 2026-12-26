"""Sheets of an old herbarium: aged paper, large pressed plants in watercolour, handwritten labels, strips of tape; the pages are paper labels taped to the right edge."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font, tabs, write

INK, PAPER = "#3B2A1A", "#F3E8CC"
HAZEL, ALDER, ASH, BIRCH, BEECH, OAK, GRASS = "#C58A2B", "#7A3E57", "#3F6F8F", "#2F7D5B", "#C4472F", "#5A4630", "#8AA12F"
STYLE = dict(tab_boxes=[[1142, 74 + i * 56, 118, 34] for i in range(6)], tab_size=11, body=[56, 124, 1056, 560], font="Segoe Print", NAVY=INK, TEAL=BIRCH, ACCENT="#A8321E", INK=INK, MUTED="#5C4630", BG=PAPER, CARD="#F8F0DA", EDGE="#D9C79C",
             nav_text=INK, nav_active_text="#A8321E", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F8F0DA", "#C9D08A", "#6F8F2A"), heat_text="ink", donut_bottom=True, series=[BIRCH, BEECH, HAZEL, ASH, ALDER, OAK, GRASS])

LEAF = {"birch": [(0, 0), (.06, .5), (.2, 1), (.4, .84), (.62, .48), (.82, .18), (1, 0)], "beech": [(0, 0), (.1, .5), (.32, .93), (.5, 1), (.7, .82), (.88, .42), (1, 0)],
        "alder": [(0, 0), (.08, .45), (.35, .85), (.65, 1), (.85, .84), (.96, .5), (1, .06)], "hazel": [(0, .1), (.08, .66), (.35, .96), (.6, 1), (.8, .8), (.92, .42), (1, 0)], "blade": [(0, .5), (.15, .9), (.4, 1), (.7, .7), (1, 0)]}
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
_noise = {}


def noise(w, h, cell, seed):
    k = (cell, seed)
    if k not in _noise:
        r = np.random.default_rng(seed).random((H * S // cell + 2, W * S // cell + 2)) * 255
        _noise[k] = np.asarray(Image.fromarray(r.astype("uint8")).resize((W * S, H * S), Image.BICUBIC), dtype=np.float32) / 255
    return _noise[k][:h, :w]


def paint(im, mask, at, colour, k=0.8, edge=0.35, grain=0.35, seed=1):
    """Lay a transparent wash over the paper (multiplied, with a darker rim, as water leaves it)."""
    x, y = at
    m = np.asarray(mask, dtype=np.float32) / 255
    soft = np.asarray(mask.filter(ImageFilter.GaussianBlur(9)), dtype=np.float32) / 255
    a = m * (k * (1 - grain + grain * 2 * noise(*mask.size, 90, seed)) + edge * np.clip(1 - soft, 0, 1) * 1.4)
    a = np.clip(a, 0, 1)[..., None]
    b = (x, y, x + mask.size[0], y + mask.size[1])
    p = np.asarray(im.crop(b).convert("RGB"), dtype=np.float32)
    im.paste(Image.fromarray((p * (1 - a * (1 - rgb(colour) / 255))).clip(0, 255).astype("uint8")), (x, y))


def shape(im, polys, colour, k=0.8, edge=0.35, grain=0.35, seed=1, lines=()):
    """Polygons (and lines = (points, width)) in page units as one wash."""
    pts = [q for p in polys for q in p] + [q for p, w in lines for q in p]
    pad = 8 + max([w for _, w in lines], default=0)
    x0, y0 = (int(max(0, (min(q[i] for q in pts) - pad) * S)) for i in (0, 1))
    x1, y1 = (int(min((W, H)[i] * S, (max(q[i] for q in pts) + pad) * S)) for i in (0, 1))
    if x1 <= x0 or y1 <= y0:
        return
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    q = ImageDraw.Draw(m)
    go = lambda p: [(a * S - x0, b * S - y0) for a, b in p]
    for p in polys:
        q.polygon(go(p), fill=255)
    for p, w in lines:
        q.line(go(p), fill=255, width=max(1, round(w * S)), joint="curve")
    paint(im, m.filter(ImageFilter.GaussianBlur(1.2)), (x0, y0), colour, k, edge, grain, seed)


def leaf(im, x, y, ang, length, width, colour, kind="birch", bend=0.12, teeth=22, tooth=0.05, veins=7, seed=1, k=0.75, old="#8A6A2A"):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    xs, ws = zip(*LEAF[kind])

    def at(t, off):
        u, v = t * length, off * width / 2 + math.sin(t * math.pi) * bend * length
        return x + u * ca - v * sa, y + u * sa + v * ca
    out = []
    for side in (1, -1):
        r = []
        for i in range(121):
            t = i / 120
            w = float(np.interp(t, xs, ws))
            saw = (t * teeth % 1) if kind != "beech" else 0.5 + 0.5 * math.sin(t * math.tau * 8)
            r.append(at(t, side * w * (1 + tooth * saw * (0.2 < t * 5))))
        out += r if side == 1 else r[::-1]
    shape(im, [out], "#6B5A3A", 0.13, 0, 0, seed) if k > 0.6 else None                 # the first, dry wash
    shape(im, [out], colour, k, 0.4, 0.4, seed)
    half = [at(i / 40, 0) for i in range(41)] + [at(1 - i / 40, float(np.interp(1 - i / 40, xs, ws)) * 0.98) for i in range(41)]
    shape(im, [half], old, 0.2, 0, 0.5, seed + 1)
    lines = [([at(i / 30, 0) for i in range(-3, 30)], max(1, length / 90))]
    for i in range(veins):
        t = 0.08 + i * 0.8 / veins
        for side in (1, -1):
            e = min(0.98, t + 0.2)
            lines.append(([at(t, 0), at((t + e) / 2, side * np.interp((t + e) / 2, xs, ws) * 0.52), at(e, side * np.interp(e, xs, ws) * 0.95)], max(0.6, length / 210)))
    shape(im, [], INK, 0.42, 0, 0, seed, lines)


def curve(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def stem(im, pts, w0, w1, colour="#6B4A2C", k=0.85, seed=2):
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        g = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        nx, ny = -(b[1] - a[1]) / g * w, (b[0] - a[0]) / g * w
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    shape(im, [left + right[::-1]], colour, k, 0.3, 0.3, seed)


def oval_poly(x, y, a, b, ang, n=14):
    c, s = math.cos(ang), math.sin(ang)
    return [(x + math.cos(t) * a * c - math.sin(t) * b * s, y + math.cos(t) * a * s + math.sin(t) * b * c) for t in (i * math.tau / n for i in range(n))]


def catkin(im, x, y, length, width, colour, sway=0.1, seed=1, dark="#6E3B1E"):
    """A hanging catkin made of small scales with dots of pollen."""
    rnd = random.Random(seed)
    p = curve((x, y), (x + sway * length, y + length * 0.5), (x + sway * length * 0.5, y + length))
    body, scales, dust = [], [], []
    for i, (u, v) in enumerate(p):
        t = i / 40
        w = width / 2 * min(1, 0.45 + 3 * t, (1 - t) * 6 + 0.35)
        body.append(oval_poly(u, v, w, length / 40 * 1.7, 0))
        for s in (-1, 0, 1):
            scales.append(oval_poly(u + s * w * 0.6 + rnd.uniform(-1, 1), v + (length / 60 if s else 0), w * 0.33, length / 95, s * 0.6))
        dust += [oval_poly(u + rnd.uniform(-w, w) * 1.05, v + rnd.uniform(-3, 3), 1.1, 1.1, 0, 7) for _ in range(2)]
    shape(im, body, colour, 0.7, 0.4, 0.4, seed)
    shape(im, scales, dark, 0.38, 0, 0.6, seed + 1)
    shape(im, dust, "#A07A10", 0.6, 0, 0, seed + 2)


def cone(im, x, y, r, seed=1):
    shape(im, [oval_poly(x, y, r * 0.8, r, 0, 24)], "#5C3A22", 0.75, 0.4, 0.5, seed)
    shape(im, [oval_poly(x + (j - (i % 2) * 0.5) * r * 0.42, y - r * 0.75 + i * r * 0.3, r * 0.17, r * 0.1, 0) for i in range(6) for j in range(-1, 2)], "#2A170B", 0.55, 0, 0, seed)


def grass(im, x, y, top, lean, colour, seed=1, head=0.34, blades=3):
    """One culm of a grass: blades below, a loose panicle at the top."""
    rnd = random.Random(seed)
    tip = (x + lean, top)
    p = curve((x, y), (x + lean * 0.15, (y + top) / 2), tip, 80)
    stem(im, p, 4.2, 1.4, colour, 0.8, seed)
    hh = y - top
    for i in range(blades):
        q = p[8 + i * 15]
        side = -1 if (i + seed) % 2 else 1
        ln = hh * rnd.uniform(0.3, 0.42)
        mid = curve(q, (q[0] + side * ln * 0.2, q[1] - ln * 0.75), (q[0] + side * ln * 0.75, q[1] - ln * rnd.uniform(0.35, 0.6)), 40)
        wd = hh / 62
        up, lo = [], []
        for j, (u, v) in enumerate(mid):
            w = wd * float(np.interp(j / 40, (0, .15, .4, .7, 1), (.45, .9, 1, .7, 0)))
            a, b = mid[max(0, j - 1)], mid[min(40, j + 1)]
            g = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            nx, ny = -(b[1] - a[1]) / g * w, (b[0] - a[0]) / g * w
            up.append((u + nx, v + ny))
            lo.append((u - nx, v - ny))
        shape(im, [up + lo[::-1]], colour, 0.7, 0.4, 0.4, seed + i)
        shape(im, [], INK, 0.3, 0, 0, seed, [(mid, 0.7)])
    n0 = round(80 * (1 - head))
    twigs, spikes = [], []
    for i in range(n0, 80, 2):
        t = (i - n0) / (80 - n0)
        side = 1 if (i // 2) % 2 else -1
        ln = hh * 0.115 * (1 - t) ** 0.7 * rnd.uniform(0.7, 1.15) + 7
        q = p[i]
        e = (q[0] + side * ln, q[1] - ln * 0.62)
        c = curve(q, (q[0] + side * ln * 0.45, q[1] - ln * 0.6), e, 12)
        twigs.append((c, 0.9))
        for j in range(3, 13, 2):
            u, v = c[j]
            spikes.append(oval_poly(u + rnd.uniform(-1.5, 1.5), v + 3, hh / 95, hh / 260, math.pi / 2 - side * 0.7 + rnd.uniform(-0.3, 0.3), 10))
    shape(im, [], colour, 0.8, 0, 0, seed, twigs)
    shape(im, spikes, "#7B5A78" if seed % 3 else "#8A7A2E", 0.72, 0.2, 0.4, seed)


def twig_birch(im, x, y, k, seed=1):
    """A hanging twig of birch: leaves on both sides and three long catkins."""
    p = curve((x, y), (x + 60 * k, y + 190 * k), (x - 20 * k, y + 520 * k), 80)
    stem(im, p, 9 * k, 2.4 * k, "#5A3A2A", 0.9)
    for i, (at, ang, ln) in enumerate(((10, 25, 150), (18, 158, 160), (32, 18, 176), (42, 165, 168), (56, 28, 158), (64, 150, 140), (77, 100, 118))):
        u, v = p[at]
        a = math.radians(ang)
        q = (u + math.cos(a) * 26 * k, v + math.sin(a) * 26 * k)
        stem(im, [(u, v), ((u + q[0]) / 2, (v + q[1]) / 2 - 2), q], 2.4 * k, 2 * k, "#5A5A2A", 0.8)
        leaf(im, *q, ang, ln * k, ln * k * 0.76, ("#4F8A4B", "#6E9A3C", "#3F7D55")[i % 3], "birch", (0.06, -0.06)[i % 2], 20, 0.12, 7, seed + i)
    for i, (at, dx, ln) in enumerate(((24, 34, 150), (27, 58, 168), (50, -44, 156))):
        u, v = p[at]
        stem(im, curve((u, v), (u + dx * k, v - 10 * k), (u + dx * 1.2 * k, v + 18 * k)), 2.6 * k, 2 * k)
        catkin(im, u + dx * 1.2 * k, v + 16 * k, ln * k, 17 * k, "#D8B23A", 0.1 if dx > 0 else -0.1, seed + 40 + i)


def twig_hazel(im, x, y, k, seed=1, colour="#D9B23C"):
    """A bare twig of hazel in winter: only the catkins."""
    p = curve((x, y), (x + 130 * k, y - 34 * k), (x + 290 * k, y + 10 * k), 60)
    stem(im, p, 7 * k, 2 * k)
    for i, (at, ln) in enumerate(((10, 104), (14, 126), (26, 118), (30, 92), (43, 122), (47, 98), (58, 84))):
        catkin(im, p[at][0], p[at][1] + 2, ln * k, 13 * k, colour, (0.08, -0.07, 0.03)[i % 3], seed + i, "#7A5A14")
    for at in (6, 20, 37, 52):
        shape(im, [oval_poly(p[at][0], p[at][1] - 6 * k, 4 * k, 6.5 * k, 0.3)], "#A23B4A", 0.7, 0.3, 0.3)


def twig_alder(im, x, y, k, seed=1):
    p = curve((x, y), (x - 40 * k, y + 60 * k), (x + 10 * k, y + 150 * k), 60)
    stem(im, p, 6 * k, 2 * k)
    leaf(im, p[20][0] + 6 * k, p[20][1], 14, 112 * k, 96 * k, "#4B7A4A", "alder", 0.03, 24, 0.06, 7, seed)
    for i, (dx, ln) in enumerate(((-16, 100), (0, 118), (15, 92))):
        catkin(im, p[-1][0] + dx * k, p[-1][1] - (8 if dx else 0), ln * k, 13 * k, "#9A5468", dx / 150, seed + i, "#4A1E30")
    for dx, dy in ((-40, 66), (-52, 88), (-30, 96)):
        cone(im, x + dx * k, y + dy * k, 11 * k, seed + dy)


def twig_beech(im, x, y, k, seed=1):
    p = curve((x, y), (x - 190 * k, y - 20 * k), (x - 420 * k, y + 90 * k), 80)
    stem(im, p, 9 * k, 2.2 * k, "#6B5240", 0.9)
    for i, (at, ang, ln) in enumerate(((10, 112, 150), (22, 236, 128), (32, 118, 172), (46, 228, 140), (56, 124, 168), (68, 222, 130), (79, 158, 168))):
        u, v = p[at]
        leaf(im, u, v, ang, ln * k, ln * k * 0.6, ("#B5533A", "#C98A3A", "#A5452F", "#8E9A45")[i % 4], "beech", (0.05, -0.05)[i % 2], 16, 0.045, 9, seed + i, 0.78, "#7A3A1A")
    for at, dy in ((26, 46), (62, 44)):                       # the husks of the nuts
        u, v = p[at]
        stem(im, [(u, v), (u + 3, v + dy * k * 0.6), (u + 2, v + dy * k)], 3 * k, 3 * k)
        for a in (-0.7, 0, 0.7):
            shape(im, [oval_poly(u + 2 + a * 14 * k, v + (dy + 14) * k, 7 * k, 17 * k, -a * 0.8, 20)], "#7A4E28", 0.72, 0.4, 0.5, at)


def tape(im, x, y, w, h, ang=0, colour=(236, 222, 170)):
    """A strip of old sticky tape: see-through, a little shiny, with torn ends."""
    lay = Image.new("RGBA", (round(w * S * 1.2), round((h + w * abs(math.sin(math.radians(ang))) + 12) * S * 1.4)), (0, 0, 0, 0))
    q = ImageDraw.Draw(lay)
    cx, cy = lay.width / 2, lay.height / 2
    n = 7
    r = random.Random(round(x * 7 + y))
    l = [(cx - w * S / 2 + r.uniform(-4, 5), cy + (i / n - 0.5) * h * S) for i in range(n + 1)]
    e = [(cx + w * S / 2 + r.uniform(-4, 5), cy + (0.5 - i / n) * h * S) for i in range(n + 1)]
    q.polygon(l + e, fill=(*colour, 168), outline=(170, 146, 90, 110))
    q.rectangle((cx - w * S / 2 + 6, cy - h * S * 0.32, cx + w * S / 2 - 6, cy - h * S * 0.18), fill=(255, 250, 225, 80))
    lay = lay.rotate(ang, Image.BICUBIC)
    im.paste(lay, (round(x * S - cx), round(y * S - cy)), lay)


def note(im, d, x, y, w, h, fill="#FBF5E3", ang=0):
    """A slip of paper with a soft shadow."""
    pts = [(x, y + 1), (x + w * 0.5, y), (x + w, y + 1.4), (x + w - 0.8, y + h), (x + w * 0.4, y + h - 1), (x + 1, y + h)]
    shape(im, [[(a + 3, b + 4) for a, b in pts]], "#8A7348", 0.5, 0, 0)
    d.polygon([(a * S, b * S) for a, b in pts], fill=fill, outline="#C9B483")


_paper = []


def paper(im):
    if not _paper:
        base = np.ones((H * S, W * S, 3), dtype=np.float32) * rgb(PAPER)
        t = 0.93 + 0.07 * noise(W * S, H * S, 240, 5) + 0.03 * noise(W * S, H * S, 24, 6) + 0.018 * (np.random.default_rng(1).random((H * S, W * S)) - 0.5)
        yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
        d = np.minimum(np.minimum(xx, W * S - xx), np.minimum(yy, H * S - yy)) / S
        brown = np.clip(1 - d / 46, 0, 1) ** 2 * (0.5 + noise(W * S, H * S, 160, 7))
        base = base * t[..., None] * (1 - brown[..., None] * 0.42 * (1 - rgb("#A87B3C") / 255))
        q = Image.fromarray(base.clip(0, 255).astype("uint8"))
        r = random.Random(4)
        for _ in range(46):                                 # brown spots of age
            z = r.uniform(1, 5)
            shape(q, [oval_poly(r.uniform(0, W), r.uniform(0, H), z, z * r.uniform(0.7, 1), 0)], "#B98A4A", r.uniform(0.12, 0.34), 0.2, 0.3, 3)
        _paper.append(q)
    im.paste(_paper[0], (0, 0))


HAND, PEN = "segoescb.ttf", "segoepr.ttf"


def slip(im, d, x, y, w, h, lines, size=13):
    """The label of the sheet, in the hand of the collector."""
    note(im, d, x, y, w, h)
    for i, t in enumerate(lines):
        write(d, x + 14, y + 20 + i * size * 1.65, t, font("segoeprb.ttf" if i == 0 else PEN, size + (2 if i == 0 else 0)), INK)
    tape(im, x + w / 2, y - 1, 74, 20, -3)


def nav(im, d, st, keys, active):
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on = keys[i] == active
        note(im, d, x - (14 if on else 0), y, w + 40, h, "#FBF5E3" if on else "#EFE0B8")
        tape(im, x + w + 4, y + h / 2, 34, 22, (-4, 3, -2, 5)[i % 4])
        if on:
            d.line([((x + 6 + j * (w - 26) / 12) * S, (y + h - 4 + math.sin(j) * 0.8) * S) for j in range(13)], fill="#A8321E", width=2 * S)


def scene(im, d, st, keys, active, title, data):
    paper(im)
    if active == "overview":
        write(d, 56, 62, "What flies when", font(HAND, 50), INK)
        write(d, 60, 112, "The pollen calendar of Switzerland", font(PEN, 19), "#5C4630")
        for a in ((880, 640, 150, 60, 1), (930, 640, 96, 40, 4), (975, 640, 170, 80, 5), (835, 640, 220, -34, 3), (1010, 640, 250, 64, 2)):
            grass(im, a[0], a[1], a[2], a[3], ("#7E9A3A", "#93A044", "#6E8C3C")[a[4] % 3], a[4])
        tape(im, 925, 566, 150, 20, 2)
        twig_hazel(im, 66, 190, 0.82, 3)
        twig_alder(im, 356, 128, 0.78, 9)
        rows = (("Hazel", "3 February", HAZEL), ("Alder", "24 February", ALDER), ("Birch", "13 April", BIRCH), ("Ash", "15 April", ASH), ("Beech", "22 April", BEECH), ("Oak", "23 April", OAK), ("Grasses", "26 May", GRASS))
        note(im, d, 566, 96, 224, 236)
        tape(im, 678, 96, 84, 22, -3)
        write(d, 584, 126, "Day of the peak", font("segoeprb.ttf", 15), INK)
        for i, (a, b, c) in enumerate(rows):
            y = 156 + i * 24
            shape(im, [oval_poly(594, y, 9, 7, 0.4)], c, 0.95, 0.3, 0.2, i)
            write(d, 612, y, a, font(PEN, 13.5), INK)
            write(d, 776, y, b, font(PEN, 13.5), INK, "rm")
        x0, w = 60 + st["cal"][0], st["cal"][1]
        for m, a, b in (("Jan", 1, 31), ("Feb", 32, 59), ("Mar", 60, 90), ("Apr", 91, 120), ("May", 121, 151), ("Jun", 152, 181), ("Jul", 182, 212), ("Aug", 213, 243), ("Sep", 244, 273)):
            q = lambda v: x0 + (v - 1) / 279 * w
            d.line([(q(a) * S, 648 * S), (q(a) * S, 656 * S)], fill=INK, width=2 * S)
            write(d, (q(a) + q(b)) / 2, 662, m, font(PEN, 14), INK, "mm")
        d.line([((x0 + i * w / 60) * S, (648 + math.sin(i * 1.7) * 0.7) * S) for i in range(61)], fill=INK, width=2 * S)
        write(d, 474, 356, "Birch: 300 grains", font(PEN, 13.5), BIRCH)
        write(d, 60, 690, "Grains in a cubic metre of air on the average day, 13 stations, 2003 to 2022, seven-day average", font(PEN, 12), "#5C4630")
    elif active == "birch":
        twig_birch(im, 290, 20, 1.02, 1)
        tape(im, 297, 56, 120, 26, -12)
        tape(im, 312, 352, 96, 24, 8)
        write(d, 566, 66, "One day of birch", font(HAND, 44), INK)
        slip(im, d, 40, 596, 206, 84, ("Betula", "Birch, flowers in April"))
    elif active == "beech":
        twig_beech(im, 1096, 60, 0.98, 2)
        tape(im, 1040, 58, 96, 24, 78)
        write(d, 56, 70, "All or nothing", font(HAND, 58), INK)
        write(d, 60, 128, "The beech trees of the whole country flower", font(PEN, 17), INK)
        write(d, 60, 156, "together in some years, and almost not at all in others.", font(PEN, 17), INK)
    elif active == "grasses":
        for a in ((70, 712, 40, 90, 1), (120, 712, 150, 60, 2), (40, 712, 210, -10, 5), (170, 712, 90, 60, 4), (205, 712, 270, 40, 3)):
            grass(im, a[0], a[1], a[2], a[3], ("#7E9A3A", "#93A044", "#6E8C3C")[a[4] % 3], a[4])
        tape(im, 128, 612, 200, 24, -3)
        write(d, 316, 60, "Summer climbs the mountain", font(HAND, 42), INK)
        write(d, 320, 104, "Grass pollen by station, from the lowest to the highest", font(PEN, 16), "#5C4630")
    else:
        write(d, 56, 66, "Notes of the collector" if active == "about" else "The full collection", font(HAND, 40), INK)
        leaf(im, 1010, 100, -28, 96, 60, "#B5533A", "beech", 0.05, 16, 0.045, 9, 5)
    nav(im, d, st, keys, active)


STYLE["cal"] = [18, 1027]                       # the chart of the first page: its first day and its width inside the visual
