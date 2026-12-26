"""A woodcut in two blocks, ink blue and vermilion, on snow white paper. One mountain is climbed page by page: valley, icefall, high camp, ridge, summit; an altitude scale at the left edge is the navigation.
The two blocks are drawn as masks, their edges are carved rough, the wood grain is taken out of the ink and the red block is printed a little out of place."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from pbiart_scenes import H, S, W, fit, font

BLUE, RED, SNOW = "#17315C", "#CE3320", "#F6F4EC"
FACE = "FRAHV.TTF"
ALT = lambda m: 52 + (8849 - m) * 0.1                                     # metres to a place on the scale, 100 pixels for 1,000 m
STOPS = [4500, 5700, 7400, 8370, 8849]
Y = [ALT(m) for m in STOPS] + [612, 650]
STYLE = dict(tab_boxes=[[8, y - 9, 82, 26] for y in Y], tab_size=11, body=[142, 150, 1112, 548], font="Trebuchet MS", NAVY=BLUE, TEAL=BLUE, ACCENT=RED, INK=BLUE, MUTED="#33496F", BG=SNOW, CARD=SNOW, EDGE=SNOW,
             nav_text=BLUE, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#F1B9A8", RED), heat_text="ink", donut_bottom=True, series=[BLUE, RED, "#5F7BA8", "#8C2417", "#9DB0CC", "#E58A78", "#33496F", "#B9C4D6"])


# ---- carving -------------------------------------------------------------------------------------------------------------------------------
def poly(d, pts, v):
    d.polygon([(x * S, y * S) for x, y in pts], fill=v)


def cut(d, x, y, ang, length, w, v, bend=0.0):
    """One pass of the gouge: thick near the start, pointed at the end; ang in degrees, 0 = to the right, 90 = down."""
    a, left, right = math.radians(ang), [], []
    for t, q in ((0, .45), (.12, 1), (.35, .85), (.65, .5), (1, 0)):
        off = bend * length * t * t
        px, py = x + math.cos(a) * length * t - math.sin(a) * off, y + math.sin(a) * length * t + math.cos(a) * off
        left.append((px - math.sin(a) * w * q / 2, py + math.cos(a) * w * q / 2))
        right.append((px + math.sin(a) * w * q / 2, py - math.cos(a) * w * q / 2))
    poly(d, left + right[::-1], v)


def rugged(pts, rnd, amount=.13, times=4):
    """A line broken again and again, the way a mountain is."""
    for _ in range(times):
        out = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = math.hypot(x1 - x0, y1 - y0)
            k = rnd.uniform(-amount, amount) * n if n > 9 else 0
            out += [((x0 + x1) / 2 - (y1 - y0) / (n or 1) * k, (y0 + y1) / 2 + (x1 - x0) / (n or 1) * k), (x1, y1)]
        pts = out
    return pts


def along(pts, step):
    """(x, y, share of the way) at even distances along a line."""
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    done, nxt = 0, 0
    for a, b in zip(pts, pts[1:]):
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        while n and nxt <= done + n:
            t = (nxt - done) / n
            yield a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, nxt / total
            nxt += step
        done += n


def spur(d, pts, rnd, reach, ang=62, keep=(), grow=1.0, lit=True, v=255):
    """A rib of the mountain: the side away from the sun is hatched down the slope, solid at the rib and open at the end."""
    pts, ph = rugged(pts, rnd), rnd.uniform(0, 9)
    for x, y, t in along(pts, 3.2):
        wave = .5 + .3 * math.sin(t * 19 + ph) + .2 * math.sin(t * 47 + ph * 2)
        n = reach * (.18 + .82 * min(1, t * 2.2) * grow) * (.3 + .7 * wave) * rnd.uniform(.75, 1.2)
        a = ang + rnd.uniform(-4, 4)
        while n > 6 and any(inside(x + math.cos(math.radians(a)) * n * q, y + math.sin(math.radians(a)) * n * q, r) for r in keep for q in (.35, .7, 1)):
            n *= .75
        if n > 6 and not any(inside(x, y, r) for r in keep):
            cut(d, x, y, a, n, 5.2, v, rnd.uniform(-.05, .1))
    if lit:                                                               # a few thin lines on the side of the sun
        for x, y, t in along(pts, 15):
            n = reach * rnd.uniform(.12, .3)
            q = (x - 5 - n * .5, y + n)
            if not any(inside(*q, r) or inside(x - 5, y, r) for r in keep):
                cut(d, x - 5, y + 3, 180 - ang + rnd.uniform(-6, 6), n, 2.2, v)


def inside(x, y, r):
    return r[0] - 4 < x < r[0] + r[2] + 4 and r[1] - 4 < y < r[1] + r[3] + 4


def snow(B, R, ridge, rnd, bottom=H):
    """Cut the mountain out of the sky; returns the broken ridge line."""
    line = rugged(ridge, rnd, .1)
    for d in (B, R):
        poly(d, line + [(line[-1][0], bottom), (line[0][0], bottom)], 0)
    for a, b in zip(line, line[1:]):
        B.line((a[0] * S, a[1] * S, b[0] * S, b[1] * S), fill=255, width=int(2.4 * S))
    return line


def sky(d, rnd, keep, y0, y1, n, x0=118, v=0):
    """Long level cuts that let the paper through, closer to one another near the horizon."""
    for _ in range(n):
        y = y0 + (y1 - y0) * rnd.random() ** .55
        x, k, side = rnd.uniform(x0, W), rnd.uniform(30, 190), rnd.choice((0, 180))
        ends = (x, x + k / 2, x + k) if side == 0 else (x, x - k / 2, x - k)
        if not any(inside(q, y, r) for r in keep for q in ends):
            cut(d, x, y, side + rnd.uniform(-1, 1), k, rnd.uniform(1.6, 3.4), v, rnd.uniform(-.01, .01))


def chips(d, rnd, keep, area, n, ang=20, v=255):
    """Small ridges the gouge has left standing in the white."""
    for _ in range(n):
        x, y, k = rnd.uniform(area[0], area[0] + area[2]), rnd.uniform(area[1], area[1] + area[3]), rnd.uniform(8, 26)
        if not any(inside(x + q, y, r) for r in keep for q in (0, k)):
            cut(d, x, y, ang + rnd.uniform(-7, 7), k, 1.7, v)


def carve(d, x, y, text, size, width, rnd, v=0, anchor="l"):
    """Letters cut by hand: each one a little turned and out of line. Returns the box that they take."""
    f = fit(d, text, FACE, size, width / 1.03)
    px = f.size
    total = d.textlength(text, font=f) * 1.03
    cx = x * S - (total if anchor == "r" else total / 2 if anchor == "m" else 0)
    x0 = cx
    for c in text:
        w = d.textlength(c, font=f)
        g = Image.new("L", (int(w + px * .6), int(px * 1.6)), 0)
        ImageDraw.Draw(g).text((px * .3, px * 1.2), c, font=f, fill=255, anchor="ls")
        g = g.rotate(rnd.uniform(-2.2, 2.2), Image.BICUBIC)
        d._image.paste(v, (int(cx - px * .3), int(y * S - px * 1.2 + rnd.uniform(-.018, .018) * px)), g)
        cx += w * 1.03
    return x0 / S - 8, y - px / S * .8, total / S + 16, px / S * .9


def climber(d, x, y, h, v=255, lean=0):
    """A small walker with a pack and an axe, feet at x, y."""
    k = h / 30
    q = lambda *p: poly(d, [(x + (a + lean * (30 - b) / 30) * k, y - (30 - b) * k) for a, b in p], v)
    q((-3, 8), (3, 8), (4, 19), (-3, 19))
    q((-3, 18), (1, 18), (-3, 30), (-7, 30))
    q((0, 18), (4, 18), (7, 30), (3, 30))
    q((-8, 9), (-3, 8), (-3, 18), (-8, 17))
    q((2, 9), (4, 9), (11, 15), (10, 17))
    q((10, 11), (11.5, 11), (12.5, 30), (11, 30))
    cx, cy = x + lean * .85 * k, y - 26 * k
    d.ellipse(((cx - 3.2 * k) * S, (cy - 3.2 * k) * S, (cx + 3.2 * k) * S, (cy + 3.2 * k) * S), fill=v)


def route(R, pts, rnd):
    """The way up, in red dashes."""
    n = list(along(pts, 13))
    for a, b in zip(n, n[1:]):
        poly_line(R, a[0], a[1], a[0] + (b[0] - a[0]) * .6, a[1] + (b[1] - a[1]) * .6, 3.6)


def poly_line(d, x0, y0, x1, y1, w, v=255):
    d.line((x0 * S, y0 * S, x1 * S, y1 * S), fill=v, width=int(w * S))


def tent(B, R, x, y, w):
    h = w * .62
    for d, v in ((B, 0), (R, 255)):
        poly(d, [(x, y), (x + w * .42, y - h), (x + w, y - h * .16), (x + w * .8, y + h * .1)], v)
    poly(B, [(x + w * .42, y - h), (x + w, y - h * .16), (x + w * .8, y + h * .1)], 255)
    for i in range(6):
        cut(B, x + w * (.46 + i * .055), y - h * (.86 - i * .1), 72, h * .62, 1.8, 0)
    poly(R, [(x + w * .42, y - h), (x + w, y - h * .16), (x + w * .8, y + h * .1)], 0)
    poly(B, [(x + w * .22, y + 1), (x + w * .40, y - h * .62), (x + w * .46, y + 2)], 255)


# ---- printing ------------------------------------------------------------------------------------------------------------------------------
def noise(rng, nx, ny):
    a = Image.fromarray((rng.random((ny, nx)) * 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC)
    return np.asarray(a, dtype=np.float32) / 255


def grain(rng, knots):
    """Lines of the wood, 0 to 1, level and bent around the knots."""
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    warp = (noise(rng, 5, 4) - .5) * 70 * S
    for kx, ky, r in knots:
        q = ((xx - kx * S) / (r * 2.6 * S)) ** 2 + ((yy - ky * S) / (r * S)) ** 2
        warp += np.sign(yy - ky * S) * r * .55 * S * np.exp(-q)
    lines = rng.random(H * 2 + 600).astype(np.float32)
    lines = np.convolve(lines, np.ones(2) / 2, "same")
    at = np.clip((yy + warp) / S * 1.15 + 200, 0, len(lines) - 2)
    i = at.astype(np.int32)
    v = lines[i] * (1 - (at - i)) + lines[i + 1] * (at - i)
    return np.clip((v - .52) / .4, 0, 1) * (.45 + .55 * noise(rng, 26, 40))


def press(im, B, R, keep, seed):
    """Print the red block, then the blue one, on the paper."""
    rng = np.random.default_rng(seed)
    rough = (noise(rng, 900, 520) - .5) * .62
    g = grain(rng, [(980, 170, 26), (300, 560, 20)])
    calm = Image.new("L", im.size, 255)
    q = ImageDraw.Draw(calm)
    for x, y, w, h in keep:
        q.rectangle((x * S, y * S, (x + w) * S, (y + h) * S), fill=110)
    g = g * (np.asarray(calm.filter(ImageFilter.GaussianBlur(10 * S)), dtype=np.float32) / 255)
    rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
    page = rgb(SNOW)[None, None, :] * (1 - .035 * g[..., None])
    for mask, colour, (dx, dy), depth in ((R, RED, (3, 2), .30), (B, BLUE, (0, 0), .34)):
        m = Image.new("L", mask.size, 0)
        m.paste(mask, (round(dx * S), round(dy * S)))
        a = np.asarray(m.filter(ImageFilter.GaussianBlur(1.0 * S)), dtype=np.float32) / 255
        a = np.clip((a + rough * .55 - .5) * 5 + .5, 0, 1) * (1 - depth * g)
        page = page * (1 - a[..., None]) + rgb(colour) * a[..., None]
    im.paste(Image.fromarray(np.clip(page, 0, 255).astype("uint8")))


def scale(B, R, keys, active):
    """The altitude at the left edge, with the pages as stops on the way."""
    poly(B, [(0, 0), (118, 0), (118, H), (0, H)], 255)
    poly(R, [(0, 0), (118, 0), (118, H), (0, H)], 0)
    poly_line(B, 117, 0, 117, H, 3, 0)
    top, foot = ALT(8849), ALT(4000)
    poly_line(B, 104, top, 104, foot, 2, 0)
    for m in range(4000, 8901, 100):
        if m <= 8800:
            poly_line(B, 104 - (12 if m % 1000 == 0 else 7 if m % 500 == 0 else 4), ALT(m), 104, ALT(m), 1.6, 0)
    poly_line(B, 92, top, 104, top, 2, 0)
    i = keys.index(active)
    for j, y in enumerate(Y):
        shape = [(8, y - 12), (89, y - 13), (97, y), (90, y + 13), (7, y + 12)]
        poly(B, shape, 0)
        if j == i:
            poly(R, shape, 255)
        elif j < 5:
            poly_line(B, 97, y, 104, y, 2, 0)


# ---- the pages -----------------------------------------------------------------------------------------------------------------------------
def valley(B, R, rnd, keep):
    poly(B, [(118, 0), (W, 0), (W, H), (118, H)], 255)
    head = [carve(B, 600, 112, "HIMALAYA", 116, 640, rnd), carve(B, 604, 172, "96,979 CLIMBERS, 11,956 EXPEDITIONS", 40, 644, rnd), carve(B, 604, 204, "ALL OF THEM, 1905 TO 2026", 20, 330, rnd)]
    sky(B, rnd, head + [(1040, 215, 220, 220)], 4, 420, 330)
    for d, v, r in ((B, 0, 80), (R, 255, 80)):
        d.ellipse(((1150 - r) * S, (322 - r) * S, (1150 + r) * S, (322 + r) * S), fill=v)
    snow(B, R, [(118, 300), (180, 236), (250, 205), (318, 112), (372, 34), (418, 92), (478, 150), (548, 232), (640, 302), (716, 322), (800, 284), (884, 350), (1000, 384), (1130, 388), (1285, 432)], rnd)
    k = keep + [(436, 392, 844, 330)]
    for pts, reach in (([(372, 34), (352, 130), (384, 220), (340, 330), (372, 430), (318, 560), (330, 640)], 118), ([(318, 112), (286, 200), (300, 290), (238, 400), (246, 500), (196, 610)], 84), ([(250, 205), (214, 290), (220, 370), (160, 480), (150, 590)], 64), ([(180, 236), (160, 300), (140, 400), (122, 450)], 40),
                       ([(418, 92), (424, 150), (462, 210), (470, 270), (530, 330)], 74), ([(478, 150), (520, 215), (548, 262), (610, 330)], 60), ([(800, 284), (792, 320), (830, 352)], 46), ([(884, 350), (900, 374)], 26), ([(716, 322), (730, 350), (760, 372)], 26), ([(1000, 384), (1016, 402)], 24)):
        spur(B, pts, rnd, reach, keep=k)
    route(R, [(118, 690), (170, 668), (238, 640), (300, 560), (278, 480), (330, 400), (306, 300), (350, 200), (346, 120), (370, 48)], rnd)
    poly(B, rugged([(118, 660), (200, 676), (300, 668), (430, 700), (520, 722)], rnd, .06) + [(118, 722)], 255)          # the floor of the valley with three walkers
    for i, x in enumerate((168, 206, 240)):
        climber(R, x, 664 + i * 2, 30)
        climber(B, x, 664 + i * 2, 30, 0)
    for _ in range(40):
        cut(B, rnd.uniform(122, 330), rnd.uniform(682, 716), rnd.uniform(-4, 6), rnd.uniform(20, 70), 2.2, 0)


def icefall(B, R, rnd, keep):
    poly(B, [(118, 0), (W, 0), (W, H), (118, H)], 255)
    head = [carve(B, 146, 114, "1,194", 128, 350, rnd), carve(B, 148, 184, "PEOPLE DIED", 50, 350, rnd), carve(B, 148, 212, "IN ALL, 1905 TO 2026", 20, 300, rnd)]
    slabs = [[(540, 34), (1236, 18), (1254, 418), (556, 436)], [(632, 474), (1250, 458), (1262, 700), (618, 704)]]
    blocks = [[(128, 560), (250, 520), (300, 610), (292, 722), (118, 722), (118, 600)], [(318, 480), (430, 452), (470, 560), (452, 722), (322, 722), (306, 590)], [(480, 610), (570, 570), (606, 640), (596, 722), (474, 722)], [(330, 420), (440, 380), (520, 404), (502, 446), (396, 442)]]
    for _ in range(300):                                                  # the walls of ice, cut downwards
        x, y, n = rnd.uniform(122, W), rnd.uniform(0, H), rnd.uniform(30, 150)
        if not any(inside(x, y + q, r) for r in head + keep for q in (0, n / 2, n)):
            cut(B, x, y, 90 + rnd.uniform(-5, 5), n, rnd.uniform(1.6, 3.4), 0)
    for pts in blocks + slabs:
        side = [(x + 16, y + 12) for x, y in pts]
        poly(B, side, 255)
        line = rugged(pts + pts[:1], rnd, .035, 4)
        poly(B, line, 0)
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        for x, y, t in along(line, 3.6):                                  # the shadow inside the right and lower edges
            if x > cx + 14 and pts not in slabs:
                cut(B, x + 1, y, 146 + rnd.uniform(-5, 5), rnd.uniform(16, 58), 4.6, 255)
            elif pts in slabs and (x > cx + 300 or y > cy + 100):
                cut(B, x + 1, y, 205 if y > cy + 100 else 150, rnd.uniform(4, 13), 4, 255)
        if pts not in slabs:
            for _ in range(9):
                cut(B, cx + rnd.uniform(-50, 10), cy + rnd.uniform(-30, 60), 75, rnd.uniform(14, 40), 1.8, 255)
    for q in (-1, 1):                                                     # the ladder over the crevasse
        poly_line(R, 224, 520 + q * 5, 344, 470 + q * 5, 3.4)
        poly_line(B, 224, 520 + q * 5, 344, 470 + q * 5, 5, 0)
    for i in range(11):
        x, y = 230 + i * 11, 517.5 - i * 4.6
        poly_line(B, x, y - 5, x, y + 5, 4, 0)
        poly_line(R, x, y - 5, x, y + 5, 2.6)
    for d, v in ((B, 0), (R, 255)):
        climber(d, 286, 492, 38, v)


def camp(B, R, rnd, keep):
    poly(B, [(118, 0), (W, 0), (W, H), (118, H)], 255)
    head = [carve(B, 150, 78, "THE LOWEST OF THE EIGHT", 60, 760, rnd), carve(B, 150, 138, "IS THE DEADLIEST", 60, 760, rnd)]
    k = keep + head + [(990, 10, 270, 260)]
    for _ in range(110):                                                  # stars: two short cuts across one another
        x, y, n = rnd.uniform(126, 1276), rnd.uniform(6, 560), rnd.uniform(3, 7)
        if not any(inside(x, y, r) for r in k):
            for a in (0, 90, 180, 270):
                cut(B, x, y, a, n, 2.4, 0)
    sky(B, rnd, k, 300, 640, 90)
    for d, v, r in ((B, 0, 112), (R, 255, 112)):
        d.ellipse(((1120 - r) * S, (136 - r) * S, (1120 + r) * S, (136 + r) * S), fill=v)
    carve(R, 1120, 158, "3.6%", 74, 190, rnd, anchor="m")
    snow(B, R, [(118, 664), (240, 640), (380, 652), (520, 628), (650, 640), (742, 596), (800, 486), (846, 430), (900, 348), (968, 300), (1040, 322), (1110, 282), (1190, 262), (1285, 214)], rnd)
    kk = keep + [(890, 404, 400, 330)]
    for pts, reach in (([(968, 300), (940, 370), (900, 420), (872, 520), (820, 600), (806, 690)], 76), ([(900, 348), (872, 430), (822, 500), (790, 590), (742, 650)], 60), ([(1040, 322), (1050, 350), (1090, 392)], 62), ([(1190, 262), (1180, 310), (1210, 360), (1240, 396)], 72), ([(1110, 282), (1104, 330), (1130, 380)], 60), ([(1285, 214), (1250, 290), (1270, 380)], 50),
                       ([(240, 640), (260, 670), (240, 710)], 46), ([(520, 628), (530, 670), (500, 715)], 50), ([(650, 640), (640, 690)], 44)):
        spur(B, pts, rnd, reach, keep=kk, ang=58)
    for x, y, w in ((330, 690, 92), (440, 676, 78), (556, 694, 98)):
        tent(B, R, x, y, w)
    route(R, [(118, 706), (220, 698), (320, 700)], rnd)
    route(R, [(660, 690), (730, 660), (790, 560), (850, 462), (890, 385), (962, 312)], rnd)


def ridge(B, R, rnd, keep):
    poly(B, [(118, 0), (W, 0), (W, H), (118, H)], 255)
    head = [carve(B, 150, 74, "MORE REACH THE TOP,", 58, 700, rnd), carve(B, 150, 130, "FEWER DIE", 58, 700, rnd)]
    sky(B, rnd, head + keep, 4, 560, 260)
    line = snow(B, R, [(118, 556), (230, 520), (350, 508), (470, 466), (560, 452), (668, 392), (742, 368), (820, 280), (900, 246), (970, 182), (1040, 162), (1110, 84), (1180, 62), (1285, 8)], rnd)
    k = [(300, 560, 980, 160), (560, 500, 720, 220), (820, 400, 460, 320), (955, 215, 325, 150)]
    for pts, reach in (([(230, 520), (222, 580), (180, 640), (170, 715)], 80), ([(350, 508), (340, 540), (300, 590)], 40), ([(470, 466), (480, 500), (520, 545)], 40), ([(668, 392), (660, 430), (690, 490)], 60), ([(820, 280), (806, 340), (840, 400), (820, 450)], 70), ([(742, 368), (740, 410), (770, 460)], 50), ([(970, 182), (940, 260), (956, 330), (900, 400)], 74), ([(900, 246), (880, 300), (890, 370)], 50),
                       ([(1110, 84), (1090, 150), (1120, 205)], 66), ([(1180, 62), (1176, 120), (1215, 200)], 66), ([(1040, 162), (1030, 200), (1046, 214)], 40), ([(1285, 8), (1250, 90), (1262, 190)], 56)):
        spur(B, pts, rnd, reach, keep=k, ang=56)
    carve(R, 1258, 318, "67%", 112, 260, rnd, 255, anchor="r")
    carve(B, 1256, 352, "OF ALL REACH A SUMMIT IN THE 2020s", 19, 290, rnd, 255, anchor="r")
    at = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(line, line[1:]) if a[0] <= x <= b[0] and b[0] > a[0])
    rope = [(x, at(x) + 1) for x in (846, 884, 922, 1010)]
    for a, b in zip(rope, rope[1:]):
        poly_line(B, a[0], a[1] - 15, b[0], b[1] - 15, 3.4, 0)
        poly_line(R, a[0], a[1] - 15, b[0], b[1] - 15, 1.8)
    for x, y in rope:
        for d, v in ((B, 0), (R, 255)):
            climber(d, x, y, 34, v, 2)


def summit(B, R, rnd, keep):
    poly(R, [(118, 0), (W, 0), (W, H), (118, H)], 255)
    head = [carve(R, 146, 112, "14,548", 112, 380, rnd), carve(R, 148, 158, "SUMMITS OF EVEREST", 34, 330, rnd), carve(R, 148, 188, "IN ALL, 1953 TO 2026", 19, 300, rnd)]
    sky(R, rnd, head + keep, 4, 640, 300)
    snow(B, R, [(118, 640), (210, 560), (300, 468), (392, 398), (470, 296), (560, 236), (628, 140), (676, 106), (712, 58), (748, 104), (806, 150), (860, 236), (946, 312), (1010, 384), (1110, 452), (1190, 540), (1285, 598)], rnd)
    k = keep + [(330, 398, 800, 330)]
    for pts, reach in (([(712, 58), (704, 130), (736, 200), (716, 280), (750, 350), (742, 392)], 118), ([(806, 150), (830, 230), (850, 300), (900, 360)], 84), ([(628, 140), (618, 210), (640, 280), (606, 350), (612, 392)], 62), ([(560, 236), (552, 300), (520, 370), (500, 392)], 48), ([(470, 296), (452, 350), (420, 392)], 36), ([(946, 312), (960, 350), (1000, 392)], 46),
                       ([(300, 468), (290, 540), (240, 620), (230, 716)], 74), ([(210, 560), (190, 620), (150, 700)], 50), ([(1110, 452), (1130, 530), (1190, 620), (1200, 700)], 74), ([(1190, 540), (1210, 600), (1262, 660)], 50)):
        spur(B, pts, rnd, reach, keep=k)
    poly_line(B, 712, 60, 712, 16, 2.6)                                   # one flag, nothing more
    poly(R, [(713, 14), (746, 22), (713, 32)], 0)
    poly(B, [(713, 14), (746, 22), (713, 32)], 255)
    route(R, [(118, 712), (180, 668), (232, 580), (306, 500), (330, 460), (420, 380), (492, 318), (570, 262), (640, 160), (690, 104), (706, 70)], rnd)


def leaf(B, R, rnd, keep, word):
    """Details and About: the foot of the mountain, almost all snow."""
    poly(B, [(118, 0), (W, 0), (W, 200), (118, 200)], 255)
    head = [carve(B, 146, 72, word, 62, 600, rnd)]
    sky(B, rnd, head, 2, 130, 120)
    for d, v in ((B, 0), (R, 255)):
        d.ellipse((1120 * S, 8 * S, 1216 * S, 104 * S), fill=v)
    snow(B, R, [(118, 118), (300, 104), (520, 122), (720, 90), (860, 102), (1000, 60), (1080, 82), (1180, 52), (1285, 74)], rnd, 722)
    for pts, reach in (([(720, 90), (730, 120)], 24), ([(1000, 60), (1010, 100), (1040, 130)], 34), ([(1180, 52), (1190, 100), (1220, 128)], 32), ([(300, 104), (310, 126)], 18)):
        spur(B, pts, rnd, reach, keep=[(130, 142, 1140, 570)])


def scene(im, d, st, keys, active, title, data):
    B, R = Image.new("L", im.size, 0), Image.new("L", im.size, 0)
    b, r = ImageDraw.Draw(B), ImageDraw.Draw(R)
    rnd = random.Random(keys.index(active) + 8849)
    page = st.get("pages", {}).get(active, {})
    keep = [tuple(q[:4]) for q in page.get("free", [])]
    draw = dict(valley=valley, icefall=icefall, camp=camp, ridge=ridge, summit=summit).get(active)
    if draw:
        draw(b, r, rnd, keep)
    else:
        leaf(b, r, rnd, keep, "THE ROWS" if active == "details" else "ABOUT")
        keep = [tuple(st["body"])]
    scale(b, r, keys, active)
    press(im, B, R, keep, keys.index(active) + 7)
    for m in range(4000, 8001, 1000):                                     # too small to be carved
        d.text((88 * S, ALT(m) * S), f"{m:,} m", font=font("trebucbd.ttf", 13), fill=SNOW, anchor="rm")
