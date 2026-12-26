"""A rough linocut: one long crocodile runs along the foot of all the pages, the tail on the first and the open jaws on the last; the names of the pages are cut into the scales of its back."""
import math
import random

import numpy as np
from PIL import Image

from pbiart_scenes import H, S, W, fit, font, tabs, write

INK, PAPER, GREEN, RUST = "#17150F", "#EFE6D2", "#5F7340", "#B5482A"
STYLE = dict(tab_boxes=[[176 + i * 121, 566, 113, 24] for i in range(6)], tab_size=10, body=[40, 40, 900, 495], font="Georgia", NAVY=INK, TEAL=GREEN, ACCENT=RUST, INK=INK, MUTED="#4A4436", BG=PAPER, CARD=PAPER, EDGE=PAPER,
             nav_text=PAPER, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(PAPER, "#C9A27A", RUST), heat_text="ink", donut_bottom=True, series=[INK, RUST, GREEN, "#8A7A55", "#D08A4E", "#33402A", "#7A2E1B", "#A9B27E"])
WOOD, SLAB = "ROCKEB.TTF", "ROCKB.TTF"
# the middle line of the body over all six pages (x, y, half of the height); 1280 a page
SPINE = [(222, 30, 1), (150, 48, 7), (84, 105, 13), (48, 200, 19), (36, 320, 26), (46, 440, 33), (86, 545, 39), (170, 622, 44), (330, 648, 50), (640, 652, 55), (1280, 654, 60), (2500, 657, 66), (4200, 656, 68), (5900, 655, 66), (6900, 654, 62), (7290, 650, 58)]


