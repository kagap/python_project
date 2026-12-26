"""A collage of torn packaging: corrugated cardboard, bin bag, foil, net bags, jar lids and a pizza box with printed handling signs and stencil letters; the pages are bottle caps."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, write

INK, RED, NAVY, BLUE, GREEN, YELLOW, CREAM, KRAFT = "#22160C", "#C62F1D", "#143C86", "#2C7FC4", "#1D6B45", "#F4B51E", "#FFF6E0", "#D3A369"
CAPS = [[958, 14], [1036, 20], [1115, 12], [1194, 21], [994, 88], [1074, 94], [1154, 87]]          # upper left corner of the seven caps, thrown into the corner
STYLE = dict(tab_boxes=[[x, y + 23, 74, 28] for x, y in CAPS], tab_size=10, body=[60, 176, 1160, 510], font="DIN", NAVY=INK, TEAL=GREEN, ACCENT=RED, INK=INK, MUTED="#3D2A18", BG="#DDB27C", CARD=CREAM, EDGE="#A87B47",
             nav_text="#FFFFFF", nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="INK", flat=True,
             heat=(CREAM, "#F6C56B", "#C62F1D"), heat_text="ink", donut_bottom=True, series=[NAVY, RED, GREEN, YELLOW, BLUE, "#6D3B7A", "#E8743B", "#5C6B73"])
STEN = "STENCIL.TTF,impact.ttf"
CAPCOL = ["#C62F1D", "#143C86", "#1D6B45", "#7A3B86", "#B4501A", "#2A2A2A", "#0E6E78"]
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def noise(seed, cells, w=W, h=H):
    """Soft noise from 0 to 1."""
    a = np.random.default_rng(seed).random((max(2, round(cells * h / w)) + 1, cells + 1)) * 255
    return np.asarray(Image.fromarray(a.astype("uint8")).resize((w, h), Image.BICUBIC), dtype="float32") / 255


def big(a):
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC)


@lru_cache(None)
def kraft(col=KRAFT, seed=1, flute=3.0, grain=5):
    """Cardboard: a base colour, the shadow of the flutes, stains and short fibres."""
    y = np.arange(H)[:, None]
    g = np.random.default_rng(seed)
    k = (noise(seed, 9) - .5) * 14 + (noise(seed + 1, 160) - .5) * 8 + np.sin(y * 2 * math.pi / 9) * flute + g.normal(0, grain, (H, W))
    im = big(np.array(rgb(col), "float32")[None, None] + k[..., None])
    d, r = ImageDraw.Draw(im), random.Random(seed)
    dark, light = (tuple(max(0, min(255, round(c * f))) for c in rgb(col)) for f in (.82, 1.12))
    for _ in range(900):
        x, y, a, n = r.random() * W * S, r.random() * H * S, r.random() * 3.1, r.uniform(8, 26)
        d.line((x, y, x + n * math.cos(a), y + n * math.sin(a)), fill=r.choice((dark, light)), width=2)
    return im


@lru_cache(None)
def flutes(col="#C08E55"):
    """The open inside of corrugated cardboard."""
    y = np.arange(H)[:, None] + (noise(5, 12) - .5) * 5
    k = np.sin(y * 2 * math.pi / 9) * 34 + np.random.default_rng(6).normal(0, 6, (H, W))
    return big(np.array(rgb(col), "float32")[None, None] + k[..., None])


@lru_cache(None)
def crumple(kind):
    """Foil or bin bag: many flat facets, each with its own slope to the light."""
    g = np.random.default_rng(12 if kind == "foil" else 31)
    yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    out = np.zeros((H, W), "float32")
    for n, share in ((70, .5), (420, .5)):
        px, py, sl, a, b = g.random(n) * W, g.random(n) * H, g.normal(0, 1, n), g.normal(0, 1, n), g.normal(0, 1, n)
        wx, wy = xx + (noise(n, 14) - .5) * 60, yy + (noise(n + 1, 14) - .5) * 60
        best, idx = np.full((H, W), 1e9, "float32"), np.zeros((H, W), int)
        for i in range(n):
            q = (wx - px[i]) ** 2 + ((wy - py[i]) * (1.5 if i % 2 else .7)) ** 2
            m = q < best
            best[m], idx[m] = q[m], i
        out += share * (sl[idx] + (a[idx] * (wx - px[idx]) + b[idx] * (wy - py[idx])) / 45)
    if kind == "foil":
        return big((np.array([196, 203, 210], "float32") + (out * 21)[..., None])).filter(ImageFilter.GaussianBlur(1.2))
    shine = np.clip(out - 1.0, 0, 3) ** 1.4 * 44
    return big(np.array([25, 27, 32], "float32") + (out * 7 + shine)[..., None]).filter(ImageFilter.GaussianBlur(3))


@lru_cache(None)
def gingham():
    a = np.full((H, W, 3), 250, "float32")
    c, q = np.array(rgb("#2F8F5B"), "float32"), 40
    y, x = (np.arange(H) // q % 2)[:, None], (np.arange(W) // q % 2)[None, :]
    t = ((y + x) * .43)[..., None]
    weave = ((np.arange(H)[:, None] + np.arange(W)[None, :]) % 4 < 2)[..., None] * 5
    return big(a * (1 - t) + c * t - weave)


def ragged(pts, amp, seed, step=9):
    """The outline of a sheet; amp is one number or one for each edge (0 = a clean cut)."""
    r, out, n = random.Random(seed), [], len(pts)
    amps = [amp] * n if isinstance(amp, (int, float)) else amp
    for i, (x, y) in enumerate(pts):
        X, Y = pts[(i + 1) % n]
        L = math.hypot(X - x, Y - y) or 1
        k, o = max(1, int(L / step)) if amps[i] else 1, 0
        for j in range(k):
            o = o * .6 + r.uniform(-1, 1) * amps[i] if j else 0
            out.append((x + (X - x) * j / k - (Y - y) / L * o, y + (Y - y) * j / k + (X - x) / L * o))
    return out


def sheet(im, pts, tex, amp=0, seed=1, shadow=130, under=None, lip=7):
    """Lay a sheet on the page with a shadow; under = the picture that shows along the torn edges."""
    top = ragged(pts, amp, seed)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in top], fill=255)
    low = m
    if under is not None:
        cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
        amps = [amp] * len(pts) if isinstance(amp, (int, float)) else amp
        wide = []
        for i, (x, y) in enumerate(pts):          # only the torn edges move out
            p, q = pts[i - 1], pts[(i + 1) % len(pts)]
            dx = dy = 0
            for (a, b), (e, f), on in ((p, (x, y), amps[i - 1]), ((x, y), q, amps[i])):
                if on:
                    L = math.hypot(e - a, f - b) or 1
                    nx, ny = (f - b) / L, -(e - a) / L
                    s = 1 if nx * ((a + e) / 2 - cx) + ny * ((b + f) / 2 - cy) > 0 else -1
                    dx, dy = dx + nx * s * lip, dy + ny * s * lip
            wide.append((x + dx, y + dy))
        low = Image.new("L", im.size, 0)
        ImageDraw.Draw(low).polygon([(x * S, y * S) for x, y in ragged(wide, amp, seed + 50)], fill=255)
        low = ImageChops.lighter(low, m)
    if shadow:
        s = low.resize((W, H)).filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * shadow // 255)
        im.paste((18, 10, 4), (0, 0), ImageChops.offset(s, 5, 9).resize(im.size))
    if under is not None:
        im.paste(under, (0, 0), low)
    im.paste(tex, (0, 0), m)


def crease(d, x0, y0, x1, y1):
    d.line((x0 * S, y0 * S, x1 * S, y1 * S), fill="#A87843", width=5)
    d.line((x0 * S + 4, y0 * S + 4, x1 * S + 4, y1 * S + 4), fill="#EBC695", width=4)


def sten(im, x, y, text, size, col, width=999, anchor="ls", seed=2, wear=True):
    """Stencil letters with a little worn paint; returns the right end."""
    d = ImageDraw.Draw(im)
    f = fit(d, text, STEN, size, width)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).text((x * S, y * S), text, font=f, fill=255, anchor=anchor)
    if wear:
        m = ImageChops.multiply(m, big(255 * np.clip((noise(seed, 260) - .10) * 9, .35, 1)))
    im.paste(rgb(col), (0, 0), m)
    return x + d.textlength(text, font=f) / S


def tape(im, x, y, w, h, turn=0, col=(226, 196, 140), a=175):
    t = Image.new("L", (round(w * S), round(h * S)), 0)
    r = random.Random(round(x + y))
    pts = [(0, i * h * S / 8) if i % 2 else (r.uniform(8, 16), i * h * S / 8) for i in range(9)] + [(w * S, h * S - i * h * S / 8) if i % 2 else (w * S - r.uniform(8, 16), h * S - i * h * S / 8) for i in range(9)]
    ImageDraw.Draw(t).polygon(pts, fill=a)
    t = t.rotate(turn, Image.BICUBIC, expand=True)
    im.paste(col, (round(x * S), round(y * S)), t)


def sign(d, kind, x, y, q, col=INK):
    """Handling signs of cardboard boxes, printed in a square of side q."""
    P = lambda *z: [((x + a * q) * S, (y + b * q) * S) for a, b in z]
    d.rounded_rectangle((x * S, y * S, (x + q) * S, (y + q) * S), radius=round(q * .08 * S), outline=col, width=round(q * .045 * S))
    L = round(q * .06 * S)
    if kind == "up":
        for c in (.32, .68):
            d.polygon(P((c, .14), (c + .15, .38), (c + .055, .38), (c + .055, .72), (c - .055, .72), (c - .055, .38), (c - .15, .38)), fill=col)
        d.line(P((.14, .84), (.86, .84)), fill=col, width=L)
    elif kind == "glass":
        d.polygon(P((.30, .13), (.70, .13), (.66, .42), (.55, .54), (.55, .76), (.70, .86), (.30, .86), (.45, .76), (.45, .54), (.34, .42)), fill=col)
    elif kind == "rain":
        d.pieslice(P((.16, .28), (.84, .96)), 180, 360, fill=col)
        d.line(P((.5, .6), (.5, .84)), fill=col, width=L)
        d.arc(P((.36, .74), (.5, .90)), 0, 180, fill=col, width=L)
        for c in (.28, .5, .72):
            d.line(P((c, .10), (c - .04, .21)), fill=col, width=L)
    elif kind == "stack":
        for a, b in ((.32, .60), (.32, .36), (.32, .12)):
            d.rectangle(P((a, b), (a + .36, b + .21)), outline=col, width=L)
        d.line(P((.14, .87), (.86, .87)), fill=col, width=L)
    elif kind == "heart":
        d.polygon(P((.5, .82), (.17, .46), (.17, .30), (.30, .20), (.42, .22), (.5, .33), (.58, .22), (.70, .20), (.83, .30), (.83, .46)), fill=col)


def cap(im, cx, cy, r, col, on=False, turn=0.0, inside=False):
    """A bottle cap from above, or from below with its liner."""
    s = Image.new("L", (W, H), 0)
    ImageDraw.Draw(s).ellipse((cx - r + 2, cy - r + 5, cx + r + 4, cy + r + 7), fill=150)
    im.paste((10, 6, 2), (0, 0), s.filter(ImageFilter.GaussianBlur(4)).resize(im.size))
    d, c = ImageDraw.Draw(im), rgb(col)
    mix = lambda t, to: tuple(round(a + (b - a) * t) for a, b in zip(c, to))
    pts = lambda k: [((cx + (r - k + 2.3 * math.cos(21 * a)) * math.cos(a + turn)) * S, (cy + (r - k + 2.3 * math.cos(21 * a)) * math.sin(a + turn)) * S) for a in (i * math.tau / 420 for i in range(420))]
    d.polygon(pts(0), fill=mix(.45, (0, 0, 0)))
    d.polygon(pts(1.6), fill=mix(.12, (255, 255, 255)))
    for i in range(21):
        a = i * math.tau / 21 + turn
        lit = .5 + .5 * math.cos(a + 2.3)
        d.line([((cx + k * math.cos(a)) * S, (cy + k * math.sin(a)) * S) for k in (r * .86, r - 1)], fill=mix(.55 * lit, (255, 255, 255)), width=5)
    oval(d, cx, cy, r * .87, mix(.28, (0, 0, 0)))
    oval(d, cx, cy + .7, r * .85, mix(.05, (0, 0, 0)))
    d.arc(((cx - r * .8) * S, (cy - r * .8) * S, (cx + r * .8) * S, (cy + r * .8) * S), 200, 262, fill=mix(.6, (255, 255, 255)), width=6)
    if inside:
        oval(d, cx, cy, r * .72, "#D9DEE0")
        oval(d, cx, cy, r * .62, "#EEF1F1")
    if on:
        d.ellipse(((cx - r * .78) * S, (cy - r * .78) * S, (cx + r * .78) * S, (cy + r * .78) * S), outline=INK, width=4)


def lid(im, cx, cy, r, a="#C62F1D", b="#FFF6E0"):
    """The lid of a jam jar with a checked print."""
    s = Image.new("L", (W, H), 0)
    ImageDraw.Draw(s).ellipse((cx - r + 4, cy - r + 8, cx + r + 6, cy + r + 10), fill=150)
    im.paste((10, 6, 2), (0, 0), s.filter(ImageFilter.GaussianBlur(6)).resize(im.size))
    d = ImageDraw.Draw(im)
    oval(d, cx, cy, r, "#8C7234")
    for i in range(90):
        q = i * math.tau / 90
        d.line([((cx + k * math.cos(q)) * S, (cy + k * math.sin(q)) * S) for k in (r * .9, r)], fill="#F0DC9A" if i % 2 else "#A98B45", width=5)
    m, t = Image.new("L", im.size, 0), Image.new("RGB", im.size, b)
    oval(ImageDraw.Draw(m), cx, cy, r * .9, 255)
    e, q = ImageDraw.Draw(t), r / 5
    mid = tuple(round((x + y) / 2) for x, y in zip(rgb(a), rgb(b)))
    for i in range(-6, 7):
        for j in range(-6, 7):
            k = i % 2 + j % 2
            if k:
                box(e, cx + i * q, cy + j * q, q, q, a if k == 2 else mid)
    im.paste(t, (0, 0), m)
    d.arc(((cx - r * .84) * S, (cy - r * .84) * S, (cx + r * .84) * S, (cy + r * .84) * S), 195, 260, fill="#FFFFFF", width=9)


def net(im, pts, col, cell=17, seed=3, line=5):
    """A net bag for fruit, stretched over the shape pts."""
    m, lay = Image.new("L", im.size, 0), Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in ragged(pts, 5, seed, 22)], fill=255)
    d = ImageDraw.Draw(lay)
    x0, x1, y0, y1 = min(x for x, _ in pts), max(x for x, _ in pts), min(y for _, y in pts), max(y for _, y in pts)
    w = lambda x, y: ((x + 9 * math.sin(y / 47 + seed) + 5 * math.sin(x / 31)) * S, (y + 9 * math.sin(x / 53) + 5 * math.sin(y / 37 + seed)) * S)
    n = int(((x1 - x0) + (y1 - y0)) / cell) + 4
    for i in range(-n, n):
        for s in (1, -1):
            c = i * cell
            d.line([w(x0 + t, (y0 + c + t * 1.3) if s == 1 else (y1 - c - t * 1.3)) for t in range(0, int(x1 - x0) + 9, 8)], fill=255, width=line)
    a = ImageChops.multiply(m, lay)
    im.paste((20, 10, 6), (0, 0), ImageChops.offset(a, 9, 15).point(lambda v: v * 80 // 255))
    im.paste(rgb(col), (0, 0), a)


def scraps(im, seed, places):
    """Small torn pieces of printed paper in the empty corners: (x, y, size, colour)."""
    r = random.Random(seed)
    for i, (x, y, q, c) in enumerate(places):
        n, t = 5, r.random() * 6
        pts = [(x + q * r.uniform(.6, 1) * math.cos(t + k * math.tau / n), y + q * r.uniform(.6, 1) * math.sin(t + k * math.tau / n)) for k in range(n)]
        sheet(im, pts, kraft(c, 20 + i, 0, 3), 2, seed + i, 120, kraft("#F6EEDD", 40, 0, 3), 3)


def caps(im, st, keys, active):
    for i, ((x, y), k) in enumerate(zip(CAPS, keys)):
        on = k == active
        cap(im, x + 37, y + 37, 41 if on else 37, YELLOW if on else CAPCOL[i], on, i * .4)


def scene(im, d, st, keys, active, title, data):
    if active == "overview":
        im.paste(kraft("#EF7F9B", 2, 0, 3), (0, 0))
        net(im, [(660, 470), (860, 420), (1290, 560), (1290, 740), (640, 740)], "#F7E04B", 19, 4, 6)
        scraps(im, 7, [(700, 36, 60, "#2C7FC4"), (1262, 236, 52, "#F4B51E"), (706, 676, 58, "#1D6B45")])
        sheet(im, [(-20, -20), (664, -20), (664, 18), (708, 46), (708, 300), (664, 326), (664, 596), (560, 740), (-20, 740)], kraft(), [0, 0, 0, 0, 0, 0, 7, 7, 0, 0], 3, 160, flutes(), 13)
        d = ImageDraw.Draw(im)
        crease(d, 664, 18, 664, 326), crease(d, 40, -10, 40, 730)
        for i, s in enumerate(("up", "glass", "rain")):
            sign(d, s, 60 + i * 54, 36, 46)
        write(d, 236, 59, "WHO RECYCLES?", fit(d, "WHO RECYCLES?", STEN, 58, 412), INK)
        sheet(im, [(748, 408), (1258, 396), (1262, 706), (742, 712)], kraft(CREAM, 9, 0, 2), [5, 0, 5, 0], 8, 140, kraft("#C9A06B", 3, 0, 4), 4)
        tape(im, 950, 384, 110, 28, 3)
        sten(im, 728, 304, "49%", 158, INK, 330)
        d = ImageDraw.Draw(im)
        for i, (t, c) in enumerate((("COMES BACK.", INK), ("HALF DOES NOT.", CREAM))):
            write(d, 732, 330 + i * 31, t, fit(d, t, STEN, 31, 300), c, "lm")
    elif active == "treatment":
        im.paste(crumple("bag"), (0, 0))
        scraps(im, 3, [(1262, 706, 46, "#EF7F9B"), (16, 206, 40, "#F4B51E")])
        sheet(im, [(24, 214), (430, 206), (912, 216), (906, 706), (440, 700), (18, 710)], kraft(), [7, 7, 6, 0, 0, 6], 5, 0, flutes(), 9)
        sheet(im, [(940, 204), (1262, 212), (1256, 700), (934, 706)], kraft("#F3E3C3", 9, 0, 3), [5, 0, 5, 0], 12, 0, kraft("#C9A06B", 3, 0, 4), 4)
        tape(im, 1040, 192, 120, 28, -3)
        x = sten(im, 34, 122, "286", 128, "#8B9299", 300)
        d = ImageDraw.Draw(im)
        d.polygon([(a * S, b * S) for a, b in ((x + 16, 66), (x + 62, 66), (x + 62, 46), (x + 96, 78), (x + 62, 110), (x + 62, 90), (x + 16, 90))], fill=YELLOW)
        x = sten(im, x + 112, 122, "106", 128, CREAM, 300)
        sten(im, x + 12, 122, "KG", 44, CREAM, 90)
        write(d, 36, 160, "BURIED FOR EACH PERSON IN THE EU, 1995 AND 2024", fit(d, "BURIED FOR EACH PERSON IN THE EU, 1995 AND 2024", STEN, 25, 850), CREAM)
    elif active == "recycling":
        im.paste(kraft("#F4B51E", 2, 0, 3), (0, 0))
        net(im, [(-20, -20), (380, -20), (330, 230), (200, 330), (-20, 380)], "#C62F1D", 21, 2, 6)
        sheet(im, [(446, 26), (930, 20), (936, 306), (440, 300)], kraft(CREAM, 9, 0, 2), [0, 5, 0, 5], 4, 140, kraft("#C9A06B", 3, 0, 4), 4)
        tape(im, 640, 6, 110, 28, 2)
        sheet(im, [(22, 372), (60, 334), (560, 326), (1220, 332), (1258, 368), (1262, 712), (640, 704), (18, 712)], kraft(), [0, 6, 6, 0, 0, 7, 7, 0], 6, 150, flutes(), 10)
        d = ImageDraw.Draw(im)
        cap(im, 1236, 304, 26, "#2C7FC4", turn=.3, inside=True)
        sheet(im, [(30, 30), (408, 24), (414, 304), (36, 312)], kraft("#1D6B45", 6, 0, 3), [5, 0, 5, 0], 9, 140, kraft("#F6EEDD", 40, 0, 3), 5)
        sten(im, 54, 88, "FROM 2%", 52, CREAM, 330)
        sten(im, 50, 216, "53%", 150, YELLOW, 340)
        d = ImageDraw.Draw(im)
        for i, t in enumerate(("LITHUANIA'S RECYCLING RATE", "IN 20 YEARS, 2004 TO 2024")):
            write(d, 54, 248 + i * 26, t, fit(d, t, STEN, 22, 334), CREAM)
    elif active == "packaging":
        im.paste(crumple("foil"), (0, 0))
        lid(im, 402, 662, 78)
        x = [(470, 236), (560, 232), (586, 196), (704, 196), (730, 234), (1240, 228), (1262, 260), (1258, 706), (474, 712)]
        sheet(im, x, kraft(CREAM, 9, 0, 2), [0, 0, 0, 0, 5, 0, 0, 5, 0], 4, 150, kraft("#C9A06B", 3, 0, 4), 5)
        d = ImageDraw.Draw(im)
        for i, s in enumerate(("rain", "stack")):
            sign(d, s, 608 + i * 40, 202, 33, NAVY)
        sheet(im, [(22, 262), (436, 268), (440, 566), (18, 560)], kraft("#A9CBE6", 6, 0, 3), [6, 0, 6, 0], 5, 140, kraft("#F6EEDD", 40, 0, 3), 5)
        tape(im, 160, 248, 110, 28, -2)
        x = sten(im, 26, 150, "181", 168, RED, 360, wear=False)
        sten(im, x + 14, 150, "KG", 60, INK, 100, wear=False)
        write(d, 30, 184, "OF WRAPPING FOR EACH PERSON IN THE EU, 2024", fit(d, "OF WRAPPING FOR EACH PERSON IN THE EU, 2024", STEN, 27, 860), INK)
    elif active == "food":
        im.paste(gingham(), (0, 0))
        sheet(im, [(-20, 60), (640, 60), (640, 740), (-20, 740)], kraft(), 0, 5, 150)
        sheet(im, [(-20, -20), (628, -20), (640, 60), (-20, 60)], kraft("#C6955B", 6), 0, 5, 0)
        d = ImageDraw.Draw(im)
        crease(d, -10, 60, 640, 60)
        r = random.Random(5)
        stain = Image.new("L", (W, H), 0)
        e = ImageDraw.Draw(stain)
        for _ in range(16):
            x, y, q = r.uniform(0, 630), r.uniform(80, 710), r.uniform(8, 30)
            e.ellipse((x, y, x + q, y + q * r.uniform(.7, 1.2)), fill=70)
        im.paste((130, 80, 30), (0, 0), stain.filter(ImageFilter.GaussianBlur(2)).resize(im.size))
        d = ImageDraw.Draw(im)
        cx, cy = 320, 396
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse((cx - 296, cy - 290, cx + 304, cy + 312), fill=150)
        im.paste((40, 20, 5), (0, 0), m.filter(ImageFilter.GaussianBlur(9)).resize(im.size))
        crust = lambda k, c: d.polygon([((cx + (k + 2.5 * math.sin(a * 9) + 1.5 * math.sin(a * 23 + 1)) * math.cos(a)) * S, (cy + (k + 2.5 * math.sin(a * 9) + 1.5 * math.sin(a * 23 + 1)) * math.sin(a)) * S) for a in (i * math.tau / 720 for i in range(720))], fill=c)
        crust(296, "#B9702B"), crust(290, "#DC9A48"), crust(276, "#E9B766"), crust(264, "#FBE7AE")
        for _ in range(60):
            a, q = r.random() * math.tau, r.uniform(272, 288)
            oval(d, cx + q * math.cos(a), cy + q * math.sin(a), r.uniform(1.5, 5), r.choice(("#C27C34", "#CB8740")))
        write(d, cx, cy - 34, "THE EU BINS", font(STEN, 25), INK, "mm")
        write(d, cx, cy + 36, "KG EACH", font(STEN, 25), INK, "mm")
        write(d, 22, 30, "THE FOOD WE BIN", fit(d, "THE FOOD WE BIN", STEN, 46, 590), INK)
        sheet(im, [(662, 16), (930, 12), (936, 158), (666, 164)], kraft(CREAM, 9, 0, 2), [4, 0, 4, 0], 4, 140, kraft("#C9A06B", 3, 0, 4), 4)
        x = sten(im, 680, 84, "129", 78, RED, 180, wear=False)
        sten(im, x + 8, 84, "KG", 36, INK, 80, wear=False)
        z = [(676 + i * 9.05, 184 + (8 if i % 2 else 0)) for i in range(65)]
        sheet(im, z + [(1256, 712), (676, 712)], kraft("#F3E3C3", 9, 0, 3), 0, 5, 150)
    else:
        im.paste(kraft(), (0, 0))
        d = ImageDraw.Draw(im)
        crease(d, 0, 158, W, 158), crease(d, 30, 0, 30, H)
        x, y, w, h = st["body"]
        sheet(im, [(x - 16, y - 10), (x + w + 16, y - 6), (x + w + 14, y + h + 16), (x - 14, y + h + 12)], kraft("#FFFAEC", 9, 0, 2), [4, 0, 4, 0], 4, 130, kraft("#C9A06B", 3, 0, 4), 4)
        d = ImageDraw.Draw(im)
        for i, s in enumerate(("up", "glass", "rain", "stack", "heart")):
            sign(d, s, 590 + i * 66, 50, 56)
        sten(im, 52, 112, "THE CONTENTS" if active == "details" else "THIS WAY UP", 66, RED if active == "about" else INK, 510)
    caps(im, st, keys, active)
