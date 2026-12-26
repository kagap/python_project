"""A Swiss paper cut: every page is drawn as its left half and folded over, so that both sides are the same; the names of the pages hang as bells on a garland around the picture."""
import math

import numpy as np
from PIL import ImageDraw, ImageOps

from pbiart_scenes import H, S, W, fit, font, tabs, write

INK, WHITE, RED, CREAM = "#141414", "#FFFFFF", "#C8102E", "#FBF8F2"
SPOT = [(10, 96), (10, 266), (44, 436), (587, 628), (1130, 436), (1164, 266), (1164, 96)]          # seven bells: down the left side, one at the foot, up the right side
STYLE = dict(tab_boxes=[[x, y, 106, 24] for x, y in SPOT], tab_size=10, body=[195, 76, 895, 480], font="Georgia", NAVY=INK, TEAL="#5B5B5B", ACCENT=RED, INK=INK, MUTED="#4A4A4A", BG=WHITE, CARD=WHITE, EDGE=WHITE,
             nav_text=WHITE, nav_active_text=WHITE, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(WHITE, "#F0B6BE", RED), heat_text="ink", donut_bottom=True, series=[RED, INK, "#8C8C8C", "#E8909C", "#5A0A16", "#BDBDBD", "#A34A57", "#3F3F3F"])
GROUND = dict(names=WHITE, tongues=RED, breeds=WHITE, cantons=INK, calves=RED, details=WHITE, about=WHITE)
COW = [(7, 15), (12, 12.5), (30, 14.5), (48, 14), (60, 10), (68, 6), (75, 1), (80, -1), (85, 3), (90, 10), (96, 16.5), (96.5, 20.5), (93, 23), (87, 22), (82, 20.5), (78, 23), (76, 30), (74, 38), (70, 44), (62, 47), (48, 49.5), (34, 48.5), (24, 47), (14, 45), (8, 38), (5.5, 26)]


def smooth(pts, n=10):
    """A closed line through the points."""
    p, out = np.array(pts, float), []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def poly(d, pts, fill):
    d.polygon([(float(x) * S, float(y) * S) for x, y in pts], fill=fill)


def dot(d, x, y, r, fill):
    d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=fill)


def line(d, pts, fill, w):
    d.line([(float(x) * S, float(y) * S) for x, y in pts], fill=fill, width=round(w * S), joint="curve")


def heart(d, x, y, w, fill, turn=0):
    """A heart around the middle (x, y)."""
    t = np.linspace(0, math.tau, 90)
    px, py = 16 * np.sin(t) ** 3 / 32 * w, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 32 * w - w * 0.07
    c, s = math.cos(turn), math.sin(turn)
    poly(d, np.stack([x + px * c - py * s, y + px * s + py * c], 1), fill)


def leaf(d, x, y, ang, ln, w, fill):
    c, s = math.cos(ang), math.sin(ang)
    t = np.linspace(0, 1, 12)
    up = [(u * ln, math.sin(math.pi * u) * w * (1 - 0.3 * u)) for u in t]
    poly(d, [(x + a * c - b * s, y + a * s + b * c) for a, b in up + [(a, -b) for a, b in up[::-1]]], fill)


def flower(d, x, y, r, fill, eye, n=8):
    for i in range(n):
        leaf(d, x, y, i * math.tau / n, r, r * 0.24, fill)
    dot(d, x, y, r * 0.3, eye)


