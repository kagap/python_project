"""Cut wool felt sewn with thick thread: a big squirrel of felt, its tail curls round the chart; leaves, buttons and stitched letters. The pages are acorns of felt on a string of yarn at the left edge."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter

from pbiart_scenes import H, S, W, font, tabs

CREAM, MUSTARD, CHESTNUT, CINN, MOSS, DEEP, BERRY, GRAY, DARK, SAND, TEAL = "#F4E9D2", "#DDA63A", "#8A4524", "#CC6A2C", "#7B8A42", "#3C4A2C", "#9E3236", "#8B8F98", "#2B211D", "#E3C48F", "#3E7480"
THREAD, ROUND = "#FBF3E0", "ARLRDBD.TTF"
STYLE = dict(tab_boxes=[[11, 54 + i * 98, 92, 26] for i in range(7)], tab_size=11, body=[150, 122, 1086, 560], font="Trebuchet MS", NAVY=DARK, TEAL=TEAL, ACCENT=BERRY, INK=DARK, MUTED="#4B3A30", BG=CREAM, CARD=CREAM, EDGE="#DCCBA6",
             nav_text=DARK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FBF3E0", "#E3C48F", "#CC6A2C"), heat_text="ink", donut_bottom=True, series=[CHESTNUT, MOSS, MUSTARD, BERRY, TEAL, GRAY, CINN, DEEP])
GROUND = dict(friends=MUSTARD, park=DEEP, doing=CINN, shy=TEAL, notes=MOSS, details=SAND, about=SAND)


# ---- felt
def wool(n=1500, seed=4):
    """A tile of matted fibres, -1 to 1."""
    r = np.random.default_rng(seed)
    im = Image.new("L", (n, n), 128); d = ImageDraw.Draw(im)
    for _ in range(26000):
        x, y, a, c = r.uniform(0, n), r.uniform(0, n), r.uniform(0, 6.3), int(128 + r.normal(0, 42))
        pts = [(x, y)]
        b = r.normal(0, .35)
        for _ in range(5):
            x += math.cos(a) * 7; y += math.sin(a) * 7; a += b; pts.append((x, y))
        d.line(pts, fill=max(0, min(255, c)), width=int(r.integers(1, 4)))
    a = (np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), float) - 128) / 60
    cloud = gaussian_filter(r.normal(0, 1, (n, n)), 45, mode="wrap"); cloud /= cloud.std()
    return a + cloud * .12


TILE = None


def texture(x0, y0, w, h, shift=0):
    global TILE
    TILE = wool() if TILE is None else TILE
    n = len(TILE)
    return TILE[np.ix_((np.arange(y0, y0 + h) + shift * 311) % n, (np.arange(x0, x0 + w) + shift * 197) % n)]


rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def trace(m):
    """The outlines of a mask as closed lines (the edges between the pixels, walked round)."""
    p = np.pad(m, 1); nxt = {}
    for (dy, dx, a, b) in ((-1, 0, (0, 0), (0, 1)), (0, 1, (0, 1), (1, 1)), (1, 0, (1, 1), (1, 0)), (0, -1, (1, 0), (0, 0))):
        ys, xs = np.nonzero(p & ~np.roll(p, (-dy, -dx), (0, 1)))
        for y, x in zip(ys.tolist(), xs.tolist()):
            nxt.setdefault((y + a[0], x + a[1]), []).append((y + b[0], x + b[1]))
    out = []
    while nxt:
        s = q = next(iter(nxt)); line = []
        while q in nxt:
            line.append(q); v = nxt[q]; t = v.pop()
            if not v:
                del nxt[q]
            q = t
            if q == s:
                break
        if len(line) > 24:
            a = np.array(line, float) - 1; k = 5
            a = sum(np.roll(a, i, 0) for i in range(-k, k + 1)) / (2 * k + 1)
            out.append(a[:, ::-1])
    return out


def dashes(line, on, off):
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([line, line[:1]]), axis=0).T))]
    n = max(3, round(L[-1] / (on + off))); step = L[-1] / n
    q = np.vstack([line, line[:1]])
    at = lambda t: (np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1]))
    return [(at(i * step), at(i * step + step * on / (on + off))) for i in range(n)]


def thread(im, segs, colour, w):
    """Short stitches: a small shadow, the thread, a light on it. segs in pixels of the big picture."""
    d = ImageDraw.Draw(im); w = w * S
    dark = tuple(int(v * .55) for v in rgb(colour)); light = tuple(int(min(255, v * 1.08 + 8)) for v in rgb(colour))
    def dash(a, b, q, dx, c):
        d.line((a[0] + dx, a[1] + dx, b[0] + dx, b[1] + dx), fill=c, width=max(1, round(q)))
        for z in (a, b):
            d.ellipse((z[0] + dx - q / 2, z[1] + dx - q / 2, z[0] + dx + q / 2, z[1] + dx + q / 2), fill=c)
    for a, b in segs:
        dash(a, b, w * 1.15, w * .4, dark); dash(a, b, w, 0, colour); dash(a, b, w * .35, -w * .15, light)


def felt(im, shape, colour, stitch=THREAD, inset=7, on=9, off=6, w=2.2, lift=1.0, shift=0):
    """One piece of felt. shape = polygons in page units, or a mask of the whole big picture."""
    if isinstance(shape, Image.Image):
        bb = shape.getbbox(); x0, y0, x1, y1 = bb[0] - 40, bb[1] - 40, bb[2] + 40, bb[3] + 40
        m = shape.crop((x0, y0, x1, y1))
    else:
        xs, ys = [a * S for p in shape for a, _ in p], [b * S for p in shape for _, b in p]
        x0, y0, x1, y1 = max(-60, int(min(xs)) - 40), max(-60, int(min(ys)) - 40), min(W * S + 60, int(max(xs)) + 40), min(H * S + 60, int(max(ys)) + 40)
        m = Image.new("L", (x1 - x0, y1 - y0)); q = ImageDraw.Draw(m)
        for p in shape:
            q.polygon([(a * S - x0, b * S - y0) for a, b in p], fill=255)
    w0, h0 = m.size
    t = texture(x0 + 100, y0 + 100, w0, h0, shift)
    soft = np.asarray(m.filter(ImageFilter.GaussianBlur(3)), float) / 255
    a = np.clip((soft - .5 + t * .09) * 3.2 + .5, 0, 1)                                   # a woolly edge
    sh = np.asarray(m.resize((w0 // 4 + 1, h0 // 4 + 1)).filter(ImageFilter.GaussianBlur(3.2 * lift)).resize((w0, h0)), float) / 255
    dy = round(8 * lift); sh = np.roll(sh, (dy, dy // 2), (0, 1)) * .5
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, W * S), min(y1, H * S)
    if X1 <= X0 or Y1 <= Y0:
        return
    cut = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    base = np.asarray(im.crop((X0, Y0, X1, Y1)), float) * (1 - sh[cut][..., None] * .75)
    wide = np.asarray(m.filter(ImageFilter.GaussianBlur(9)), float) / 255
    edge = np.clip((np.roll(wide, (-7, -5), (0, 1)) - np.roll(wide, (7, 5), (0, 1))), -1, 1)      # light from the upper left
    col = rgb(colour) * (1 + t[..., None] * .07) - edge[..., None] * 55 + t[..., None] * 4
    out = base * (1 - a[cut][..., None]) + np.clip(col, 0, 255)[cut] * a[cut][..., None]
    im.paste(Image.fromarray(out.clip(0, 255).astype("uint8")), (X0, Y0))
    if stitch:
        small = np.asarray(m.resize((w0 // S, h0 // S)), float) > 127
        for line in trace(distance_transform_edt(np.pad(small, 1))[1:-1, 1:-1] > inset):
            thread(im, [((p[0] * S + x0, p[1] * S + y0), (q[0] * S + x0, q[1] * S + y0)) for p, q in dashes(line, on, off)], stitch, w)


def seam(im, pts, colour=THREAD, on=9, off=6, w=2.2):
    """A row of stitches along an open line."""
    q = np.array(pts, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    at = lambda t: (np.interp(t, L, q[:, 0]) * S, np.interp(t, L, q[:, 1]) * S)
    thread(im, [(at(t), at(min(t + on, L[-1]))) for t in np.arange(0, L[-1] - on * .4, on + off)], colour, w)


def words(im, x, y, text, size, colour, stitch=THREAD, anchor="lm", fat=2.2, face=ROUND, width=None):
    """Letters cut from felt, with a seam inside when they are big enough."""
    f = font(face, size)
    while width and f.getlength(text) > width * S:
        size -= 1; f = font(face, size)
    m = Image.new("L", (W * S, H * S)); ImageDraw.Draw(m).text((x * S, y * S), text, font=f, fill=255, anchor=anchor, stroke_width=round(fat * S * size / 60))
    felt(im, m, colour, None, lift=.7)
    if stitch and size >= 40:                                             # a seam that follows the letters on the ground, like quilting
        small = np.asarray(m.resize((W, H)), float) > 127
        far = distance_transform_edt(~np.pad(small, 8))[8:-8, 8:-8]
        for line in trace(far < 6.5):
            if abs(np.sum(line[:, 0] * np.roll(line[:, 1], 1) - line[:, 1] * np.roll(line[:, 0], 1))) > 900:
                thread(im, [((p[0] * S, p[1] * S), (q[0] * S, q[1] * S)) for p, q in dashes(line, 6.5, 5.5)], stitch, 1.5)


def button(im, x, y, r, colour, holes=4):
    ring = lambda q, dx=0: (((x - q) * S + dx, (y - q) * S + dx, (x + q) * S + dx, (y + q) * S + dx))
    sh = Image.new("L", im.size); ImageDraw.Draw(sh).ellipse(ring(r + .5, 8), fill=130)
    im.paste("#1D1512", (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im); c = rgb(colour); tone = lambda k: tuple(int(max(0, min(255, v))) for v in c * k + (18 if k > 1 else 0))
    d.ellipse(ring(r), fill=tone(.72)); d.ellipse(ring(r * .95, -3), fill=tone(1.12)); d.ellipse(ring(r * .8), fill=tone(.82)); d.ellipse(ring(r * .76, 2), fill=tone(1))
    h = [(x + a * r * .25, y + b * r * .25) for a, b in ((-1, -1), (1, 1), (1, -1), (-1, 1))][:holes]
    for a, b in h:
        d.ellipse(((a - r * .1) * S, (b - r * .1) * S, (a + r * .1) * S, (b + r * .1) * S), fill=tone(.35))
    p = lambda q: (q[0] * S, q[1] * S)
    thread(im, [(p(h[i]), p(h[i + 1])) for i in range(0, holes, 2)], THREAD, max(1.4, r * .13))


# ---- shapes
def curve(pts, n=10, closed=True):
    p, out, k = np.array(pts, float), [], len(pts)
    at = (lambda i: p[i % k]) if closed else (lambda i: p[min(max(i, 0), k - 1)])
    for i in range(k if closed else k - 1):
        a, b, c, e = at(i - 1), at(i), at(i + 1), at(i + 2)
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)))
    return out + ([] if closed else [tuple(p[-1])])


def put(pts, x, y, s=1.0, deg=0, flip=False):
    c, z = math.cos(math.radians(deg)) * s, math.sin(math.radians(deg)) * s
    return [(x + (-a if flip else a) * c - b * z, y + (-a if flip else a) * z + b * c) for a, b in pts]


def rounded(x, y, w, h, r=24):
    out = []
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        out += [(cx + r * math.cos(math.radians(a + t)), cy + r * math.sin(math.radians(a + t))) for t in range(0, 91, 6)]
    return out


def loop(cx, cy, rx, ry, p=2.0, n=120):
    f = lambda v: math.copysign(abs(v) ** (2 / p), v)
    return [(cx + rx * f(math.cos(i * 2 * math.pi / n)), cy + ry * f(math.sin(i * 2 * math.pi / n))) for i in range(n)]


def strip(pts, widths):
    q = np.array(pts, float); g = np.gradient(q, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9
    v = np.c_[-g[:, 1], g[:, 0]] * (np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(widths)), widths) / 2)[:, None]
    return [tuple(z) for z in np.vstack([q + v, (q - v)[::-1]])]


def leaf(im, x, y, s, deg, colour, veins=THREAD):
    half = [(0, -1), (.2, -.86), (.17, -.7), (.4, -.62), (.33, -.42), (.52, -.3), (.42, -.1), (.52, .06), (.36, .22), (.38, .4), (.14, .46), (.05, .62)]           # an oak leaf
    felt(im, [put(curve(half + [(-a, b + .03) for a, b in half[::-1][:-1]], 5), x, y, s, deg)], colour, None)
    if veins:
        seam(im, put([(0, -.8), (.02, 0), (0, .85)], x, y, s, deg), veins, 6, 4.5, 1.7)
        for b in (-.45, -.12, .2):
            for k in (-1, 1):
                seam(im, put([(0, b + .12), (k * .28, b - .06)], x, y, s, deg), veins, 6, 4.5, 1.5)


def acorn(im, x, y, s, nut, cap, deg=0, stitch=THREAD, shift=0):
    """s = half the width of the cup."""
    felt(im, [put(curve([(-.86, -.1), (-.84, .4), (-.55, .92), (-.12, 1.22), (0, 1.42), (.12, 1.22), (.55, .92), (.84, .4), (.86, -.1), (0, -.3)], 8), x, y, s, deg)], nut, stitch if s > 60 else None, 7, shift=shift)
    felt(im, [put([(-.09, -.6), (-.14, -1.02), (.05, -1.06), (.1, -.6)], x, y, s, deg)], cap, None)
    felt(im, [put(curve([(-1, -.02), (-.92, -.42), (-.5, -.74), (0, -.82), (.5, -.74), (.92, -.42), (1, -.02), (.6, .1), (0, .14), (-.6, .1)], 8), x, y, s, deg)], cap, stitch, 4 if s < 60 else 8, 5 if s < 60 else 9, 4 if s < 60 else 6, 1.4 if s < 60 else 2.2, shift=shift + 3)


SQ = dict(
    ear=[(44, 10), (41, 0), (45, -7), (50, -15), (54, -5), (61, 2), (60, 13)],
    ear2=[(31, 10), (30, 0), (33, -5), (36, -12), (41, -4), (46, 2), (46, 10)],
    body=[(7, 33), (13, 21), (24, 9), (38, 3), (53, 5), (65, 14), (71, 29), (72, 44), (82, 60), (93, 80), (98, 104), (92, 126), (76, 138), (48, 139), (36, 130), (33, 108), (31, 88), (33, 70), (35, 58), (25, 54), (12, 48), (6, 41)],
    belly=[(39, 58), (48, 64), (50, 84), (48, 106), (50, 128), (40, 130), (36, 110), (34, 88), (35, 70)],
    haunch=[(56, 94), (74, 88), (90, 102), (90, 122), (78, 136), (58, 137), (48, 124), (48, 106)],
    foot=[(24, 134), (34, 126), (56, 128), (74, 134), (70, 142), (44, 143), (26, 142)],
    arm=[(46, 60), (56, 64), (55, 76), (42, 84), (26, 86), (18, 82), (20, 76), (34, 73)],
    cheek=[(9, 40), (20, 36), (33, 41), (34, 51), (23, 52), (12, 47)])


def squirrel(im, x, y, s, fur=CINN, dark=CHESTNUT, pale=CREAM, flip=False, nut=True, only=None):
    P = lambda k: [put(curve(SQ[k], 8), x, y, s, 0, flip)]
    q = min(1.0, s / 3)
    line = dict(inset=6 * q + 1, on=9 * q, off=6 * q, w=2.2 * q ** .5)
    felt(im, P("ear2"), dark, None); felt(im, P("ear"), dark, None)
    felt(im, P("body"), fur, THREAD, **line)
    felt(im, P("belly"), pale, None, lift=.5); felt(im, P("cheek"), pale, None, lift=.4)
    if not only:
        felt(im, P("haunch"), fur, THREAD, lift=.7, shift=5, **line); felt(im, P("foot"), dark, None, lift=.7)
        if nut:
            a = put([(15, 80)], x, y, s, 0, flip)[0]; acorn(im, *a, 11 * s, SAND, dark, -14 if not flip else 14, None)
    felt(im, P("arm"), dark, None if s < 2 else THREAD, 5 * q, 7 * q, 5 * q, 1.8 * q, .6)
    a = put([(34, 25)], x, y, s, 0, flip)[0]; button(im, *a, 4.6 * s, "#2B211D")
    a = put([(7, 36)], x, y, s, 0, flip)[0]; felt(im, [loop(*a, 3.4 * s, 2.8 * s)], DARK, None, lift=.3)


def nav(im, st, keys, active):
    import random
    r = random.Random(3)
    line = [(57 + 7 * math.sin(y / 37), y) for y in range(-10, 736, 6)]
    d = ImageDraw.Draw(im)
    for dx, c in ((4, "#241A15"), (0, "#F0DDB4"), (-2, "#FFF6DF")):
        d.line([(a * S + dx, b * S + dx) for a, b in line], fill=c, width=12 if c != "#FFF6DF" else 3)
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        acorn(im, x + w / 2, y - 3, 47 if on else 43, BERRY if on else (SAND if GROUND[active] != SAND else "#F6EAD0"), "#FFF1D2" if on else CHESTNUT, r.uniform(-3, 3), CHESTNUT if on else THREAD, len(k))


def scene(im, d, st, keys, active, title, data):
    g = GROUND.get(active, SAND)
    felt(im, [[(-30, -30), (W + 30, -30), (W + 30, H + 30), (-30, H + 30)]], g, None)
    if active == "friends":
        leaf(im, 1230, 62, 92, 40, BERRY); leaf(im, 1180, 640, 104, 100, "#5F6E30", None); leaf(im, 168, 640, 70, -120, CINN)
        cx, cy = 836, 352
        ring = [(cx + 352 * math.cos(math.radians(a)), cy + 284 * math.sin(math.radians(a))) for a in range(90, -186, -3)]
        path = curve([(350, 590), (420, 646), (540, 664), (690, 654), ring[0]], 10, False)[:-1] + ring
        felt(im, [strip(path, [40, 100, 108, 112, 118, 124, 126, 122, 112, 92, 60, 6])], CHESTNUT, THREAD, 9)
        felt(im, [strip(path[14:-10], [8, 22, 34, 40, 42, 42, 36, 24, 6])], CINN, None, lift=.5)
        felt(im, [loop(cx, cy, 312, 240, 2.7)], CREAM, CHESTNUT, 8)
        squirrel(im, 118, 262, 3.12)
        words(im, 132, 62, "Cinnamon", 62, BERRY); words(im, 134, 126, "comes", 62, CHESTNUT); words(im, 134, 194, "closer", 62, CHESTNUT)
    elif active == "park":
        words(im, 132, 54, "The park, dot by dot", 54, MUSTARD)
        for i, c in enumerate((CINN, GRAY, "#7A5A45")):
            leaf(im, 1120 + i * 52, 46, 44, 20 + i * 22, c)
        felt(im, [rounded(122, 96, 1140, 346, 34)], "#DDE0B0", MOSS, 8)
        felt(im, [loop(792, 298, 57, 70, 2.8)], "#8FB6BC", THREAD, 6, lift=.5); words(im, 792, 298, "Reservoir", 16, DEEP, None, "mm", .4)
        felt(im, [rounded(122, 460, 1140, 244, 26)], CREAM, CINN, 8)
    elif active == "doing":
        leaf(im, 1236, 52, 104, 30, MUSTARD); words(im, 862, 122, "47%", 120, CREAM); leaf(im, 860, 660, 90, -70, MOSS)
        felt(im, [rounded(850, 306, 412, 398, 30)], CREAM, MOSS, 9)
        felt(im, [curve([(156, 170), (150, 420), (206, 600), (330, 690), (480, 716), (630, 690), (754, 600), (810, 420), (804, 170), (480, 120)], 14)], "#F0D7A4", CHESTNUT, 9)
        cap = [(130, 158), (146, 70), (250, 14), (480, -8), (710, 14), (814, 70), (830, 158), (700, 178), (480, 184), (260, 178)]
        felt(im, [curve(cap, 14)], CHESTNUT, THREAD, 9)
        words(im, 480, 92, "Lunch comes first", 58, MUSTARD, THREAD, "mm")
    elif active == "shy":
        words(im, 132, 60, "The north runs away", 60, MUSTARD)
        squirrel(im, 866, 34, 2.3, GRAY, "#5F636C", CREAM, only=True)
        felt(im, [curve([(1040, 300), (1090, 250), (1128, 180), (1120, 96), (1158, 40), (1220, 60), (1236, 140), (1210, 230), (1160, 300)], 10)], GRAY, THREAD, 9)
        leaf(im, 790, 100, 80, 60, MUSTARD)
        felt(im, [[(126, 210), (836, 210), (836, 560), (790, 640), (481, 702), (172, 640), (126, 560)]], CREAM, BERRY, 10)
        felt(im, [rounded(118, 172, 726, 56, 10)], BERRY, THREAD, 7); button(im, 481, 200, 19, MUSTARD)
        felt(im, [rounded(860, 262, 396, 440, 30)], CREAM, MUSTARD, 9)
    elif active == "notes":
        felt(im, [[(150, 740), (172, 560), (176, 300), (168, -20), (404, -20), (398, 300), (410, 560), (450, 740)]], CHESTNUT, None)
        for a, b in ((186, 1), (206, -1), (374, 1), (390, -1)):
            seam(im, [(a + 5 * math.sin(y / 60 + b), y) for y in range(-10, 740, 6)], CINN, 16, 9, 2.4)
        felt(im, [rounded(452, 100, 800, 372, 24)], CREAM, BERRY, 8)
        felt(im, [rounded(452, 486, 800, 218, 24)], CREAM, CHESTNUT, 8)
        words(im, 456, 50, "Notes from the field", 54, MUSTARD)
        squirrel(im, 196, 330, 2.0, CINN, "#5C2C16", CREAM)
        leaf(im, 360, 40, 84, 200, MUSTARD); leaf(im, 180, 120, 70, 120, BERRY)
    else:
        felt(im, [rounded(122, 92, 1140, 612, 30)], CREAM, CHESTNUT, 9)
        leaf(im, 1200, 44, 74, 60, BERRY); leaf(im, 1110, 40, 60, -40, MOSS)
        words(im, 136, 48, "Every squirrel" if active == "details" else "About the count", 52, BERRY)
    nav(im, st, keys, active)