def spline(pts, n=24):
    """A smooth line through the points."""
    p = np.array([pts[0], *pts, pts[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array([*out, p[-1]])


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def gouge(d, x, y, ang, ln, w, fill):
    """One cut of the knife: thin at both ends."""
    c, s = math.cos(ang), math.sin(ang)
    side = [(-0.5, 0), (-0.2, 0.42), (0.15, 0.5), (0.5, 0), (0.15, -0.5), (-0.2, -0.42)]
    poly(d, [(x + u * ln * c - v * w * s, y + u * ln * s + v * w * c) for u, v in side], fill)


def rough(d, x, y, w, h, fill, rnd, j=2.2):
    """A field cut by hand: the edges are not straight."""
    pts = []
    for (ax, ay), (bx, by) in zip([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], [(x + w, y), (x + w, y + h), (x, y + h), (x, y)]):
        n = int(max(abs(bx - ax), abs(by - ay)) / 22) + 1
        pts += [(ax + (bx - ax) * i / n + rnd.uniform(-j, j), ay + (by - ay) * i / n + rnd.uniform(-j, j)) for i in range(n)]
    poly(d, pts, fill)


def chatter(d, x, y, w, h, fill, rnd, n, keep=()):
    """Traces of the knife left on the ground, never in the places to keep free."""
    for _ in range(n):
        px, py = rnd.uniform(x, x + w), rnd.uniform(y, y + h)
        if not any(a - 14 < px < a + c + 14 and b - 10 < py < b + e + 10 for a, b, c, e in keep):
            gouge(d, px, py, rnd.uniform(-0.35, 0.35) + 0.5 * math.sin(px / 170), rnd.uniform(10, 30), rnd.uniform(1.2, 3), fill)


def wood(d, x, y, text, size, fill, rnd, ground, width=9999, name=WOOD, wear=True):
    """Worn wood type: big letters with a few scratches in the colour of the ground."""
    f = fit(d, text, name, size, width)
    write(d, x, y, text, f, fill, "ls")
    if wear:
        a, b, c, e = d.textbbox((x * S, y * S), text, font=f, anchor="ls")
        for _ in range(int((c - a) / S / 9)):
            gouge(d, rnd.uniform(a, c) / S, rnd.uniform(b, e) / S, rnd.uniform(-0.1, 0.1), rnd.uniform(4, 16), rnd.uniform(0.6, 1.5), ground)
    return d.textlength(text, font=f) / S


def body(d, off, rnd, light):
    """The crocodile between the pages: green ink first, a little out of place, then the black block with its cuts."""
    line = spline(SPINE, 30)
    line = line[(line[:, 0] > off - 400) & (line[:, 0] < off + W + 400)] - (off, 0, 0)
    tan = np.gradient(line[:, :2], axis=0)
    tan /= np.maximum(np.hypot(*tan.T), 1e-6)[:, None]
    up = np.stack([tan[:, 1], -tan[:, 0]], 1)
    top, low = line[:, :2] + up * line[:, 2:], line[:, :2] - up * line[:, 2:]
    skin = [*top, *low[::-1]]
    poly(d, [(x + 6, y - 6) for x, y in skin], GREEN)
    # the comb of the tail
    way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line[:, :2], axis=0).T))])
    at = lambda s: [np.interp(s, way, c) for c in (line[:, 0], line[:, 1], line[:, 2], tan[:, 0], tan[:, 1])]
    if off == 0:
        s = 40
        while s < way[-1]:
            x, y, r, tx, ty = at(s)
            if x > 165 and y > 560:
                break
            q = 9 + r * 0.72
            for dx, dy, col in ((5, -5, GREEN), (0, 0, INK)):
                bx, by = x + ty * r * 0.8 + dx, y - tx * r * 0.8 + dy
                poly(d, [(bx - tx * q * 0.75, by - ty * q * 0.75), (bx + ty * q * 1.15 - tx * q * 0.55, by - tx * q * 1.15 - ty * q * 0.55), (bx + tx * q * 0.75, by + ty * q * 0.75)], col)
            s += q * 1.35
    poly(d, skin, INK)
    s, k = 30 + (off * 7) % 11, 0
    while s < way[-1]:
        x, y, r, tx, ty = at(s)
        gap = 10 + r * 0.32
        if -30 < x < W + 30 and r > 5:
            ang = math.atan2(ty, tx)
            n = max(1, int(r / 11))
            for i in range(-n, n + 1):
                v = (i + (0.5 if k % 2 else 0)) / (n + 0.5) * 0.84
                if abs(v) > 0.9:
                    continue
                px, py = x + ty * r * v, y - tx * r * v
                if v > -0.42:                                  # the back: scales, each a cut with a green heart
                    big = gap * 0.78
                    gouge(d, px, py, ang, big, min(9, r * 0.2), light if (i + k) % 3 else GREEN)
                    if r > 30:
                        gouge(d, px, py, ang, big * 0.5, 2.6, INK)
                else:                                          # the belly: long cuts across
                    gouge(d, px, py, ang + 1.45, r * 0.24, 2.6, light)
        s += gap
        k += 1


