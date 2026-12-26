"""A linocut of what lies under a street of New York: brownstones on top, then earth cut by brick sewers, iron pipes and burrows. The charts sit inside the tunnels, rats run along the pipes, the pages are manhole covers in a shaft."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font

INK, PAPER, BRICK, RUST, OCHRE, GREEN, MOULD, CLAY = "#231A14", "#F4E6C4", "#B23C22", "#7C2F1D", "#D4952F", "#5F7A33", "#87994A", "#DDB871"
CX, R0, DY, STEP = 58, 40, 160, 86                                      # the shaft with the covers
STYLE = dict(tab_boxes=[[CX - 48, DY + i * STEP - 13, 96, 26] for i in range(7)], tab_size=11, body=[160, 122, 1076, 552], font="Trebuchet MS", NAVY=INK, TEAL=GREEN, ACCENT=BRICK, INK=INK, MUTED="#4A382B", BG=OCHRE, CARD=PAPER, EDGE="#A98B5C",
             nav_text=PAPER, nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(PAPER, "#E0A03A", BRICK), heat_text="ink", donut_bottom=True, series=[BRICK, OCHRE, GREEN, INK, "#8A5A34", MOULD, "#D9713A", "#6E6A5C"])
FAT = "GILLUBCD.TTF"
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
up = lambda pts: [(x * S, y * S) for x, y in pts]


def mix(a, b, t):
    return "#%02x%02x%02x" % tuple(int(p + (q - p) * t) for p, q in zip(rgb(a), rgb(b)))


def noise(gen, a, b, w, h):
    return np.asarray(Image.fromarray((gen.random((max(2, a), max(2, b))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255


def curve(p, closed=True, n=10):
    """A smooth line through the points."""
    m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, e = (p[(i + k) % m] if closed else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n; out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out if closed else out + [p[-1]]


def rounded(x, y, w, h, r, r2=None):
    """The outline of a window, clockwise from the top left; r2 = radius at the bottom."""
    r2 = r if r2 is None else r2; out = []
    for cx, cy, q, a in ((x + r, y + r, r, 180), (x + w - r, y + r, r, 270), (x + w - r2, y + h - r2, r2, 0), (x + r2, y + h - r2, r2, 90)):
        out += [(cx + q * math.cos(math.radians(a + t)), cy + q * math.sin(math.radians(a + t))) for t in range(0, 91, 6)]
    return out


def ring(cx, cy, r):
    return [(cx + r * math.cos(t * math.pi / 60), cy + r * math.sin(t * math.pi / 60)) for t in range(120)]


def even(path, closed, step):
    """Points at equal distances, each with the normal that points to the left of the way (outwards when clockwise)."""
    p = path + [path[0]] if closed else path; seg = [math.dist(a, b) for a, b in zip(p, p[1:])]; total = sum(seg); n = max(2, round(total / step)); out = []; i = 0; done = 0
    for k in range(n + (0 if closed else 1)):
        t = total * k / n
        while i < len(seg) - 1 and done + seg[i] < t:
            done += seg[i]; i += 1
        q = (t - done) / max(seg[i], 1e-6); (a, b), (c, e) = p[i], p[i + 1]; l = max(seg[i], 1e-6)
        out.append((a + (c - a) * q, b + (e - b) * q, (e - b) / l, -(c - a) / l))
    return out


def gouge(d, pts, width, fill):
    """One cut of the knife: thick in the middle, sharp at both ends."""
    n = len(pts); a, b = [], []
    for i, (x, y) in enumerate(pts):
        u, v = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; l = math.dist(u, v) or 1; w = width * math.sin(math.pi * (i + .15) / (n - .7)) / 2
        nx, ny = -(v[1] - u[1]) / l * w, (v[0] - u[0]) / l * w; a.append((x + nx, y + ny)); b.append((x - nx, y - ny))
    d.polygon(up(a + b[::-1]), fill=fill)


def courses(im, path, thick, rows=2, seed=1, closed=True, length=27, tone=(BRICK, "#C4532F", "#99331F", "#A8452B")):
    """A wall of cut bricks along the path, on its outer side."""
    d = ImageDraw.Draw(im); r = random.Random(seed); step = 3; q = even(path, closed, step); n = len(q)
    off = lambda i, o: (q[i % n][0] + q[i % n][2] * o, q[i % n][1] + q[i % n][3] * o)
    idx = range(n) if closed else range(n)
    body = [off(i, thick + 4) for i in idx] + [off(i, -3) for i in reversed(idx)]
    if closed:
        d.polygon(up([off(i, thick + 4) for i in idx]), fill=INK)
    else:
        d.polygon(up(body), fill=INK)
    for c in range(rows):
        lo, hi = thick * c / rows + 1, thick * (c + 1) / rows - 1.2; count = max(3, round(n * step / length)); k = n / count
        for j in range(count):
            a, b = (j + (c % 2) * .5) * k + .5, (j + 1 + (c % 2) * .5) * k - .4
            if not closed and b > n - 1:
                continue
            ii = [a + (b - a) * t / 4 for t in range(5)]
            def at(f, o):
                i = int(f); t = f - i; u, v = off(i, o), off(i + 1 if closed else min(i + 1, n - 1), o); return u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t
            j2 = lambda: r.uniform(-.7, .7); base = r.choice(tone)
            d.polygon(up([at(f, hi + j2()) for f in ii] + [at(f, lo + j2()) for f in ii[::-1]]), fill=base)
            for m in range(r.randrange(1, 4)):                          # light cuts in the brick
                o = r.uniform(lo + 2, hi - 2); s = r.uniform(.05, .4); e = s + r.uniform(.25, .5)
                gouge(d, [at(a + (b - a) * (s + (e - s) * t / 4), o) for t in range(5)], 1.7, mix(base, PAPER, .55) if m else mix(base, INK, .5))


def window(im, x, y, w, h, r, thick, rows=2, seed=1, fill=PAPER, r2=None):
    p = rounded(x, y, w, h, r, r2); courses(im, p, thick, rows, seed); d = ImageDraw.Draw(im); d.polygon(up(p), fill=fill); d.line(up(p + p[:2]), fill=INK, width=3 * S, joint="curve")


def ground(im, base, cuts, shapes=(), seed=1, dens=1.0, calm=()):
    """Earth: long cuts that flow round the tunnels like rings in wood."""
    im.paste(base, (0, 0, W * S, H * S)); d = ImageDraw.Draw(im); gen = np.random.default_rng(seed); r = random.Random(seed)
    m = Image.new("L", (W // 4, H // 4)); q = ImageDraw.Draw(m)
    for p in shapes:
        q.polygon([(x / 4, y / 4) for x, y in p], fill=255)
    f = np.asarray(m.filter(ImageFilter.GaussianBlur(17)), float) / 255 * 3 + noise(gen, 5, 8, W // 4, H // 4) * .5 + np.linspace(0, 1.6, H // 4)[:, None]
    gy, gx = np.gradient(f)
    def way(x, y):
        i, j = min(max(int(y / 4), 0), H // 4 - 1), min(max(int(x / 4), 0), W // 4 - 1); a, b = -gy[i, j], gx[i, j]; l = math.hypot(a, b) or 1; return a / l, b / l
    y = 0
    while y < H:
        x = -r.uniform(0, 40)
        while x < W:
            u, v = x, y + r.uniform(-4, 4); p = [(u, v)]; long = r.randrange(5, 13)
            for _ in range(long):
                a, b = way(u, v); s = 1 if a >= 0 else -1; u += a * 4.5 * s; v += b * 4.5 * s; p.append((u, v))
            if r.random() < dens and not any(cx - 6 < c[0] < cx + cw + 6 and cy - 5 < c[1] < cy + ch + 5 for c in p[::3] + p[-1:] for cx, cy, cw, ch in calm):
                gouge(d, p, r.uniform(1.6, 3.6), r.choice(cuts))
            x += long * 4.5 + r.uniform(6, 26)
        y += 9
    for _ in range(46):                                                 # stones
        x, y, k = r.uniform(125, W), r.uniform(120, H), r.uniform(3, 8)
        if any(cx - 12 < x < cx + cw + 12 and cy - 12 < y < cy + ch + 12 for cx, cy, cw, ch in calm):
            continue
        p = [(x + k * r.uniform(.8, 1.3) * math.cos(a), y + k * r.uniform(.5, .9) * math.sin(a)) for a in (0, .9, 1.8, 2.9, 3.9, 5.1)]; d.polygon(up(p), fill=INK); d.polygon(up([(a + (x - a) * .3, b + (y - b) * .3) for a, b in p]), fill=mix(base, PAPER, .45))


def lino(im, x, y, text, size, fill, width=None, anchor="lm", shade=INK, seed=1, fnt=FAT, drop=4):
    """Letters cut by hand: rough edges, a few slips of the knife."""
    d = ImageDraw.Draw(im); f = fit(d, text, fnt, size, width) if width else font(fnt, size); box = d.textbbox((x * S, y * S), text, font=f, anchor=anchor); p = 40
    w, h = box[2] - box[0] + 2 * p, box[3] - box[1] + 2 * p; m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((x * S - box[0] + p, y * S - box[1] + p), text, font=f, fill=255, anchor=anchor)
    gen = np.random.default_rng(seed); big = size > 30; v = np.asarray(m.filter(ImageFilter.GaussianBlur(3 if big else 1)), float) / 255 + (noise(gen, h // 11, w // 11, w, h) - .5) * (.62 if big else .22)
    a = Image.fromarray((np.clip((v - .5) * 6 + .5, 0, 1) * 255).astype("uint8")); at = (box[0] - p, box[1] - p)
    if drop:
        im.paste(Image.new("RGB", (w, h), shade), (at[0] + drop * S, at[1] + drop * S), a)
    c = Image.new("RGB", (w, h), fill)
    if big:
        q = ImageDraw.Draw(c); r = random.Random(seed)
        for _ in range(int(w * h / 26000)):
            u, z = r.uniform(0, w / S), r.uniform(0, h / S); gouge(q, [(u + 4 * i, z - 1.3 * i) for i in range(6)], r.uniform(1, 2), mix(fill, shade, .45))
    im.paste(c, at, a); return (box[2] - box[0]) / S


BODY = [(63, -12), (54, -21), (43, -29), (32, -33), (16, -35), (-6, -43), (-32, -41), (-51, -27), (-57, -11), (-50, 0), (-28, 3), (0, -1), (24, -3), (42, -3), (56, -6)]


def rat(im, x, y, k=1.0, left=False, fill=INK, cut=PAPER, seed=1, turn=0, ear=None):
    """A running rat; x, y = the ground under its middle."""
    d = ImageDraw.Draw(im); s = -1 if left else 1; c, z = math.cos(math.radians(turn)), math.sin(math.radians(turn)); r = random.Random(seed)
    P = lambda pts: [(x + (a * s * c - b * z) * k, y + (a * s * z + b * c) * k) for a, b in pts]; ear = ear or mix(fill, BRICK, .6)
    tail = curve([(-52, -10), (-76, -3), (-98, -13), (-122, -8), (-140, -16)], False)
    for i, (a, b) in enumerate(zip(P(tail), P(tail)[1:])):
        d.line(up([a, b]), fill=fill, width=max(2, round((7 - 5.4 * i / len(tail)) * k * S)), joint="curve")
    for leg in ([(30, -8), (38, 4), (51, 7)], [(17, -8), (12, 5), (21, 8)], [(-34, -6), (-24, 6), (-9, 8)], [(-46, -8), (-57, 4), (-68, 8)]):
        q = P(curve(leg, False)); d.line(up(q), fill=fill, width=max(2, round(7 * k * S)), joint="curve"); u = q[-1]; e = 3.4 * k; d.ellipse(((u[0] - e) * S, (u[1] - e) * S, (u[0] + e) * S, (u[1] + e) * S), fill=fill)
    d.polygon(up(P(curve(BODY))), fill=fill)
    for a, b, q, col in ((22, -38, 9, fill), (30, -37, 9.5, fill), (30, -37, 5.6, ear), (45, -21, 2.9, cut), (45.6, -20.6, 1.3, fill), (62, -12, 2.6, ear)):
        (u, v), = P([(a, b)]); d.ellipse(((u - q * k) * S, (v - q * k) * S, (u + q * k) * S, (v + q * k) * S), fill=col)
    for i in range(int(34 if k > .9 else 13)):                          # fur
        a = r.uniform(-48, 12); t = (a + 48) / 60; b = r.uniform(-34, -8) - 3 * math.sin(math.pi * t); l = r.uniform(7, 14)
        gouge(d, P([(a + l * j / 4, b - 1.6 * math.sin(j / 4 * math.pi) + j * .4) for j in range(5)]), max(.8, 1.7 * k ** .7), cut)
    for b, e in ((-15, -21), (-11, -13), (-8, -5)):
        d.line(up(P([(56, b + 2), (76, e)])), fill=fill, width=max(2, round(.9 * k * S)))


def pipe(im, x0, y0, x1, y1, r, base=GREEN, joints=(), seed=1):
    """An iron pipe, level or upright."""
    d = ImageDraw.Draw(im); q = random.Random(seed); flat = y0 == y1; a, b = ((x0, x1) if flat else (y0, y1))
    P = lambda u, v: ((u * S, (y0 + v) * S) if flat else ((x0 + v) * S, u * S)); rect = lambda u0, v0, u1, v1, c: d.rectangle((*P(u0, v0), *P(u1, v1)) if flat else (P(u0, v0)[0], P(u0, v0)[1], P(u1, v1)[0], P(u1, v1)[1]), fill=c)
    rect(a, -r - 2, b, r + 2, INK); rect(a, -r, b, r, base); rect(a, r * .45, b, r, mix(base, INK, .5)); u = a
    while u < b:
        l = q.uniform(20, 60); v = q.uniform(-r * .75, r * .2); p = [(u + l * i / 5, v) for i in range(6)]; gouge(d, [(c, y0 + e) if flat else (x0 + e, c) for c, e in p], 2, mix(base, PAPER, .6)); u += l * .6
    for j in joints:
        rect(j - 9, -r - 6, j + 9, r + 6, INK); rect(j - 7, -r - 4, j - 1.5, r + 4, mix(base, PAPER, .25)); rect(j + 1.5, -r - 4, j + 7, r + 4, base)


def water(im, path, top, seed=1):
    """Sewer water inside the outline, from the height `top` down."""
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(up(path), fill=255); c = Image.new("RGB", im.size, GREEN); d = ImageDraw.Draw(c); r = random.Random(seed); x0, x1 = min(p[0] for p in path), max(p[0] for p in path); y1 = max(p[1] for p in path)
    y = top + 9
    while y < y1:
        x = x0 + r.uniform(-20, 20)
        while x < x1:
            l = r.uniform(24, 60); gouge(d, [(x + l * i / 8, y + 2.6 * math.sin(i * .8)) for i in range(9)], r.uniform(2, 4), r.choice([MOULD, "#C2C782", INK, "#3E5222"])); x += l + r.uniform(4, 22)
        y += 9
    k = ImageDraw.Draw(m); k.rectangle((0, 0, W * S, top * S), fill=0); im.paste(c, (0, 0), m)
    ImageDraw.Draw(im).line(up([(x, top + 1.6 * math.sin(x / 9)) for x in np.arange(x0 + 2, x1 - 1, 3)]), fill=INK, width=3 * S, joint="curve")


def house(im, x, w, h, base, col, r):
    d = ImageDraw.Draw(im); y = base - h; box = lambda a, b, c, e, f: d.rectangle((a * S, b * S, c * S, e * S), fill=f); lite = mix(col, PAPER, .6)
    box(x, y, x + w, base, INK); box(x + 2, y + 2, x + w - 2, base, col); box(x - 3, y - 4, x + w + 3, y + 4, INK); box(x - 1, y - 2, x + w + 1, y + 1, lite)
    for i in range(int(w / 9)):
        box(x + 4 + i * 9, y + 5, x + 8 + i * 9, y + 9, INK)
    for _ in range(int(w * h / 90)):
        a, b = r.uniform(x + 4, x + w - 14), r.uniform(y + 12, base - 4); gouge(d, [(a + 2.2 * i, b) for i in range(5)], 1.3, mix(col, INK, .4))
    n = 3; step = w / n; door = r.randrange(n)
    for f in range(max(1, int((h - 14) // 25))):
        for i in range(n):
            a, b = x + step * (i + .5), y + 14 + f * 25; low = b + 25 > base - 12
            if low and i == door:
                box(a - 7, b, a + 7, base, INK); box(a - 5, b + 2, a + 5, base, OCHRE if col != OCHRE else GREEN)
                for s in range(4):
                    box(a - 9 - s * 2.5, base - 12 + s * 3, a + 9 + s * 2.5, base - 9.6 + s * 3, PAPER); box(a - 9 - s * 2.5, base - 9.8 + s * 3, a + 9 + s * 2.5, base - 9 + s * 3, INK)
                continue
            lit = r.random() < .45; box(a - 6, b - 2, a + 6, b + 16, INK); box(a - 8, b - 4, a + 8, b - 1, lite); box(a - 4.4, b + .4, a - .6, b + 14, "#F0C35A" if lit else "#4C3B2E"); box(a + .6, b + .4, a + 4.4, b + 14, "#F0C35A" if lit else "#4C3B2E")


def street(im, base):
    d = ImageDraw.Draw(im); r = random.Random(11); d.rectangle((0, 0, W * S, base * S), fill=PAPER)
    for i in range(60):
        x, y = r.uniform(0, W), r.uniform(0, 40); gouge(d, [(x + 9 * j, y) for j in range(7)], 2, "#E3C98F")
    x = -14; k = 0; tone = [BRICK, "#8A5A34", RUST, MOULD, "#C4532F", OCHRE, "#8A5A34"]
    while x < W:
        w = r.choice([66, 74, 82, 90]); house(im, x, w, r.choice([66, 74, 80, 86, 62]), base, tone[k % 7], r); x += w - 1; k += 1
        if k % 4 == 0:                                                  # a gap with a tree
            for a, b, q in ((22, 40, 17), (12, 52, 12), (32, 50, 13)):
                d.ellipse(((x + a - q) * S, (base - b - q + 8) * S, (x + a + q) * S, (base - b + q + 8) * S), fill=GREEN)
            for _ in range(16):
                a, b = x + r.uniform(4, 34), base - r.uniform(30, 58); gouge(d, [(a + 2 * j, b - j) for j in range(4)], 1.6, "#C2C782")
            d.rectangle(((x + 20) * S, (base - 28) * S, (x + 24) * S, base * S), fill=INK); x += 46
    d.rectangle((0, base * S, W * S, (base + 12) * S), fill=INK)
    x = 0
    while x < W:
        w = r.uniform(38, 60); d.rectangle(((x + 1.5) * S, (base + 2) * S, (x + w - 1) * S, (base + 9) * S), fill=r.choice(["#CFC09A", "#BDAE8A", "#D9CBA6"])); x += w


def shaft(im, keys, active, top=0):
    d = ImageDraw.Draw(im); d.rectangle((0, top * S, 112 * S, H * S), fill=INK); r = random.Random(2)
    courses(im, [(112, top), (112, H + 6)], 13, 1, 5, False, 24)
    for x in (30, 86):
        d.rectangle(((x - 3) * S, top * S, (x + 3) * S, H * S), fill="#6E6A5C")
    for y in range(top + 12, H, 21):
        d.rectangle((30 * S, (y - 2) * S, 86 * S, (y + 2) * S), fill="#8C8670")
    for i, k in enumerate(keys):
        y = DY + i * STEP; on = k == active; iron, stud = (OCHRE, INK) if on else ("#47553D", "#A8AE86")
        o = lambda q, c: d.ellipse(((CX - q) * S, (y - q) * S, (CX + q) * S, (y + q) * S), fill=c)
        o(R0 + 4, INK); o(R0 + 1, PAPER if on else "#7D8566"); o(R0 - 2, INK); o(R0 - 4, iron)
        for a in range(0, 360, 20):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); d.line(up([(CX + 24 * c, y + 24 * s), (CX + 33 * c, y + 33 * s)]), fill=stud, width=3 * S)
        for q in (20, 14):
            d.ellipse(((CX - q) * S, (y - q) * S, (CX + q) * S, (y + q) * S), outline=stud, width=2 * S)
        b = (CX - 47, y - 12, CX + 47, y + 12); d.rounded_rectangle([v * S for v in b], 5 * S, fill=INK); d.rounded_rectangle([v * S for v in (b[0] + 2, b[1] + 2, b[2] - 2, b[3] - 2)], 4 * S, fill=PAPER if on else "#2E3A26")


def burrows(im, ways, width):
    """Dug passages that open into each other: dark, with a light cut edge."""
    d = ImageDraw.Draw(im); ways = [curve(p, False) for p in ways]
    for w, c, p in [(w, c, p) for w, c in ((width + 10, INK), (width + 5, "#F0D59A"), (width, "#3A2A1E")) for p in ways]:
        d.line(up(p), fill=c, width=round(w * S), joint="curve")
        for x, y in (p[0], p[-1]):
            d.ellipse(((x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S), fill=c)


def blob(x, y, w, h, seed, wob=7):
    """A chamber dug by paws: a window with an uneven edge."""
    r = random.Random(seed); q = even(rounded(x, y, w, h, min(w, h) * .2), True, 58); return curve([(a + n * r.uniform(0, wob * 1.6), b + m * r.uniform(0, wob * 1.6)) for a, b, n, m in q])


def chamber(im, p, fill=PAPER):
    d = ImageDraw.Draw(im); q = even(p, True, 9)
    d.polygon(up([(a + n * 9, b + m * 9) for a, b, n, m in q]), fill=INK); d.polygon(up([(a + n * 5.5, b + m * 5.5) for a, b, n, m in q]), fill="#F0D59A"); d.polygon(up([(a + n * 3, b + m * 3) for a, b, n, m in q]), fill=INK); d.polygon(up(p), fill=fill)
    r = random.Random(3)
    for a, b, n, m in q:                                                # marks of claws round the edge
        if r.random() < .8:
            t = r.uniform(-.4, .4); u, v = n * math.cos(t) - m * math.sin(t), n * math.sin(t) + m * math.cos(t); l = r.uniform(8, 17); gouge(d, [(a + u * (13 + l * i / 4), b + v * (13 + l * i / 4)) for i in range(5)], 2.4, INK)


def printed(im, seed=3):
    """The grain of the paper shows through the ink a little."""
    gen = np.random.default_rng(seed); px = np.asarray(im, float); h, w = px.shape[:2]; g = noise(gen, h // 5, w // 5, w, h) * .6 + noise(gen, h // 14, w // 14, w, h) * .4
    dark = np.clip(1 - px.mean(axis=2) / 190, 0, 1); a = np.clip((g - .74) * 7, 0, 1) * dark * .30
    im.paste(Image.fromarray(np.clip(px + (rgb(PAPER) - px) * a[..., None], 0, 255).astype("uint8")))


def scene(im, d, st, keys, active, title, data):
    P = "trebucbd.ttf"; say = lambda x, y, t, size, c=INK, w=None: lino(im, x, y, t, size, c, w, fnt=P, drop=0)
    if active == "street":
        big, small = rounded(496, 188, 752, 500, 86, 60), rounded(152, 464, 288, 226, 34)
        ground(im, OCHRE, ["#B4761E", "#E9BC62", "#9A6219", "#E3AE4C"], [big, small, rounded(-20, 100, 135, 700, 4)], 4, calm=[(134, 166, 322, 262)])
        street(im, 100); pipe(im, 112, 148, W, 148, 8, joints=(210, 470, 760, 1040))
        for x, k, l, c in ((300, .68, False, INK), (450, .6, False, RUST), (650, .7, False, INK), (880, .74, True, INK), (1150, .62, True, RUST)):
            rat(im, x, 134.5, k, l, c, seed=x)
        window(im, 496, 188, 752, 500, 86, 25, 2, 3, r2=60); water(im, big, 634, 2); window(im, 152, 464, 288, 226, 34, 15, 1, 6)
        lino(im, 136, 236, "29%", 128, PAPER, 318, seed=5, drop=5)
        say(140, 326, "of inspections in 2021", 21); say(140, 354, "found signs of rats.", 21); say(140, 390, "In 2019 it was 13%.", 21, "#7A2413")
        shaft(im, keys, active, 111)
    elif active == "years":
        line = rounded(800, 330, 450, 358, 44); wall = rounded(142, 24, 616, 672, 8)
        ground(im, MOULD, ["#6D8038", "#A7B468", "#5B6E2C", "#B7C27C"], [line, wall], 7, calm=[(786, 20, 480, 262)])
        window(im, 142, 24, 616, 672, 8, 13, 1, 8); pipe(im, 771, 296, W, 296, 9, BRICK, joints=(860, 1180)); rat(im, 960, 281, .72, True, seed=4); rat(im, 1110, 281, .6, True, RUST, seed=9)
        window(im, 800, 330, 450, 358, 44, 17, 1, 9)
        lino(im, 790, 66, "NOBODY LOOKED", 66, PAPER, 470, seed=6); say(792, 128, "in April 2020: not one inspection.", 22, w=470)
        say(792, 166, "Then finds went up. In October 2021", 19, w=470); say(792, 192, "it was 57%, but on only 1,074 visits.", 19, w=470); say(792, 232, "One row is a year, one brick a month.", 17, "#33421A", 470)
        shaft(im, keys, active)
    elif active == "map":
        hole = ring(916, 360, 330); a, b = rounded(146, 206, 356, 218, 22), rounded(146, 456, 380, 236, 26)
        ground(im, BRICK, ["#97301B", "#CC5C3A", "#7F2714", "#D87450"], [hole, a, b], 9, calm=[(134, 14, 440, 188)])
        courses(im, hole, 28, 2, 4, length=30); ImageDraw.Draw(im).polygon(up(hole), fill="#1C1511")
        q = ImageDraw.Draw(im); r = random.Random(6)
        for k in range(120):                                            # the round wall inside the pipe
            t, z = r.uniform(0, 360), r.choice([322, 315]); gouge(q, [(916 + z * math.cos(math.radians(t + i * 1.6)), 360 + z * math.sin(math.radians(t + i * 1.6))) for i in range(6)], 2, "#5A4534")
        window(im, 146, 206, 356, 218, 22, 11, 1, 5); window(im, 146, 456, 380, 236, 26, 11, 1, 6)
        rat(im, 1190, 672, 1.0, True, INK, seed=8, turn=-32); rat(im, 1196, 62, .9, True, INK, seed=3, turn=38)
        x = lino(im, 138, 64, "456 squares", 100, PAPER, 420, seed=8); say(142, 128, "of 2,339 stand out: here at least", 18, PAPER, 420); say(142, 152, "4 in 10 inspections found signs of rats.", 18, PAPER, 420); say(142, 174, "One dot is one square of 370 metres.", 15, "#F3C9A0")
        shaft(im, keys, active)
    elif active == "clues":
        a, b, nest = blob(560, 34, 684, 350, 2), blob(560, 438, 684, 250, 5), blob(160, 420, 316, 246, 8)
        ground(im, CLAY, ["#C0964A", "#EBD09A", "#A67C36", "#F2DDB0"], [a, b, nest], 12, calm=[(134, 20, 392, 312)])
        burrows(im, [[(112, 380), (200, 372), (330, 384), (470, 392), (540, 340), (620, 300)], [(330, 384), (322, 440), (320, 520)], [(470, 540), (520, 560), (600, 580)], [(900, 360), (880, 410), (900, 480)]], 40)
        chamber(im, nest, "#3A2A1E"); chamber(im, a); chamber(im, b)
        q = ImageDraw.Draw(im); r = random.Random(4)
        for k in range(150):                                            # straw
            x, y, t = r.uniform(180, 456), 640 + r.uniform(-20, 20) - 10 * abs(math.cos((k % 30) / 9)), r.uniform(-.5, .5); l = r.uniform(18, 44); gouge(q, [(x + l * i / 4 * math.cos(t) - l / 2, y + l * i / 4 * math.sin(t)) for i in range(5)], 2.6, r.choice([OCHRE, "#F0D59A", "#B4761E"]))
        rat(im, 350, 622, 1.62, False, OCHRE, INK, 7, ear=BRICK)
        for x, y, k in ((238, 506, .5), (402, 484, .44)):
            rat(im, x, y + 12, k, k < .48, "#B4761E", INK, 5, ear=BRICK)
        rat(im, 210, 386, .56, False, OCHRE, INK, 3, ear=BRICK)
        lino(im, 136, 90, "3 in 100", 118, BRICK, 384, seed=9, drop=4); say(140, 170, "finds had a live rat.", 25); say(140, 214, "65 in 100 had a burrow, 48 had", 19, w=384); say(140, 240, "droppings. Inspectors read the", 19, w=384); say(140, 266, "traces, they rarely meet the rat.", 19, w=384)
        shaft(im, keys, active)
    elif active == "second":
        a, b = rounded(580, 44, 668, 292, 50), rounded(580, 412, 668, 276, 50)
        ground(im, "#C98A4B", ["#A96E33", "#E2B074", "#8F5926", "#E9BE86"], [a, b, rounded(118, 440, 460, 170, 60)], 15, calm=[(134, 20, 400, 360)])
        way = [curve([(100, 560), (330, 556), (440, 505), (492, 380), (530, 235), (640, 190)], False), curve([(100, 560), (260, 566), (420, 556), (560, 552), (660, 550)], False)]
        for p in way:
            courses(im, [(x + q[2] * 42, y + q[3] * 42) for q in even(p, False, 6) for x, y in [q[:2]]], 15, 1, 3, False); courses(im, [(q[0] - q[2] * 42, q[1] - q[3] * 42) for q in even(p, False, 6)][::-1], 15, 1, 4, False)
        q = ImageDraw.Draw(im)
        for w, c in ((86, INK), (80, "#4A3527")):
            for p in way:
                q.line(up(p), fill=c, width=w * S, joint="curve")
        r = random.Random(3)
        for p in way:                                                   # cuts along the way of the water
            for k in range(46):
                i = r.randrange(2, len(p) - 9); o = r.uniform(-32, 32); gouge(q, [(p[i + j][0], p[i + j][1] + o) for j in range(5)], 2.6, r.choice(["#7A5A3F", "#2E2119", "#8A6A4A"]))
        window(im, 580, 44, 668, 292, 50, 22, 2, 5); window(im, 580, 412, 668, 276, 50, 22, 2, 6)
        rat(im, 280, 580, 1.0, False, OCHRE, INK, 3, ear=BRICK); rat(im, 512, 372, .66, False, PAPER, INK, 4, turn=-72, ear=BRICK); rat(im, 490, 578, .7, False, PAPER, INK, 5, ear=BRICK)
        lino(im, 136, 100, "55%", 150, "#A8321A", 330, seed=10, shade=INK, drop=5); [say(140, 202 + 28 * i, s, 20) for i, s in enumerate(("still had signs of rats", "when the inspector came", "again: 147,749 of 266,866", "cases with a second visit."))]
        shaft(im, keys, active)
    else:
        x, y, w, h = st["body"]; p = rounded(x - 14, y - 12, w + 28, h + 24, 30); col = MOULD if active == "details" else OCHRE
        ground(im, col, [mix(col, INK, .2), mix(col, PAPER, .35), mix(col, INK, .32)], [p], 20, calm=[(134, 14, 700, 76)])
        window(im, x - 14, y - 12, w + 28, h + 24, 30, 15, 1, 7); lino(im, 142, 52, "Every number below ground" if active == "details" else "How the rats were counted", 54, PAPER, 700, seed=12)
        rat(im, 1010, 88, .9, False, INK, seed=2); rat(im, 1160, 88, .7, False, RUST, seed=6); shaft(im, keys, active)
    printed(im)
    if active == "map":                                                 # no grain where it could be taken for a dot
        ImageDraw.Draw(im).polygon(up(ring(916, 360, 311)), fill="#1C1511")
