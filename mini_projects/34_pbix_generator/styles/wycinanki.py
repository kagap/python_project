"""Polish paper cut-outs from Lowicz: layers of bright paper with toothed edges and small shadows; a tree whose leaves carry the names, a big rooster, a cottage, a hare; the pages are seven paper roosters on a green strip."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font, tabs, write

PAPER, BLACK, RED, GREEN, LEAF, PINK, ORANGE, YELLOW, BLUE, VIOLET, SKY = "#FBF6EA", "#1D1A1E", "#D3222A", "#1B7A3A", "#58A83C", "#E23A86", "#EE7F1A", "#FBC926", "#1C62AE", "#672C8C", "#BFE0EC"
FAT, TEXT, BOLD = "BRLNSDB.TTF", "segoeuisl.ttf,segoeui.ttf", "segoeuib.ttf"
BIRDS = [RED, BLUE, "#B4480A", "#17733A", VIOLET, "#B81E63", "#14707A"]
STYLE = dict(tab_boxes=[[62 + i * 174, 675, 96, 27] for i in range(7)], tab_size=12, body=[60, 100, 1160, 530], font="Segoe UI", NAVY=BLACK, TEAL=GREEN, ACCENT=RED, INK=BLACK, MUTED="#4A4248", BG=PAPER, CARD="#FFFDF7", EDGE="#E2D8C2",
             nav_text="#FFFFFF", nav_active_text=BLACK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFDF7", "#FBD98A", "#F19A5B"), heat_text="ink", donut_bottom=True, series=[RED, GREEN, BLUE, ORANGE, VIOLET, PINK])
_g = np.random.default_rng(5).normal(0, 2.2, (H * S, W * S, 1)).astype(np.float32)
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def layer(im, draw, colour, sh=3.0):
    """One sheet of paper: draw(d) fills the shape on a mask; a small shadow falls to the lower right."""
    m = Image.new("L", im.size, 0)
    draw(ImageDraw.Draw(m))
    b = m.getbbox()
    if not b:
        return
    p = round((sh * 4 + 2) * S)
    b = (max(0, b[0] - p), max(0, b[1] - p), min(W * S, b[2] + p), min(H * S, b[3] + p))
    m = m.crop(b)
    a = np.asarray(im.crop(b), np.float32)
    if sh:
        q = Image.new("L", m.size, 0)
        q.paste(m, (round(sh * .7 * S), round(sh * S)))
        a = a * (1 - np.asarray(q.filter(ImageFilter.GaussianBlur(sh * .8 * S)), np.float32)[..., None] / 255 * .42)
    k = np.asarray(m, np.float32)[..., None] / 255
    a = a * (1 - k) + (rgb(colour) + _g[b[1]:b[3], b[0]:b[2]]) * k
    im.paste(Image.fromarray(a.clip(0, 255).astype("uint8")), b[:2])


def smooth(p, n=14):
    out, m = [], len(p)
    for i in range(m):
        a, b, c, e = p[i - 1], p[i], p[(i + 1) % m], p[(i + 2) % m]
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out


def teeth(p, amp=4, step=8):
    """The outline p with the small teeth that the sheep shears leave."""
    p = p + [p[0]]
    L = [0]
    for a, b in zip(p, p[1:]):
        L.append(L[-1] + math.dist(a, b))
    n = max(6, round(L[-1] / step)) * 2
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:]))
    out, i = [], 0
    for j in range(n):
        s = L[-1] * j / n
        while L[i + 1] < s:
            i += 1
        a, b, l = p[i], p[i + 1], L[i + 1] - L[i] or 1
        t = (s - L[i]) / l
        u, v = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        k = (amp if j % 2 else 0) * (1 if area > 0 else -1)
        out.append((a[0] + (b[0] - a[0]) * t + v * k, a[1] + (b[1] - a[1]) * t - u * k))
    return out


def cut(im, pts, colour, sh=3.0, curve=True, tooth=0, step=8):
    p = smooth(pts) if curve else list(pts)
    p = teeth(p, tooth, step) if tooth else p
    layer(im, lambda d: d.polygon([(x * S, y * S) for x, y in p], fill=255), colour, sh)


def disc(im, x, y, r, colour, sh=2.0, tooth=0, step=7):
    cut(im, [(x + r * math.cos(i * math.tau / 60), y + r * math.sin(i * math.tau / 60)) for i in range(60)], colour, sh, False, tooth, step)


def turn(x, y, a, s=1.0, flip=1):
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
    return lambda u, v: (x + (u * c - v * q) * s * flip, y + (u * q + v * c) * s)


def flower(im, x, y, r, cols, n=8, a0=0, sh=2.5):
    """Sheets of petals on one another: big ones with a notch, smaller ones between them, a toothed heart."""
    for k, (c, f) in enumerate(zip(cols, (1, .74, .48, .24))):
        if k == 3 or (k == 2 and len(cols) == 3):
            disc(im, x, y, r * f, c, sh * .6, r * .05, max(3, r * .12))
            continue
        q = []
        for i in range(n):
            for da, l in ((0, .56), (.18, .9), (.36, 1), (.5, .84), (.64, 1), (.82, .9)):
                a = math.radians(a0) + (i + da + k * .5) * math.tau / n
                q.append((x + math.cos(a) * r * f * l, y + math.sin(a) * r * f * l))
        cut(im, smooth(q, 5), c, sh, False)


def leaf(im, x, y, a, l, w, c, c2, flip=1, sh=2.5):
    """A toothed leaf from its stalk at (x, y) with a lighter sheet and cut veins."""
    q = turn(x, y, a, 1, flip)
    cut(im, [q(0, 0), q(l * .25, -w * .42), q(l * .6, -w * .46), q(l, 0), q(l * .6, w * .46), q(l * .25, w * .42)], c, sh, True, w * .07, max(4, w * .16))
    cut(im, [q(l * .1, 0), q(l * .32, -w * .24), q(l * .6, -w * .26), q(l * .86, 0), q(l * .6, w * .26), q(l * .32, w * .24)], c2, sh * .5)
    for t in (.3, .46, .62):
        for z in (-1, 1):
            cut(im, [q(l * t, z * w * .03), q(l * (t + .13), z * w * .2), q(l * (t + .06), z * w * .03)], c, 0, False)


def label(im, x, y, a, text, size, colour):
    f = font(BOLD, size)
    n = round((ImageDraw.Draw(im).textlength(text, font=f) + 12 * S))
    t = Image.new("L", (n, round(size * 2 * S)), 0)
    ImageDraw.Draw(t).text((n // 2, size * S), text, font=f, fill=255, anchor="mm")
    t = t.rotate(-a, resample=Image.BICUBIC, expand=True)
    im.paste(Image.new("RGB", t.size, colour), (round(x * S - t.width / 2), round(y * S - t.height / 2)), t)


def letters(im, x, y, text, size, colour, width=1200, sh=3.0, anchor="lm"):
    """Words cut from paper."""
    f = fit(ImageDraw.Draw(im), text, FAT, size, width)
    layer(im, lambda d: d.text((x * S, y * S), text, font=f, fill=255, anchor=anchor), colour, sh)


def lines(im, x, y, rows, size, colour, gap=1.4, anchor="lm", face=BOLD):
    d = ImageDraw.Draw(im)
    for i, t in enumerate(rows):
        write(d, x, y + i * size * gap, t, font(face, size), colour, anchor)


def rooster(im, x, y, s, flip=1, body=RED, tail=(GREEN, YELLOW, BLUE, ORANGE, PINK, LEAF, VIOLET), wing=(YELLOW, GREEN, PINK)):
    """A rooster of about 300 x 320 units, x, y = the middle of the body; flip = 1 looks to the right."""
    q = turn(x, y, 0, s, flip)
    for i, c in enumerate(tail):                                         # curved feathers, the longest at the top
        a, l = -104 - i * 15, 196 - i * 11
        f = turn(*q(-52, 4), a if flip > 0 else a, s, 1)
        g = lambda u, v, f=f: (lambda p: (p[0] if flip > 0 else 2 * q(-52, 4)[0] - p[0], p[1]))(f(u, v))
        cut(im, [g(0, -9), g(l * .5, -26), g(l * .9, -34), g(l * 1.04, -62), g(l * 1.08, -20), g(l * .86, 12), g(l * .45, 14), g(0, 12)], c, 3 * max(.5, s), True, 3 * s, 9 * s)
        cut(im, [g(l * .35, -8), g(l * .72, -16), g(l * .94, -26), g(l * .8, -3), g(l * .4, 3)], PAPER if i % 2 else BLACK, 0)
    for u in (-14, 26):
        cut(im, [q(u - 6, 70), q(u + 6, 70), q(u + 5, 124), q(u + 34, 134), q(u + 4, 134), q(u - 16, 142), q(u - 5, 124)], ORANGE, 2 * s, False)
    for c, k, z in ((BLACK, 1.07, 3), (body, .97, 1.5)):
        cut(im, [q(a * k, b * k - (k < 1) * 2) for a, b in ((-88, -10), (-66, 50), (-6, 84), (58, 64), (92, 6), (98, -56), (112, -104), (90, -134), (58, -118), (40, -66), (6, -30), (-44, -26))], c, z * s, True, 4 * s, 9 * s)
    for i, (u, v) in enumerate(((58, -142), (78, -160), (102, -152), (116, -128))):
        disc(im, *q(u, v), 14 * s, PINK if body == RED else RED, 1.5 * s)
    cut(im, [q(112, -118), q(146, -100), q(110, -92)], YELLOW, 2 * s, False)
    cut(im, [q(104, -88), q(116, -58), q(100, -50), q(92, -78)], PINK if body == RED else RED, 1.5 * s)
    disc(im, *q(88, -108), 9 * s, PAPER, 0)
    disc(im, *q(90, -108), 4.5 * s, BLACK, 0)
    for i, c in enumerate((GREEN, YELLOW, BLUE)):                        # collar
        cut(im, [q(46 + i * 2, -66 + i * 17), q(74, -52 + i * 17), q(100 - i, -62 + i * 17), q(98 - i, -48 + i * 17), q(74, -36 + i * 17), q(44 + i * 2, -52 + i * 17)], c, 1.5 * s, True, 2.5 * s, 7 * s)
    for i, c in enumerate(wing):
        k = 1 - i * .27
        cut(im, [q(-4 + a * k, 22 + b * k) for a, b in ((52, -18), (44, 24), (0, 38), (-50, 22), (-86, -22), (-40, -14), (4, -36))], c, 2 * s, True, 3 * s, 8 * s)


def hare(im):
    """A sitting hare; the big back is an empty sheet for a chart."""
    fur, dark = "#A65A22", "#6E3512"
    for c, k in ((dark, 0), (fur, 7)):
        cut(im, [(470 + k, 236), (452 + k, 130), (474 + k, 40 + k), (508 - k * .4, 60 + k), (520 - k, 140), (520 - k, 226)], c, 3, True, 3, 9)
        cut(im, [(526 + k, 226), (538 + k, 130), (580, 52 + k), (606 - k, 76 + k), (598 - k, 150), (566 - k, 236)], c, 3, True, 3, 9)
    cut(im, [(486, 210), (478, 130), (490, 74), (504, 130), (506, 210)], PINK, 1)
    cut(im, [(546, 212), (560, 134), (584, 86), (582, 146), (558, 216)], PINK, 1)
    disc(im, 46, 566, 34, PAPER, 3, 5, 9)
    for c, k in ((dark, 0), (fur, 8)):
        cut(im, [(36 + k, 470), (60 + k, 270 + k), (190, 150 + k), (360, 134 + k), (500, 196 + k), (596 - k, 330), (612 - k, 480), (584 - k, 600 - k), (440, 640 - k), (200, 640 - k), (74 + k, 604 - k)], c, 4, True, 4, 10)
    for c, k in ((dark, 1.07), (fur, 1)):
        cut(im, [(552 + a * k, 252 + b * k) for a, b in ((-70, -8), (-44, -56), (10, -62), (60, -30), (92, 16), (72, 48), (10, 56), (-46, 40))], c, 3, True, 3, 9)
    disc(im, 578, 234, 13, PAPER, 0); disc(im, 581, 234, 7, BLACK, 0)
    disc(im, 640, 266, 10, PINK, 1.5)
    for v in (262, 278, 294):
        cut(im, [(612, 274), (690, v - 8), (690, v - 6)], BLACK, 0, False)
    cut(im, [(66, 440), (92, 290), (200, 184), (350, 166), (462, 226), (530, 330), (566, 440), (556, 566), (440, 614), (210, 614), (90, 578)], "#FFF6DD", 2.5, True, 4, 10)
    flower(im, 588, 588, 34, (GREEN, YELLOW, RED, BLACK), 8)
    flower(im, 116, 214, 40, (RED, YELLOW, BLUE, BLACK), 8)


def tree(im, names):
    """A tree folded along the middle: the first name in the flower at the top, the others in pairs of leaves."""
    cx = 390
    for z in (-1, 1):                                                     # boughs
        X = lambda v: cx + z * v
        for y0, x1, y1 in ((560, 250, 500), (470, 262, 404), (380, 250, 306), (300, 170, 214)):
            cut(im, [(X(0), y0 + 26), (X(x1 * .5), y0 - 6), (X(x1), y1), (X(x1 * .5), y0 - 22), (X(0), y0 - 8)], "#6E3512", 2.5)
    cut(im, [(cx - 92, 652), (cx - 34, 610), (cx - 20, 470), (cx - 9, 200), (cx + 9, 200), (cx + 20, 470), (cx + 34, 610), (cx + 92, 652)], "#6E3512", 3, True)
    for i in range(6):
        cut(im, [(cx, 330 + i * 46), (cx + 9 + i, 350 + i * 46), (cx, 370 + i * 46), (cx - 9 - i, 350 + i * 46)], YELLOW if i % 2 else PINK, 0, False)
    cols = ((GREEN, "#D9EBA4"), (BLUE, "#CFE4F6"), (RED, "#FBD3CB"), (VIOLET, "#E5D2EF"), (ORANGE, "#FDE3B4"), ("#0F6E6E", "#C9EBE3"), (PINK, "#FBD3E4"))
    spots = [(92, 246, -30, 214), (66, 336, -16, 246), (70, 410, -10, 262), (64, 482, -5, 262), (40, 556, 3, 226)]
    pair = names[1:]
    for i, (dx, y, a, l) in enumerate(spots):
        for j, z in enumerate((-1, 1)):
            n = pair[2 * i + j]
            c, c2 = cols[i]
            q = turn(cx + z * dx, y, a, 1, z)
            w = 64
            cut(im, [q(0, 0), q(l * .16, -w * .46), q(l * .74, -w * .48), q(l, 0), q(l * .74, w * .48), q(l * .16, w * .46)], c, 3, True, 4, 9)
            cut(im, [q(l * .07, 0), q(l * .2, -w * .3), q(l * .74, -w * .32), q(l * .93, 0), q(l * .74, w * .32), q(l * .2, w * .3)], c2, 1.2)
            label(im, *q(l * .5, 0), a * z, n, 19, BLACK)
            flower(im, *q(l + 12, 0), 17, (cols[(i + 2) % 7][0], YELLOW, BLACK), 6, sh=1.5)
    for z in (-1, 1):
        for y in (300, 374, 448, 520):
            flower(im, cx + z * 26, y + 8, 14, (PINK if y % 4 else YELLOW, RED, YELLOW), 6, sh=1.5)
    flower(im, cx, 142, 128, (RED, YELLOW, PINK), 12, 0)
    disc(im, cx, 142, 72, GREEN, 2.5, 5, 9)
    disc(im, cx, 142, 63, PAPER, 1.5)
    label(im, cx, 142, 0, names[0], 34, RED)
    rooster(im, 84, 588, .42, 1, BLUE, (RED, YELLOW, GREEN, ORANGE, PINK, LEAF))
    rooster(im, 696, 588, .42, -1, BLUE, (RED, YELLOW, GREEN, ORANGE, PINK, LEAF))


def cottage(im):
    """The front of a painted cottage with a thatched roof; the wall is the place of the table."""
    cut(im, [(600, 30), (648, 30), (648, 170), (600, 170)], "#B4480A", 3, False)
    cut(im, [(592, 22), (656, 22), (656, 42), (592, 42)], RED, 2, False)
    cut(im, [(66, 190), (764, 190), (764, 642), (66, 642)], "#1C62AE", 4, False)
    cut(im, [(78, 190), (752, 190), (752, 642), (78, 642)], "#FFFDF7", 2, False)
    cut(im, [(150, 62), (680, 62), (806, 214), (24, 214)], "#8C1A20", 5, False, 5, 11)
    cut(im, [(158, 70), (672, 70), (786, 204), (44, 204)], RED, 2, False)
    for i in range(24):
        disc(im, 54 + i * 31.4, 212, 11, YELLOW if i % 2 else PAPER, 1.5)
    for z in (0, 1):
        for i in range(4):
            y = 290 + i * 96
            flower(im, 66 + z * 698, y, 25, ((PINK, YELLOW, RED, BLACK), (YELLOW, RED, GREEN, BLACK))[i % 2], 8)


def scene(im, d, st, keys, active, title, data):
    f = st["pages"].get(active, {}).get("facts", {})
    ground = lambda c: layer(im, lambda q: q.rectangle((0, 0, W * S, H * S), fill=255), c, 0)
    if active == "tree":
        ground(PAPER)
        tree(im, f["names"])
        letters(im, 816, 66, f["n"], 92, RED, 440)
        lines(im, 818, 128, ["people in all are called Nowak.", "No other surname is as common."], 19, BLACK)
    elif active == "rare":
        ground(BLACK)
        for z in (-1, 1):
            X = lambda v: 640 + z * v
            leaf(im, X(20), 150, -78, 130, 62, GREEN, LEAF, z)
            leaf(im, X(30), 176, -24, 150, 60, BLUE, SKY, z)
            leaf(im, X(20), 192, 18, 120, 50, GREEN, LEAF, z)
            flower(im, X(196), 80, 32, (ORANGE, YELLOW, RED, BLACK), 8)
        cut(im, [(634, 230), (634, 100), (646, 100), (646, 230)], GREEN, 2, False)
        flower(im, 640, 82, 62, (PINK, YELLOW, RED, BLACK), 10)
        letters(im, 40, 92, f["a"], 128, PINK)
        lines(im, 42, 172, ["of the surnames, in all, have", "fewer than ten people each."], 20, PAPER)
        letters(im, 1240, 92, f["b"], 128, YELLOW, anchor="rm")
        lines(im, 1238, 172, ["of the people, in all,", "carry one of them."], 20, PAPER, anchor="rm")
        for i in range(27):                                              # the fold of the paper
            cut(im, [(638.6, 236 + i * 15), (641.4, 236 + i * 15), (641.4, 244 + i * 15), (638.6, 244 + i * 15)], "#8C858E", 0, False)
    elif active == "endings":
        ground(PAPER)
        cut(im, [(0, 0), (500, 0), (470, 180), (510, 360), (470, 520), (500, 660), (0, 660)], YELLOW, 4, False, 7, 15)
        rooster(im, 312, 416, 1.34, 1)
        letters(im, 540, 56, f["head"], 54, RED, 700)
        lines(im, 542, 104, f["sub"], 18, BLACK)
        lines(im, 26, 28, ["Of all people counted:"], 17, BLACK)
        for i, t in enumerate(f["ends"]):
            lines(im, 26 + (i % 4) * 116, 56 + (i // 4) * 25, [t], 16, "#8C1A20" if i == 0 else BLACK)
    elif active == "home":
        ground(SKY)
        disc(im, 1210, 40, 74, YELLOW, 4, 9, 15); disc(im, 1210, 40, 54, ORANGE, 2)
        cut(im, [(0, 600), (200, 584), (640, 612), (900, 590), (1280, 606), (1280, 730), (0, 730)], LEAF, 3, False, 5, 12)
        cottage(im)
        letters(im, 415, 118, f["n"] + " stayed at home", 50, PAPER, 500, anchor="mm")
        lines(im, 415, 166, ["surnames, in all, with over half of their people in one region"], 16, PAPER, anchor="mm")
        for y, h, c in ((34, 298, GREEN), (344, 296, VIOLET)):
            cut(im, [(836, y), (1262, y), (1262, y + h), (836, y + h)], c, 4, False, 5, 11)
            cut(im, [(844, y + 8), (1254, y + 8), (1254, y + h - 8), (844, y + h - 8)], "#FFFDF7", 1.5, False)
    elif active == "meanings":
        ground("#F9BE2E")
        hare(im)
        letters(im, 690, 48, "Hare, smith, apple tree", 50, RED, 560)
        lines(im, 692, 88, ["Zając, Kowalczyk, Jabłoński: names made of plain words"], 17, BLACK)
        cut(im, [(676, 112), (1262, 112), (1262, 344), (676, 344)], BLUE, 4, False, 5, 11)
        cut(im, [(685, 121), (1253, 121), (1253, 335), (685, 335)], "#FFFDF7", 1.5, False)
        for c, k in (("#8C1A20", 1.03), (RED, 1)):
            cut(im, [(1062 + a * k, 512 + b * k) for a, b in ((0, -112), (90, -138), (178, -96), (196, 10), (150, 112), (70, 134), (0, 122), (-70, 134), (-150, 112), (-196, 10), (-178, -96), (-90, -138))], c, 4, True, 4, 10)
        cut(im, [(1062 + a * .91, 512 + b * .9) for a, b in ((0, -108), (90, -134), (178, -96), (196, 10), (150, 112), (70, 134), (0, 122), (-70, 134), (-150, 112), (-196, 10), (-178, -96), (-90, -134))], "#FFFDF7", 1.5)
        cut(im, [(1056, 404), (1062, 372), (1080, 352), (1090, 358), (1074, 380), (1070, 406)], "#6E3512", 2)
        leaf(im, 1078, 384, -14, 100, 44, GREEN, LEAF)
        lines(im, 694, 372, f["words"], 16, BLACK, 1.5)
    else:
        ground(PAPER)
        letters(im, 60, 52, {"details": "All the names", "about": "About this register"}[active], 52, GREEN if active == "details" else BLUE)
        for i in range(5):
            flower(im, 860 + i * 84, 50, 30 + 8 * (i == 2), ((RED, YELLOW, GREEN, BLACK), (BLUE, PINK, YELLOW, BLACK))[i % 2], 8)
        if active == "details":
            rooster(im, 1034, 420, .6, -1)
    cut(im, [(-20, 704), (1300, 704), (1300, 740), (-20, 740)], GREEN, 2, False, 4, 10)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):               # a small rooster for each page
        on = keys[i] == active
        c, u, v = YELLOW if on else BIRDS[i], x + w / 2, y + h / 2
        for k, t in enumerate((GREEN, ORANGE, BLUE) if on else (YELLOW, PINK, LEAF)):
            cut(im, [(x + 12, v - 4 + k * 5), (x - 12, v - 16 + k * 9), (x - 26, v - 30 + k * 13), (x - 34, v - 14 + k * 11), (x - 16, v + 6 + k * 3), (x + 12, v + 8)], t, 1.5)
        for a in (-9, 9):
            cut(im, [(u + a - 2, v + 12), (u + a + 2, v + 12), (u + a + 2, y + h + 7), (u + a + 8, y + h + 9), (u + a - 2, y + h + 9)], ORANGE, 0, False)
        for a, b in ((w - 1, -23), (w + 8, -25), (w + 16, -20)):
            disc(im, x + a, v + b, 5, RED if on or c != RED else YELLOW, 1)
        cut(im, [(x + w + 16, v - 17), (x + w + 30, v - 10), (x + w + 15, v - 6)], ORANGE, 1, False)
        for z, col in ((1.5, BLACK if on else PAPER), (0, c)):
            cut(im, [(x - 4 - z, v - 6), (x + 14, v - 13 - z), (x + w - 22, v - 13 - z), (x + w - 4, v - 20 - z), (x + w + 14, v - 22 - z), (x + w + 20 + z, v - 9), (x + w + 7 + z, v + 4), (x + w - 12, v + 14 + z), (x + 16, v + 14 + z)], col, 2 if z else 0)
        disc(im, x + w + 10, v - 14, 2.6, BLACK if on else PAPER, 0)
