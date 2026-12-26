"""A poster of the Polish school: free brush painting in wine, ochre, teal and off-white; a surreal painted figure on every page with letters growing out of it; the pages are brush strokes down the left edge."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font, tabs, write

INK, WHITE, WINE, OCHRE, TEAL, ROSE, SAGE, NIGHT = "#231A1C", "#F4ECD9", "#84213A", "#D39A2D", "#1E6A6C", "#D9897B", "#A9B79A", "#2A2333"
FAT, TEXT = "COOPBL.TTF,ROCKB.TTF,georgiab.ttf", "trebucbd.ttf"
SPOT = [TEAL, WINE, OCHRE, "#4B5D8A", "#8A7B3A", ROSE, "#5F3A5C"]
STYLE = dict(tab_boxes=[[20, 388 + i * 46, 122, 32] for i in range(7)], tab_size=12, body=[190, 122, 1040, 562], font="Trebuchet MS", NAVY=INK, TEAL=TEAL, ACCENT=WINE, INK=INK, MUTED="#3D3034", BG=WHITE, CARD=WHITE, EDGE="#D8CBAF",
             nav_text="#FFFFFF", nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(WHITE, "#E5B868", WINE), heat_text="ink", donut_bottom=True, series=[TEAL, WINE, "#C58316", "#4B5D8A", "#8A7B3A", ROSE])
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
_t = {}


def bristle(kind):
    """Streaks of a brush over the whole page: 0 along x, 1 along y, 2 and 3 slanted; about -1 to 1."""
    if kind not in _t:
        g = np.random.default_rng(kind + 11)
        big = (2400, 2400)
        lay = lambda a, b, k: np.asarray(Image.fromarray((g.random((a, b)) * 255).astype("uint8")).resize(big, Image.BICUBIC), np.float32) / 255 * k
        a = lay(520, 14, 1.0) + lay(160, 9, 1.0) + lay(26, 14, .8)
        a = (a - a.mean()) / (2.2 * a.std())
        p = Image.fromarray(((a * .5 + .5).clip(0, 1) * 255).astype("uint8"))
        p = p.rotate([0, 90, 32, -28][kind], resample=Image.BICUBIC)
        c = {0: 0, 1: 0}.get(kind, 380)
        p = p.crop((c, c, 2400 - c, 2400 - c)).resize((W * S, W * S)).crop((0, 0, W * S, H * S))
        _t[kind] = np.asarray(p, np.float32) / 127.5 - 1
    return _t[kind]


def paint(im, draw, colour, kind=0, rough=.6, amp=20, soft=3, second=None):
    """Lay what draw(d) puts on a mask as thick paint: a torn dry edge, streaks of the brush, a little of a second colour."""
    m = Image.new("L", im.size, 0)
    draw(ImageDraw.Draw(m))
    b = m.getbbox()
    if not b:
        return
    p = 8 * S
    b = (max(0, b[0] - p), max(0, b[1] - p), min(W * S, b[2] + p), min(H * S, b[3] + p))
    k = np.asarray(m.crop(b).filter(ImageFilter.GaussianBlur(soft * S / 2)), np.float32) / 255
    t = bristle(kind)[b[1]:b[3], b[0]:b[2]]
    a = np.clip((k + t * rough * .5 * (k < .97) - .5) * 5 + .5, 0, 1)[..., None]
    c = rgb(colour) + t[..., None] * amp
    if second:
        c = c + (rgb(second) - rgb(colour)) * np.clip((t - .25) * 1.3, 0, .75)[..., None]
    under = np.asarray(im.crop(b), np.float32)
    im.paste(Image.fromarray((under * (1 - a) + c * a).clip(0, 255).astype("uint8")), b[:2])


def smooth(p, closed=True, n=12):
    out, m = [], len(p)
    at = (lambda i: p[i % m]) if closed else (lambda i: p[min(m - 1, max(0, i))])
    for i in range(m if closed else m - 1):
        a, b, c, e = at(i - 1), at(i), at(i + 1), at(i + 2)
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out + ([] if closed else [p[-1]])


def blob(im, pts, colour, kind=0, curve=True, **k):
    q = [(a * S, b * S) for a, b in (smooth(pts) if curve else pts)]
    paint(im, lambda d: d.polygon(q, fill=255), colour, kind, **k)


def stroke(im, pts, w0, w1, colour, kind=0, **k):
    p = smooth(pts, False)

    def go(d):
        for i, (x, y) in enumerate(p):
            r = (w0 + (w1 - w0) * i / len(p)) / 2 * S
            d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=255)
            if i:
                d.line((p[i - 1][0] * S, p[i - 1][1] * S, x * S, y * S), fill=255, width=round(2 * r))
    paint(im, go, colour, kind, **k)


def disc(im, x, y, a, b, colour, kind=0, **k):
    paint(im, lambda d: d.ellipse(((x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S), fill=255), colour, kind, **k)


def glyph(d, x, y, ch, size, ang):
    f = font(FAT, size)
    n = round(size * 2 * S)
    t = Image.new("L", (n, n), 0)
    ImageDraw.Draw(t).text((n // 2, n // 2), ch, font=f, fill=255, anchor="mm")
    d._image.paste(255, (round(x * S - n / 2), round(y * S - n / 2)), t.rotate(ang, resample=Image.BICUBIC))


def letter(im, x, y, ch, size, ang, colour, kind=0):
    def go(d):
        glyph(d, x, y, ch, size, ang)
    paint(im, go, colour, kind, rough=.35, amp=14, soft=1.2)


def lettering(im, x, y, text, size, colour, width=None, seed=1, right=False):
    """Hand-painted words: every letter a little turned and moved."""
    d = ImageDraw.Draw(im)
    f = fit(d, text, FAT, size, width or 1200)
    size, r = f.size / S, random.Random(seed)
    x = x - d.textlength(text, font=f) / S if right else x

    def go(q):
        u = x
        for i, c in enumerate(text):
            adv = (d.textlength(text[:i + 1], font=f) - d.textlength(text[:i], font=f)) / S
            if c != " ":
                n = round(size * 2.2 * S)
                t = Image.new("L", (n, n), 0)
                ImageDraw.Draw(t).text((n // 2, round(n * .62)), c, font=font(FAT, size * r.uniform(.96, 1.05)), fill=255, anchor="ms")
                t = t.rotate(r.uniform(-4, 4), resample=Image.BICUBIC)
                q._image.paste(255, (round((u + adv / 2) * S - n / 2), round((y + size * .34 + r.uniform(-.03, .03) * size) * S - n * .62)), t)
            u += adv
    paint(im, go, colour, 0, rough=.3, amp=14, soft=1)


def ground(im, colour, second, kind=2):
    t = bristle(kind)[..., None]
    c = rgb(colour) + t * 13 + (rgb(second) - rgb(colour)) * np.clip((t - .3) * .8, 0, .4)
    im.paste(Image.fromarray(c.clip(0, 255).astype("uint8")), (0, 0))


def patch(im, x, y, w, h, colour=WHITE, seed=1):
    """A calm painted field for a chart, with an uneven outline."""
    r = random.Random(seed)
    j = lambda q=9: r.uniform(-q, q)
    p = [(x + j(), y + j()), (x + w * .35, y + j()), (x + w * .7, y + j()), (x + w + j(), y + j()), (x + w + j(), y + h * .5), (x + w + j(), y + h + j()), (x + w * .6, y + h + j()), (x + w * .3, y + h + j()), (x + j(), y + h + j()), (x + j(), y + h * .5)]
    blob(im, p, colour, 0, curve=False, amp=6, rough=.9, soft=6)


def eye(im, x, y, r, iris=TEAL, look=0, lid=INK):
    blob(im, [(x - r, y), (x - r * .4, y - r * .55), (x + r * .4, y - r * .55), (x + r, y), (x + r * .4, y + r * .5), (x - r * .4, y + r * .5)], WHITE, 0, amp=8)
    disc(im, x + look * r * .25, y, r * .42, r * .46, iris, 1)
    disc(im, x + look * r * .3, y, r * .2, r * .22, INK, 0, amp=4)
    stroke(im, [(x - r * 1.05, y + r * .02), (x - r * .4, y - r * .6), (x + r * .4, y - r * .6), (x + r * 1.05, y + r * .02)], r * .14, r * .2, lid)


def lips(im, x, y, w, colour=WINE):
    blob(im, [(x - w, y), (x - w * .45, y - w * .32), (x, y - w * .18), (x + w * .45, y - w * .32), (x + w, y), (x + w * .4, y + w * .42), (x - w * .4, y + w * .42)], colour, 0, amp=14)
    stroke(im, [(x - w * .85, y + 1), (x, y + w * .08), (x + w * .85, y + 1)], w * .06, w * .08, INK)


def lines(im, x, y, rows, size, colour, gap=1.4, anchor="lm"):
    d = ImageDraw.Draw(im)
    for i, t in enumerate(rows):
        write(d, x, y + i * size * gap, t, font(TEXT, size), colour, anchor)


def flower(im):
    cx, cy = 372, 286
    stroke(im, [(cx + 4, cy + 80), (cx - 14, 480), (cx + 16, 610), (cx - 4, 740)], 30, 46, TEAL, 1, second=SAGE)
    blob(im, [(368, 640), (300, 560), (196, 548), (170, 590), (240, 640), (330, 676)], TEAL, 3, second=SAGE)
    blob(im, [(378, 668), (440, 580), (560, 560), (596, 596), (520, 660), (420, 700)], TEAL, 2, second=SAGE)
    for i, c in enumerate("NATALIANIKODEM"):
        a = math.radians(-90 + (i + .5) * 360 / 14)
        u, v, n1, n2 = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        R = 236 if i % 2 else 252
        at = lambda r, s: (cx + u * r + n1 * s, cy + v * r + n2 * s)
        boy = i > 6
        blob(im, [at(70, -16), at(150, -46), at(R - 26, -44), at(R, 0), at(R - 26, 44), at(150, 46), at(70, 16)], (TEAL if i % 2 else "#2F7F7B") if boy else (WINE if i % 2 else "#9C2F49"), 2 + i % 2, second=OCHRE if i % 3 else ROSE)
        letter(im, *at(188, 0), c, 62, -math.degrees(a) - 90, WHITE if i % 4 else "#F2C75B")
    disc(im, cx, cy, 112, 116, OCHRE, 2, second="#F0C766")
    disc(im, cx, cy + 2, 92, 98, "#EFD3A8", 1, second=ROSE)
    eye(im, cx - 38, cy - 16, 28, TEAL, 1)
    eye(im, cx + 40, cy - 16, 28, WINE, 1)
    stroke(im, [(cx + 2, cy - 14), (cx + 12, cy + 22), (cx - 4, cy + 26)], 5, 7, WINE)
    lips(im, cx + 2, cy + 56, 30)


def bird(im):
    """One bird with two heads: hers looks left, his looks right."""
    for s, c, c2 in ((-1, WINE, ROSE), (1, NIGHT, "#4B5D8A")):
        x = lambda v: 706 + s * v
        blob(im, [(x(-4), 470), (x(70), 440), (x(92), 340), (x(60), 262), (x(52), 210), (x(74), 164), (x(40), 134), (x(6), 168), (x(-2), 250), (x(-10), 340)], c, 1, second=c2)
        blob(im, [(x(66), 146), (x(112), 164), (x(64), 180)], OCHRE, 0, curve=False)
        eye(im, x(38), 166, 17, OCHRE, s)
        for i in range(3):
            stroke(im, [(x(24 + i * 14), 300 + i * 30), (x(58 + i * 6), 330 + i * 30), (x(82), 320 + i * 34)], 8, 4, OCHRE if i % 2 else WHITE)
        stroke(im, [(x(26), 440), (x(24), 500), (x(48), 506)], 8, 6, OCHRE)
        blob(im, [(x(14), 146), (x(2), 104), (x(24), 124), (x(32), 92), (x(40), 128)], OCHRE, 0, curve=False)


def person(im, x, y, ch, colour, head, up=True):
    """A painted acrobat whose head is a letter."""
    k = 1 if up else -1
    q = lambda a, b: (x + a, y + b * k)
    for p in ([q(-10, 20), q(-46, -20), q(-40, -72)], [q(10, 20), q(48, -8), q(62, -58)]):
        stroke(im, p, 17, 11, colour, 1)
    for p in ([q(-8, 96), q(-44, 126), q(-30, 178)], [q(8, 96), q(44, 116), q(54, 170)]):
        stroke(im, p, 21, 12, NIGHT, 1)
    blob(im, [q(-22, 0), q(22, 0), q(32, 60), q(20, 110), q(-20, 110), q(-32, 60)], colour, 1, second=ROSE)
    disc(im, *q(0, -38), 40, 40, head, 2, second=OCHRE)
    letter(im, *q(0, -38), ch, 52, 0 if up else 168, WHITE)


def walker(im):
    """The letter A goes for a walk."""
    stroke(im, [(976, 540), (950, 600), (964, 668)], 26, 20, "#EFD3A8", 1)
    stroke(im, [(1148, 540), (1180, 600), (1160, 668)], 26, 20, "#EFD3A8", 1)
    blob(im, [(936, 660), (984, 660), (980, 694), (900, 696), (904, 680)], OCHRE, 0, curve=False)
    blob(im, [(1138, 660), (1186, 660), (1226, 682), (1228, 696), (1142, 694)], OCHRE, 0, curve=False)
    blob(im, [(1020, 176), (1112, 176), (1226, 560), (1112, 560), (1092, 476), (1026, 476), (1004, 560), (894, 560)], TEAL, 1, curve=False, second=SAGE)
    blob(im, [(1062, 300), (1086, 396), (1036, 396)], WINE, 0, curve=False)
    eye(im, 1064, 254, 38, OCHRE, -1)
    lips(im, 1060, 436, 32, "#C4495B")
    stroke(im, [(930, 440), (890, 400), (900, 340)], 18, 12, "#EFD3A8", 1)
    stroke(im, [(1186, 430), (1234, 440), (1240, 500)], 18, 12, "#EFD3A8", 1)
    for x, y, c, z, a in ((906, 306, "K", 44, 14), (1000, 140, "Z", 40, 16), (1062, 128, "L", 46, -4), (1124, 144, "H", 40, -18)):
        letter(im, x, y, c, z, a, OCHRE)


def tree(im):
    stroke(im, [(478, 560), (486, 640), (470, 740)], 74, 96, "#6A3A2C", 1, second=OCHRE)
    r = random.Random(4)
    for i in range(44):
        a = i * math.tau / 44
        x, y = 486 + math.cos(a) * 304, 330 + math.sin(a) * 268
        u, v = math.cos(a + .5), math.sin(a + .5)
        n = r.uniform(54, 74)
        blob(im, [(x - u * n * .5, y - v * n * .5), (x - v * 15, y + u * 15), (x + u * n, y + v * n), (x + v * 15, y - u * 15)], r.choice([TEAL, TEAL, "#2F7F7B", WINE, OCHRE]), 2 + i % 2, second=SAGE)
    disc(im, 486, 330, 304, 270, "#E9E6CF", 0, amp=6, rough=.8, soft=6)
    eye(im, 462, 644, 19, TEAL, 1); eye(im, 504, 644, 19, TEAL, 1)
    lips(im, 484, 682, 20)


def scene(im, d, st, keys, active, title, data):
    f = st["pages"].get(active, {}).get("facts", {})
    if active == "overview":
        ground(im, WHITE, "#E7D3A6", 2)
        flower(im)
        lettering(im, 652, 66, "From Natalia", 70, WINE, 590, 3)
        lettering(im, 652, 132, "to Nikodem", 70, TEAL, 590, 5)
        lines(im, 656, 556, f["a"], 17, WINE)
        lines(im, 950, 556, f["b"], 17, TEAL)
    elif active == "topten":
        ground(im, TEAL, "#2F8580", 3)
        patch(im, 168, 112, 420, 372, seed=2)
        patch(im, 826, 112, 420, 372, seed=3)
        patch(im, 168, 526, 1078, 176, "#EBD9AE", 4)
        bird(im)
        lettering(im, 170, 56, "She sings Zofia, he sings Nikodem", 48, "#F2C75B", 1070, 2)
    elif active == "fashion":
        ground(im, OCHRE, "#E6B95A", 2)
        patch(im, 480, 114, 766, 580, seed=5)
        lettering(im, 170, 60, "Leon climbs, Natalia falls", 54, WINE, 1070, 7)
        for x in (192, 282):
            stroke(im, [(x, 372), (x + 4, 240), (x - 2, 118)], 9, 9, "#6A3A2C", 1)
        for i in range(7):
            stroke(im, [(192, 142 + i * 34), (282, 140 + i * 34)], 7, 7, "#6A3A2C", 0)
        person(im, 236, 222, "L", TEAL, NIGHT)
        person(im, 390, 280, "N", WINE, "#5F2438", False)
        lines(im, 184, 466, f["a"], 16, NIGHT)
        lines(im, 184, 584, f["b"], 16, "#5F1830")
    elif active == "letters":
        ground(im, WINE, "#9C2F49", 3)
        patch(im, 168, 112, 696, 270, seed=8)
        patch(im, 168, 408, 696, 288, seed=9)
        walker(im)
        lettering(im, 170, 56, "Girls lost a letter", 54, WHITE, 700, 4)
    elif active == "regions":
        ground(im, "#C9D3C6", "#E3DDBE", 2)
        tree(im)
        patch(im, 838, 196, 410, 500, seed=6)
        lettering(im, 836, 64, "Nikodem rules", 52, WINE, 410, 6)
        lines(im, 840, 112, f["a"], 17, INK)
    else:
        ground(im, SAGE if active == "about" else "#E2BC72", WHITE, 2)
        patch(im, 168, 104, 1080, 594, "#FAF5E8", 3)
        lettering(im, 170, 52, {"details": "All the names, one by one", "about": "About these names"}[active], 48, WINE if active == "about" else TEAL, 1000, 5)
        for i, c in enumerate("AZ"):
            letter(im, 60 + i * 44, 120 + i * 60, c, 90, 10 - i * 24, [WINE, TEAL][i])
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on, c = keys[i] == active, ["#A8452F", "#1A5557", "#8F5A12", "#6B2440", "#3E4D78", "#5F3A5C", "#4C5A33"][i]
        j = (i * 37 % 7) - 3
        c = "#F2C75B" if on else c
        if on:
            stroke(im, [(x + 2, y + h / 2 + j), (x + w / 2, y + h / 2 - j), (x + w + 14, y + h / 2 + j)], h + 10, h + 4, INK, 0, rough=.9)
        stroke(im, [(x + 4, y + h / 2 + j), (x + w / 2, y + h / 2 - j), (x + w + (6 if on else -2), y + h / 2 + j)], h + 2, h - 6, c, 0, rough=.9, amp=12)
