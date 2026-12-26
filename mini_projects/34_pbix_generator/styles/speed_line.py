"""Italian futurism: a fast train as shards of repeated diagonal shapes in blue, steel and orange. Everything leans forward, speed lines run into slanted chart fields, slanted capitals; the pages are the windows of the train at the foot."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, font

NAVY, BLUE, SKY, STEEL, PALE, CREAM, ORANGE, AMBER, OXIDE = "#0C2340", "#1C5586", "#5F9BBF", "#93A9B4", "#D3DDDD", "#F5EAD6", "#EF5A1A", "#F9A54C", "#8C2B10"
K = .20                                                                 # the lean of every field: 20 to the right for 100 up
RISE = .045                                                             # the train climbs a little
roof = lambda x: 662 - RISE * x
WIN = [[34 + i * 126, 684 - i * 126 * RISE, 106, 24] for i in range(7)]
STYLE = dict(tab_boxes=[[x, round(y), w, h] for x, y, w, h in WIN], tab_size=12, body=[170, 108, 920, 484], font="Trebuchet MS", NAVY=NAVY, TEAL=BLUE, ACCENT=ORANGE, INK=NAVY, MUTED="#3B4E60", BG=CREAM, CARD=CREAM, EDGE=STEEL,
             nav_text="#F2F5F2", nav_active_text=NAVY, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FBF3E4", "#F6B777", "#E0531B"), heat_text="ink", donut_bottom=True, series=[NAVY, ORANGE, SKY, OXIDE, AMBER, BLUE, STEEL, "#C98B4A"])
MAP = lambda lon, lat: (650 + (lon + 5.9) * 33.8, 202 + (48.85 - lat) * 48.2)                                                        # degrees to the page, as the chart of the page Star draws them
CITY = [("PARIS", 2.37, 48.85, 0), ("BREST", -4.48, 48.39, -1), ("LILLE", 3.07, 50.64, 1), ("STUTTGART", 9.18, 48.78, 1), ("FRANKFURT", 8.66, 50.11, 1), ("ZURICH", 8.54, 47.38, 1), ("MILAN", 9.2, 45.48, 1), ("NICE", 7.26, 43.7, 1), ("MARSEILLE", 5.38, 43.3, 1), ("BARCELONA", 2.14, 41.38, 1), ("TOULOUSE", 1.45, 43.61, -1), ("BORDEAUX", -.56, 44.83, -1), ("NANTES", -1.54, 47.22, -1)]
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def shard(im, pts, a, b, ang=0.0, alpha=1.0, power=1.0):
    """A flat facet with an airbrushed run from colour a to b along the angle; alpha may be a pair (start, end)."""
    p = [(x * S, y * S) for x, y in pts]
    x0, y0 = max(0, int(min(q[0] for q in p))), max(0, int(min(q[1] for q in p)))
    x1, y1 = min(im.width, int(max(q[0] for q in p)) + 2), min(im.height, int(max(q[1] for q in p)) + 2)
    if x1 <= x0 or y1 <= y0:
        return
    m = Image.new("L", (x1 - x0, y1 - y0)); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in p], fill=255)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); v = [x * c + y * s for x, y in p]; lo, hi = min(v), max(v)
    t = np.clip((np.arange(x0, x1, dtype="float32")[None] * c + np.arange(y0, y1, dtype="float32")[:, None] * s - lo) / max(1, hi - lo), 0, 1) ** power
    px = rgb(a).astype("float32") * (1 - t[..., None]) + rgb(b).astype("float32") * t[..., None]
    q = alpha if isinstance(alpha, tuple) else (alpha, alpha)
    im.paste(Image.fromarray(px.astype("uint8")), (x0, y0), Image.fromarray((np.asarray(m) * (q[0] + (q[1] - q[0]) * t)).astype("uint8")))


def lean(x, y, w, h, k=K):
    """A parallelogram with the foot at x, y + h and the top pushed forward."""
    return [(x + k * h, y), (x + w + k * h, y), (x + w, y + h), (x, y + h)]


def fan(im, cx, cy, r, a0, a1, n, pairs, alpha=1.0, seed=1):
    """Shards that burst from one point, uneven in width."""
    rnd = random.Random(seed); cut = [0] + sorted((i + rnd.uniform(-.32, .32)) / n for i in range(1, n)) + [1]
    P = lambda t: (cx + r * math.cos(math.radians(a0 + (a1 - a0) * t)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * t)))
    for i in range(n):
        a, b = pairs[i % len(pairs)]; mid = a0 + (a1 - a0) * (cut[i] + cut[i + 1]) / 2
        shard(im, [(cx, cy), P(cut[i]), P(cut[i + 1])], a, b, mid + (72 if i % 2 else -72), alpha)


def speed(im, x, y, w, h, n, colours, seed=1, slope=-RISE, thick=(1, 7)):
    """Long thin needles that run forward."""
    r = random.Random(seed)
    for _ in range(n):
        a, b, l, t = x + r.uniform(-.1, .7) * w, y + r.random() * h, r.uniform(.25, .75) * w, r.uniform(*thick); c = r.choice(colours)
        shard(im, [(a, b), (a + l, b + slope * l - t / 2), (a + l, b + slope * l + t / 2)], c, c, 0, (0, .95))


def field(im, x, y, w, h, colour=CREAM, trail=(ORANGE, BLUE, AMBER, STEEL, NAVY), step=15, pad=8, k=None):
    """The calm field for one chart (the rectangle fits inside); its own shape is repeated behind it like a movement."""
    k = min(K, 68 / h) if k is None else k
    x, y, w, h = x - pad - k * (h + 2 * pad), y - pad, w + 2 * pad + k * (h + 2 * pad), h + 2 * pad
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([((a + 7) * S, (b + 9) * S) for a, b in lean(x, y, w, h, k)], fill=120)
    im.paste(Image.new("RGB", im.size, "#07131F"), (0, 0), m.filter(ImageFilter.GaussianBlur(14)))
    for i in range(len(trail), 0, -1):
        q = i * step + i * i * 1.4; cut = i * 9
        shard(im, lean(x - q + k * -cut, y + cut, 90, h - cut * 1.5, k), trail[i - 1], NAVY if trail[i - 1] != NAVY else BLUE, 80, 1, 1.8)
    shard(im, lean(x, y, w, h, k), colour, colour)


def slant(im, x, y, text, size, colour, width=None, echo=(), gap=9, k=.25, fnt="FRAHV.TTF", end=None):
    """Slanted capitals on the base line y; `echo` are the colours of the copies left behind. `end` = second colour from top to foot."""
    d = ImageDraw.Draw(im); f = font(fnt, size)
    while width and d.textlength(text, font=f) > (width - k * size * .7) * S:
        size -= .5; f = font(fnt, size)
    b = d.textbbox((0, 0), text, font=f, anchor="ls"); p = 6; h, up = b[3] - b[1] + 2 * p, -b[1] + p; w = int(b[2] - b[0] + 2 * p + k * h) + 2
    m = Image.new("L", (int(w), int(h))); ImageDraw.Draw(m).text((p - b[0], up), text, font=f, fill=255, anchor="ls")
    m = m.transform(m.size, Image.AFFINE, (1, k, -k * up, 0, 1, 0), Image.BICUBIC)
    at = lambda q: (round((x - q) * S) - p, round(y * S) - int(up))
    for i in range(len(echo), 0, -1):
        im.paste(Image.new("RGB", m.size, echo[i - 1]), at(i * gap), m)
    if end:
        t = np.linspace(0, 1, m.height)[:, None, None]; px = np.repeat(rgb(colour) * (1 - t) + rgb(end) * t, m.width, 1); im.paste(Image.fromarray(px.astype("uint8")), at(0), m)
    else:
        im.paste(Image.new("RGB", m.size, colour), at(0), m)


def nose(x, base, l, h):
    """The profile of the engine, pointing right."""
    up = []
    for i in range(61):
        u = i / 60; q = max(0, (u - .12) / .88); up.append((x + u * l, base - h * (.13 + .87 * max(0, 1 - q ** 1.9) ** .92)))
    return [(x, base)] + [p for p in up if p[0] - x >= .2 * (base - p[1])] + [(x + l * 1.004, base - h * .06), (x + l * .985, base)]


def train(im, keys, active):
    """Carriages pass at the foot of every page; the first page shows the engine and the last one the tail."""
    i0 = keys.index(active); first, last = i0 == 0, i0 == len(keys) - 1
    x0, x1 = (12 if last else -20), (930 if first else 1300)
    y = lambda x, o=0: roof(x) + o
    body = lambda a, b, p, q: [(a + (720 - y(a, p)) * K * 0, y(a, p)), (b, y(b, p)), (b, y(b, q)), (a, y(a, q))]
    shard(im, body(x0 - (0 if last else 0), x1, -4, 130), NAVY, NAVY)
    shard(im, body(x0, x1, 0, 130), "#EEF2EF", STEEL, 86)
    if first:
        n = nose(916, 726, 346, 105); shard(im, n, "#F4F6F2", STEEL, 84)
        shard(im, [(1040, 631), (1092, 640), (1142, 664), (1066, 660)], NAVY, BLUE, 20)
        shard(im, [(1048, 634), (1066, 637), (1088, 659), (1070, 658)], SKY, NAVY, 60, .8)
        shard(im, [(928, 672), (1240, 698), (1246, 704), (928, 679)], ORANGE, AMBER); shard(im, [(928, 682), (1250, 707), (1261, 722), (928, 726)], BLUE, NAVY, 90)
        shard(im, [(1186, 688), (1226, 694), (1222, 699), (1184, 696)], "#FFF6D8", AMBER)
    shard(im, body(x0, x1, 52, 58), ORANGE, AMBER); shard(im, body(x0, x1, 61, 130), BLUE, NAVY, 90)
    for j in range(10):
        x = 34 + j * 126
        if x > (900 if first else 1240):
            break
        w, t = 106, 662 + 20 - RISE * x; k = .22
        on = j == i0
        P = [(x - 4 + k * 28, t - 3), (x + w + 2 + k * 28, t - 3 - RISE * w), (x + w - 2, t + 27 - RISE * w * .6), (x - 8, t + 27)]
        if on:
            shard(im, [(a - 7, b) for a, b in P], OXIDE, OXIDE); shard(im, P, "#FFD08A", AMBER, 70)
        else:
            shard(im, P, NAVY, "#17406A", 60); 
            if j > 6:
                shard(im, [(x + 30, t - 4), (x + 52, t - 5), (x + 34, t + 26), (x + 12, t + 26)], SKY, BLUE, 40, .7)
    if last:
        shard(im, [(x0 - 1, 0 + y(0) - 6), (x0 + 5, y(0) - 6), (x0 + 5, 720), (x0 - 1, 720)], NAVY, NAVY)


def engines(im):
    """The engine again and again, larger and earlier."""
    for i in range(6, 0, -1):
        a, b = [(NAVY, SKY), (ORANGE, AMBER), (BLUE, PALE), (OXIDE, ORANGE), (STEEL, CREAM), (NAVY, BLUE)][i - 1]
        shard(im, nose(826 - i * 23, 724, 430 + i * 17 - i * i, 108 + i * 52), a, b, -58, 1, 1.25)


def grain(im, seed=4, k=7):
    g = np.random.default_rng(seed).normal(0, k, (H * S // 2, W * S // 2)).astype("float32")
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]; im.paste(Image.fromarray(np.clip(np.asarray(im, "float32") + g, 0, 255).astype("uint8")))


def scene(im, d, st, keys, active, title, data):
    at = [q[:4] for q in next((p.get("free", []) for k, p in st["pages"].items() if k == active), [])] if isinstance(st.get("pages"), dict) else []
    all_ = [(0, 0), (W, 0), (W, H), (0, H)]
    if active == "sixth":
        shard(im, all_, "#F9D9A6", ORANGE, 24)
        fan(im, 1300, 700, 1700, 178, 268, 15, [(ORANGE, AMBER), (AMBER, CREAM), ("#D94A12", ORANGE), (CREAM, "#F7BD78")], seed=3)
        speed(im, 400, 300, 900, 330, 26, [CREAM, NAVY, OXIDE, "#FFFFFF"], 5, -.10)
        engines(im); grain(im)
        slant(im, 62, 176, "1 IN 6", 176, NAVY, 600, (ORANGE, CREAM, BLUE, AMBER, PALE), 13)
        slant(im, 640, 92, "CAME", 60, NAVY, 230); slant(im, 624, 156, "LATE", 76, OXIDE, 230)
        slant(im, 60, 216, "OF ALL FAST TRAINS IN FRANCE, JANUARY TO SEPTEMBER 2026", 24, NAVY, 740, k=.2, fnt="FRADM.TTF")
    elif active == "star":
        shard(im, all_, "#133A63", "#071628", 60)
        cx, cy = MAP(2.37, 48.85)
        fan(im, cx, cy, 1500, 0, 360, 34, [("#0E2F52", "#1A4C79"), ("#0A213C", "#133E67"), ("#16456F", "#0C2946"), ("#091B31", "#0F3154")], seed=6)
        speed(im, -60, 330, 640, 300, 16, [ORANGE, SKY, STEEL], 8, -.10)
        grain(im, 5, 4)
        for n, lon, lat, side in CITY[1:]:
            x, y = MAP(lon, lat); f = font("FRADM.TTF", 13.5); ImageDraw.Draw(im).text(((x + side * 11) * S, (y + (12 if n == "BARCELONA" else 23 if n == "MARSEILLE" else 3)) * S), n, font=f, fill="#F5EAD6", anchor="mm" if n == "MARSEILLE" else "lm" if side > 0 else "rm")
        slant(im, 52, 172, "58%", 170, ORANGE, 440, (OXIDE, BLUE, SKY, BLUE), 12, end=AMBER)
        slant(im, 54, 214, "LATE FROM PARIS TO STUTTGART.", 26, CREAM, 460, k=.2, fnt="FRADM.TTF")
        slant(im, 48, 246, "ZURICH TO PARIS: ONLY 8%.", 26, SKY, 460, k=.2, fnt="FRADM.TTF")
    elif active == "long":
        shard(im, all_, PALE, STEEL, 30)
        for i in range(11):                                             # rails and wheels: circles cut in slices
            r = 640 - i * 56; a, b = [(STEEL, PALE), (SKY, PALE), (BLUE, SKY), (PALE, "#FFFFFF")][i % 4]
            shard(im, [(1180 + r * math.cos(t / 40 * math.pi * 2) * 1.12 - i * 14, 330 + r * math.sin(t / 40 * math.pi * 2)) for t in range(40)], a, b, 25 + i * 31)
        fan(im, 1100, 330, 1500, 158, 204, 8, [(CREAM, STEEL), (STEEL, PALE), (SKY, STEEL)], .75, 9)
        speed(im, 0, 20, 1200, 600, 24, [NAVY, ORANGE, "#FFFFFF"], 3, -.05)
        grain(im, 6)
        slant(im, 54, 84, "FOUR HOURS: 8% LATE", 74, BLUE, 760, (PALE, SKY), 7)
        slant(im, 96, 150, "50 MINUTES: 28% LATE", 74, ORANGE, 790, (CREAM,), 7)
        slant(im, 912, 72, "ZURICH TO PARIS", 26, BLUE, 330, k=.2, fnt="FRADM.TTF"); slant(im, 912, 142, "ARRAS TO PARIS", 26, OXIDE, 330, k=.2, fnt="FRADM.TTF")
    elif active == "summer":
        shard(im, all_, BLUE, NAVY, 100)
        for i in range(13):                                             # a wave of leaning slabs
            x = -140 + i * 118; t = 250 - 170 * math.sin(i / 12 * math.pi) + (i % 2) * 40
            a, b = [(ORANGE, NAVY), (AMBER, OXIDE), (SKY, BLUE), (STEEL, NAVY)][i % 4]; shard(im, lean(x, t, 104, 760 - t, .28), a, b, 82, 1, .9)
        speed(im, 0, 60, 1280, 520, 20, [CREAM, AMBER, SKY], 12, -.14)
        grain(im, 7)
        slant(im, 952, 124, "JUNE", 124, CREAM, 310, (ORANGE, BLUE, SKY), 9)
        slant(im, 940, 184, "2026", 60, AMBER, 310)
        shard(im, lean(904, 200, 330, 78, .2), NAVY, NAVY)
        slant(im, 934, 232, "22% CAME LATE: THE WORST", 23, CREAM, 300, k=.2, fnt="FRADM.TTF"); slant(im, 928, 262, "OF 141 MONTHS", 23, CREAM, 300, k=.2, fnt="FRADM.TTF")
    elif active == "blame":
        shard(im, all_, CREAM, "#E9C79A", 60)
        fan(im, -40, 760, 1800, -92, 2, 13, [(CREAM, AMBER), (PALE, STEEL), (CREAM, "#F6CB94"), (SKY, PALE), (AMBER, ORANGE)], seed=12)
        speed(im, 0, 0, 1200, 240, 16, [NAVY, ORANGE, OXIDE], 6, -.08)
        grain(im, 8)
        slant(im, 890, 170, "84%", 160, OXIDE, 380, (AMBER, CREAM, BLUE, STEEL), 11, end=ORANGE)
        slant(im, 872, 212, "OF THE BLAME, IN ALL,", 28, NAVY, 400, k=.2, fnt="FRADM.TTF"); slant(im, 865, 246, "GOES TO FOUR CAUSES", 28, NAVY, 400, k=.2, fnt="FRADM.TTF")
    else:
        det = active == "details"
        shard(im, all_, STEEL if det else ORANGE, NAVY if det else AMBER, 40)
        fan(im, 1320 if det else -30, -30, 1900, 92 if det else 0, 178 if det else 88, 12, [(BLUE, SKY), (STEEL, PALE), (NAVY, BLUE)] if det else [(ORANGE, AMBER), (AMBER, CREAM), (OXIDE, ORANGE)], seed=15)
        speed(im, 0, 20, 1280, 600, 18, [CREAM, NAVY, ORANGE], 9, -.07); grain(im, 9)
        slant(im, 150, 78, "EVERY MONTH, EVERY LINE" if det else "HOW LATE IS LATE?", 62, CREAM if det else NAVY, 900, (NAVY, ORANGE) if det else (CREAM, OXIDE), 7)
        field(im, *st["body"], CREAM, k=.10)
    for i, (x, y, w, h) in enumerate(at):
        h = 500 if active == "summer" and i == 0 else h                 # the table ends before its box
        field(im, x, y, w, h, "#0B2542" if active == "star" else CREAM, trail=(ORANGE, BLUE, AMBER, STEEL, NAVY) if i == 0 else (NAVY, AMBER, SKY)) if not (active == "star" and i == 0) else None
    train(im, keys, active)