def cow(d, x, y, k, fill, cut, face=1, crown=True, spots=0):
    """A cow; (x, y) is the ground under the middle, k the scale, face 1 = looks to the right."""
    at = lambda pts: [(x + (u - 48) * k * face, y + (v - 70) * k) for u, v in pts]
    line(d, at([(8, 15), (3, 19), (1.5, 30), (2.5, 43)]), fill, 1.7 * k)
    leaf(d, *at([(2.4, 40)])[0], math.pi / 2, 13 * k, 2.6 * k, fill)
    for leg in ([(9, 36), (22, 40), (21, 52), (17.5, 57), (18.5, 66), (20, 70), (12.5, 70), (13, 57), (9.5, 48)], [(22, 42), (33, 44), (30, 56), (30.5, 66), (32, 70), (25, 70), (25.5, 57)],
                [(66, 38), (75, 36), (73.5, 50), (72.5, 58), (73, 66), (75, 70), (67, 70), (67.5, 57)], [(57, 42), (66, 42), (64, 56), (64, 66), (65.5, 70), (58.5, 70), (59, 57)]):
        poly(d, at(leg), fill)
    poly(d, smooth(at([(22, 46), (30, 47), (39, 48), (38, 53), (33, 56), (26, 54.5)])), fill)
    poly(d, smooth(at(COW)), fill)
    line(d, at([(77, 1), (76, -6), (80, -11)]), fill, 1.8 * k)
    line(d, at([(82, 0), (85, -5), (90, -8)]), fill, 1.8 * k)
    poly(d, smooth(at([(75, 4), (70, 3), (65, 6), (69, 9.5), (75, 8)])), fill)
    if spots == 0:                                 # a heart and leaves cut out of the body
        q = at([(37, 29)])[0]
        heart(d, *q, 17 * k, cut)
        for u, v, a in ((23, 26, 2.6), (23, 33, 3.5), (51, 26, 0.5), (51, 33, -0.4)):
            leaf(d, *at([(u, v)])[0], a if face == 1 else math.pi - a, 9 * k, 1.9 * k, cut)
    elif spots == 1:
        for s in ([(18, 20), (27, 17), (33, 23), (30, 31), (22, 33), (16, 28)], [(40, 30), (47, 26), (55, 31), (53, 40), (44, 42), (38, 37)], [(56, 17), (62, 15), (65, 20), (60, 25), (55, 22)]):
            poly(d, smooth(at(s)), cut)
    else:
        for u in range(16, 62, 9):
            leaf(d, *at([(u, 21 + (u % 2) * 2)])[0], math.pi / 2, 20 * k, 1.6 * k, cut)
    line(d, at([(70, 9), (73.5, 17), (77.5, 23)]), cut, 2.4 * k)
    dot(d, *at([(86.5, 8.6)])[0], 1.15 * k, cut)
    line(d, at([(92.5, 19.6), (89, 18.6)]), cut, 0.7 * k)
    bx, by = at([(77.5, 27.5)])[0]
    poly(d, [(bx - 3.4 * k, by - 4 * k), (bx + 3.4 * k, by - 4 * k), (bx + 5 * k, by + 5 * k), (bx - 5 * k, by + 5 * k)], cut)
    poly(d, [(bx - 2.4 * k, by - 3 * k), (bx + 2.4 * k, by - 3 * k), (bx + 3.8 * k, by + 4 * k), (bx - 3.8 * k, by + 4 * k)], RED if fill == INK else fill)
    if crown:                                      # the flowers for the way down from the alp
        for u, v, r in ((74, -8, 4.6), (80, -13, 5.6), (87, -9, 4.6)):
            flower(d, *at([(u, v)])[0], r * k, RED if fill == INK else fill, cut)
        flower(d, *at([(80, -13)])[0], 2.6 * k, cut, fill, 6)


def fir(d, x, y, h, fill, cut):
    """A fir on the ground (x, y)."""
    d.rectangle(((x - h * 0.025) * S, (y - h * 0.14) * S, (x + h * 0.025) * S, y * S), fill=fill)
    n = 6
    for i in range(n):
        top, w = y - h + i * h * 0.13, h * (0.09 + i * 0.045)
        low = top + h * 0.22
        pts = [(x, top)]
        for j in range(5):
            u = 1 - j * 0.5
            pts += [(x + w * u, low + (0.022 * h if abs(u) == 1 else 0.035 * h)), (x + w * (u - 0.25), low - 0.012 * h)] if j < 4 else [(x + w * u, low + 0.022 * h)]
        poly(d, pts, fill)
        if i:
            for m in (-1, 1):
                leaf(d, x + m * w * 0.16, low - h * 0.028, math.pi / 2 - m * 0.75, -h * 0.07, h * 0.011, cut)


