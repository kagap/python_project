"""A spell book: the first page is its closed cover (dark leather tooled in gold, five gems in a ring), inside are vellum leaves with gold initials and hairline ivy, a painted night, a canon table with arches and a row of roundels; the pages are silk ribbons that hang out at the right."""
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, gradient, oval, tabs, write

INK, VELLUM, GOLD, LEATHER = "#2A1B2E", "#F5EBD2", "#D9A62E", "#2B1231"
WINE = "#A32638"
GEM = ["#E9B949", "#2F80ED", "#3D3350", "#E5383B", "#2E9E4F"]            # white, blue, black, red, green
RIB = ["#C8962A", "#2A62B8", "#B23A6B", "#8E2F2B", "#2B7A48", "#6A4A94", "#4E5968"]
PAGE = 1122                                                                # right edge of the book
STYLE = dict(tab_boxes=[[1140, 62 + i * 88, 122, 36] for i in range(7)], tab_size=12, body=[62, 128, 1000, 526], font="Georgia", NAVY=INK, TEAL="#6A4A94", ACCENT="#A32638", INK=INK, MUTED="#57465A", BG=VELLUM, CARD="#FBF5E6", EDGE=VELLUM,
             nav_text="#FFFFFF", nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FBF5E6", "#EFCB7A", "#C97BA6"), heat_text="ink", donut_bottom=True, series=["#6A4A94", "#2F80ED", "#E9A820", "#2E9E4F", "#E5383B", "#17A2A2", "#C2447A", "#8D99AE"])
CAPS, PAL, PALB, ITAL = "CASTELAR.TTF", "pala.ttf", "palab.ttf", "palai.ttf"


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return "#%02X%02X%02X" % tuple(round(p + (q - p) * t) for p, q in zip(rgb(a), rgb(b)))


def poly(d, pts, fill, line=0, ink=INK):
    p = [(x * S, y * S) for x, y in pts]
    d.polygon(p, fill=fill)
    if line:
        d.line([*p, p[0], p[1]], fill=ink, width=max(1, round(line * S)), joint="curve")


def path(d, pts, fill, w=1.0):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=max(1, round(w * S)), joint="curve")


