"""An illuminated manuscript: an open book of parchment, a huge initial in gold, blue and vermilion on each page, vines with small beasts in the margins, charts as miniatures in gold frames, one spread of black vellum; the pages are ribbons that hang out of the book."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, write

INK, PARCH, GOLD, BLUE, RED, GREEN = "#2C1D12", "#F1E3C1", "#D8A22B", "#1F4C97", "#C4351F", "#4B7F4A"
NIGHT, DARK, SHINE, ROSE = "#1C2F63", "#7A4E12", "#F8E19A", "#D98A7A"
RIB = [RED, BLUE, GREEN, "#7B2F5B", "#A65A17", "#2F6E73", "#5A4A3A"]
STYLE = dict(tab_boxes=[[112 + i * 154, 664, 132, 28] for i in range(7)], tab_size=12, body=[176, 112, 1040, 510], font="Georgia", NAVY=INK, TEAL=BLUE, ACCENT=RED, INK=INK, MUTED="#5A4530", BG=PARCH, CARD="#FAF1DA", EDGE=PARCH,
             nav_text="#FFF6DF", nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FAF1DA", "#EBC777", "#D8A22B"), heat_text="ink", donut_bottom=True, series=[RED, BLUE, GOLD, GREEN, "#7B2F5B", "#2F8C8C", "#8A6B4F", ROSE])
OLD, PAL, ITAL = "OLDENGL.TTF", "palab.ttf", "palai.ttf"


def poly(d, pts, fill, line=0, ink=INK):
    p = [(x * S, y * S) for x, y in pts]
    d.polygon(p, fill=fill)
    if line:
        d.line([*p, p[0], p[1]], fill=ink, width=round(line * S), joint="curve")


def spline(pts, closed=False, n=14):
    p = np.array([pts[-1], *pts, pts[0], pts[1]] if closed else [pts[0], *pts, pts[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)))
    return out if closed else [*out, tuple(p[-1])]


def stroke(d, pts, w0, w1, fill):
    """A line that gets thinner from w0 to w1."""
    n = len(pts)
    for i in range(n):
        x, y = pts[i]
        oval(d, x, y, (w0 + (w1 - w0) * i / n) / 2, fill)
        if i:
            d.line((pts[i - 1][0] * S, pts[i - 1][1] * S, x * S, y * S), fill=fill, width=max(1, round((w0 + (w1 - w0) * i / n) * S)))


# ---------------------------------------------------------------- vines
def leaf(d, x, y, a, r, colour, night=False):
    """Three lobes with a light vein."""
    out = []
    for k in range(48):
        t = k / 47 * math.tau
        q = r * (0.62 + 0.38 * abs(math.cos(1.5 * t)) ** 0.7) * (1.15 if abs(t - math.pi) > 2.2 else 0.8)
        out.append((x + math.cos(a) * r * 0.75 + math.cos(a + t) * q, y + math.sin(a) * r * 0.75 + math.sin(a + t) * q))
    poly(d, out, colour, 0.8, "#000000" if night else INK)
    for off in (-0.75, 0, 0.75):
        d.line((x * S, y * S, (x + math.cos(a) * r * .55 + math.cos(a + off) * r * 0.75) * S, (y + math.sin(a) * r * .55 + math.sin(a + off) * r * 0.75) * S), fill="#FFF3D0", width=round(0.8 * S))


def ball(d, x, y, r, ray=INK):
    """A drop of burnished gold with hair lines."""
    for k in range(5):
        a = k * math.tau / 5 + x
        d.line((x * S, y * S, (x + math.cos(a) * r * 2.1) * S, (y + math.sin(a) * r * 2.1) * S), fill=ray, width=max(1, round(0.5 * S)))
    oval(d, x, y, r + 0.6, DARK)
    oval(d, x, y, r, GOLD)
    oval(d, x - r * 0.3, y - r * 0.3, r * 0.35, SHINE)


def curl(d, x, y, a, r, turn, stem, colour, rnd, night):
    """A spiral branch that starts at (x, y) in the direction a and ends in a leaf."""
    cx, cy = x + math.cos(a + turn * math.pi / 2) * r, y + math.sin(a + turn * math.pi / 2) * r
    s = math.atan2(y - cy, x - cx)
    pts = []
    for i in range(70):
        t = i / 69
        q = r * (1 - 0.74 * t)
        pts.append((cx + math.cos(s + turn * t * 8.2) * q, cy + math.sin(s + turn * t * 8.2) * q))
    stroke(d, pts, 2.6, 1.3, stem)
    for i, c in ((12, 0), (24, 1), (36, 2)):
        px, py = pts[i]
        out = math.atan2(py - cy, px - cx)
        leaf(d, px, py, out + turn * 0.5, r * 0.36, [RED, BLUE, GREEN][(c + colour) % 3], night)
    ex, ey = pts[-1]
    for k in range(6):
        oval(d, ex + math.cos(k * math.tau / 6) * r * 0.16, ey + math.sin(k * math.tau / 6) * r * 0.16, r * 0.12, [ROSE, "#7FA3DA", "#E5BE59"][colour % 3])
    oval(d, ex, ey, r * 0.1, GOLD)


def vine(d, pts, r=24, seed=1, night=False, keep=()):
    """A stem with curls on both sides and drops of gold; keep = boxes where nothing grows."""
    rnd = random.Random(seed)
    line = spline(pts, n=40)
    stem = "#C9A24A" if night else "#3F6B3F"
    stroke(d, line, 3.4, 2.4, stem)
    ray = "#C9A24A" if night else INK
    gone, side, k = 0, 1, 0
    for i in range(1, len(line)):
        (x0, y0), (x, y) = line[i - 1], line[i]
        gone += math.hypot(x - x0, y - y0)
        if gone < r * 1.5:
            continue
        gone, a = 0, math.atan2(y - y0, x - x0)
        cx, cy = x + math.cos(a + side * math.pi / 2) * r, y + math.sin(a + side * math.pi / 2) * r
        if not any(p - r < cx < p + w + r and q - r < cy < q + h + r for p, q, w, h in keep):
            curl(d, x, y, a, r * rnd.uniform(0.86, 1.05), side, stem, k, rnd, night)
        bx, by = x - math.cos(a + side * math.pi / 2) * r * 0.8, y - math.sin(a + side * math.pi / 2) * r * 0.8
        if not any(p - 9 < bx < p + w + 9 and q - 9 < by < q + h + 9 for p, q, w, h in keep):
            ball(d, bx, by, rnd.uniform(3, 4.4), ray)
        side, k = -side, k + 1


# ---------------------------------------------------------------- beasts, drawn in a square of 100
def put(pts, x, y, k, flip):
    return [(x + (100 - a if flip else a) * k, y + b * k) for a, b in pts]


def snail(d, x, y, k=0.6, flip=False, ink=INK):
    q = lambda p: put(p, x, y, k, flip)
    poly(d, q(spline([(2, 94), (20, 84), (60, 82), (74, 70), (78, 48), (88, 42), (96, 52), (92, 72), (84, 92), (60, 97)], True)), "#D9B98A", 1.2, ink)
    for a, b in ((84, 26), (98, 30)):
        stroke(d, q([(89, 46), (a, b)]), 1.6, 1.2, ink)
        oval(d, *q([(a, b)])[0], 2.2 * k * 1.6, RED)
    cx, cy = q([(44, 52)])[0]
    oval(d, cx, cy, 35 * k, ink)
    oval(d, cx, cy, 33 * k, RED)
    stroke(d, [(cx + math.cos(t / 9) * (33 - t * 0.34) * k, cy + math.sin(t / 9) * (33 - t * 0.34) * k) for t in range(95)], 3.4 * k * 1.6, 1.4, GOLD)
    oval(d, *q([(90, 52)])[0], 1.8 * k * 1.4, ink)


def rabbit(d, x, y, k=0.6, flip=False, ink=INK):
    q = lambda p: put(p, x, y, k, flip)
    c = "#E9DCC6"
    for e in ([(66, 36), (52, 14), (52, 0), (62, 6), (74, 32)], [(72, 34), (70, 8), (76, -2), (82, 8), (80, 34)]):
        poly(d, q(spline(e, True)), c, 1.1, ink)
    poly(d, q(spline([(10, 92), (6, 66), (22, 46), (46, 46), (60, 50), (62, 38), (74, 28), (90, 34), (97, 46), (88, 54), (78, 58), (76, 74), (82, 94), (70, 96), (62, 80), (54, 88), (58, 97), (24, 97)], True)), c, 1.2, ink)
    oval(d, *q([(13, 82)])[0], 7 * k, "#FFFFFF")
    stroke(d, q(spline([(22, 86), (30, 66), (46, 68), (52, 84)])), 1.3, 1, ink)
    oval(d, *q([(83, 40)])[0], 2.6 * k, ink)


def dragon(d, x, y, k=0.8, flip=False, ink=INK):
    q = lambda p: put(p, x, y, k, flip)
    line = spline([(4, 40), (0, 58), (12, 66), (22, 52), (14, 44), (22, 34), (40, 60), (54, 82), (74, 78), (76, 56), (66, 38), (72, 22), (86, 20)], n=16)
    n = len(line)
    for grow, c in ((2.4, ink), (0, GREEN)):
        for i, (a, b) in enumerate(line):
            t = i / n
            oval(d, *q([(a, b)])[0], (1.6 + 11 * math.sin(min(1, t * 1.05) * math.pi * 0.86) ** 1.4) * k + grow / 2, c)
    for i in range(int(n * 0.45), int(n * 0.9), 7):
        oval(d, *q([line[i]])[0], 1.8 * k, GOLD)
    poly(d, q([(56, 72), (30, 30), (22, 2), (38, 12), (48, 0), (56, 16), (70, 8), (68, 40), (70, 64)]), RED, 1.2, ink)
    for e in ((22, 2), (48, 0), (70, 8)):
        stroke(d, q([(62, 66), e]), 1.4, 1, GOLD)
    for lx in (50, 68):
        stroke(d, q([(lx, 84), (lx - 2, 95), (lx + 7, 97)]), 3.4 * k * 1.3, 2, ink)
    poly(d, q(spline([(70, 26), (72, 10), (84, 8), (100, 16), (103, 22), (90, 24), (100, 30), (86, 34), (74, 34)], True)), GREEN, 1.2, ink)
    poly(d, q([(74, 12), (66, -2), (82, 8)]), GOLD, 1, ink)
    poly(d, q([(101, 25), (116, 19), (112, 26), (120, 31), (103, 29)]), RED)
    oval(d, *q([(84, 16)])[0], 2.6 * k, "#FFF3D0")
    oval(d, *q([(84.5, 16)])[0], 1.4 * k, ink)


def bird(d, x, y, k=0.6, flip=False, ink=INK):
    q = lambda p: put(p, x, y, k, flip)
    for lx in (46, 56):
        stroke(d, q([(lx, 74), (lx + 2, 95), (lx + 10, 97)]), 2, 1.6, RED)
    poly(d, q([(30, 50), (-12, 66), (-8, 78), (0, 82), (34, 68)]), GOLD, 1.1, ink)
    poly(d, q(spline([(24, 58), (34, 40), (56, 36), (66, 18), (80, 12), (90, 22), (84, 40), (76, 62), (56, 77), (34, 74)], True)), BLUE, 1.2, ink)
    poly(d, q(spline([(28, 56), (44, 46), (62, 50), (54, 66), (36, 68)], True)), RED, 1, ink)
    poly(d, q([(89, 20), (104, 25), (88, 30)]), GOLD, 1, ink)
    oval(d, *q([(80, 22)])[0], 2.8 * k, "#FFFFFF")
    oval(d, *q([(80.5, 22)])[0], 1.6 * k, ink)


# ---------------------------------------------------------------- gold, frames, initials
def gold(im, x, y, w, h):
    """A leaf of gold: soft light across the field."""
    gy, gx = np.mgrid[0:round(h * S), 0:round(w * S)] / S
    t = 0.5 + 0.5 * np.sin((gx + gy * 0.7) / 46 + 0.6 * np.sin(gy / 31))
    a, b = np.array([196, 139, 30]), np.array([244, 210, 112])
    im.paste(Image.fromarray((a + (b - a) * t[..., None]).astype("uint8")), (round(x * S), round(y * S)))


def frame(im, x, y, w, h, fill, t=13, inner=BLUE):
    """A miniature: gold band, bosses at the corners, thin coloured line inside."""
    d = ImageDraw.Draw(im)
    box(d, x - t - 2, y - t - 2, w + 2 * t + 4, h + 2 * t + 4, INK)
    gold(im, x - t, y - t, w + 2 * t, h + 2 * t)
    for i in range(int((w + t) / 26) + 1):
        for yy in (y - t / 2, y + h + t / 2):
            oval(d, x + i * (w / max(1, int((w + t) / 26))), yy, 2.1, [RED, BLUE][i % 2])
    for i in range(1, int((h + t) / 26)):
        for xx in (x - t / 2, x + w + t / 2):
            oval(d, xx, y + i * (h / int((h + t) / 26)), 2.1, [RED, BLUE][i % 2])
    box(d, x - 4, y - 4, w + 8, h + 8, INK)
    box(d, x - 3, y - 3, w + 6, h + 6, inner)
    box(d, x, y, w, h, fill)
    for a in (x - t / 2, x + w + t / 2):
        for b in (y - t / 2, y + h + t / 2):
            for c, r in ((INK, 13), (GOLD, 11.5), (RED, 8), (SHINE, 3)):
                oval(d, a, b, r, c)


def initial(im, ch, x, y, w, h, ground=RED, letter=BLUE, seed=1, grow=0.84):
    """The giant letter: painted ground with vines, burnished frame, white line work on the letter."""
    frame(im, x, y, w, h, ground, 11, letter)
    d = ImageDraw.Draw(im)
    lay = im.copy()
    k = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    r = min(w, h) / 6.2
    for i in range(int(w / r / 1.9) + 1):                           # curls on the ground, in lighter tones
        for j in range(int(h / r / 1.9) + 1):
            curl(k, x + r * 0.2 + i * r * 2, y + r + j * r * 2, -math.pi / 2 if (i + j) % 2 else math.pi / 2, r * 0.92, 1, "#F0C25A", i + j, rnd, False)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rectangle((x * S, y * S, (x + w) * S, (y + h) * S), fill=255)
    im.paste(Image.blend(im, lay, 0.8), (0, 0), m)
    f = font(OLD, 300)
    a, b, c, e = f.getbbox(ch)
    t = Image.new("L", (c - a, e - b), 0)
    ImageDraw.Draw(t).text((-a, -b), ch, font=f, fill=255)
    q = min(w * grow * S / t.width, h * grow * S / t.height)
    t = t.resize((round(t.width * q), round(t.height * q)), Image.LANCZOS)
    big = Image.new("L", im.size, 0)
    big.paste(t, (round((x + w / 2) * S - t.width / 2), round((y + h / 2) * S - t.height / 2)))
    edge = big.filter(ImageFilter.MaxFilter(15))
    im.paste(Image.new("RGB", im.size, SHINE), (0, 0), edge.filter(ImageFilter.MaxFilter(9)))
    im.paste(Image.new("RGB", im.size, INK), (0, 0), edge)
    im.paste(Image.new("RGB", im.size, letter), (0, 0), big)
    core = big.filter(ImageFilter.MinFilter(17))
    line = Image.fromarray(np.where((np.array(core) > 128) & (np.array(core.filter(ImageFilter.MinFilter(7))) < 128), 255, 0).astype("uint8"))
    im.paste(Image.new("RGB", im.size, "#F4E9CC"), (0, 0), line.filter(ImageFilter.GaussianBlur(1)))


# ---------------------------------------------------------------- the book
def vellum(w, h, colour, seed):
    rnd = np.random.default_rng(seed)
    t = np.zeros((h * S, w * S))
    for cell, k in ((170, 7), (48, 4), (9, 2.4)):
        g = rnd.random((h // cell + 2, w // cell + 2)) * 255
        t += (np.array(Image.fromarray(g.astype("uint8")).resize((w * S, h * S), Image.BICUBIC), float) / 255 - 0.5) * k * 2
    yy, xx = np.mgrid[0:h * S, 0:w * S] / S
    near = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy))
    t -= 26 * np.exp(-near / 16)
    base = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float)
    k = 1.0 if base.mean() > 90 else 0.45
    return Image.fromarray(np.clip(base + t[..., None] * np.array([1, 1.06, 1.3]) * k, 0, 255).astype("uint8"))


def book(im, d, keys, active, colour, fold=True):
    box(d, 0, 0, W, H, "#3A1712")
    for i in range(0, W + H, 26):                                   # the cloth on the desk
        d.line((i * S, 0, (i - H) * S, H * S), fill="#43201A", width=S)
        d.line(((i - H) * S, 0, i * S, H * S), fill="#331310", width=S)
    on = keys.index(active)
    for i in range(7):                                              # ribbons, under the leaves
        x, y, w, h = STYLE["tab_boxes"][i]
        end, c = (716, "#EDBE4A") if i == on else (704, RIB[i])
        poly(d, [(x + 3, 640), (x + w + 3, 640), (x + w + 3, end + 3), (x + w / 2 + 3, end - 9), (x + 3, end + 3)], "#1C0A08")
        poly(d, [(x, 640), (x + w, 640), (x + w, end), (x + w / 2, end - 12), (x, end)], c)
        for e in (x + 5, x + w - 5):
            d.line((e * S, 640 * S, e * S, (end - 4) * S), fill="#FFF0C4" if i != on else DARK, width=S)
    box(d, 14, 8, 1252, 646, "#6E2A1B", 6)
    for i in range(5):
        box(d, 20 + i, 10 + i, 1240 - 2 * i, 640 - 2 * i, ["#8F7A50", "#E0CFA3"][i % 2])
    im.paste(vellum(1230, 630, colour, 5), (25 * S, 15 * S))
    if fold:
        a = np.array(im.crop((560 * S, 15 * S, 720 * S, 645 * S)), float)
        xx = np.abs(np.arange(a.shape[1]) / S - 80)
        a *= (1 - 0.42 * np.exp(-xx / 13) - 0.08 * np.clip(1 - xx / 78, 0, 1))[None, :, None]
        im.paste(Image.fromarray(a.astype("uint8")), (560 * S, 15 * S))
    return ImageDraw.Draw(im)


def head(d, x, y, text, size, width, fill, name=OLD):
    write(d, x, y, text, fit(d, text, name, size, width), fill, "ls")


def scene(im, d, st, keys, active, title, data):
    night = active == "lost"
    d = book(im, d, keys, active, "#15161F" if night else PARCH, active in ("map", "word", "lost", "famous"))
    if active == "map":
        vine(d, [(66, 34), (58, 180), (66, 330), (58, 480), (66, 606)], 21, 3, keep=[(92, 0, 600, 700)])
        vine(d, [(66, 606), (200, 612), (330, 618), (460, 610), (596, 616)], 17, 5, keep=[(0, 0, 700, 585)])
        initial(im, "C", 112, 48, 236, 236, RED, BLUE, 2)
        head(d, 370, 150, "astles", 92, 244, INK)
        head(d, 372, 206, "and palaces", 44, 240, RED)
        head(d, 372, 256, "of Europe", 44, 240, BLUE)
        frame(im, 676, 48, 540, 560, NIGHT, 14, RED)
        d = ImageDraw.Draw(im)
        for i, (n, c) in enumerate((("Castle", "#F0563C"), ("Chateau or Schloss", "#F8EBC8"), ("Palace", "#F2B632"), ("Ruin or site", "#7CC98F"), ("Fort", "#8CC4F2"), ("Motte, tower house", "#E39BC8"))):
            x, y = 366, 412 + i * 27
            oval(d, x, y, 8.5, INK)
            oval(d, x, y, 7, c)
            write(d, x + 18, y, n, font("georgia.ttf", 17), INK)
        write(d, 356, 380, "The most common kind", fit(d, "The most common kind", PAL, 20, 250), RED)
        snail(d, 196, 556, 0.62)
        rabbit(d, 300, 556, 0.6, True)
    elif active == "word":
        frame(im, 60, 92, 536, 512, "#FAF1DA", 13, BLUE)
        d = ImageDraw.Draw(im)
        head(d, 56, 64, "Every land has its own word", 40, 540, BLUE)
        initial(im, "W", 684, 48, 300, 250, BLUE, RED, 4, 0.88)
        d = ImageDraw.Draw(im)
        head(d, 1008, 140, "hat is", 72, 200, INK)
        head(d, 1008, 208, "a castle?", 60, 200, RED)
        vine(d, [(1218, 40), (1226, 200), (1216, 340), (1226, 480), (1218, 622)], 17, 8, keep=[(600, 0, 604, 700)])
        bird(d, 1010, 226, 0.7)
        dragon(d, 1102, 224, 0.74)
    elif active == "time":
        initial(im, "T", 70, 50, 210, 210, GREEN, RED, 6)
        d = ImageDraw.Draw(im)
        head(d, 304, 104, "he age of castles,", 66, 560, INK)
        head(d, 304, 170, "the age of palaces", 66, 560, RED)
        frame(im, 312, 214, 900, 396, "#FAF1DA", 13, RED)
        d = ImageDraw.Draw(im)
        vine(d, [(150, 290), (176, 380), (140, 480), (176, 560), (150, 622)], 27, 12, keep=[(300, 0, 900, 720), (0, 0, 300, 286)])
        dragon(d, 208, 520, 0.78, True)
        rabbit(d, 52, 552, 0.62)
    elif active == "lost":
        frame(im, 60, 48, 536, 560, "#0E0F17", 14, RED)
        initial(im, "G", 690, 48, 220, 220, "#0B2A3A", "#E2B13C", 9)
        d = ImageDraw.Draw(im)
        head(d, 936, 140, "one, or in", 66, 262, "#E9DDB9")
        head(d, 936, 206, "ruins", 66, 262, "#E2B13C")
        vine(d, [(1224, 34), (1216, 160), (1226, 300), (1216, 450), (1224, 622)], 17, 21, True, keep=[(600, 0, 602, 700)])
        for x, c, t in ((936, "#E2B13C", "mostly gone"), (1066, "#E8543C", "mostly ruins")):
            oval(d, x + 7, 244, 6, c)
            write(d, x + 20, 244, t, font("georgia.ttf", 15), "#E9DDB9")
    elif active == "famous":
        initial(im, "V", 64, 48, 236, 300, "#7B2F5B", GOLD, 14)
        d = ImageDraw.Draw(im)
        head(d, 322, 134, "ersailles", 80, 280, INK)
        head(d, 324, 186, "is read about most", 34, 280, RED)
        frame(im, 684, 92, 530, 512, "#FAF1DA", 13, GREEN)
        d = ImageDraw.Draw(im)
        head(d, 680, 64, "The book of the famous", 40, 530, BLUE)
        frame(im, 64, 400, 532, 204, "#FAF1DA", 11, RED)
        d = ImageDraw.Draw(im)
        bird(d, 536, 338, 0.52, True)
    else:
        vine(d, [(98, 34), (88, 170), (104, 320), (88, 470), (98, 610)], 28, 30 + len(active), keep=[(150, 0, 1200, 720)])
        head(d, 176, 84, "The register of all places" if active == "details" else "About this book", 54, 900, BLUE if active == "details" else RED)
        (snail if active == "details" else rabbit)(d, 1150, 40, 0.6)