def farmer(d, x, y, k, fill, cut, face=1):
    """A herdsman with a hat, a pipe and a stick."""
    at = lambda pts: [(x + u * k * face, y + v * k) for u, v in pts]
    for p in ([(-7, -32), (1, -32), (-1, -16), (-3, -3), (2, 0), (-9, 0), (-8, -15)], [(-2, -32), (7, -32), (9, -17), (8, -3), (14, 0), (4, 0), (3, -15)], [(-9, -58), (-2, -61), (6, -58), (9, -46), (8, -30), (-8, -30), (-10, -44)],
              [(5, -57), (10, -52), (20, -42), (18, -39), (8, -44)]):
        poly(d, at(p), fill)
    dot(d, *at([(0, -67)])[0], 5.6 * k, fill)
    poly(d, at([(-10, -70), (10, -71), (10, -72.6), (6, -73), (5, -80), (-5, -79), (-6, -72), (-10, -72)]), fill)
    poly(d, smooth(at([(-4, -64), (4, -64), (5, -59), (1, -55), (-3, -58)])), fill)
    line(d, at([(4, -64), (9, -62), (10.5, -65)]), fill, 1.3 * k)
    line(d, at([(19, -50), (20, 0)]), fill, 1.7 * k)
    line(d, at([(-4, -57), (3, -33)]), cut, 1.2 * k)
    line(d, at([(4, -57), (-3, -33)]), cut, 1.2 * k)


def chalet(d, x, y, k, fill, cut):
    at = lambda pts: [(x + u * k, y + v * k) for u, v in pts]
    poly(d, at([(-26, 0), (-26, -22), (26, -22), (26, 0)]), fill)
    poly(d, at([(-36, -18), (0, -42), (36, -18), (33, -14), (0, -35), (-33, -14)]), fill)
    poly(d, at([(-27, -20), (0, -38), (27, -20)]), fill)
    for u in (-18, -6, 6, 18):
        poly(d, at([(u - 3.4, -16), (u + 3.4, -16), (u + 3.4, -8), (u - 3.4, -8)]), cut)
    heart(d, *at([(0, -25)])[0], 8 * k, cut)


def bell(d, x, y, w, h, fill, edge, clap, ring=3.2):
    """A cow bell around the box of a name."""
    c = x + w / 2
    for g, col in ((ring, edge), (0, fill)):
        line(d, [(c - 11, y - 14), (c - 9, y - 25), (c + 9, y - 25), (c + 11, y - 14)], col, 5 + g * 2)
        poly(d, smooth([(c - 26 - g, y - 15 - g), (c + 26 + g, y - 15 - g), (c + 38 + g, y - 4), (c + w * 0.47 + g, y + h * 0.7), (c + w * 0.53 + g, y + h + 8 + g), (c, y + h + 11 + g), (c - w * 0.53 - g, y + h + 8 + g), (c - w * 0.47 - g, y + h * 0.7), (c - 38 - g, y - 4)]), col)
    dot(d, c, y + h + 15, 5, clap)
    for m in (-1, 0, 1):
        heart(d, c + m * 15, y - 6, 9, edge)


def vine(d, pts, fill, hot, step=22):
    """A branch with leaves and hearts along the points."""
    p = np.array(pts, float)
    way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    at = lambda s: (np.interp(s, way, p[:, 0]), np.interp(s, way, p[:, 1]))
    line(d, p, fill, 3.4)
    for i, s in enumerate(np.arange(10, way[-1] - 4, step)):
        (x, y), (u, v) = at(s), at(s + 3)
        a = math.atan2(v - y, u - x)
        for m in (-1, 1):
            leaf(d, x, y, a + m * 0.95, 19, 4.6, fill)
        if i % 4 == 2:
            heart(d, x, y, 12, hot, 0)


def ridge(d, pts, base, fill):
    poly(d, [*pts, (pts[-1][0], base), (pts[0][0], base)], fill)


