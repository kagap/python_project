"""A cross-section of the earth: every page is rock in horizontal layers, and one huge skeleton of a big theropod is dug out of them page by page; the pages are the segments of a drill core."""
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

BONE, SOIL, OCHRE, RUST, SLATE, DEEP = "#F1E4C6", "#23170F", "#C48A35", "#8E3E1F", "#4B5A62", "#29343A"
CORE = ["#C48A35", "#8E3E1F", "#D9C8A2", "#4B5A62", "#A8602C", "#5B2417", "#29343A"]
CX, CW_ = 1168, 92
STYLE = dict(tab_boxes=[[CX, 62 + i * 90, CW_, 30] for i in range(7)], tab_size=11, body=[36, 176, 1090, 520], font="Segoe UI", NAVY="#5B2417", TEAL=SLATE, ACCENT=RUST, INK="#2A1B12", MUTED="#5A4634", BG="#E3D3AE", CARD="#EFE3C8", EDGE="#C9B68C",
             nav_texts=["#23170F", BONE, "#23170F", BONE, "#FFFFFF", BONE, BONE], nav_text=BONE, nav_active_text="#23170F", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#EFE3C8", "#DDB368", "#C4793A"), heat_text="ink", donut_bottom=True, series=["#B5482A", "#E0A33A", "#F1E4C6", "#93826C", "#5F7885", "#5B2417", "#151C20", "#A8602C"])
STENCIL, SLAB, SLABB = "STENCIL.TTF", "ROCK.TTF", "ROCKB.TTF"
AGE9 = ["#A86C28", "#8E3E1F", "#56656D", "#74502F", "#9C4C26", "#3D4A51", "#97703A", "#5E2A1C", "#29343A"]
AGES = ["66 to 80", "80 to 100", "100 to 120", "120 to 140", "140 to 160", "160 to 180", "180 to 200", "200 to 220", "over 220"]
# page: the layers from the top as (y, colour)
LAYERS = dict(depth=[(0, "#E3D3AE"), (118, SOIL)] + [(132 + i * 65.3, c) for i, c in enumerate(AGE9)],
              where=[(0, OCHRE), (112, RUST), (132, DEEP), (560, "#5E2A1C"), (680, "#A86C28")],
              who=[(0, RUST), (40, DEEP), (660, "#74502F"), (690, "#A86C28")],
              names=[(0, SLATE), (150, "#3D4A51"), (262, OCHRE), (282, "#E3D3AE"), (690, RUST)],
              tracks=[(0, "#E0B567"), (330, "#74502F"), (346, "#7A3219"), (700, DEEP)])


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def rock(im, layers, seed):
    rnd, gen = random.Random(seed), np.random.default_rng(seed)
    x = np.arange(W * S)
    noise = lambda a, b, s: np.asarray(Image.fromarray((gen.random((a, b)) * 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC), float)[..., None] / 255 - 0.5
    grain = noise(H * 2, W // 4, 0) * 13 + noise(90, 30, 0) * 14
    px, yy = np.zeros((H * S, W * S, 3)), np.arange(H * S)[:, None]
    for i, (y, c) in enumerate(layers):
        a, b = rnd.random() * 6, rnd.random() * 6
        amp = 0 if y == 0 else min(3.2, 1.2 + y / 160)
        line = (y + amp * (np.sin(x / S / 97 + a) + 0.6 * np.sin(x / S / 41 + b))) * S
        px = np.where((yy >= line)[..., None], rgb(c), px)
        if y:
            px = np.where(((yy >= line) & (yy < line + 2.2 * S))[..., None], rgb(c) * 0.62, px)
    im.paste(Image.fromarray(np.clip(px + grain, 0, 255).astype("uint8")), (0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(420):                                                  # pebbles
        X, Y, r = rnd.uniform(0, W), rnd.uniform(130, H), rnd.uniform(0.8, 2.8)
        d.ellipse(((X - r * 1.7) * S, (Y - r * .8) * S, (X + r * 1.7) * S, (Y + r * .8) * S), fill=rnd.choice([(255, 240, 210, 34), (0, 0, 0, 44)]))


def curve(pts, closed=False, n=10):
    """Catmull-Rom through the points."""
    q = [pts[-1], *pts, pts[0], pts[1]] if closed else [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out + ([] if closed else [pts[-1]])


def shaft(a, b, w, k=1.55, bend=0.0):
    """A long bone with two knobs."""
    L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    prof = [(0, .55), (.03, .95), (.1, .95), (.2, .6), (.5, .48), (.8, .56), (.9, .9), (.97, .9), (1, .5)]
    w1 = w * k / 1.55
    side = lambda s: [(a[0] + ux * L * t - uy * (s * w1 * r + bend * math.sin(math.pi * t)), a[1] + uy * L * t + ux * (s * w1 * r + bend * math.sin(math.pi * t))) for t, r in prof]
    return curve(side(1) + side(-1)[::-1], True, 6)


def taper(pts, w0, w1):
    c = curve(pts, n=12); l, r = [], []
    for i, (x, y) in enumerate(c):
        a, b = c[max(0, i - 1)], c[min(len(c) - 1, i + 1)]; L = math.dist(a, b) or 1
        w = (w0 + (w1 - w0) * i / (len(c) - 1)) / 2; nx, ny = -(b[1] - a[1]) / L * w, (b[0] - a[0]) / L * w
        l.append((x + nx, y + ny)); r.append((x - nx, y - ny))
    return l + r[::-1]


SPINE = curve([(101, 20), (118, 30), (140, 29), (162, 15), (190, 2), (230, -7), (280, -8), (330, -2), (380, 6), (440, 12), (520, 13), (600, 8), (690, 2), (780, 3), (870, 12)], n=30)


def bones():
    """[(part, polygon, holes)] in the units of the skull: 100 long, nose to the left, y down."""
    out = []
    add = lambda part, poly, holes=(): out.append((part, poly, holes))
    # the far leg and arm come first: the near ones lie over them
    add("legs", shaft((368, 30), (404, 112), 13)); add("legs", shaft((404, 112), (450, 176), 10)); add("legs", shaft((450, 176), (440, 232), 8))
    for tip in ((398, 246), (404, 254), (420, 260)):
        mid = ((440 + tip[0]) / 2, (232 + tip[1]) / 2 - 3)
        add("feet", shaft((438, 234), mid, 6)); add("feet", taper([mid, ((mid[0] + tip[0]) / 2, mid[1] + 2), tip], 7, 1))
    cum = [0]
    for a, b in zip(SPINE, SPINE[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    at = lambda s: SPINE[min(range(len(cum)), key=lambda i: abs(cum[i] - s))]
    s, verts = 6, []
    while s < cum[-1] - 4:
        x, y = at(s); size = 13 if x < 165 else 15 if x < 400 else max(3.2, 15 - (x - 400) / 38)
        x2, y2 = at(s + size); verts.append((x, y, x2, y2, size)); s += size * 1.06
    ribs = [v for v in verts if 166 < v[0] < 318]
    for i, (x, y, *_r) in enumerate(ribs):                                 # ribs
        t = i / (len(ribs) - 1); L = 52 + 52 * math.sin(math.pi * min(1, .22 + t * .95))
        add("ribs", taper([(x + 5, y + 6), (x + 17, y + L * .3), (x + 19, y + L * .68), (x + 5, y + L)], 5.4, 2.2))
    for x, y, x2, y2, z in verts:
        part = "neck" if x < 166 else "ribs" if x < 318 else "hips" if x < 402 else "tail"
        L = math.dist((x, y), (x2, y2)) or 1; ux, uy = (x2 - x) / L, (y2 - y) / L
        P = lambda a, b: (x + ux * a * z - uy * b * z, y + uy * a * z + ux * b * z)
        high = .95 if part == "neck" else 1.35 if part in ("ribs", "hips") else 1.15 * z / 15 + .25
        add(part, curve([P(.2, -.3), P(.32, -high), P(.55, -high - .08), P(.86, -high + .05), P(.8, -.3)], True, 5))
        if part == "tail" and z > 4.4:
            add(part, taper([P(.9, .35), P(1.05, .8), P(1.35, .5 + 1.05 * z / 15 + .3)], z * .24, z * .1))
        add(part, curve([P(.02, -.42), P(.5, -.32), P(.95, -.42), P(1, 0), P(.95, .42), P(.5, .3), P(.02, .42), P(-.03, 0)], True, 5))
    add("hips", taper([(350, 36), (336, 74), (326, 104)], 11, 7)); add("hips", curve([(308, 106), (322, 98), (338, 104), (352, 111), (338, 117), (318, 115)], True))
    add("hips", taper([(372, 34), (394, 66), (420, 92)], 10, 4))
    add("hips", curve([(312, 6), (324, -10), (350, -17), (380, -13), (404, -1), (408, 14), (392, 21), (378, 24), (370, 36), (356, 34), (348, 38), (338, 27), (322, 22)], True))
    add("ribs", taper([(178, 56), (190, 36), (212, 16), (236, 4)], 13, 9))                       # shoulder blade and the small arm
    add("ribs", shaft((178, 56), (194, 78), 7)); add("ribs", shaft((194, 78), (180, 92), 5)); add("ribs", taper([(180, 92), (172, 97), (168, 104)], 4, .8)); add("ribs", taper([(181, 93), (177, 101), (176, 109)], 4, .8))
    add("legs", shaft((358, 30), (330, 122), 17, bend=5)); add("legs", shaft((331, 122), (386, 198), 13)); add("legs", shaft((386, 198), (362, 258), 11))
    for tip in ((302, 270), (308, 281), (328, 290)):
        a = (362, 261); m1 = (a[0] + (tip[0] - a[0]) * .38, a[1] + (tip[1] - a[1]) * .38 - 4); m2 = (a[0] + (tip[0] - a[0]) * .7, a[1] + (tip[1] - a[1]) * .7 - 4)
        add("feet", shaft(a, m1, 8.5)); add("feet", shaft(m1, m2, 7)); add("feet", taper([m2, ((m2[0] + tip[0]) / 2 - 2, (m2[1] + tip[1]) / 2 - 3), tip], 7, .8))
    add("feet", taper([(370, 250), (380, 258), (383, 268)], 5, .8))
    # the skull
    rot = lambda p, g=math.radians(-13), c=(92, 44): (c[0] + (p[0] - c[0]) * math.cos(g) - (p[1] - c[1]) * math.sin(g), c[1] + (p[0] - c[0]) * math.sin(g) + (p[1] - c[1]) * math.cos(g))
    jaw_top = lambda x: 47.5 - .9 * math.sin((x - 6) / 45 * math.pi)
    for i in range(12):
        x = 8 + i * 3.4; L = 4.2 + 2.4 * math.sin(i * 2.1) ** 2
        add("skull", [rot(p) for p in curve([(x - 1.5, jaw_top(x) + 1.5), (x - .8, jaw_top(x) - L * .55), (x + .8, jaw_top(x) - L), (x + 1.5, jaw_top(x) - L * .4), (x + 1.7, jaw_top(x) + 1.5)], True, 4)])
    add("skull", [rot(p) for p in curve([(94, 43), (95, 48), (89, 54), (78, 60), (62, 60), (42, 57), (22, 56.5), (9, 55), (4.5, 50), (7, 46.5), (20, 46.5), (38, 47), (52, 46), (62, 42), (74, 40), (84, 43)], True)],
        [[rot(p) for p in curve([(66, 49), (72, 47.5), (78, 50), (72, 53), (66, 52)], True)]])
    for i in range(12):
        x = 5 + i * 3.9; y = 34.6 + 4.6 * math.sin(min(1, x / 60) * math.pi); L = 5 + 4.6 * math.sin((i + 1.4) / 13 * math.pi) + 1.4 * math.sin(i * 2.4)
        add("skull", curve([(x - 1.7, y - 2), (x - 1.5, y + L * .5), (x + .9, y + L), (x + 1.7, y + L * .45), (x + 1.8, y - 2)], True, 4))
    add("skull", curve([(2, 31), (2.5, 22), (8, 14.5), (18, 11), (30, 8.5), (44, 6.5), (54, 2.5), (62, 4), (70, 2), (80, 3), (91, 4), (98, 8), (101, 15), (98, 23), (97, 33), (94, 43), (88, 44), (80, 41.5), (68, 38.5), (54, 37.5), (42, 40), (30, 41.5), (16, 38.5), (6, 36)], True),
        [curve([(6.5, 22), (11, 17.5), (15.5, 18), (13, 22.5), (8, 25)], True), curve([(21.5, 25), (24.5, 21), (27.5, 24), (25, 28.5)], True), curve([(30, 30), (33, 20), (40, 14), (50, 13), (52, 22), (50, 31), (40, 33)], True),
         curve([(60, 12), (65, 8.5), (70.5, 11), (70, 18), (66, 24), (64, 31), (61, 30), (61, 21)], True), curve([(77, 14), (86, 12.5), (91, 17), (87, 24), (90, 33), (84, 36), (77, 33), (80, 24)], True)])
    return out


def skeleton(im, x0, y0, k, turn, dug, ghost=True, shadow=True):
    """Bones at (x0, y0) with k canvas units to a unit of the skull; the parts in `dug` lie free, the rest is only an outline in the rock."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    T = lambda poly: [((x0 + (x * c - y * s) * k) * S, (y0 + (x * s + y * c) * k) * S) for x, y in poly]
    mask, faint = Image.new("L", im.size, 0), Image.new("L", im.size, 0)
    m, f = ImageDraw.Draw(mask), ImageDraw.Draw(faint)
    gap = max(2, round(k * 1.1 * S * .55))
    for part, poly, holes in bones():
        q = T(poly)
        if part in dug:
            m.polygon(q, fill=255); m.line(q + q[:2], fill=0, width=gap, joint="curve")
            for h in holes:
                m.polygon(T(h), fill=0)
        elif ghost:
            f.polygon(q, fill=0); f.line(q + q[:1], fill=95, width=max(2, round(k * .35 * S)))
    im.paste(Image.new("RGB", im.size, BONE), (0, 0), faint)
    if shadow:                                                            # the pit around the bones
        small = mask.resize((W, H)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7)).resize(im.size)
        im.paste(Image.new("RGB", im.size, "#0E0905"), (0, 0), small.point(lambda v: v * 150 // 255))
    a = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(2, k * 1.7 * S / 2))), float) / 255
    gy, gx = np.gradient(a)
    g = max(1e-6, np.percentile(np.hypot(gx, gy)[np.asarray(mask) > 128], 97))
    light = np.clip(.70 + .30 * a + .30 * (gx + 1.3 * gy) / g * .6, .30, 1.12)[..., None]
    im.paste(Image.fromarray(np.clip(np.array([240, 226, 192]) * light, 0, 255).astype("uint8")), (0, 0), mask)


def track(im, x, y, size, turn, dark=130):
    """A three-toed footprint pressed into the rock."""
    lay = Image.new("L", im.size, 0); d = ImageDraw.Draw(lay)
    for a, L in ((-34, .85), (0, 1.1), (34, .85)):
        t = math.radians(turn + a); ux, uy = math.sin(t), -math.cos(t)
        d.polygon([((x + p * size) * S, (y + q * size) * S) for p, q in taper([(0, 0), (ux * L * .5, uy * L * .5), (ux * L, uy * L)], .34, .06)], fill=255)
    d.ellipse(((x - .25 * size) * S, (y - .2 * size) * S, (x + .25 * size) * S, (y + .3 * size) * S), fill=255)
    lay = lay.filter(ImageFilter.GaussianBlur(3))
    im.paste(Image.new("RGB", im.size, "#FFE9BC"), (4, 5), lay.point(lambda v: v * 110 // 255))
    im.paste(Image.new("RGB", im.size, "#4A2A10"), (0, 0), lay.point(lambda v: v * dark // 255))


def egg(d, x, y, r, c="#E9D6AC"):
    d.ellipse(((x - r) * S, (y - r * 1.25) * S, (x + r) * S, (y + r * 1.25) * S), fill="#2B1009")
    d.ellipse(((x - r + 1.5) * S, (y - r * 1.25 + 1.5) * S, (x + r - 1.5) * S, (y + r * 1.25 - 2.5) * S), fill=c)
    d.ellipse(((x - r * .55) * S, (y - r * .9) * S, (x + r * .05) * S, (y - r * .15) * S), fill="#F7EBCB")


def core(d, st, keys, active):
    x0 = CX - 16
    box(d, x0, 0, W - x0, H, "#1A120C")
    for i, (k, (x, y, w, h)) in enumerate(zip(keys, tabs(st, len(keys)))):
        top, on = y - 28, k == active
        box(d, CX, top, CW_, 86, CORE[i])
        for t in (.2, .82):
            box(d, CX, top + 86 * t, CW_, 1.4, "#1A120C")
        for j in range(6):                                                # round like a cylinder
            box(d, CX + j * 2.2, top, 2.2, 86, tuple(int(v * (.55 + .07 * j)) for v in rgb(CORE[i])))
            box(d, CX + CW_ - (j + 1) * 2.2, top, 2.2, 86, tuple(int(v * (.45 + .09 * j)) for v in rgb(CORE[i])))
        box(d, CX - 14, top + 43, 12, 2, BONE)                            # depth marks
        for j in range(1, 5):
            box(d, CX - 8, top + 43 + j * 18, 6, 1, "#8C7A5C")
        if on:
            box(d, CX - 14, y - 4, CW_ + 28, h + 8, BONE)
            d.polygon([(q * S, v * S) for q, v in ((CX - 14, y - 4), (CX - 30, y + h / 2), (CX - 14, y + h + 4))], fill=BONE)


def say(d, x, y, text, size, fill, f=STENCIL, anchor="lm"):
    write(d, x, y, text, font(f, size), fill, anchor)


def scene(im, d, st, keys, active, title, data):
    rock(im, LAYERS.get(active, [(0, SLATE), (130, RUST), (146, "#E9DBB9"), (704, OCHRE)]), 7 + keys.index(active))
    if active == "depth":
        skeleton(im, 560, 364, 4.7, 4, {"skull", "neck"})
        say(d, 28, 62, "21,285", 104, RUST)
        say(d, 470, 40, "FINDS OF DINOSAURS", 40, SOIL)
        say(d, 471, 84, "in the rock of their time: the deeper, the older", 21, SOIL, SLAB)
        for i, a in enumerate(AGES):
            y = 132 + 65.3 * (i + .5)
            say(d, 24, y - 7, a, 21, BONE, SLABB); say(d, 24, y + 13, "million years", 12, BONE, SLAB)
    elif active == "where":
        skeleton(im, 60, 598, 1.32, 1, {"skull", "neck", "ribs"})
        say(d, 28, 56, "ALBERTA FIRST: 1,617 FINDS", 60, SOIL)
        for i, (c, t) in enumerate((("#8CB9C9", "Triassic"), ("#F0B23E", "Jurassic"), ("#E8663A", "Cretaceous"))):
            oval(d, 44, 470 + i * 28, 6, c); say(d, 60, 470 + i * 28, t, 16, BONE, SLAB)
    elif active == "who":
        skeleton(im, 128, 118, 2.12, 0, {"hips", "legs", "feet", "tail"}, ghost=False)
        say(d, 28, 74, "THE HORNED CAME LATE", 50, BONE)
    elif active == "names":
        skeleton(im, -840, 176, 2.2, 0, {"tail"}, ghost=False)
        say(d, 28, 72, "TRICERATOPS", 96, BONE)
        say(d, 700, 50, "is only second.", 28, BONE, SLAB); say(d, 700, 88, "The most common name is Richardoestesia.", 20, BONE, SLAB)
    elif active == "tracks":
        for i in range(1, 5):
            track(im, 890 + i * 54 + (10 if i % 2 else -10), 262 - i * 40 + (15 if i % 2 else -15), 36, -123)
        skeleton(im, 190, -108, 1.5, 0, {"hips", "legs", "feet"}, ghost=False)
        say(d, 28, 56, "THEY WALKED HERE", 56, SOIL)
        for x, y in ((760, 640), (806, 652), (852, 640), (898, 652), (944, 640), (783, 604), (829, 612), (875, 604), (921, 612), (806, 568), (852, 574), (898, 568)):
            egg(d, x + 130, y, 24)
        say(d, 700, 400, "AND LAID EGGS", 56, BONE)
    else:
        say(d, 34, 74, title.split(":")[0].upper(), 60, BONE)
        skeleton(im, 700, 34, .42, 0, {"skull", "neck", "ribs", "hips", "legs", "feet", "tail"}, ghost=False)
    core(d, st, keys, active)