def grain(im, x, y, w, h, colour, amount, seed, soft=2, blotch=0.0):
    """A field of one colour with the unevenness of skin."""
    r = np.random.default_rng(seed)
    a, b = round(w * S), round(h * S)
    n = np.asarray(Image.fromarray(r.integers(0, 255, (b // soft + 1, a // soft + 1), dtype=np.uint8)).resize((a, b), Image.BICUBIC), float) / 255 - 0.5
    m = np.asarray(Image.fromarray(r.integers(0, 255, (7, 11), dtype=np.uint8)).resize((a, b), Image.BICUBIC), float) / 255 - 0.5
    f = np.array(rgb(colour), float)[None, None] * (1 + (n * amount + m * blotch)[..., None])
    im.paste(Image.fromarray(f.clip(0, 255).astype(np.uint8)), (round(x * S), round(y * S)))


_gold = []


def foil(im, paint, dark="#5C3B08", lift=1.0):
    """Gold leaf where paint(draw) draws: a sheen that runs across, a dark lower edge and a light upper one."""
    if not _gold:
        yy, xx = np.mgrid[0:H * S:4, 0:W * S:4] / S
        t = 0.5 + 0.5 * np.sin((xx * 0.8 + yy * 1.3) / 38) * np.cos((xx - yy) / 71)
        a, b = np.array(rgb("#C08A1E"), float), np.array(rgb("#FBE08C"), float)
        _gold.append(Image.fromarray((a + (b - a) * t[..., None]).astype(np.uint8)).resize((W * S, H * S), Image.BICUBIC))
    m = Image.new("L", im.size, 0)
    paint(ImageDraw.Draw(m))
    k = max(1, round(lift * S / 1.6))
    im.paste(Image.new("RGB", im.size, dark), (0, 0), ImageChops.offset(m, k, k))
    im.paste(Image.new("RGB", im.size, "#FFF6CF"), (0, 0), ImageChops.offset(m, -max(1, k // 2), -max(1, k // 2)))
    im.paste(_gold[0], (0, 0), m)


def ring(d, x, y, r, w, fill=255):
    d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), outline=fill, width=max(1, round(w * S)))


def frame(d, x, y, w, h, line, fill=255):
    d.rectangle((x * S, y * S, (x + w) * S, (y + h) * S), outline=fill, width=max(1, round(line * S)))


def shade(im, x, y, w, h, blur=12, dark=120, round_=False):
    m = Image.new("L", im.size, 0)
    q = ImageDraw.Draw(m)
    (q.ellipse if round_ else q.rectangle)((x * S, y * S, (x + w) * S, (y + h) * S), fill=dark)
    a = (max(0, round((x - 3 * blur) * S)), max(0, round((y - 3 * blur) * S)), min(W * S, round((x + w + 3 * blur) * S)), min(H * S, round((y + h + 3 * blur) * S)))
    im.paste(Image.new("RGB", (a[2] - a[0], a[3] - a[1]), "#0B0410"), a[:2], m.crop(a).filter(ImageFilter.GaussianBlur(blur * S / 2)))


def gem(im, d, x, y, r, c, bezel=True):
    """A cut stone in a gold setting."""
    if bezel:
        oval(d, x + r * 0.08, y + r * 0.12, r * 1.36, "#1B0B10")
        oval(d, x, y, r * 1.32, "#7A5110")
        oval(d, x - r * 0.03, y - r * 0.04, r * 1.26, "#F0C95A")
        oval(d, x, y, r * 1.1, "#5C3B08")
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            oval(d, x + math.cos(a) * r * 1.17, y + math.sin(a) * r * 1.17, r * 0.17, "#FBE08C")
    pt = lambda q, a: (x + math.cos(a) * r * q, y + math.sin(a) * r * q)
    for k in range(8):
        a, b = math.pi / 8 + k * math.pi / 4, math.pi / 8 + (k + 1) * math.pi / 4
        m = (a + b) / 2
        t = math.cos(m + math.pi * 0.72)                                   # light from the upper left
        poly(d, [pt(1, a), pt(1, b), pt(0.6, b), pt(0.6, a)], mix(c, "#FFFFFF", 0.55 * t) if t > 0 else mix(c, "#000000", -0.5 * t))
        poly(d, [pt(0.6, a), pt(0.6, b), pt(0, a)], mix(c, "#FFFFFF", 0.22 + 0.2 * math.cos(3 * m)))
    poly(d, [pt(0.5, 3.5), pt(0.5, 4.3), pt(0.18, 4.6), pt(0.2, 3.2)], mix(c, "#FFFFFF", 0.8))


def star(d, x, y, r, c, n=8, q=0.34):
    poly(d, [(x + (r if i % 2 == 0 else r * q) * math.cos(math.pi * i / n - math.pi / 2), y + (r if i % 2 == 0 else r * q) * math.sin(math.pi * i / n - math.pi / 2)) for i in range(2 * n)], c)


# ---------------------------------------------------------------- hairline ivy with gold leaves
def ivy(im, d, x, y, w, h, seed, step=34):
    """Fills a strip with pen spirals; each hair ends in a small gold leaf, some in a flower."""
    r, tall, leaves = random.Random(seed), h > w, []
    n = max(1, round((h if tall else w) / step))
    band, size = (w if tall else h), (h if tall else w) / n
    at = lambda u, v: (x + v, y + u) if tall else (x + u, y + v)
    path(d, [at(i * size / 8, band / 2 + band * 0.27 * math.sin(i / 8 * math.pi)) for i in range(n * 8 + 1)], "#4A3550", 1.1)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        cu, cv, big = (i + 0.5) * size, band / 2 - s * band * 0.06, min(size * 0.52, band * 0.36)
        pts = [(cu + math.cos(s * (t / 40 * 9.5 + 1.2)) * big * (1 - 0.8 * t / 40), cv + math.sin(s * (t / 40 * 9.5 + 1.2)) * big * (1 - 0.8 * t / 40)) for t in range(41)]
        path(d, [at(*p) for p in pts], "#4A3550", 0.8)
        for t in range(1, 30, 5):
            u, v = pts[t]
            a = math.atan2(v - cv, u - cu) + 0.5 * s
            k = big * 0.34
            u2, v2 = u + math.cos(a) * k, v + math.sin(a) * k
            if 3 < v2 < band - 3 and 3 < u2 < size * n - 3:
                path(d, [at(u, v), at(u2, v2)], "#4A3550", 0.6)
                leaves.append((*at(u2, v2), r.uniform(0, 6.3)))
        fx, fy = at(cu, cv)
        c = [GEM[1], GEM[3], GEM[4], "#C2447A"][(i + seed) % 4]
        for k in range(5):
            oval(d, fx + math.cos(k * math.tau / 5) * 4.2, fy + math.sin(k * math.tau / 5) * 4.2, 3.4, c)
        leaves.append((fx, fy, 9))

    def paint(m):
        for lx, ly, a in leaves:
            if a == 9:
                oval(m, lx, ly, 2.4, 255)
            else:
                for k in range(3):
                    oval(m, lx + math.cos(a + k * math.tau / 3) * 1.9, ly + math.sin(a + k * math.tau / 3) * 1.9, 2.0, 255)
    foil(im, paint, lift=0.5)


def initial(im, d, x, y, q, letter, field, second):
    """A gold capital on a quartered field with white pen work, in a gold frame."""
    box(d, x, y, q, q, field)
    box(d, x + q / 2, y, q / 2, q / 2, second)
    box(d, x, y + q / 2, q / 2, q / 2, second)
    pale = mix(field, "#FFFFFF", 0.55)
    for cx, cy, s in ((0.25, 0.25, 1), (0.75, 0.25, -1), (0.25, 0.75, -1), (0.75, 0.75, 1)):
        pts = [(x + q * cx + math.cos(s * t / 9) * q * 0.21 * (1 - t / 95), y + q * cy + math.sin(s * t / 9) * q * 0.21 * (1 - t / 95)) for t in range(90)]
        path(d, pts, pale, 1.2)
        for t in range(6, 60, 9):
            oval(d, *pts[t], 2.2, pale)
    f = font(CAPS + ",palab.ttf", q * 0.8)
    write(d, x + q / 2 + 2, y + q / 2 + 3, letter, f, "#160A18", "mm")
    foil(im, lambda m: (write(m, x + q / 2, y + q / 2, letter, f, 255, "mm"), frame(m, x, y, q, q, 5)), lift=1.3)


def ribbon(im, d, st, keys, active):
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        y -= 4                                                             # the letters of a tab sit a little high
        on = k == active
        c, x0, x1 = (VELLUM if on else RIB[i % 7]), PAGE - 6, x + w + (12 if on else 4)
        shade(im, x0, y + 5, x1 - x0, h, 5, 150)
        poly(d, [(x0, y), (x1, y), (x1 - 13, y + h / 2), (x1, y + h), (x0, y + h)], c)
        for q in (3.2, h - 3.2):
            path(d, [(x0, y + q), (x1 - (10 if on else 5), y + q)], RIB[i % 7] if on else mix(c, "#FFFFFF", 0.45), 1.1)
        for q in range(8):                                                 # the fold where the silk leaves the book
            box(d, x0 + q, y, 1, h, mix(c, "#000000", 0.5 - q * 0.06))


def leaf(im, d):
    """An open vellum leaf on a dark table."""
    grain(im, 0, 0, W, H, "#1C1119", 0.35, 3, 3, 0.4)
    shade(im, 0, 0, PAGE + 6, H, 14, 210)
    for q in range(5):
        box(d, 0, 0, PAGE + 10 - q * 2, H, ["#8E7A55", "#E2D3AE", "#A6906A", "#EBDDBB", "#B8A47C"][q])
    grain(im, 0, 0, PAGE, H, VELLUM, 0.045, 11, 3, 0.07)


def clasp(im, d, x, y, sx, sy):
    """A pierced metal corner of the cover."""
    p = lambda a, b: (x + sx * a, y + sy * b)
    pts = [p(0, 0), p(112, 0), p(104, 16), p(84, 24), p(66, 26), p(56, 44), p(44, 56), p(26, 66), p(24, 84), p(16, 104), p(0, 112)]
    foil(im, lambda m: poly(m, pts, 255), lift=2)
    for a, b, r in ((78, 11, 4), (11, 78, 4), (44, 30, 4), (30, 44, 4)):
        oval(d, *p(a, b), r, LEATHER)
    foil(im, lambda m: oval(m, *p(24, 24), 11, 255), lift=2)


def cover(im, d, st, active):
    grain(im, 0, 0, W, H, "#120A12", 0.3, 3, 3, 0.4)
    for q in range(26):                                                    # the block of leaves behind the cover
        box(d, 0, 12, PAGE + 13 - q * 0.5, H - 24, "#CDBB92" if q % 2 else "#8E7A55")
    shade(im, 0, 4, PAGE, H - 8, 6, 200)
    grain(im, 0, 0, PAGE, H, LEATHER, 0.42, 8, 4, 0.5)
    pens = Image.new("L", im.size, 0)
    m = ImageDraw.Draw(pens)
    for i in range(-12, 30):                                               # blind tooling: a lattice pressed into the leather
        for s in (1, -1):
            a = i * 62
            path(m, [(a if s == 1 else a + 720, 0), (a + 720 if s == 1 else a, 720)], 70, 1.4)
    im.paste(Image.new("RGB", im.size, "#0E0412"), (0, 0), pens)
    x, y = 392, 360
    shade(im, x - 332, y - 326, 664, 664, 12, 200, True)

    def tool(m):
        frame(m, 14, 14, PAGE - 28, H - 28, 3)
        frame(m, 22, 22, PAGE - 44, H - 44, 1)
        ring(m, x, y, 334, 3)
        for k in range(100):
            a = k * math.tau / 100
            oval(m, x + math.cos(a) * 326, y + math.sin(a) * 326, 2.4, 255)
        ring(m, x, y, 319, 24)
    foil(im, tool, lift=1.4)
    for k in range(60):                                                    # engraved teeth on the ring
        a = k * math.tau / 60
        path(d, [(x + math.cos(a) * 299, y + math.sin(a) * 299), (x + math.cos(a + .05) * 315, y + math.sin(a + .05) * 315), (x + math.cos(a + .1) * 299, y + math.sin(a + .1) * 299)], "#7A5110", 1.1)
    skin = Image.new("RGB", im.size)
    grain(skin, x - 296, y - 296, 592, 592, "#F8F0DB", 0.04, 5, 3, 0.06)
    disc = Image.new("L", im.size, 0)
    oval(ImageDraw.Draw(disc), x, y, 295, 255)
    im.paste(skin, (0, 0), disc)
    ring(d, x, y, 295, 2, "#5C3B08")
    for k, c in enumerate(GEM):
        a = -math.pi / 2 + k * math.tau / 5
        gem(im, d, x + math.cos(a) * 307, y + math.sin(a) * 307, 25, c)
    for a in ((0, 0, 1, 1), (PAGE, 0, -1, 1), (0, H, 1, -1), (PAGE, H, -1, -1)):
        clasp(im, d, *a)
    big = fit(d, "32,605", "CASTELAR.TTF", 90, 330)
    foil(im, lambda m: (write(m, 923, 112, "32,605", big, 255, "mm"), write(m, 923, 172, "CARDS IN ALL", font(CAPS, 24), 255, "mm"), path(m, [(770, 200), (895, 200)], 255, 1.4), path(m, [(951, 200), (1076, 200)], 255, 1.4), star(m, 923, 200, 11, 255)), lift=1.2)
    bx, by, bw, bh = st["pages"][active]["free"][1][:4]
    shade(im, bx - 14, by - 10, bw + 28, bh + 20, 7, 190)
    foil(im, lambda m: box(m, bx - 16, by - 12, bw + 32, bh + 24, 255), lift=1.4)
    grain(im, bx - 11, by - 7, bw + 22, bh + 14, "#F8F0DB", 0.04, 6, 3, 0.05)


def pairs(im, d):
    leaf(im, d)
    ivy(im, d, 8, 14, 44, 692, 2, 46)
    initial(im, d, 70, 34, 158, "T", "#23479A", "#A32638")
    write(d, 248, 64, "en pairs of colours,", font(PALB, 45), INK)
    write(d, 248, 116, "ten nearly equal shares", font(PALB, 45), "#A32638")
    write(d, 250, 164, "From 436 to 507 cards a pair, of all cards", font(ITAL, 21), INK)
    x, y, r = 960, 146, 100
    p = [(x + math.cos(-math.pi / 2 + k * math.tau / 5) * r, y + math.sin(-math.pi / 2 + k * math.tau / 5) * r) for k in range(5)]
    foil(im, lambda m: [path(m, [p[a], p[b]], 255, 2.6) for a in range(5) for b in range(a)], lift=0.9)
    for q, c in zip(p, GEM):
        gem(im, d, *q, 20, c)
    two = [(2, 4), (2, 3), (1, 2), (1, 4), (1, 3), (3, 4), (0, 2), (0, 1), (0, 4), (0, 3)]           # in alphabetical order, as in the chart
    for i, (a, b) in enumerate(two):
        cx = PAIR_X[0] + i * PAIR_X[1]
        gem(im, d, cx - 10, 640, 9.5, GEM[a])
        gem(im, d, cx + 13, 640, 9.5, GEM[b])
    foil(im, lambda m: (box(m, 742, 270, 354, 402, 255)), lift=1.4)
    box(d, 747, 275, 344, 392, "#FBF5E6")


PAIR_X = (111, 61.4)


def dragon(im, d, x, y, k):
    """A long gold and red dragon with open wings that flies to the left."""
    q = lambda pts: [(x + a * k, y + b * k) for a, b in pts]
    body = [(60 + t * 3.6, 112 + 22 * math.sin(t / 12) + t * 0.22) for t in range(0, 96)]
    wing = lambda s, dx, dy: [(130 + dx, 112 + dy), (150 + dx, 40 + dy), (205 + dx, -12 + dy), (290 + dx, -34 + dy), (262 + dx, 8 + dy), (300 + dx, 24 + dy), (254 + dx, 44 + dy), (272 + dx, 74 + dy), (224 + dx, 76 + dy), (214 + dx, 116 + dy)]
    poly(d, q(wing(1, 34, -8)), "#7E1F2B", 1.4, "#F0C95A")
    for i, (a, b) in enumerate(body):
        r = 15 * math.sin(min(1, (i + 14) / 40) * math.pi / 2) * (1 - (max(0, i - 40) / 58) ** 1.2) + 1.5
        oval(d, x + a * k, y + b * k, (r + 1.6) * k, "#F0C95A")
    for i, (a, b) in enumerate(body):
        r = 15 * math.sin(min(1, (i + 14) / 40) * math.pi / 2) * (1 - (max(0, i - 40) / 58) ** 1.2) + 1.5
        oval(d, x + a * k, y + b * k, r * k, "#C8342F")
    for i in range(3, 90, 5):
        a, b = body[i]
        poly(d, q([(a - 5, b - 9 + i * 0.05), (a + 3, b - 23 + i * 0.13), (a + 7, b - 9 + i * 0.05)]), "#F0C95A")
    w = wing(1, 0, 0)
    poly(d, q(w), "#E0533F", 1.6, "#F0C95A")
    for i in (3, 5, 7):
        path(d, q([w[1], w[i]]), "#F0C95A", 1.4)
    a, b = body[-1]
    poly(d, q([(a - 6, b), (a + 14, b - 18), (a + 30, b), (a + 14, b + 16)]), "#E0533F", 1.2, "#F0C95A")
    poly(d, q([(74, 98), (58, 84), (44, 90), (18, 100), (2, 112), (22, 113), (8, 122), (30, 124), (60, 130), (78, 124)]), "#C8342F", 1.6, "#F0C95A")
    poly(d, q([(60, 88), (84, 62), (74, 94)]), "#F0C95A")
    poly(d, q([(50, 90), (66, 60), (62, 94)]), "#FBE08C")
    oval(d, x + 44 * k, y + 100 * k, 4 * k, "#FBE08C")
    oval(d, x + 43 * k, y + 100 * k, 1.9 * k, "#160A18")
    for s, c in ((1, "#F0C95A"), (0.66, "#F47B30")):
        poly(d, q([(6, 116), (-30 * s, 104), (-24 * s, 114), (-62 * s, 116), (-26 * s, 121), (-34 * s, 132)]), c)
    for a in (150, 215):
        path(d, q([(a, 130), (a + 14, 152), (a + 4, 160)]), "#C8342F", 5 * k)
        for t in (-8, 0, 8):
            path(d, q([(a + 4, 158), (a - 4 + t, 168)]), "#F0C95A", 2 * k)


def night(im, d, st, active):
    leaf(im, d)
    foil(im, lambda m: box(m, 14, 14, PAGE - 28, H - 28, 255), lift=1.4)
    gradient(im, 22, 22, PAGE - 44, H - 44, "#0C1848", "#2C5AA8")
    r = random.Random(4)

    def stars(m):
        for i in range(17):
            for j in range(9):
                x, y = 60 + i * 64 + (32 if j % 2 else 0), 46 + j * 62
                if x < PAGE - 34 and not (y < 200 and x < 500) and not (y > 200 and x < 610):
                    star(m, x, y, 3.4 if r.random() < 0.7 else 5.5, 255, 4, 0.3)
    foil(im, stars, lift=0.4)
    for base, amp, c, seed in ((640, 22, "#24508F", 1), (664, 16, "#1E6A5A", 2), (684, 9, "#174B38", 3)):
        pts = [(22, 698)] + [(x, base + amp * math.sin(x / 90 + seed * 2) + amp * 0.5 * math.sin(x / 37 + seed)) for x in range(22, PAGE - 21, 6)] + [(PAGE - 22, 698)]
        poly(d, pts, c)
    write(d, 50, 74, "One blue creature", font(PALB, 47), "#FFFFFF")
    f = font(PALB, 47)
    foil(im, lambda m: write(m, 50, 128, "in three can fly.", f, 255), lift=1)
    write(d, 52, 176, "Of the green ones, one in 63. All cards.", font(ITAL, 21), "#FFFFFF")
    dragon(im, d, 690, 62, 0.9)
    x, y, w, h = st["pages"][active]["free"][1][:4]
    shade(im, x - 8, y - 4, w + 20, h + 14, 8, 170)
    foil(im, lambda m: box(m, x - 14, y - 12, w + 28, h + 24, 255), lift=1.4)
    grain(im, x - 9, y - 7, w + 18, h + 14, "#FBF5E6", 0.03, 9, 3, 0.04)


ARCH = (115.6, 74.6)                                                          # centre of the first column of the chart and the step


def arcade(im, d):
    """A canon table: one arch for each cost, the columns of the chart stand in them."""
    leaf(im, d)
    x0, step, n = ARCH[0] - ARCH[1] / 2, ARCH[1], 8
    top, foot = 226, 622
    tint = ["#EAD9F0", "#D8E6F8", "#F8DCD8", "#DDEFD9"]
    box(d, x0 - 20, 60, step * n + 40, top - 62, "#23479A")
    for k in range(4):
        cx = x0 + step * (2 * k + 1)
        d.pieslice(((cx - step) * S, (top - step) * S, (cx + step) * S, (top + step) * S), 180, 360, fill=["#A32638", "#2B7A48"][k % 2])
    for i in range(n):
        cx = x0 + step * (i + 0.5)
        c = tint[i % 4]
        box(d, cx - step / 2, top, step, foot - top, "#FBF5E6")
        poly(d, [(cx + math.cos(math.pi + t * math.pi / 30) * step / 2, top + 1 + math.sin(math.pi + t * math.pi / 30) * step / 2) for t in range(31)], c)

    def gild(m):
        frame(m, x0 - 20, 60, step * n + 40, top - 62, 4)
        for i in range(n):
            cx = x0 + step * (i + 0.5)
            m.arc(((cx - step / 2) * S, (top - step / 2) * S, (cx + step / 2) * S, (top + step / 2) * S), 180, 360, fill=255, width=round(4 * S))
        for k in range(4):
            cx = x0 + step * (2 * k + 1)
            m.arc(((cx - step) * S, (top - step) * S, (cx + step) * S, (top + step) * S), 180, 360, fill=255, width=round(5 * S))
        for i in range(n + 1):
            cx = x0 + step * i
            box(m, cx - 9, top - 4, 18, 9, 255)
            box(m, cx - 9, foot - 6, 18, 9, 255)
        box(m, x0 - 20, foot + 2, step * n + 40, 4, 255)
    for i in range(n + 1):                                                 # marble shafts
        cx = x0 + step * i
        box(d, cx - 4.5, top, 9, foot - top, ["#A32638", "#23479A", "#2B7A48"][i % 3])
        for q in range(14):
            path(d, [(cx - 4, top + 14 + q * 28), (cx + 4, top + 24 + q * 28)], "#F5EBD2", 1)
    foil(im, gild, lift=1.1)
    for k in range(4):
        gem(im, d, x0 + step * (2 * k + 1), top - 52, 13, GEM[[3, 0, 4, 1][k]])
    for i in range(9):
        star(d, x0 + step * i, 82, 7, "#F0C95A")
    for q, s in ((x0 + step * 2, 1), (x0 + step * 6, -1)):                 # two peacocks on the roof
        bird(d, q, 58, s)
    write(d, x0 + step * 4, 34, "The cost of a spell", font(ITAL, 27), INK, "mm")
    initial(im, d, 782, 36, 142, "3", "#6A2C70", "#1F6F6A")
    write(d, 940, 64, "is the", font(PALB, 33), INK)
    write(d, 940, 102, "favourite", font(PALB, 33), "#A32638")
    write(d, 940, 140, "price", font(PALB, 33), INK)
    ivy(im, d, 782, 668, 320, 40, 4, 40)


def bird(d, x, y, s):
    p = lambda pts: [(x + s * a, y + b) for a, b in pts]
    poly(d, p([(6, -10), (70, -8), (88, 0), (30, 2)]), "#2B7A48", 0.8)
    for k in range(5):
        oval(d, x + s * (36 + k * 10), y - 4, 2.6, "#F0C95A")
        oval(d, x + s * (36 + k * 10), y - 4, 1.3, "#23479A")
    poly(d, p([(-14, -34), (-6, -30), (-2, -18), (12, -12), (20, -4), (6, 1), (-8, -2), (-12, -14), (-13, -26), (-24, -27)]), "#2A62B8", 0.8)
    oval(d, x - s * 12, y - 30, 1.3, "#FFFFFF")
    for k in (-3, 0, 3):
        path(d, [(x - s * 11, y - 33), (x + s * (k - 9), y - 42)], INK, 0.7)


def head(d, x, y, r, kind):
    """Five small painted heads."""
    skin = dict(human="#F0C9A0", goblin="#C95B3A", zombie="#8FA58C", elf="#F3D3B0", wizard="#EBC29C")[kind]
    k = r / 50
    q = lambda pts: [(x + a * k, y + b * k) for a, b in pts]
    robe = dict(human="#8B8E99", goblin="#5A3A22", zombie="#3D3350", elf="#2B7A48", wizard="#2A62B8")[kind]
    poly(d, q([(-34, 34), (-14, 22), (14, 22), (34, 34), (26, 43), (0, 49), (-26, 43)]), robe, 1)
    if kind in ("goblin", "elf"):
        for s in (1, -1):
            poly(d, q([(s * 16, -6), (s * (44 if kind == "goblin" else 32), -20 if kind == "goblin" else -26), (s * 18, 10)]), skin, 1)
    if kind == "elf":
        poly(d, q([(-21, 26), (-23, -10), (-12, -28), (12, -28), (23, -10), (21, 26)]), "#D9A62E", 1)
    if kind == "wizard":
        poly(d, q([(-20, 6), (-14, 34), (0, 44), (14, 34), (20, 6)]), "#F4F1EA", 1)
    poly(d, q([(math.cos(t / 20 * math.pi) * 19, -2 + math.sin(t / 20 * math.pi) * (23 if t < 21 else 21)) for t in range(41)]), skin, 1)
    for s in (1, -1):
        oval(d, x + s * 7.5 * k, y - 3 * k, 4 * k, "#F0C95A" if kind == "goblin" else "#FFFFFF")
        oval(d, x + s * 7.5 * k, y - 3 * k, 2 * k, INK if kind != "zombie" else "#A32638")
        path(d, q([(s * 3, -9 if kind != "goblin" else -7), (s * 13, -10 if kind != "goblin" else -14)]), INK, 1.4)
    path(d, q([(0, -1), (4 if kind != "goblin" else 8, 7), (0, 8)]), INK, 1.1)
    path(d, q([(-7, 13), (0, 15 if kind != "zombie" else 11), (7, 13)]), "#7E1F2B", 1.5)
    if kind == "human":
        poly(d, q([(-22, 2), (-22, -18), (-12, -30), (12, -30), (22, -18), (22, 2), (18, -10), (-18, -10)]), "#A9AEB9", 1)
        path(d, q([(-20, -14), (20, -14)]), "#F0C95A", 2.4)
    if kind == "goblin":
        for s in (1, -1):
            poly(d, q([(s * 5, 13), (s * 7, 7), (s * 9, 13)]), "#FFFFFF")
    if kind == "zombie":
        path(d, q([(-14, -14), (-2, -20)]), "#4F6650", 1.6)
        for t in range(3):
            path(d, q([(-12 + t * 4, -18 - t * 2), (-9 + t * 4, -12 - t * 2)]), "#4F6650", 1)
        poly(d, q([(-18, -12), (-20, -24), (-8, -22), (-4, -30), (4, -23), (14, -28), (18, -12), (6, -20)]), "#2A1B2E")
    if kind == "wizard":
        poly(d, q([(-27, -10), (-14, -17), (4, -46), (14, -17), (27, -10), (0, -14)]), "#2A62B8", 1)
        star(d, x + 2 * k, y - 25 * k, 5 * k, "#F0C95A", 5, 0.45)
        path(d, q([(-9, 12), (0, 9), (9, 12)]), "#FFFFFF", 3)


def folk(im, d):
    leaf(im, d)
    foil(im, lambda m: box(m, 0, 0, 140, H, 255), lift=1.6)
    for i in range(5):                                                     # a painted diaper behind the heads
        for j in range(26):
            x, y = i * 28 + 14, j * 28 + 10
            poly(d, [(x, y - 13), (x + 13, y), (x, y + 13), (x - 13, y)], "#7E2440" if (i + j) % 2 else "#5C1B3A")
    kinds = [("human", "#C8962A"), ("wizard", GEM[1]), ("zombie", GEM[2]), ("goblin", GEM[3]), ("elf", GEM[4])]
    for i, (k, c) in enumerate(kinds):
        y = 78 + i * 141
        foil(im, lambda m: oval(m, 69, y, 60, 255), lift=1.6)
        oval(d, 69, y, 53, mix(c, "#FFFFFF", 0.25))
        head(d, 69, y + 4, 53, k)
    write(d, 166, 50, "Goblins are red,", font(PALB, 47), WINE)
    write(d, 166, 104, "zombies are black", font(PALB, 47), INK)
    ivy(im, d, 752, 14, 38, 692, 7, 42)


def scene(im, d, st, keys, active, title, data):
    if active == "cover":
        cover(im, d, st, active)
    elif active == "pairs":
        pairs(im, d)
    elif active == "flight":
        night(im, d, st, active)
    elif active == "cost":
        arcade(im, d)
    elif active == "folk":
        folk(im, d)
    else:
        leaf(im, d)
        initial(im, d, 40, 22, 88, active[0].upper(), "#23479A", "#1F6F6A")
        write(d, 146, 66, "All the cards, line by line" if active == "details" else "About this book", font(PALB, 40), INK)
        ivy(im, d, 40, 668, 1040, 42, 3, 42)
    ribbon(im, d, st, keys, active)