def lace(d, x0, x1, y, fill, r, down=1):
    """A row of arches with a hole in each."""
    n = round((x1 - x0) / (2 * r))
    r = (x1 - x0) / n / 2
    for i in range(n):
        dot(d, x0 + r + 2 * r * i, y, r, fill)
    d.rectangle((x0 * S, (y - (r if down > 0 else 0)) * S, x1 * S, (y + (0 if down > 0 else r)) * S), fill=fill)
    return n, r


def frame(d, active, fill, cut, hot):
    """The left half of the frame; each page has its own cut."""
    k = ["names", "tongues", "breeds", "cantons", "calves", "details", "about"].index(active)
    d.rectangle((0, 0, W * S, 13 * S), fill=fill)
    n, r = lace(d, 0, W / 2, 13, fill, [16, 20, 12, 16, 20, 12, 12][k])
    for i in range(n):
        x = r + 2 * r * i
        if k in (0, 3, 6):
            heart(d, x, 15, r * 0.95, cut)
        elif k in (1, 4):
            flower(d, x, 14, r * 0.7, cut, fill, 6)
        else:
            poly(d, [(x, 6), (x + r * 0.42, 14), (x, 22), (x - r * 0.42, 14)], cut)


def scene(im, d, st, keys, active, title, data):
    bg = GROUND[active]
    fig, hot = (INK, RED) if bg == WHITE else (WHITE, RED) if bg == INK else (WHITE, INK)
    k = keys.index(active)
    d.rectangle((0, 0, W * S, H * S), fill=bg)
    frame(d, active, fig, bg, hot)
    boxes = tabs(st, len(keys))
    t = np.linspace(0, 1, 60)                      # the garland: from the upper corner down the side and along the foot
    rope = [(62 * (1 - u) ** 3 + 3 * 6 * u * (1 - u) ** 2 + 3 * 60 * u * u * (1 - u) + 640 * u ** 3, 20 * (1 - u) ** 3 + 3 * 460 * u * (1 - u) ** 2 + 3 * 690 * u * u * (1 - u) + 602 * u ** 3) for u in t]
    if active == "names":
        poly(d, smooth([(110, 432), (200, 412), (310, 405), (430, 412), (540, 428), (640, 434), (640, 443), (520, 440), (400, 428), (300, 424), (190, 432)]), fig)
        cow(d, 322, 409, 2.2, fig, bg)
        farmer(d, 200, 416, 1.5, fig, bg)
        for x, y in ((150, 120), (216, 78), (300, 60)):
            flower(d, x, y, 13, hot if x == 216 else fig, bg)
        for x, y in ((180, 220), (262, 140)):      # birds
            for m in (-1, 1):
                leaf(d, x, y, -math.pi / 2 + m * 1.0, 22, 3.6, fig)
    elif active == "tongues":
        for x, w, y, z in ((168, 262, 214, 540), (450, 380, 126, 584)):
            poly(d, smooth([(x + w / 2, y - 92), (x + w * 0.86, y - 36), (x + w, y + 60), (x + w, y + 220), (x + w, z - 6), (x + w * 0.7, z), (x + w * 0.3, z), (x, z - 6), (x, y + 220), (x, y + 60), (x + w * 0.14, y - 36)], 16), WHITE)
        flower(d, 299, 156, 18, RED, WHITE)
        fir(d, 440, 586, 130, INK, WHITE)
        cow(d, 250, 106, 0.95, WHITE, RED, spots=1)
        d.rectangle((190 * S, 105 * S, 340 * S, 109 * S), fill=WHITE)
        for x, y in ((400, 62), (372, 100), (420, 120)):
            flower(d, x, y, 11, WHITE, RED)
    elif active == "breeds":
        ridge(d, [(0, 640), (60, 622), (140, 598), (240, 586), (330, 592), (420, 606), (520, 612), (640, 604)], H, fig)
        for x, kk, s in ((214, 0.98, 2), (330, 0.98, 1), (446, 0.98, 0)):
            cow(d, x, {214: 590, 330: 594, 446: 608}[x], kk, fig, bg, crown=False, spots=s)
        fir(d, 146, 604, 96, fig, bg)
        fir(d, 520, 616, 84, fig, bg)
        for i in range(9):
            flower(d, 170 + i * 46, 640 + 14 * (i % 2), 11, bg if i % 3 else RED, fig)
    elif active == "cantons":
        t2 = np.linspace(0, math.tau, 200)
        for g, c in ((26, WHITE), (17, INK), (11, WHITE)):
            poly(d, np.stack([640 + (468 + g) * np.sign(np.cos(t2)) * np.abs(np.cos(t2)) ** 0.8, 352 + (226 + g) * np.sign(np.sin(t2)) * np.abs(np.sin(t2)) ** 0.8], 1), c)
        for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 25):
            x, y = 640 + 491 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 352 + 248 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))
            heart(d, x, y, 13, RED)
    elif active == "calves":
        ridge(d, [(0, 660), (80, 636), (180, 606), (300, 596), (420, 602), (520, 616), (640, 606)], H, WHITE)
        cow(d, 330, 602, 1.0, WHITE, RED, face=1, crown=True)
        cow(d, 432, 606, 0.6, WHITE, RED, face=-1, crown=False, spots=1)
        cow(d, 500, 614, 0.5, WHITE, RED, face=-1, crown=False, spots=2)
        chalet(d, 214, 608, 1.3, WHITE, RED)
        for i in range(8):
            heart(d, 190 + i * 48, 650 + 12 * (i % 2), 15, RED)
    else:
        ridge(d, [(0, 660), (90, 640), (200, 626), (330, 622), (460, 628), (640, 618)], H, fig)
        for i in range(9):
            (heart if i % 2 else flower)(d, 170 + i * 48, 656, *((16, bg) if i % 2 else (12, bg, fig)))
    vine(d, rope, fig, hot)
    half = im.crop((0, 0, W * S // 2, H * S))
    im.paste(ImageOps.mirror(half), (W * S // 2, 0))
    if active == "names":
        for g, c in ((22, RED), (14, WHITE), (8, RED)):
            heart(d, 640, 226, 384 + g * 2, c)
        name(d, 640, 172, "Bella", 98, WHITE, 310)
    elif active == "tongues":
        name(d, 640, 92, "French", 34, INK, 300)
        write(d, 640, 118, "flowers, fruit and vanilla", font("georgiai.ttf", 14), INK, "mm")
        name(d, 299, 198, "German", 26, INK, 240)
        name(d, 981, 198, "Italian", 26, INK, 240)
    elif active == "breeds":
        name(d, 640, 72, "Black and white overtakes brown", 44, INK, 900)
    elif active == "cantons":
        name(d, 640, 76, "Lucerne: 100 cattle to the square kilometre", 31, WHITE, 820)
        for x, c, t in ((432, "#CFCFCF", "under 15"), (532, "#EBA3AD", "15 to 39"), (632, RED, "40 to 69"), (732, INK, "70 or more")):
            dot(d, x, 154, 6, c)
            write(d, x + 12, 154, t, font("georgia.ttf", 14), INK)
    elif active == "calves":
        name(d, 640, 82, "October, the month of calves", 48, WHITE, 900)
    elif active == "details":
        name(d, 640, 52, "The whole herd", 34, INK, 700)
    else:
        name(d, 640, 52, "Behind the paper", 34, INK, 700)
    for i, (x, y, w, h) in enumerate(boxes):
        on = i == k
        body, edge = (RED, WHITE) if on else (INK, WHITE)
        if bg == RED and on:
            body, edge = "#7A0A1C", WHITE
        bell(d, x, y, w, h, body, edge, body if bg == WHITE else WHITE, 6.5 if on and bg == RED else 3.2)


def name(d, x, y, text, size, fill, width):
    write(d, x, y, text, fit(d, text, "GOUDYSTO.TTF" if size > 200 else "georgiab.ttf", size, width), fill, "mm")
