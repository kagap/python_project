"""A laptop lid full of vinyl stickers: brushed graphite metal, die-cut white outlines, curled corners, glossy light, candy colours. Every chart is one big sticker and the pages are small round ones. All faces and things are drawn here."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, gaussian_filter1d, map_coordinates

from pbiart_scenes import H, S, W, font

INK, PLUM, WHITE = "#251A35", "#2B1B45", "#FFFFFF"
PINK, YELLOW, MINT, SKY, ORANGE, VIOLET, RED, LIME = "#FF4FA0", "#FFC91F", "#2FD6A3", "#35B6FF", "#FF7A2F", "#9B5DE5", "#F0384F", "#A8E05F"
SPOTS = [(58, 62), (72, 160), (54, 258), (72, 356), (54, 454), (72, 552), (58, 652)]
TAB = [PINK, YELLOW, MINT, SKY, ORANGE, "#C9A6FF", LIME]
STYLE = dict(tab_boxes=[[x - 40, y - 13, 80, 26] for x, y in SPOTS], tab_size=12, body=[142, 132, 1092, 548], font="Trebuchet MS", NAVY=INK, TEAL="#0E9C8E", ACCENT=PINK, INK=INK, MUTED="#4B4060", BG="#3A3D42", CARD=WHITE, EDGE=WHITE,
             nav_text=INK, nav_active_text=WHITE, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFF6D6", "#FFB3D1", "#FF4FA0"), heat_text="ink", donut_bottom=True, series=[YELLOW, ORANGE, "#2FB36D", RED, "#1E88E5", VIOLET, "#7F93A8", PINK, "#12A5A0"])

rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(rgb(a), rgb(b)))


@lru_cache(None)
def metal():
    """Brushed graphite: long horizontal scratches, a soft light from above and a lit edge."""
    r = np.random.default_rng(4)
    n = gaussian_filter1d(r.normal(0, 1, (H * S, W * S)).astype("f4"), 60, axis=1)
    n = n / n.std() * 4.2 + gaussian_filter1d(r.normal(0, 1, (H * S, 1)).astype("f4"), 1, axis=0) * 3
    y, x = np.mgrid[0:H * S, 0:W * S].astype("f4")
    light = 38 * np.exp(-((x / S - 760 - y / S * 0.45) / 330) ** 2) + 14 * (1 - y / (H * S))
    v = 62 + n + light
    im = np.stack([v, v * 1.02, v * 1.07], -1)
    return np.clip(im, 0, 255).astype("u1")


def sticker(im, art, cx, cy, border=6, angle=0, curl=None, gloss=0.2, shade=0.5):
    """Lay an RGBA picture (scale S) with its middle at cx, cy: white die-cut edge, shine, shadow; curl = (corner, size): the vinyl lifts there and shows its white back."""
    pad = round((border + 26) * S)
    if angle:
        art = art.rotate(angle, Image.BICUBIC, expand=True)
    w, h = art.width + 2 * pad, art.height + 2 * pad
    big = np.zeros((h, w, 4), "f4")
    big[pad:-pad, pad:-pad] = np.asarray(art, "f4")
    a = big[..., 3:] / 255
    body = np.clip(border * S - distance_transform_edt(a[..., 0] < 0.5) + 0.5, 0, 1).astype("f4")
    col = big[..., :3] * a + 253 * (1 - a)
    y, x = np.mgrid[0:h, 0:w].astype("f4")
    t = (x / w * 0.55 + y / h)                                     # a slanted window of light
    shine = gloss * np.clip((0.52 - t) * 18, 0, 1) * np.clip(1.0 - (0.52 - t) * 1.2, 0, 1) + gloss * 0.7 * np.clip((t - 0.58) * 26, 0, 1) * np.clip((0.63 - t) * 26, 0, 1)
    col += (255 - col) * shine[..., None]
    inside = distance_transform_edt(body > 0.5)
    col *= (1 - 0.16 * np.clip(1 - inside / (1.6 * S), 0, 1))[..., None]
    lift = np.zeros_like(body)
    if curl:
        side, c = curl
        n = {"tr": (0.80, -0.60), "br": (0.76, 0.65), "tl": (-0.72, -0.69), "bl": (-0.82, 0.57)}[side]
        p = x * n[0] + y * n[1]
        cut = p[body > 0.5].max() - c * S
        k = 1.22
        u = np.clip((cut - p) / (c * S / k), 0, 1)
        back = map_coordinates(body, [y + (cut - p) * (1 + k) * n[1], x + (cut - p) * (1 + k) * n[0]], order=1) * (p <= cut)
        under = gaussian_filter(back, 5 * S)
        under = np.roll(under, (round(3 * S), round(2 * S)), (0, 1)) * (1 - back)
        col *= (1 - 0.42 * np.clip(under * 1.5, 0, 1))[..., None]
        tone = 176 + 78 * np.sin(np.pi * np.clip(u * 0.9 + 0.08, 0, 1)) ** 0.8
        col = col * (1 - back[..., None]) + np.stack([tone, tone, tone * 1.01], -1) * back[..., None]
        lift = gaussian_filter(body * (p > cut), 7 * S) * 0.55
        body = np.maximum(body * np.clip(cut - p + 0.5, 0, 1), back)
    X, Y = round(cx * S - w / 2), round(cy * S - h / 2)
    x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X + w, W * S), min(Y + h, H * S)
    if x0 >= x1 or y0 >= y1:
        return
    cutout = (slice(y0 - Y, y1 - Y), slice(x0 - X, x1 - X))
    dark = np.maximum(np.roll(gaussian_filter(body, 4.5 * S), (4 * S, 2 * S), (0, 1)) * shade, lift)[cutout][..., None]
    under = np.asarray(im.crop((x0, y0, x1, y1)), "f4") * (1 - dark)
    b = body[cutout][..., None]
    im.paste(Image.fromarray(np.clip(under * (1 - b) + col[cutout] * b, 0, 255).astype("u1")), (x0, y0))


class Tile:
    """A small canvas of 100 x 100 units for one motif."""

    def __init__(self, size, w=100, h=100):
        self.k = size * S / 100
        self.im = Image.new("RGBA", (round(w * self.k), round(h * self.k)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def p(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def oval(self, x, y, rx, ry=None, fill=None, line=0, ink=INK):
        ry = ry or rx
        if line:
            self.d.ellipse([q * self.k for q in (x - rx, y - ry, x + rx, y + ry)], fill=ink)
            rx, ry = rx - line, ry - line
        self.d.ellipse([q * self.k for q in (x - rx, y - ry, x + rx, y + ry)], fill=fill)

    def line(self, pts, fill=INK, w=4):
        q = self.p(pts)
        self.d.line(q, fill=fill, width=round(w * self.k), joint="curve")
        for x, y in (q[0], q[-1]):
            r = w * self.k / 2
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def poly(self, pts, fill, line=0, ink=INK):
        if line:
            self.line([*pts, pts[0], pts[1]], ink, line * 2)
        self.d.polygon(self.p(pts), fill=fill)

    def arc(self, x, y, rx, ry, a, b, fill=INK, w=4):
        self.line([(x + rx * math.cos(math.radians(t)), y + ry * math.sin(math.radians(t))) for t in np.linspace(a, b, 40)], fill, w)

    def rect(self, x, y, w, h, r, fill, line=0, ink=INK):
        k = self.k
        if line:
            self.d.rounded_rectangle([q * k for q in (x, y, x + w, y + h)], r * k, fill=ink)
            x, y, w, h, r = x + line, y + line, w - 2 * line, h - 2 * line, max(r - line, 1)
        self.d.rounded_rectangle([q * k for q in (x, y, x + w, y + h)], r * k, fill=fill)

    def eyes(self, x1, x2, y, r=5):
        for x in (x1, x2):
            self.oval(x, y, r, r * 1.25, INK)
            self.oval(x + r * 0.3, y - r * 0.45, r * 0.35, None, WHITE)


ring = lambda n, r, x=50, y=50, a=0: [(x + r * math.cos(math.radians(a + i * 360 / n)), y + r * math.sin(math.radians(a + i * 360 / n))) for i in range(n)]


def heart_pts(x, y, s):
    return [(x + s * 16 * math.sin(t) ** 3 / 16, y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in np.linspace(0, 2 * math.pi, 90)]


def blob(n, r1, r2, x=50, y=50, a=0):
    return [(x + (r1 + (r2 - r1) * (0.5 + 0.5 * math.cos(n * t))) * math.cos(t + a), y + (r1 + (r2 - r1) * (0.5 + 0.5 * math.cos(n * t))) * math.sin(t + a)) for t in np.linspace(0, 2 * math.pi, 240)]


@lru_cache(None)
def motif(name, size):
    t = Tile(size)
    o, e, r, p = t.oval, t.eyes, t.rect, t.poly
    if name == "tooth":                                            # a pink jelly with one tooth
        p(blob(7, 41, 47), PINK, 3)
        e(36, 62, 40, 6)
        t.arc(50, 54, 20, 18, 10, 170)
        r(52, 67, 9, 11, 2, WHITE, 1.6)
    elif name == "cyclops":
        o(50, 50, 46, None, LIME, 3)
        o(50, 42, 20, None, WHITE, 3)
        o(54, 44, 9, None, "#1E88E5")
        o(54, 44, 4.5, None, INK)
        t.arc(50, 64, 17, 14, 15, 165)
    elif name == "sleepy":
        o(50, 54, 43, None, SKY, 3)
        t.arc(34, 50, 9, 6, 0, 180)
        t.arc(66, 50, 9, 6, 0, 180)
        o(52, 74, 7, 9, INK)
        for x, y, q in ((66, 24, 13), (82, 8, 9)):
            t.line([(x, y), (x + q, y), (x, y + q), (x + q, y + q)], INK, 3.4)
    elif name == "square":
        r(6, 8, 88, 84, 20, ORANGE, 3)
        r(18, 32, 28, 16, 5, INK)
        r(54, 32, 28, 16, 5, INK)
        t.line([(18, 35), (82, 35)], INK, 5)
        t.line([(36, 70), (56, 73), (68, 64)], INK, 4.5)
    elif name == "tongue":
        o(50, 50, 46, None, VIOLET, 3)
        t.line([(26, 30), (42, 38), (26, 46)], INK, 4.5)
        t.line([(74, 30), (58, 38), (74, 46)], INK, 4.5)
        t.arc(50, 56, 22, 6, 0, 180)
        r(42, 60, 17, 24, 8, "#FF8FB5", 3)
    elif name == "heart":
        p(heart_pts(50, 47, 44), RED, 3)
        e(36, 62, 36, 5)
        t.arc(49, 46, 10, 9, 15, 165)
    elif name == "star":
        q = ring(5, 47, 50, 53, -90)
        s = ring(5, 25, 50, 53, -54)
        p([v for ab in zip(q, s) for v in ab], YELLOW, 3)
        e(42, 59, 48, 4.5)
        t.arc(50.5, 57, 8, 7, 15, 165, w=3.5)
    elif name == "bolt":
        p([(60, 4), (20, 56), (45, 56), (34, 96), (80, 40), (54, 40)], YELLOW, 3.5)
    elif name == "rainbow":
        for i, c in enumerate((INK, RED, ORANGE, YELLOW, MINT, SKY, INK)):
            q = 47 - i * 5.3 + (2.6 if i else 0)
            t.d.pieslice([v * t.k for v in (50 - q, 72 - q, 50 + q, 72 + q)], 180, 360, fill=c)
        for x in (18, 82):
            for dx, dy, q in ((-7, 2, 10), (7, 2, 10), (0, -5, 11)):
                o(x + dx, 74 + dy, q + 3, None, INK)
            for dx, dy, q in ((-7, 2, 10), (7, 2, 10), (0, -5, 11)):
                o(x + dx, 74 + dy, q, None, WHITE)
    elif name == "ghost":
        p([(14, 90), (14, 44)] + [(50 + 36 * math.cos(a), 44 + 38 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 40)] + [(86, 90), (74, 80), (62, 92), (50, 80), (38, 92), (26, 80)], "#F3EEFF", 3)
        e(38, 62, 40, 6)
        o(50, 60, 6, 8, INK)
    elif name == "cat":
        p([(12, 8), (40, 24), (60, 24), (88, 8), (90, 56), (72, 88), (28, 88), (10, 56)], "#5A4B78", 3)
        for x in (32, 68):
            o(x, 50, 11, None, LIME)
            o(x, 50, 3, 9, INK)
        p([(45, 64), (55, 64), (50, 70)], PINK)
        for s in (-1, 1):
            for y in (66, 74):
                t.line([(50 + s * 18, y), (50 + s * 40, y - 3 + (y - 66))], WHITE, 1.8)
    elif name == "donut":
        o(50, 50, 46, None, "#E9A55C", 3)
        p(blob(9, 36, 42), PINK)
        o(50, 50, 15, None, INK)
        o(50, 50, 12, None, "#D9CFEA")
        for i in range(16):
            a = i * 2.4
            q = 23 + (i % 3) * 5
            x, y = 50 + q * math.cos(a), 50 + q * math.sin(a)
            t.line([(x, y), (x + 5 * math.cos(a * 3), y + 5 * math.sin(a * 3))], (YELLOW, WHITE, SKY, MINT)[i % 4], 3)
    elif name == "planet":
        o(50, 50, 32, None, "#FF9BC6", 3)
        for y, c in ((40, "#FFD0E4"), (60, PINK)):
            t.line([(26, y), (74, y)], c, 5)
        t.arc(50, 50, 47, 15, -22, 202, INK, 11)
        t.arc(50, 50, 47, 15, -22, 202, YELLOW, 5.5)
    elif name == "cherry":
        t.line([(32, 66), (44, 34), (66, 10)], INK, 8)
        t.line([(70, 68), (66, 34), (66, 10)], INK, 8)
        t.line([(32, 66), (44, 34), (66, 10)], "#3AA655", 3.5)
        t.line([(70, 68), (66, 34), (66, 10)], "#3AA655", 3.5)
        for x, y in ((30, 72), (71, 74)):
            o(x, y, 22, None, RED, 3)
            o(x - 7, y - 8, 5, None, "#FFC2CB")
    elif name == "cactus":
        t.line([(24, 44), (24, 60), (50, 60)], INK, 21)
        t.line([(78, 32), (78, 50), (50, 50)], INK, 21)
        r(33, 4, 34, 78, 17, "#2FB36D", 3)
        t.line([(24, 44), (24, 60), (46, 60)], "#2FB36D", 15)
        t.line([(78, 32), (78, 50), (54, 50)], "#2FB36D", 15)
        p([(26, 72), (74, 72), (68, 97), (32, 97)], ORANGE, 3)
        e(43, 57, 30, 4)
        t.arc(50, 38, 6, 5, 15, 165, w=3)
    elif name == "eye":
        p([(4, 50)] + [(50 + 46 * math.cos(a), 56 + 40 * math.sin(a)) for a in np.linspace(math.pi * 1.06, math.pi * 1.94, 30)] + [(96, 50)] + [(50 + 46 * math.cos(a), 44 + 40 * math.sin(a)) for a in np.linspace(0.06 * math.pi, 0.94 * math.pi, 30)], WHITE, 3)
        o(50, 50, 22, None, MINT, 3)
        o(50, 50, 10, None, INK)
        o(57, 42, 5, None, WHITE)
    elif name == "mushroom":
        r(34, 48, 32, 46, 12, "#FFF1D6", 3)
        p([(6, 58)] + [(50 + 44 * math.cos(a), 54 + 48 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 40)] + [(94, 58)], RED, 3)
        for x, y, q in ((30, 36, 8), (56, 24, 9), (74, 44, 7)):
            o(x, y, q, None, WHITE)
        e(43, 57, 72, 3.6)
    elif name == "hey":
        p([(8, 12), (92, 12), (92, 68), (48, 68), (28, 92), (30, 68), (8, 68)], MINT, 3.5)
        t.d.text((50 * t.k, 41 * t.k), "HEY!", font=font("GILSANUB.TTF", 30 * size / 100), fill=INK, anchor="mm")
    elif name == "monster":                                        # the hairy creature, our own
        rnd = random.Random(3)
        pts = []
        for i in range(56):
            a = 2 * math.pi * i / 56
            q = (47 if i % 2 else 38) + rnd.uniform(-2, 2)
            pts.append((50 + q * 0.86 * math.cos(a), 51 + q * math.sin(a)))
        p(pts, "#B5713D", 2.4)
        p(blob(5, 21, 24, 50, 43), "#F2C692")
        e(41, 59, 40, 4.6)
        t.arc(50, 50, 9, 6, 15, 165, w=3.4)
        p([(43, 55), (48, 56), (45.5, 61)], WHITE)
        for x in (32, 68):
            p([(x - 11, 90), (x + 11, 90), (x + 8, 98), (x - 8, 98)], "#7C4A24", 2)
    elif name == "kiss":
        p([(6, 48), (30, 26), (50, 36), (70, 26), (94, 48), (72, 74), (50, 80), (28, 74)], RED, 3)
        t.line([(12, 49), (34, 47), (50, 52), (66, 47), (88, 49)], INK, 4)
    elif name == "tape":
        r(4, 20, 92, 62, 8, SKY, 3)
        r(16, 30, 68, 26, 4, WHITE, 2.5)
        for x in (34, 66):
            o(x, 43, 8, None, INK)
            o(x, 43, 3.4, None, WHITE)
        p([(28, 80), (34, 64), (66, 64), (72, 80)], YELLOW, 2.5)
    return t.im


MOTIFS = "tooth cyclops sleepy square tongue heart star bolt rainbow ghost cat donut planet cherry cactus eye mushroom hey tape".split()


def lettering(im, text, cx, cy, size, face="BAUHS93.TTF", top=YELLOW, bottom=PINK, angle=0, track=-0.02, border=8, out=5, drop=7, curl=None):
    """Fat letters with a gradient, a dark outline and a dark side, cut out as one sticker."""
    f = font(face, size)
    gap = track * size * S
    ws = [f.getlength(c) + gap for c in text]
    m = round((out + drop + 4) * S)
    w, h = round(sum(ws) + 2 * m), round(size * S * 1.25 + 2 * m)
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    x, r = m, random.Random(text)
    for c, q in zip(text, ws):
        d.text((x, h / 2 + (r.uniform(-0.03, 0.03) * size * S if c.isalnum() else 0)), c, font=f, fill=255, anchor="lm" if c.isalnum() or c == " " else "lm")
        x += q
    a = np.asarray(mask, "f4") / 255
    line = np.clip(out * S - distance_transform_edt(a < 0.5) + 0.5, 0, 1)
    side = line.copy()
    for i in range(1, drop * S):
        side = np.maximum(side, np.roll(line, (i, round(i * 0.7)), (0, 1)))
    rows = np.where(a.max(1) > 0.5)[0]
    g = np.clip((np.arange(h) - rows[0]) / (rows[-1] - rows[0]), 0, 1)[:, None, None]
    fill = np.array(rgb(top)) * (1 - g) + np.array(rgb(bottom)) * g
    fill = np.broadcast_to(fill, (h, w, 3)).copy()
    ins = distance_transform_edt(a > 0.5)
    hi = np.roll(a, (round(2.2 * S), round(2.2 * S)), (0, 1))
    fill += (255 - fill) * (0.75 * np.clip(1 - hi, 0, 1) * (ins > 1.2 * S))[..., None]      # a thin light on the upper edge
    col = np.array(rgb(PLUM)) * (1 - a[..., None]) + fill * a[..., None]
    art = Image.fromarray(np.dstack([col, side * 255]).clip(0, 255).astype("u1"), "RGBA")
    art = art.crop(art.getbbox())
    sticker(im, art, cx, cy, border, angle, curl, gloss=0.12)


def panel(im, x, y, w, h, fill, edge, r=26, curl=None, angle=0, line=5, border=7, shape="rect", tail=None):
    """A big sticker around a chart; x, y, w, h = the coloured surface."""
    pad = 60 if tail else 0
    art = Image.new("RGBA", (round((w + 2 * pad) * S), round((h + 2 * pad) * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    b = lambda q: [v * S for v in (pad + q, pad + q, pad + w - q, pad + h - q)]
    draw = d.ellipse if shape == "round" else lambda q, fill: d.rounded_rectangle(q, r * S, fill=fill)
    if tail:
        pts = [((px - x + pad) * S, (py - y + pad) * S) for px, py in tail]
        d.polygon(pts, fill=edge)
    draw(b(0), fill=edge)
    draw(b(line), fill=fill)
    if tail:
        mx, my = sum(q[0] for q in pts) / 3, sum(q[1] for q in pts) / 3
        d.polygon([(mx + (px - mx) * 0.80, my + (py - my) * 0.80 - 5 * S) for px, py in pts], fill=fill)
    sticker(im, art, x + w / 2, y + h / 2, border, angle, curl, gloss=0.10)


def burst(im, cx, cy, r, fill, n=16, curl=None, inner=0.84):
    art = Image.new("RGBA", (round(2 * r * S), round(2 * r * S)), (0, 0, 0, 0))
    pts = [((r + (r if i % 2 == 0 else r * inner) * math.cos(math.pi * i / n)) * S, (r + (r if i % 2 == 0 else r * inner) * math.sin(math.pi * i / n)) * S) for i in range(2 * n)]
    ImageDraw.Draw(art).polygon(pts, fill=fill)
    sticker(im, art, cx, cy, 6, 0, curl, gloss=0.16)


def strip(im, text, cx, cy, size, fill=INK, ink=WHITE, angle=0, face="GILSANUB.TTF", curl=None, px=18, py=9):
    """A label with one line of text."""
    f = font(face, size)
    w = f.getlength(text) / S
    art = Image.new("RGBA", (round((w + 2 * px) * S), round((size + 2 * py) * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    d.rounded_rectangle((0, 0, art.width - 1, art.height - 1), 9 * S, fill=fill)
    d.text((art.width / 2, art.height / 2), text, font=f, fill=ink, anchor="mm")
    sticker(im, art, cx, cy, 5, angle, curl, gloss=0.12)


def one(im, name, x, y, size, angle=0, curl=None):
    sticker(im, motif(name, size), x, y, max(3.5, size * 0.05), angle, curl)


def pizza(im, cx, cy, size):
    """A slice, point down."""
    t = Tile(size, 100, 124)
    t.poly([(6, 22), (94, 22), (50, 120)], YELLOW, 3)
    t.poly([(6, 22), (94, 22), (90, 31), (10, 31)], "#F08A24")
    t.line([(8, 17), (30, 11), (50, 9), (70, 11), (92, 17)], INK, 21)
    t.line([(8, 17), (30, 11), (50, 9), (70, 11), (92, 17)], "#D98A3D", 15)
    t.line([(12, 13), (32, 7), (50, 5.5), (66, 7)], "#F2B56B", 3)
    for x, y, r in ((22, 41, 8), (79, 40, 8), (36, 84, 7), (62, 88, 6.5)):
        t.oval(x, y, r, None, "#D5382C", 1.8)
        t.oval(x - r * 0.3, y - r * 0.3, r * 0.25, None, "#F2836F")
    for x, y in ((50, 38), (35, 73), (66, 76), (49, 101)):
        t.arc(x, y, 3.4, 3.4, 0, 250, "#2E8B57", 2)
    sticker(im, t.im, cx, cy, 8, 6, None, gloss=0.16)


def bomb(im, seed, spots=None, step=116, keep=0.72):
    """The layer under everything: many small stickers, metal between them."""
    r = random.Random(seed)
    bag, last = [], None
    for j in range(-1, 8):
        for i in range(-1, 13):
            x, y = i * step + (step / 2 if j % 2 else 0) + r.uniform(-16, 16), j * 92 + 40 + r.uniform(-12, 12)
            if spots and not any(a <= x <= a + c and b <= y <= b + e for a, b, c, e in spots):
                continue
            if r.random() > keep:
                continue
            if not bag:
                bag = MOTIFS[:]
                r.shuffle(bag)
            one(im, bag.pop(), x, y, r.choice((70, 80, 92, 104)), r.uniform(-28, 28), (r.choice(("tr", "br", "tl")), r.uniform(9, 15)) if r.random() < 0.4 else None)


def tabs(im, keys, active):
    for i, (k, (x, y)) in enumerate(zip(keys, SPOTS)):
        on = k == active
        t = Tile(94 if on else 84)
        t.oval(50, 50, 50, None, PLUM if on else TAB[i])
        if on:
            t.oval(50, 50, 45, None, PINK)
            t.oval(50, 50, 41, None, PLUM)
        sticker(im, t.im, x, y, 6 if on else 4.5, 0, None if on else (("tr", "br")[i % 2], 13), gloss=0.12)


def pieces(im):
    """One kiss taken apart: ten characters, three of them joiners and one a variation sign that nobody sees."""
    panel(im, 122, 26, 1132, 158, PLUM, VIOLET, 24, ("tr", 30))
    f, g = font("trebucbd.ttf", 12), font("GILSANUB.TTF", 24)
    d = ImageDraw.Draw(im)
    parts = ["person", "tone", "join", "heart", "colour", "join", "kiss", "join", "person", "tone"]
    for i, q in enumerate(parts):
        x, y = 188 + i * 110, 88
        if q == "person":
            t = Tile(74)
            t.oval(50, 50, 46, None, SKY if i == 0 else MINT, 3)
            t.eyes(37, 63, 44, 5)
            t.arc(50, 58, 15, 12, 15, 165)
            sticker(im, t.im, x, y, 4)
        elif q == "tone":
            t = Tile(66)
            t.rect(8, 8, 84, 84, 18, "#F7DECE" if i == 1 else "#F3D2A2", 3)
            sticker(im, t.im, x, y, 4, -6)
        elif q in ("heart", "kiss"):
            one(im, q, x, y, 74, 5)
        else:
            for a in range(0, 360, 30):
                d.arc([v * S for v in (x - 31, y - 31, x + 31, y + 31)], a, a + 17, fill="#C9B8F2", width=3 * S)
            d.text((x * S, y * S), "+" if q == "join" else "VS", font=g, fill="#C9B8F2", anchor="mm")
        d.text((x * S, 154 * S), {"tone": "skin tone", "join": "joiner", "colour": "in colour"}.get(q, q), font=f, fill=WHITE, anchor="mm")
        d.text((x * S, 40 * S), str(i + 1), font=f, fill=YELLOW, anchor="mm")


def scene(im, d, st, keys, active, title, data):
    im.paste(Image.fromarray(metal()), (0, 0))
    if active == "overview":
        bomb(im, 11)
        panel(im, 602, 22, 660, 660, PLUM, PINK, shape="round", line=7, border=10, curl=("br", 13))
        panel(im, 122, 336, 462, 352, "#FFF9E3", YELLOW, 28, ("bl", 26))
        lettering(im, "3,963", 358, 108, 178, angle=4)
        strip(im, "EMOJI IN ALL", 262, 232, 25, INK, YELLOW, -3)
        burst(im, 504, 254, 80, MINT, 18)
    elif active == "years":
        bomb(im, 23)
        panel(im, 122, 24, 880, 428, "#FFFFFF", SKY, 30, ("tr", 30))
        panel(im, 122, 482, 520, 208, "#FFE3EF", PINK, 26, ("br", 22))
        burst(im, 1134, 160, 118, YELLOW, 20, ("br", 20))
        lettering(im, "248 flags", 950, 522, 118, top="#7DF0CF", bottom="#1E88E5", angle=3)
        strip(im, "OF ALL 270 CAME IN 2015", 900, 630, 25, RED, WHITE, -2)
        one(im, "rainbow", 1130, 372, 150, 8)
    elif active == "parts":
        bomb(im, 37)
        pieces(im)
        lettering(im, "one kiss, ten pieces", 632, 232, 64, top=YELLOW, bottom=ORANGE, angle=0, out=4, drop=5, border=7)
        panel(im, 122, 288, 690, 402, "#EAFBF4", MINT, 28, ("bl", 26))
        panel(im, 832, 270, 424, 424, "#C4E8FF", ORANGE, shape="round", line=7, curl=("br", 10))
    elif active == "words":
        bomb(im, 41)
        panel(im, 122, 24, 548, 592, "#E3F3FF", SKY, 44, ("tr", 30), tail=[(220, 600), (330, 600), (196, 668)])
        lettering(im, "flag beats", 962, 74, 88, top=LIME, bottom="#12A5A0", angle=2)
        lettering(im, "face", 1080, 174, 100, top=YELLOW, bottom=PINK, angle=-3)
        one(im, "tooth", 868, 180, 118, -10, ("tr", 16))
        panel(im, 698, 262, 556, 330, "#FFFFFF", VIOLET, 26, ("br", 24))
        panel(im, 400, 640, 854, 52, YELLOW, INK, 14, line=0, border=5)
    elif active == "lookups":
        bomb(im, 53)
        pizza(im, 300, 266, 370)
        lettering(im, "1,761", 292, 214, 122, top=WHITE, bottom="#FFE27A", angle=5)
        panel(im, 122, 538, 368, 150, "#FFFFFF", RED, 24, ("bl", 20))
        panel(im, 514, 24, 410, 668, "#FFF9E3", ORANGE, 30, ("tr", 28))
        panel(im, 948, 236, 306, 456, "#FFE3EF", PINK, 28, ("br", 26))
        one(im, "monster", 1106, 122, 200, 6)
    else:
        bomb(im, 61, [(700, -40, 600, 130), (96, 690, 1300, 60)], keep=1)
        panel(im, 122, 112, 1132, 588, WHITE, YELLOW if active == "details" else MINT, 26, ("tr", 26))
        lettering(im, "every emoji" if active == "details" else "read the label", 380, 58, 74, top=YELLOW if active == "details" else LIME, bottom=PINK if active == "details" else "#12A5A0", angle=1, out=4, drop=5)
    tabs(im, keys, active)