def leg(d, x, y, light, back):
    """A bent leg laid over the body, with four claws."""
    m = -1 if back else 1
    shape = [(-52, -36), (-8, -52), (40, -34), (52, 6), (30, 34), (44, 50), (98, 52), (112, 62), (60, 66), (-14, 66), (-30, 44), (-58, 12)]
    p = spline([(x + u * m, y + v) for u, v in [*shape, shape[0]]], 8)[:, :2]
    c = p.mean(0)
    poly(d, c + (p - c) * 1.09, light)
    poly(d, p, INK)
    for i in range(4):
        gouge(d, x + (66 + i * 13) * m, y + 60 - i * 0.6, 0.35 * m, 17, 4.5, light)
    for i in range(5):
        for j in range(4 - i // 2):
            gouge(d, x + (-28 + j * 19 + (i % 2) * 8) * m, y - 32 + i * 15, 0.5 * m, 12, 4, light if (i + j) % 3 else GREEN)


def head(d, light, rnd):
    """The open jaws on the last page."""
    upper = [(850, 604), (872, 566), (900, 536), (934, 520), (956, 494), (984, 486), (1006, 500), (1022, 478), (1080, 432), (1140, 384), (1186, 344), (1206, 318), (1236, 306), (1258, 322), (1258, 352), (1236, 378), (1190, 424), (1130, 480), (1070, 534), (1010, 584), (960, 622), (900, 650)]
    lower = [(840, 600), (930, 626), (980, 628), (1060, 622), (1140, 606), (1200, 588), (1238, 580), (1262, 590), (1260, 612), (1220, 640), (1150, 672), (1060, 700), (950, 716), (840, 712), (790, 660)]
    mouth = [(930, 640), (1010, 584), (1110, 505), (1150, 600), (1060, 626)]
    a, b = (spline([*q, q[0]], 8)[:, :2] for q in (upper, lower))
    poly(d, a + (7, -7), GREEN)
    poly(d, b + (7, -5), GREEN)
    poly(d, spline([*mouth, mouth[0]], 6)[:, :2], RUST)
    poly(d, b, INK)
    poly(d, a, INK)
    for i in range(9):                                         # teeth: down from the upper jaw, up from the lower one
        x, y = 1236 - i * 26, 380 + i * 24.6
        q = 11 + (i in (1, 5)) * 5
        poly(d, [(x - 9, y + 5), (x + 9, y - 12), (x + q * 0.9, y + q * 1.25)], light)
        poly(d, [(x + 1, y - 1), (x + 9, y - 12), (x + q * 0.9, y + q * 1.25)], "#D8CBAE")
        x2, y2 = 1244 - i * 28, 583 + min(i, 5) * 7.4 + max(0, i - 5) * 2
        poly(d, [(x2 - 9, y2 + 7), (x2 + 9, y2 + 3), (x2 - 1, y2 - q * 1.35)], light)
        poly(d, [(x2 + 2, y2 + 4), (x2 + 9, y2 + 3), (x2 - 1, y2 - q * 1.35)], "#D8CBAE")
    for r, c in ((17, light), (13, RUST), (0, INK)):
        if r:
            d.ellipse([(976 - r) * S, (516 - r) * S, (976 + r) * S, (516 + r) * S], fill=c)
    poly(d, [(973, 503), (979, 503), (977, 529)], INK)
    gouge(d, 1236, 326, -0.6, 17, 6, light)
    for i in range(9):
        for j in range(3):
            x, y = 1030 + i * 21 - j * 5, 492 - i * 17.4 + j * 17
            gouge(d, x, y, -0.68, 15, 5, light if (i + j) % 3 else GREEN)
    for i in range(13):
        for j in range(2 + (i < 9)):
            gouge(d, 880 + i * 24 + j * 9, 668 - max(0, i - 4) * 4.2 + j * 15, -0.12, 17, 5, light if (i + j) % 3 else GREEN)
    for i in range(4):
        for j in range(4):
            gouge(d, 872 + i * 23 + j * 5, 580 + j * 17 - i * 12, -0.3, 15, 6, light if (i + j) % 3 else GREEN)


def scene(im, d, st, keys, active, title, data):
    k = keys.index(active)
    rnd = random.Random(40 + k)
    places = [q[:4] for q in st["pages"].get(active, {}).get("free", [])] if active in st.get("pages", {}) else [st["body"]]
    d.rectangle((0, 0, W * S, H * S), fill=PAPER)
    light = PAPER
    if active == "call":
        r = 205
        sun = [(505 + (r + rnd.uniform(-3, 3)) * math.cos(a), 250 + (r + rnd.uniform(-3, 3)) * math.sin(a)) for a in np.linspace(0, math.tau, 90)]
        poly(d, sun, RUST)
        for i in range(46):
            a = i / 46 * math.tau
            gouge(d, 505 + 236 * math.cos(a), 250 + 236 * math.sin(a), a, 34 + 10 * (i % 2), 7, RUST)
        wood(d, 222, 142, "LOOK OUT!", 100, INK, rnd, RUST, 560)
        chatter(d, 230, 20, 1040, 520, "#CDBF9F", rnd, 90, [*places, (240, 0, 540, 540)])
    elif active == "october":
        d.rectangle((0, 0, W * S, 590 * S), fill=GREEN)
        rough(d, 226, 168, 1022, 372, PAPER, rnd)
        chatter(d, 0, 0, W, 560, "#8C9C66", rnd, 330, [(220, 160, 1034, 386), (30, 20, 1220, 140), (10, 180, 212, 220)])
        wood(d, 34, 142, "OCTOBER", 138, PAPER, rnd, GREEN, 820)
    elif active == "metres":
        rough(d, 0, 0, 430, 590, INK, rnd)
        chatter(d, 0, 0, 424, 560, PAPER, rnd, 60, [(20, 20, 400, 500)])
        chatter(d, 440, 0, 840, 540, "#CDBF9F", rnd, 60, places)
        wood(d, 30, 330, "METRES", 84, RUST, rnd, INK, 372)
        for i in range(31):                                    # a ruler
            y = 545 - i * 17.6
            gouge(d, 424 - (16 if i % 5 else 28) / 2, y, 0, 16 if i % 5 else 28, 3.4, PAPER)
    elif active == "wanted":
        d.rectangle((0, 0, W * S, 590 * S), fill=RUST)
        chatter(d, 0, 0, W, 560, "#D9825F", rnd, 300, [(330, 14, 930, 530), (20, 20, 290, 510)])
        rough(d, 340, 18, 912, 524, INK, rnd)
        rough(d, 348, 26, 896, 508, PAPER, rnd)
        f = fit(d, "WANTED", "PLAYBILL.TTF", 190, 860)
        write(d, 796, 92, "WANTED", font("ROCKEB.TTF", 92), INK, "mm")
        for y in (146, 151):
            gouge(d, 796, y, 0, 850, 2.4, INK)
    elif active == "details":
        d.rectangle((965 * S, 0, W * S, 590 * S), fill=GREEN)
        rough(d, 0, 0, 966, 590, PAPER, rnd)
        chatter(d, 970, 0, 310, 560, "#8C9C66", rnd, 120, [(990, 30, 270, 150)])
        wood(d, 992, 100, "EVERY", 66, PAPER, rnd, GREEN, 262)
        wood(d, 992, 160, "REPORT", 66, PAPER, rnd, GREEN, 262)
    else:
        chatter(d, 960, 0, 320, 300, "#CDBF9F", rnd, 60, [(960, 20, 300, 130)])
        wood(d, 968, 92, "SNAP", 78, RUST, rnd, PAPER, 280)
        write(d, 970, 118, "What is behind the numbers", font("ROCK.TTF", 14), INK)
    body(d, 1280 * k, rnd, light)
    if k == 1:
        leg(d, 1080, 650, light, True)
    if k == 4:
        leg(d, 1080, 650, light, False)
    if active == "about":
        head(d, light, rnd)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):     # the scales of the back carry the names
        on = i == k
        up = 9 if on else 0
        plate = lambda g, u: [(x - 5 - g, 598 + g), (x + 6 - g, y - 5 - u - g), (x + w * 0.5, y - 13 - u - g * 1.4), (x + w - 6 + g, y - 5 - u - g), (x + w + 5 + g, 598 + g)]
        poly(d, plate(3.5, up), light)
        poly(d, plate(0, up), RUST if on else INK)
        for j in range(5):
            gouge(d, x + 18 + j * (w - 36) / 4, y - 5 - up * 0.6, 0, 11, 2, light)
    # the grain of the paper and thin places in the ink
    g = np.random.default_rng(k)
    noise = Image.fromarray(np.clip(g.normal(128, 26, (H * S // 2, W * S // 2)), 0, 255).astype("uint8")).resize((W * S, H * S), Image.BILINEAR)
    im.paste(Image.blend(im, Image.merge("RGB", (noise,) * 3), 0.045))
