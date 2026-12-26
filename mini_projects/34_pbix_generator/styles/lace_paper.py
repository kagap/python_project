"""Paper lace: ivory doilies punched with drops, eyelets and scallops lie on plain fields of raspberry, peach, sage and plum; one green satin ribbon runs through all pages and carries the place cards that are the tabs. Thin Bodoni letters, a little confetti."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, tabs, write

IVORY, RASP, PEACH, SAGE, PLUM, BLUSH, GREEN, INK, GOLD = "#FCF6EA", "#A8204E", "#F3AE8B", "#8FA67C", "#43182F", "#F9D9CB", "#1F5A4C", "#3A2230", "#D79A2B"
THIN, SLANT = "BOD_R.TTF", "BOD_I.TTF"
CX = [26 + i * 178 for i in range(7)]
STYLE = dict(tab_boxes=[[x, 27 + (6 if i % 2 else 0), 130, 26] for i, x in enumerate(CX)], tab_size=12, body=[92, 128, 1096, 530], font="Georgia", NAVY=INK, TEAL=GREEN, ACCENT=RASP, INK=INK, MUTED="#5B4450", BG=IVORY, CARD=IVORY, EDGE="#E4D6C4",
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FCF6EA", "#F3C0A6", "#C8476F"), heat_text="ink", donut_bottom=True, series=[RASP, GREEN, GOLD, "#C8693F", "#7A4A86", "#5F7F52", "#4F7FA3", "#8C6A5B"])
FIELD = dict(half=RASP, rush=PEACH, brides=SAGE, divorce=PLUM, children=BLUSH, details="#C3CFB5", about="#EFC3AE")
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


# ---- outlines, clockwise, closed
def circle(cx, cy, r, n=720):
    return [(cx + r * math.sin(i * 2 * math.pi / n), cy - r * math.cos(i * 2 * math.pi / n)) for i in range(n)]


def frame(x, y, w, h, r):
    out = []
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        out += [(cx + r * math.cos(math.radians(a + t)), cy + r * math.sin(math.radians(a + t))) for t in range(0, 91, 3)]
    return out


def arch(x, y, w, h):
    r = w / 2
    return [(x + r + r * math.cos(math.radians(a)), y + r + r * math.sin(math.radians(a))) for a in range(-180, 1, 2)] + [(x + w, y + h), (x, y + h)]


def walk(path, u):
    """Points at even steps of about u along the outline, each with the direction to the outside."""
    q = np.array(path + path[:1], float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = max(4, round(L[-1] / u))
    at = lambda t: np.array([np.interp(t % L[-1], L, q[:, 0]), np.interp(t % L[-1], L, q[:, 1])])
    def one(k):
        t = k * L[-1] / n; a, b = at(t - 3), at(t + 3); g = (b - a) / (math.hypot(*(b - a)) or 1)
        return at(t), np.array([g[1], -g[0]]), g
    return one, n, L[-1] / n


def lace(im, path, u=34, rows=3, colour=IVORY, cut=None, move=(0, 0), shade=1.0):
    """A sheet of paper lace. u = width of a scallop, rows = how deep the pattern goes; cut = polygon that is taken away."""
    m = Image.new("L", (W * S + 240, H * S + 240)); d = ImageDraw.Draw(m); O = 120
    P = lambda p: ((p[0] + move[0]) * S + O, (p[1] + move[1]) * S + O)
    one, n, u = walk(path, u)
    d.polygon([P(p) for p in path], fill=255)
    def dot(p, r, f=0):
        a, b = P(p); d.ellipse((a - r * S, b - r * S, a + r * S, b + r * S), fill=f)
    def drop(p, v, long, wide):                                            # a teardrop, its point against v
        g = np.array([-v[1], v[0]]); pts = []
        for i in range(28):
            t = i / 28 * 2 * math.pi; pts.append(P(p + v * long * (math.cos(t) * .5) + g * wide * .5 * math.sin(t) * math.sin(t / 2) ** .9))
        d.polygon(pts, fill=0)
    fan = [(math.cos(a), math.sin(a)) for a in np.radians([18, 54, 90, 126, 162])]
    for k in range(n):
        p, v, g = one(k)
        dot(p, u * .56, 255)
        for a in np.radians([10, 50, 90, 130, 170]):                      # a small picot edge
            dot(p + (g * math.cos(a) + v * math.sin(a)) * u * .56, u * .085, 255)
    for k in range(n):
        p, v, g = one(k)
        for a, b in fan:
            dot(p + (g * a + v * b) * u * .37, u * .07)
        dot(p + v * u * .06, u * .15)
        h, z, e = one(k + .5)
        if rows > 1:
            drop(h - z * u * .42, z, u * .62, u * .34); dot(p - v * u * .36, u * .06)
        if rows > 2:
            q = p - v * u * 1.12
            for a in (-60, -30, 0, 30, 60):                               # an open flower
                r = math.radians(a); w = v * math.cos(r) + g * math.sin(r)
                drop(q + w * u * .33, w, u * .36, u * .17)
            dot(q - v * u * .04, u * .06); dot(h - z * u * 1.0, u * .055)
        if rows > 3:
            dot(h - z * u * 1.62, u * .05); drop(p - v * u * 1.72, -v, u * .42, u * .22)
        if rows > 4:
            for a in (-.25, .25):
                j, z2, _ = one(k + a); dot(j - z2 * u * 2.2, u * .06)
    if cut:
        d.polygon([P(p) for p in cut], fill=0)
    bb = m.getbbox(); x0, y0, x1, y1 = max(O, bb[0] - 60), max(O, bb[1] - 60), min(O + W * S, bb[2] + 60), min(O + H * S, bb[3] + 60)
    a = np.asarray(m, float) / 255
    sh = np.asarray(m.resize((m.width // 3, m.height // 3)).filter(ImageFilter.GaussianBlur(3)).resize(m.size), float) / 255
    sh = np.roll(sh, (15, 9), (0, 1)) * .42 * shade
    soft = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), float) / 255
    lit = (np.roll(soft, (4, 4), (0, 1)) - np.roll(soft, (-4, -4), (0, 1)))
    c = np.s_[y0:y1, x0:x1]
    base = np.asarray(im.crop((x0 - O, y0 - O, x1 - O, y1 - O)), float)
    base = base * (1 - sh[c][..., None])
    r = np.random.default_rng(3); grain = np.asarray(Image.fromarray((r.random(((y1 - y0) // 3 + 1, (x1 - x0) // 3 + 1)) * 255).astype("uint8")).resize((x1 - x0, y1 - y0), Image.BICUBIC), float) / 255 - .5
    col = np.clip(rgb(colour) + lit[c][..., None] * 26 + grain[..., None] * 5, 0, 255)
    im.paste(Image.fromarray((base * (1 - a[c][..., None]) + col * a[c][..., None]).astype("uint8")), (x0 - O, y0 - O))


# ---- ribbon, cards, confetti
def spline(pts, n=24):
    p = np.array(pts, float); k = len(p); at = lambda i: p[min(max(i, 0), k - 1)]; out = []
    for i in range(k - 1):
        a, b, c, e = at(i - 1), at(i), at(i + 1), at(i + 2)
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out + [p[-1]])


def ribbon(im, pts, w=22, turn=150, phase=0.0, colour=GREEN):
    """Satin: the band turns over again and again, the back is darker."""
    q = spline(pts); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    t = np.arange(0, L[-1], 1.0); q = np.c_[np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])]
    g = np.gradient(q, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9
    f = np.sin(t / turn * math.pi + phase); f = np.sign(f) * np.abs(f) ** .45
    v = np.c_[-g[:, 1], g[:, 0]] * (np.maximum(np.abs(f), .16) * w / 2)[:, None]
    m = Image.new("L", im.size); sd = ImageDraw.Draw(m)
    sd.polygon([(x * S + 8, y * S + 14) for x, y in np.vstack([q + v, (q - v)[::-1]])], fill=105)
    im.paste("#1A0A12", (0, 0), m.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im); c = rgb(colour); shine = np.gradient(f) * 20
    for i in range(len(t) - 1):
        for a0, a1, k in ((-1, -.86, .72), (-.86, .86, 1), (.86, 1, .72)):
            z = (1.0 if f[i] > 0 else .66) * k + .55 * max(0, math.cos(t[i] / turn * 2 * math.pi + phase * 2 + 2.2)) ** 5 * k + shine[i] * .02
            col = tuple(int(min(255, max(0, x * z + (14 if z > 1.1 else 0)))) for x in c)
            p = [q[i] + v[i] * a0, q[i + 1] + v[i + 1] * a0, q[i + 1] + v[i + 1] * a1, q[i] + v[i] * a1]
            d.polygon([(x * S, y * S) for x, y in p], fill=col)


def card(im, x, y, w, h, on):
    """A folded place card that stands on the ribbon."""
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(a * S, b * S) for a, b in ((x - 4, y - 5), (x + w + 7, y - 5), (x + w + 13, y + h + 10), (x + 6, y + h + 10))], fill=120)
    im.paste("#1A0A12", (0, 0), m.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); P = lambda *p: [(a * S, b * S) for a, b in p]
    d.polygon(P((x + 2, y - 11), (x + w + 2, y - 11), (x + w + 8, y - 4), (x - 2, y - 4)), fill="#D9CBB8" if not on else "#6E1131")
    d.polygon(P((x - 6, y - 7), (x + w + 6, y - 7), (x + w + 6, y + h + 5), (x - 6, y + h + 5)), fill=IVORY if not on else "#C22A5E")
    d.rectangle(((x - 2) * S, (y - 3) * S, (x + w + 2) * S, (y + h + 1) * S), outline="#D8B98A" if not on else "#F6C3D2", width=3)


def confetti(im, seed, n, zones, colours):
    r = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(n):
        x0, y0, x1, y1 = r.choice(zones); x, y, k, a = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(3.5, 7.5), r.uniform(.35, 1)
        t = r.uniform(0, 3.1); ell = [(x + k * math.cos(q) * math.cos(t) - k * a * math.sin(q) * math.sin(t), y + k * math.cos(q) * math.sin(t) + k * a * math.sin(q) * math.cos(t)) for q in np.linspace(0, 6.28, 24)]
        d.polygon([((p + 1) * S, (q + 2) * S) for p, q in ell], fill="#00000022" if im.mode == "RGBA" else tuple(int(v * .8) for v in im.getpixel((min(im.width - 1, max(0, int(x * S))), min(im.height - 1, max(0, int(y * S)))))))
        d.polygon([(p * S, q * S) for p, q in ell], fill=r.choice(colours))


def say(d, x, y, text, size, fill, face=THIN, anchor="ls", width=None):
    write(d, x, y, text, fit(d, text, face, size, width or 1300), fill, anchor)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, FIELD.get(active, BLUSH))
    if active == "half":
        box(d, 716, 0, 564, H, "#8C1741")
        confetti(im, 5, 60, [(1140, 230, 1225, 560), (1140, 230, 1225, 560), (4, 80, 90, 330), (640, 560, 712, 712)], [PEACH, IVORY, SAGE, "#E9738F"])
        lace(im, circle(372, 424, 310), 40, 4)
        say(d, 762, 206, "8.0", 118, PEACH); say(d, 760, 500, "3.9", 300, IVORY)
        say(d, 972, 168, "weddings per 1,000", 27, IVORY, SLANT); say(d, 972, 202, "people in 1964", 27, IVORY, SLANT)
        say(d, 768, 552, "and in 2024, in all of the EU:", 27, IVORY, SLANT); say(d, 768, 590, "half of the weddings are gone.", 27, IVORY, SLANT)
    elif active == "rush":
        confetti(im, 8, 70, [(1112, 90, 1276, 262), (1112, 90, 1276, 262)], [RASP, IVORY, SAGE, GOLD])
        say(d, 34, 236, "1989", 178, RASP)
        say(d, 440, 140, "The year the Swedes ran to the altar", 45, PLUM, width=670)
        lace(im, [(-60, 296), (1340, 296), (1340, 690), (-60, 690)], 40, 2)
    elif active == "brides":
        lace(im, arch(48, 104, 500, 720), 38, 3)
        say(d, 596, 158, "A bride is 25 in Ukraine,", 58, IVORY, width=650); say(d, 596, 226, "and 35 in Spain", 58, PLUM, width=650)
        lace(im, frame(606, 306, 636, 380, 10), 32, 1)
    elif active == "divorce":
        confetti(im, 4, 26, [(1160, 84, 1205, 200)], ["#8C1741", PEACH, SAGE])
        say(d, 46, 172, "After four years", 92, PEACH, SLANT, width=590)
        zig = [(x + (8 if i % 2 else -8) + 5 * math.sin(i * 2.3), 180 + i * 22) for i, x in enumerate([748 - i * 3.2 for i in range(28)])]
        whole = frame(54, 244, 1172, 434, 14)
        lace(im, whole, 40, 2, cut=zig + [(1400, 800), (1400, 100)], move=(-10, 4))
        lace(im, whole, 40, 2, cut=zig + [(-200, 800), (-200, 100)], move=(24, -8))
    elif active == "children":
        confetti(im, 12, 90, [(560, 76, 1276, 230), (470, 90, 760, 250)], [RASP, SAGE, GOLD, IVORY, PEACH])
        lace(im, circle(1296, 742, 660), 44, 4)
        say(d, 26, 258, "41%", 200, RASP)
    else:
        lace(im, frame(66, 104, 1148, 578, 18), 36, 1)
    line = [(-30, 44)] + [(x + 65 + o, y + 20 + s) for i, (x, y) in enumerate((b[0], b[1]) for b in st["tab_boxes"]) for o, s in ((0, 2), (89, 14 if i % 2 else -10))][:-1] + [(1310, 44)]
    ribbon(im, line, 24, 178, .5)
    if active == "half":
        ribbon(im, [(1262, 40), (1240, 150), (1268, 260), (1232, 380), (1262, 500), (1236, 610), (1270, 740)], 24, 130)
    elif active == "divorce":
        ribbon(im, [(1262, 40), (1244, 96), (1214, 150), (1236, 206)], 24, 120)
    for b, k in zip(tabs(st, len(keys)), keys):
        card(im, *b, k == active)
