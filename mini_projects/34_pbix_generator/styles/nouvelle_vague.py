"""A wall of torn billposters of the 1960s: black-and-white halftone pictures, one spot colour a sheet, hand-painted capitals, a strip of film along the foot with the pages as metro tickets."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, oval, tabs, write

BLACK, PAPER, YELLOW, RED, BLUE, PINK, GREEN = "#151413", "#F6F2E7", "#F8C808", "#DF2A1B", "#1F50B0", "#F2648C", "#2FA37A"
SPOT = dict(map=YELLOW, season=RED, streets=BLUE, emily=PINK, snail=GREEN, details=YELLOW, about=RED)
STYLE = dict(tab_boxes=[[42 + i * 173, 674, 156, 30] for i in range(7)], tab_size=12, body=[150, 118, 980, 500], font="Trebuchet MS", NAVY=BLACK, TEAL=BLUE, ACCENT=RED, INK=BLACK, MUTED="#3E3A36", BG=PAPER, CARD=PAPER, EDGE=PAPER,
             nav_text=BLACK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#F6B9A8", RED), heat_text="ink", donut_bottom=True, series=[BLACK, RED, BLUE, YELLOW, GREEN, PINK, "#8C867C", "#C9C2B4"])


def noise(h, w, cell, seed):
    """Soft noise from 0 to 1, one hill about every `cell` pixels."""
    a = np.random.default_rng(seed).random((max(2, h // cell + 2), max(2, w // cell + 2))) * 255
    return np.asarray(Image.fromarray(a.astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255


def ragged(pts, seed, rough):
    """The torn line around the corners: big bites and small fibres."""
    r, out = random.Random(seed), []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        ln = math.hypot(x1 - x0, y1 - y0)
        n, v = max(2, int(ln / 5)), 0
        for i in range(n):
            t = i / n
            v = v * 0.86 + r.uniform(-rough, rough) * 0.5
            a, b = -(y1 - y0) / ln, (x1 - x0) / ln
            k = v + r.uniform(-0.7, 0.7)
            out.append((x0 + (x1 - x0) * t + a * k, y0 + (y1 - y0) * t + b * k))
    return out


def sheet(im, pts, fill, seed=1, rough=4, rim=5):
    """A torn poster: shadow, white fibre at the edge, colour. Returns the mask of the coloured part."""
    def mask(q):
        m = Image.new("L", im.size)
        ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in q], fill=255)
        return m
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    grow = [(x + math.copysign(rim, x - cx), y + math.copysign(rim, y - cy)) for x, y in pts]
    base = mask(ragged(grow, seed, rough))
    sh = base.resize((W, H)).filter(ImageFilter.GaussianBlur(5)).resize(im.size).point(lambda v: round(v * 0.5))
    im.paste("#000000", (5 * S, 7 * S), sh)
    im.paste("#FFFFFF", (0, 0), base)
    top = mask(ragged(pts, seed + 50, rough))
    im.paste(fill, (0, 0), top)
    return top


def paint(im, x, y, text, size, fill, face="GILSANUB.TTF", tilt=0, seed=1, width=None, wob=0.03, dry=0.16):
    """Capitals painted with a flat brush: the edge wobbles and the brush runs dry; x = left, y = middle. Returns the right end."""
    f = font(face, size)
    if width:
        while f.getlength(text) > width * S:
            size -= 1
            f = font(face, size)
    l, t, q, b = f.getbbox(text)
    pad = round(size * S * 0.18)
    m = Image.new("L", (q - l + 2 * pad, b - t + 2 * pad))
    ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255)
    a = np.asarray(m, float)
    h, w = a.shape
    k = size * S * wob
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = ((noise(h, w, round(size * S * 0.22), seed + i) - 0.5) * 3 * k for i in (1, 2))
    a = a[np.clip(yy + dy, 0, h - 1).astype(int), np.clip(xx + dx, 0, w - 1).astype(int)]
    g = np.random.default_rng(seed).random((max(2, h // 5), max(2, w // 130 + 2))) * 255
    g = np.asarray(Image.fromarray(g.astype("uint8")).resize((w, h), Image.BILINEAR), float) / 255
    a = a * np.clip((g * 0.55 + noise(h, w, 120, seed + 7) * 0.65 - dry) * 9, 0, 1)
    m = Image.fromarray(a.astype("uint8")).rotate(tilt, Image.BICUBIC, expand=True)
    im.paste(fill, (round(x * S) - pad, round(y * S) - m.height // 2), m)
    return x + (q - l) / S


def halftone(im, x, y, grey, cell=5.5, ink=BLACK, clip=None):
    """A grey picture (PIL L, 1 px = 1 unit) printed as dots at 45 degrees; white stays empty."""
    a = np.asarray(grey.filter(ImageFilter.GaussianBlur(1)), float) / 255
    layer = Image.new("L", im.size)
    d = ImageDraw.Draw(layer)
    h, w = a.shape
    s = cell / math.sqrt(2)
    for j in range(int(h / s) + 1):
        for i in range(int(w / s) + 1):
            if (i + j) % 2:
                continue
            u, v = i * s, j * s
            k = 1 - a[min(h - 1, int(v)), min(w - 1, int(u))]
            if k > 0.03:
                r = cell * math.sqrt(k) * 0.74
                d.ellipse(((x + u - r) * S, (y + v - r) * S, (x + u + r) * S, (y + v + r) * S), fill=255)
    if clip is not None:
        layer = Image.composite(layer, Image.new("L", im.size), clip)
    im.paste(ink, (0, 0), layer)


def grey(w, h, base=255):
    g = Image.new("L", (w, h), base)
    return g, ImageDraw.Draw(g)


def shade(g, lo=0.0, hi=1.0, ang=0):
    """Light from the left: the picture gets paler or darker across."""
    a = np.asarray(g, float)
    h, w = a.shape
    t = (np.mgrid[0:h, 0:w][1] * math.cos(ang) / w + np.mgrid[0:h, 0:w][0] * math.sin(ang) / h)
    return Image.fromarray(np.clip(255 - (255 - a) * (lo + (hi - lo) * t), 0, 255).astype("uint8"))


def camera(k=1.0):
    """An old film camera on its tripod."""
    g, d = grey(360, 400)
    for x in (70, 180, 280):
        d.line((180, 230, x, 400), fill=20, width=13)
    d.rectangle((150, 222, 212, 246), fill=10)
    for cx, r in ((130, 66), (252, 56)):
        d.ellipse((cx - r, 78 - r, cx + r, 78 + r), fill=25)
        d.ellipse((cx - r + 9, 78 - r + 9, cx + r - 9, 78 + r - 9), fill=130)
        for i in range(5):
            a = i * math.tau / 5 + 0.3
            px, py = cx + math.cos(a) * r * 0.52, 78 + math.sin(a) * r * 0.52
            d.ellipse((px - r * 0.2, py - r * 0.2, px + r * 0.2, py + r * 0.2), fill=245)
        d.ellipse((cx - 8, 70, cx + 8, 86), fill=10)
    d.rectangle((82, 134, 282, 226), fill=45)
    d.rectangle((94, 146, 196, 214), fill=110)
    d.rectangle((210, 150, 268, 172), fill=190)
    d.polygon([(282, 160), (318, 148), (318, 212), (282, 200)], fill=30)
    d.polygon([(318, 140), (356, 122), (356, 236), (318, 220)], fill=70)
    d.rectangle((52, 150, 82, 170), fill=20)
    return g


def lamp_and_umbrella():
    g, d = grey(330, 400)
    d.rectangle((52, 90, 62, 400), fill=20)
    d.polygon([(34, 40), (80, 40), (70, 92), (44, 92)], fill=120)
    d.polygon([(28, 40), (86, 40), (57, 14)], fill=20)
    d.rectangle((40, 370, 74, 400), fill=20)
    d.pieslice((92, 120, 322, 350), 180, 360, fill=40)
    for i, v in enumerate((90, 30, 130)):
        d.pieslice((150 + i * 0 - 0, 120, 264, 350), 180 + i * 60, 240 + i * 60, fill=v)
    for i in range(4):
        x = 92 + i * 57.5
        d.pieslice((x, 216, x + 57.5, 254), 180, 360, fill=255)
    d.line((207, 120, 207, 372), fill=15, width=7)
    d.arc((207, 354, 239, 386), 0, 180, fill=15, width=7)
    r = random.Random(5)
    for _ in range(70):
        x, y = r.uniform(80, 330), r.uniform(0, 118)
        d.line((x, y, x - 7, y + 22), fill=110, width=2)
    return g


def car():
    """A small open car from the side."""
    g, d = grey(420, 190)
    d.polygon([(10, 118), (30, 88), (130, 78), (300, 76), (392, 92), (412, 118), (408, 146), (14, 146)], fill=60)
    d.polygon([(142, 78), (176, 30), (186, 30), (158, 78)], fill=20)
    d.line((178, 32, 236, 76), fill=140, width=4)
    d.polygon([(238, 78), (250, 54), (296, 58), (302, 78)], fill=20)
    d.rectangle((24, 112, 404, 118), fill=220)
    d.ellipse((12, 92, 36, 114), fill=235)
    for x in (92, 330):
        d.ellipse((x - 40, 104, x + 40, 184), fill=255)
        d.ellipse((x - 35, 109, x + 35, 179), fill=15)
        d.ellipse((x - 18, 126, x + 18, 162), fill=200)
    return g


def beret():
    """A beret, sunglasses and a scarf; nobody is under them."""
    g, d = grey(330, 380)
    d.ellipse((24, 40, 306, 160), fill=25)
    d.ellipse((60, 58, 200, 110), fill=95)
    d.rectangle((158, 22, 168, 52), fill=20)
    d.rounded_rectangle((76, 136, 262, 158), 10, fill=70)
    for x in (48, 176):
        d.rounded_rectangle((x, 196, x + 108, 270), 32, fill=10)
        d.polygon([(x + 20, 206), (x + 48, 206), (x + 26, 262), (x + 10, 244)], fill=150)
    d.arc((140, 200, 192, 250), 180, 360, fill=10, width=9)
    d.polygon([(66, 312), (264, 312), (240, 360), (90, 360)], fill=40)
    for i in range(6):
        d.line((84 + i * 32, 312, 96 + i * 26, 360), fill=235, width=8)
    d.polygon([(190, 340), (262, 336), (300, 380), (226, 380)], fill=60)
    return g


def blob(d, im, x, y, k, fill):
    d.ellipse(((x - k) * S, (y - k) * S, (x + k) * S, (y + k) * S), fill=fill)


def snail(im, d, x, y, k):
    """The snail of the districts: twenty numbers wind out from the middle of the shell."""
    g, q = grey(round(560 * k), round(480 * k))
    p = lambda a: [(u * k, v * k) for u, v in a]
    q.polygon(p([(20, 420), (90, 392), (150, 380), (420, 380), (440, 330), (452, 268), (480, 244), (520, 250), (538, 282), (526, 326), (508, 372), (484, 424), (440, 446), (60, 446)]), fill=90)
    q.line(p([(494, 252), (486, 190)]), fill=30, width=round(8 * k))
    q.line(p([(516, 254), (536, 196)]), fill=30, width=round(8 * k))
    for u, v in ((486, 188), (537, 194)):
        q.ellipse((u * k - 9 * k, v * k - 9 * k, u * k + 9 * k, v * k + 9 * k), fill=15)
    halftone(im, x, y, g, 5)
    cx, cy, R = x + 250 * k, y + 212 * k, 196 * k
    oval(d, cx, cy, R + 6 * k, BLACK)
    oval(d, cx, cy, R, PAPER)
    pts = []
    for i in range(400):
        t = i / 399
        a = 0.5 + t * math.tau * 2.85
        r = R * (0.05 + 0.95 * t ** 0.86)
        pts.append(((cx + math.cos(a) * r) * S, (cy + math.sin(a) * r) * S))
    d.line(pts, fill=BLACK, width=round(7 * k * S), joint="curve")
    for n in range(1, 21):                       # the numbers sit in the middle of the channel, half a turn of the spiral further in
        t = ((n + 1.6) / 22.6) ** 0.62
        a = 0.5 + t * math.tau * 2.85
        r = R * (0.05 + 0.95 * t ** 0.86) - R * 0.155
        f = font("GILSANUB.TTF", (15 + 9 * t) * k)
        if n == 16:
            oval(d, cx + math.cos(a) * r, cy + math.sin(a) * r, 23 * k, RED)
        write(d, cx + math.cos(a) * r, cy + math.sin(a) * r, str(n), f, "#FFFFFF" if n == 16 else BLACK, "mm")


def wall(im, d):
    """Plaster with what is left of older posters."""
    box(d, 0, 0, W, H, "#8F897F")
    r = random.Random(12)
    for i in range(26):
        x, y, w, h = r.uniform(-60, W), r.uniform(-60, 640), r.uniform(70, 260), r.uniform(60, 220)
        c = r.choice(["#B9B2A5", "#D8D1C1", "#5E5952", "#C8A93A", "#A8473B", "#4D6796", "#E9E3D4", "#76706A"])
        sheet(im, [(x, y), (x + w, y + r.uniform(-20, 20)), (x + w + r.uniform(-30, 30), y + h), (x + r.uniform(-30, 30), y + h)], c, 100 + i, 9, 3)


def strip(im, d, st, keys, active):
    box(d, 0, 654, W, 66, "#0E0D0C")
    for i in range(0, 64):
        for y in (658, 711):
            box(d, 4 + i * 20, y, 10, 6, "#D9D3C5", 1.5)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on = keys[i] == active
        c = RED if on else "#F1E3B4"
        box(d, x, y - 4, w, h + 8, c, 3)
        for j in range(5):                       # punched edges of the stub
            for u in (x, x + w):
                oval(d, u, y + j * h / 4, 2.6, "#0E0D0C")
        box(d, x + 8, y - 4, w - 16, 3, "#FFFFFF" if on else "#7A5230")
        box(d, x + 8, y + h + 1, w - 16, 3, "#FFFFFF" if on else "#7A5230")
        if on:
            oval(d, x + w - 15, y + h / 2, 5, "#0E0D0C")


def scene(im, d, st, keys, active, title, data):
    wall(im, d)
    c = SPOT.get(active, YELLOW)
    if active == "map":
        m = sheet(im, [(-20, -20), (452, -20), (436, 668), (-20, 668)], YELLOW, 3, 6)
        halftone(im, 22, 268, camera(), 4.6, clip=m)
        paint(im, 24, 64, "15,852", 104, BLACK, tilt=2, seed=4, width=392)
        paint(im, 26, 150, "SHOOTS", 78, RED, tilt=2, seed=6, width=370)
        paint(im, 26, 222, "IN ALL, 2016 TO 2025", 34, BLACK, tilt=2, seed=8, width=380)
        sheet(im, [(424, 26), (1252, 12), (1262, 630), (438, 642)], PAPER, 9, 5)
    elif active == "season":
        m = sheet(im, [(-20, -20), (1300, -20), (1300, 268), (640, 330), (-20, 300)], RED, 13, 7)
        paint(im, 30, 88, "OCTOBER", 170, PAPER, tilt=2, seed=3, width=830, dry=0.13)
        paint(im, 40, 210, "THE MONTH TO SHOOT", 60, BLACK, tilt=1.5, seed=5, width=640)
        halftone(im, 930, -20, lamp_and_umbrella(), 4.6, clip=m)
        sheet(im, [(30, 262), (640, 250), (650, 634), (22, 640)], PAPER, 21, 5)
        sheet(im, [(676, 300), (1254, 288), (1246, 636), (684, 630)], PAPER, 25, 5)
    elif active == "streets":
        m = sheet(im, [(690, -20), (1300, -20), (1300, 668), (720, 668)], BLUE, 33, 7)
        paint(im, 742, 62, "RUE DE", 82, PAPER, tilt=-2, seed=4, width=330)
        paint(im, 742, 158, "RIVOLI", 140, YELLOW, tilt=-2, seed=9, width=510)
        halftone(im, 826, 190, car(), 4.6, "#0B1A3A", m)
        sheet(im, [(22, 24), (712, 14), (724, 630), (16, 640)], PAPER, 37, 5)
        sheet(im, [(742, 378), (1254, 390), (1246, 636), (752, 630)], PAPER, 39, 5)
    elif active == "emily":
        m = sheet(im, [(330, -20), (846, -20), (806, 668), (366, 668)], PINK, 43, 7)
        halftone(im, 446, 262, beret(), 4.6, clip=m)
        paint(im, 416, 82, "EMILY", 150, BLACK, tilt=3, seed=4, width=366)
        paint(im, 420, 170, "30 TIMES ON", 48, PAPER, tilt=2, seed=5, width=356)
        paint(im, 420, 216, "ONE SQUARE", 48, PAPER, tilt=2, seed=6, width=356)
        sheet(im, [(-20, 34), (392, 22), (404, 610), (-20, 624)], PAPER, 47, 5)
        sheet(im, [(806, 60), (1300, 44), (1300, 634), (794, 624)], PAPER, 49, 5)
    elif active == "snail":
        sheet(im, [(-20, -20), (1300, -20), (1300, 668), (-20, 668)], GREEN, 53, 5)
        snail(im, d, 20, 176, 1.0)
        paint(im, 30, 62, "THE CITY", 92, PAPER, tilt=1.5, seed=4, width=520)
        paint(im, 32, 138, "IS A SNAIL", 72, BLACK, tilt=1.5, seed=5, width=500)
        sheet(im, [(640, 20), (1256, 34), (1248, 632), (628, 640)], PAPER, 57, 5)
    else:
        sheet(im, [(-20, -20), (900, -20), (860, 300), (-20, 260)], c, 61 if active == "details" else 63, 7)
        paint(im, 34, 46, "EVERY SHOOT" if active == "details" else "SMALL PRINT", 72, BLACK if active == "details" else PAPER, tilt=1, seed=5, width=620)
        sheet(im, [(120, 98), (1158, 90), (1166, 634), (112, 640)], PAPER, 67, 5)
    grain = (0.96 + 0.045 * noise(H * S, W * S, 90, 2) + 0.035 * noise(H * S, W * S, 4, 3))[..., None]
    im.paste(Image.fromarray(np.clip(np.asarray(im, float) * np.minimum(grain, 1.04), 0, 255).astype("uint8")))
    strip(im, d, st, keys, active)
