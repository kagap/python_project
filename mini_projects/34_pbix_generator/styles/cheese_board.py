"""A cheese board seen from above: slate, marble, oak and linen in soft window light, wheels cut by the numbers, figs, grapes and a knife that throw real shadows, chalk on the slate; the pages are paper flags on sticks in cubes of cheese."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, fit, font

CHALK, BROWN, RED, AMBER = "#F4F0E4", "#3A2210", "#B3261E", "#F2B233"
FLAGS = [[1172, 118 + i * 74, 96, 34] for i in range(7)]
STYLE = dict(tab_boxes=FLAGS, tab_size=12, body=[52, 118, 1046, 562], font="Trebuchet MS", NAVY=BROWN, TEAL="#1F6F78", ACCENT=RED, INK=BROWN, MUTED="#6B4E35", BG="#2C3237", CARD="#FBF5E6", EDGE="#D9C9A5",
             nav_text=BROWN, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#5C8FA8", "#FBF1D6", "#EE9A2E"), heat_text="ink", donut_bottom=True, series=["#A35A12", "#F2B233", "#F6E7B8", "#7FB3C8", "#C8553D", "#9DB46A", "#D98BA0", "#C9C2B4"])
HAND, SMALL, FAT = "MISTRAL.TTF,segoescb.ttf", "segoeprb.ttf,segoepr.ttf", "COOPBL.TTF,ROCKEB.TTF,georgiab.ttf"


def blur(a, r):
    """Three box blurs, close to a gaussian; r in pixels."""
    r = max(1, int(r)); n = 2 * r + 1
    for _ in range(3):
        for ax in (0, 1):
            p = [(0, 0)] * a.ndim; p[ax] = (r + 1, r)
            c = np.cumsum(np.pad(a, p, mode="edge"), axis=ax, dtype="float64")
            a = ((c[n:] - c[:-n]) if ax == 0 else (c[:, n:] - c[:, :-n])) / n
    return a.astype("float32")


def noise(h, w, cell, seed, stretch=(1, 1)):
    """Smooth noise from -0.5 to 0.5; cell = size of a grain on the page."""
    g = np.random.default_rng(seed).random((max(2, int(h / S / cell / stretch[0]) + 2), max(2, int(w / S / cell / stretch[1]) + 2))).astype("float32")
    return np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)) - .5


def fbm(h, w, cell, seed, n=4, stretch=(1, 1)):
    return sum(noise(h, w, max(cell / 2 ** i, .4), seed + i, stretch) / 1.7 ** i for i in range(n))


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], "float32")


def light(h, k):
    gy, gx = np.gradient(h)
    return np.clip(1 + k * (gx + gy), .35, 1.7)[..., None]


def lay(im, x, y, w, h, shape, paint, thick=8, rim=3, k=5, holes=(), rough=0):
    """Put a thing on the table: shape(draw, p) draws its outline, paint(h, w) gives its colours; the light comes from the top left."""
    m = 30 + thick * 3; x0, y0, x1, y1 = max(0, int(x - m)), max(0, int(y - m)), min(W, int(x + w + m)), min(H, int(y + h + m)); hh, ww = (y1 - y0) * S, (x1 - x0) * S
    mk = Image.new("L", (ww, hh)); p = lambda a, b: ((a - x0) * S, (b - y0) * S); shape(ImageDraw.Draw(mk), p); a = np.asarray(mk, "float32") / 255
    base = np.asarray(im.crop((x0 * S, y0 * S, x1 * S, y1 * S)), "float32")
    for d, b, v in ((thick * .35, max(1.5, thick * .3), .48), (thick * 1.1, thick * .9, .42)):                     # a tight shadow and a soft one
        s = blur(a, b * S / 2); o = int(d * S); s = np.pad(s, ((o, 0), (o, 0)))[:hh, :ww]; base = base * (1 - v * s[..., None])
    top = np.pad(blur(a, rim * S), ((0, 0), (0, 0))) * rim * 2.2; hole = np.zeros((hh, ww), "float32")
    if holes:
        hm = Image.new("L", (ww, hh)); q = ImageDraw.Draw(hm)
        for cx, cy, r in holes:
            u, v = p(cx, cy); q.ellipse((u - r * S, v - r * S * .93, u + r * S, v + r * S * .93), fill=255)
        hole = blur(np.asarray(hm, "float32") / 255, 1.2 * S)
        top -= hole * 5
    if rough:
        top += rough * fbm(hh, ww, 5, 77, 3)
    col = paint(hh, ww) * light(top, k / S) * (1 - .30 * hole[..., None])
    if holes:                                                                                                    # inside a hole the upper edge throws a shadow
        o = 3 * S; sh = np.clip(hole - np.pad(blur(hole, 2 * S), ((o, 0), (o, 0)))[:hh, :ww], 0, 1); col *= 1 - .45 * sh[..., None]
    out = base * (1 - a[..., None]) + np.clip(col, 0, 255) * a[..., None]
    im.paste(Image.fromarray(np.clip(out, 0, 255).astype("uint8")), (x0 * S, y0 * S))


def cheese(c, grain=.05, cell=7, seed=3, specks=0):
    def f(h, w):
        t = 1 + fbm(h, w, cell * 6, seed, 3) * .07 + fbm(h, w, cell / 4, seed + 9, 3) * grain * 2
        px = rgb(c) * t[..., None]
        if specks:
            s = np.clip((noise(h, w, 1.6, seed + 20) - .27) * 9, 0, 1) * specks; px = px * (1 - s[..., None]) + 252 * s[..., None]
        return px
    return f


def disc(cx, cy, r, wob=0, seed=0):
    def f(d, p):
        g = np.random.default_rng(seed).random(4) * 6.3
        d.polygon([p(cx + (r + wob * (math.sin(3 * t + g[0]) + .6 * math.sin(7 * t + g[1]))) * math.cos(t), cy + (r + wob * (math.sin(3 * t + g[0]) + .6 * math.sin(7 * t + g[1]))) * math.sin(t)) for t in (i * math.tau / 240 for i in range(240))], fill=255)
    return f


def slab(x, y, w, h, r=6, chip=0, seed=1):
    """A rectangle; chip = how rough the broken edge of the stone is."""
    def f(d, p):
        if not chip:
            d.rounded_rectangle((*p(x, y), *p(x + w, y + h)), radius=r * S, fill=255); return
        g = np.random.default_rng(seed); pts = []
        for (a, b), (c, e) in zip(((x, y), (x + w, y), (x + w, y + h), (x, y + h)), ((x + w, y), (x + w, y + h), (x, y + h), (x, y))):
            n = int(math.hypot(c - a, e - b) / 5); off = np.convolve(g.random(n + 8) - .5, np.ones(5) / 5, "same") * chip * 2.4 + (g.random(n + 8) - .5) * chip * .5
            for i in range(n):
                t = i / n; pts.append(p(a + (c - a) * t + (off[i] if a == c else 0), b + (e - b) * t + (off[i] if b == e else 0)))
        d.polygon(pts, fill=255)
    return f


def rock(h, w):
    n = fbm(h, w, 90, 11, 5, (1, 1.8)); steps = n * 9; terr = np.floor(steps) + np.clip((steps % 1 - .86) / .14, 0, 1)             # thin layers that broke off
    li = light(blur(terr.astype("float32"), 2) * .8 + fbm(h, w, 3, 40, 3) * .9, .30)
    return np.array([49, 56, 62], "float32") * (1 + n[..., None] * .26) * li + noise(h, w, .5, 5)[..., None] * 7


def oak(h, w, c="#B98247", seed=60):
    yy = np.linspace(0, h / S, h, dtype="float32")[:, None]; ring = np.sin((yy + fbm(h, w, 60, seed, 3, (1, 7)) * 34) * .62)
    v = 1 + ring * .05 + fbm(h, w, 1.6, seed + 5, 3, (1, 45)) * .24 + fbm(h, w, 60, seed + 9, 2, (1, 4)) * .16
    return rgb(c) * v[..., None]


def marble(h, w):
    n = fbm(h, w, 260, 31, 3, (1, 1.6)); v = np.exp(-np.abs(n + fbm(h, w, 40, 90, 2) * .05) * 24) * .5 + np.exp(-np.abs(fbm(h, w, 200, 131, 3) + .1) * 60) * .28
    return rgb("#F1EEE8") * (1 + fbm(h, w, 160, 7, 3) * .06)[..., None] * (1 - v[..., None] * np.array([.26, .24, .20], "float32"))


def linen(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype("float32") / S; weave = .5 * np.sin(xx * 2.5 + noise(h, w, 4, 3) * 2) + .5 * np.sin(yy * 2.5 + noise(h, w, 4, 4) * 2)
    px = rgb("#E9DEC8") * (1 + weave * .045 + fbm(h, w, 150, 21, 3) * .16)[..., None]
    for a in (xx, yy):
        s = ((a % 118 < 7) | ((a % 118 > 12) & (a % 118 < 14.5))).astype("float32") * .55; px = px * (1 - s[..., None]) + rgb("#4F7F96") * s[..., None] * (1 + weave[..., None] * .1)
    return px


def paper(c="#FBF5E6"):
    return lambda h, w: rgb(c) * (1 + fbm(h, w, 70, 71, 4) * .045 + noise(h, w, .6, 72) * .02)[..., None]


@lru_cache(None)
def ground(kind):
    f = dict(oak=oak, marble=marble, linen=linen)[kind](H * S, W * S)
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype("float32"); f = f * (1.10 - .26 * (xx / W / S * .6 + yy / H / S * .4))[..., None]        # window light
    return Image.fromarray(np.clip(f, 0, 255).astype("uint8"))


def chalk(im, x, y, text, names, size, colour=CHALK, anchor="ls", width=None, strong=.95, turn=0):
    """Handwriting in chalk: the stick skips over the pits of the stone."""
    d = ImageDraw.Draw(im); f = fit(d, text, names, size, width) if width else font(names, size); m = Image.new("L", im.size); ImageDraw.Draw(m).text((x * S, y * S), text, font=f, fill=255, anchor=anchor)
    rub(im, m, colour, strong)


def rub(im, m, colour=CHALK, strong=.95):
    b = m.getbbox()
    if not b:
        return
    a = np.asarray(m.crop(b), "float32") / 255; h, w = a.shape
    a = a * np.clip(1.12 - np.clip(noise(h, w, .75, 14) + .5 * noise(h, w, 2.5, 15) - .16, 0, 1) * 2.6, .2, 1) * strong
    im.paste(Image.new("RGB", (w, h), colour), b[:2], Image.fromarray((a * 255).astype("uint8")))


def stroke(im, pts, width=1.6, colour=CHALK):
    m = Image.new("L", im.size); ImageDraw.Draw(m).line([(x * S, y * S) for x, y in pts], fill=255, width=round(width * S), joint="curve"); rub(im, m, colour)


def ink(im, x, y, text, names, size, colour=BROWN, anchor="ls", width=None):
    d = ImageDraw.Draw(im); d.text((x * S, y * S), text, font=fit(d, text, names, size, width) if width else font(names, size), fill=colour, anchor=anchor)


def letters(im, x, y, text, size, colour="#F4B731", holes=(), thick=9):
    """Big numbers cut out of cheese."""
    f = font(FAT, size); b = ImageDraw.Draw(im).textbbox((0, 0), text, font=f, anchor="ls"); w, h = b[2] / S, -b[1] / S
    lay(im, x, y - h, w, h + 6, lambda d, p: d.text(p(x, y), text, font=f, fill=255, anchor="ls"), cheese(colour, .04), thick, 2.4, 6, holes)
    return w


def ball(im, x, y, r, c, shine=.8):
    def paint(h, w):
        cx, cy = (x - max(0, int(x - r - 30 - 15))) * S, (y - max(0, int(y - r - 30 - 15))) * S
        yy, xx = np.mgrid[0:h, 0:w].astype("float32"); u, v = (xx - cx) / r / S, (yy - cy) / r / S; z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
        n = np.clip(-.52 * u - .52 * v + .68 * z, 0, 1); px = rgb(c) * (.34 + .95 * n)[..., None]
        return px + 235 * shine * np.exp(-(((u + .36) ** 2 + (v + .38) ** 2) * 26))[..., None] + 26 * np.clip(u + v - .5, 0, 1)[..., None]
    lay(im, x - r, y - r, 2 * r, 2 * r, disc(x, y, r), paint, 5, 1, .1)


def grapes(im, x, y, r=15, n=(4, 5, 4, 3, 2, 1), c="#5B2352", lean=.25, seed=2):
    g = np.random.default_rng(seed); pts = [(x + (j - (k - 1) / 2) * r * 1.72 + i * r * lean + g.normal(0, r * .14), y + i * r * 1.45 + g.normal(0, r * .12)) for i, k in enumerate(n) for j in range(k)]
    lay(im, x - 6, y - 58, 30, 60, lambda d, p: d.line([p(x + 14, y - 54), p(x + 4, y - 26), p(x, y)], fill=255, width=5 * S, joint="curve"), cheese("#7A6036", .12), 4, 1)
    for a, b in pts:
        ball(im, a, b, r * g.uniform(.93, 1.08), c, .55)


def fig(im, x, y, r):
    """Half a fig, cut open."""
    def paint(h, w):
        x0, y0 = max(0, int(x - r - 51)), max(0, int(y - r - 51)); yy, xx = np.mgrid[0:h, 0:w].astype("float32"); u, v = xx / S + x0 - x, yy / S + y0 - y
        q = np.hypot(u, v) / r + fbm(h, w, 9, 3, 2) * .05; t = np.arctan2(v, u); ray = .5 + .5 * np.sin(t * 46 + noise(h, w, 5, 8) * 9)
        px = np.where((q > .87)[..., None], rgb("#4B2147"), np.where((q > .74)[..., None], rgb("#F3E3C4"), rgb("#B8313F") * (1.25 - .55 * ray * np.clip(q * 1.4, 0, 1))[..., None]))
        px = np.where(((q < .72) & (q > .22) & (noise(h, w, 1.7, 33) > .27))[..., None], rgb("#F2C879"), px); core = np.clip(1 - q / .2, 0, 1)[..., None]
        return px * (1 - core * .5) + rgb("#6E1525") * core * .5
    lay(im, x - r, y - r, 2 * r, 2 * r, disc(x, y, r, r * .025, 4), paint, 7, 2.5, 4)


def leaf(im, x, y, n=11, size=17, ang=-.9, c="#587048"):
    """A sprig of rosemary."""
    ux, uy = math.cos(ang), math.sin(ang); L = n * size * .62
    lay(im, min(x, x + ux * L) - 22, min(y, y + uy * L) - 22, abs(ux * L) + 44, abs(uy * L) + 44, lambda d, p: (d.line([p(x, y), p(x + ux * L, y + uy * L)], fill=255, width=2 * S), [d.line([p(x + ux * i * size * .6, y + uy * i * size * .6), p(x + ux * i * size * .6 + size * math.cos(ang + s * .75), y + uy * i * size * .6 + size * math.sin(ang + s * .75))], fill=255, width=round(3.4 * S)) for i in range(n) for s in (-1, 1)]), cheese(c, .14), 4, 1, 3)


def knife(im, x, y, L, w=26, up=True):
    """A cheese knife that lies along the board, the blade up."""
    s = -1 if up else 1; b = L * .60
    def steel(h, ww):
        yy, xx = np.mgrid[0:h, 0:ww].astype("float32") / S; x0 = max(0, int(x - 2 - 51)); t = np.clip((xx + x0 - x) / w, 0, 1)
        return (188 + 46 * np.sin(t * 5 + .6) - 60 * (t > .80) * (t - .8) * 3 + noise(h, ww, .6, 9, (60, 1)) * 14)[..., None] * np.array([.97, 1, 1.03], "float32")
    lay(im, x - 2, min(y, y + s * b), w + 4, b, lambda d, p: d.polygon([p(x + 4, y), p(x, y + s * b * .9), p(x + w * .25, y + s * b), p(x + w * .75, y + s * b * .93), p(x + w, y + s * b * .75), p(x + w - 5, y)], fill=255), steel, 7, 1.2, 4)
    lay(im, x, y - (0 if up else L * .4), w, L * .4, lambda d, p: d.rounded_rectangle((*p(x + 1, y - (4 if up else L * .4)), *p(x + w - 2, y + (L * .4 if up else 4))), radius=9 * S, fill=255), lambda h, ww: np.swapaxes(oak(ww, h, "#6B3E22", 81), 0, 1), 9, 4, 5)
    for q in (.10, .30):
        ball(im, x + w / 2, y - s * L * q, 3.4, "#C9A65B", .4)


def flags(im, d, st, keys, active):
    for i, ((x, y, w, h), k) in enumerate(zip(st["tab_boxes"], keys)):
        on = k == active; cy = y + h / 2
        c = ("#F4B731", "#F7E3A1", "#E9922E", "#FBF3DC", "#F0C24B", "#D9CDB4", "#D9CDB4")[i]
        lay(im, x - 32, cy + 5, 28, 28, slab(x - 32, cy + 5, 28, 28, 4), cheese(c, .06, 5, 5 + i), 7, 2, 5, ((x - 25, cy + 26, 3), (x - 11, cy + 27, 2)) if i in (0, 2, 4) else ())
        lay(im, x - 20, y - 4, 8, h + 14, lambda q, p: q.line([p(x - 18, cy + 19), p(x - 4, y - 6)], fill=255, width=3 * S), cheese("#E2BE84", .1), 4, 1)
        lay(im, x - 6, y, w + 4, h, lambda q, p: q.polygon([p(x - 6, y), p(x + w, y), p(x + w - 11, cy), p(x + w, y + h), p(x - 14, y + h)], fill=255), paper("#C0281F" if on else "#FFF9EA"), 5 if on else 3, 1, 3)


def wheel(im, d, a):
    """The wheel of page one: every wedge is a kind of cheese, as wide as its share."""
    cx, cy, R = a["wheel"]; t = -90.0
    kinds = [("#FAF6EA", .10, 0, 0, 1.2, "#F1EBDC"), ("#FBEBB9", .03, 0, 0, 0, "#F6F1E4"), ("#F6D26B", .05, 40, 3.2, 0, "#D9822B"), ("#F3B63A", .04, 9, 12, 0, "#C77A1C"), ("#DE9A3C", .12, 0, 0, .9, "#7A4317"), ("#A9601C", .10, 0, 0, .9, "#3F210E"), ("#B9B3A6", .05, 0, 0, 0, "#8E887C")]
    for i, (share, (c, grain, nh, hr, rough, rind)) in enumerate(zip(a["shares"], kinds)):
        w = share * 360; t0, t1 = math.radians(t), math.radians(t + w); mid = (t0 + t1) / 2; t += w
        gap = 3.2 if w > 5 else 1; ox, oy = cx + gap * math.cos(mid), cy + gap * math.sin(mid)
        def pie(r0, r1, ox=ox, oy=oy, t0=t0, t1=t1):
            arc = lambda r: [(ox + r * math.cos(t0 + (t1 - t0) * j / 60), oy + r * math.sin(t0 + (t1 - t0) * j / 60)) for j in range(61)]
            return lambda q, p: q.polygon([p(*z) for z in arc(r1) + (arc(r0)[::-1] if r0 else [(ox, oy)])], fill=255)
        g = np.random.default_rng(12 + i); holes = []
        for _ in range(nh * 30):
            r, f = R * math.sqrt(g.uniform(.03, .86)), g.uniform(t0, t1); hs = hr * g.uniform(.45, 1.25); q = (ox + r * math.cos(f), oy + r * math.sin(f), hs)
            side = r * math.sin(min(f - t0, t1 - f)); lab = math.hypot(q[0] - cx - a["label_r"][i] * R * math.cos(mid), (q[1] - cy - a["label_r"][i] * R * math.sin(mid)) * 1.6)
            if side > hs + 4 and lab > 62 + hs and all(math.hypot(q[0] - u, q[1] - v) > hs + z + 4 for u, v, z in holes) and len(holes) < nh:
                holes.append(q)
        lay(im, cx - R - 5, cy - R - 5, 2 * R + 10, 2 * R + 10, pie(0, R), cheese(rind, .07, 6, 40 + i), 15, 2.5, 5)
        lay(im, cx - R - 5, cy - R - 5, 2 * R + 10, 2 * R + 10, pie(0, R - 8), cheese(c, grain, 7, 50 + i, .7 if i in (4, 5) else 0), 1, 1.2, 5, holes, rough)
        if w > 20:
            x, y = cx + a["label_r"][i] * R * math.cos(mid), cy + a["label_r"][i] * R * math.sin(mid)
            big = w > 30; ink(im, x, y - 11, a["names"][i], SMALL, 16 if big else 11.5, BROWN, "mm"); ink(im, x, y + 14, f"{share:.1%}", FAT, 25 if big else 18, BROWN, "mm")


def scene(im, d, st, keys, active, title, data):
    a = st["pages"].get(active, {}).get("art", {}) if active in st["pages"] else {}
    im.paste(ground({"animals": "marble", "seasons": "linen"}.get(active, "oak")), (0, 0))
    if active == "wheel":
        lay(im, 14, 12, 1116, 696, slab(14, 12, 1116, 696, 0, 3.4, 1), rock, 12, 2, 4)
        wheel(im, d, a); cx, cy, R = a["wheel"]
        chalk(im, 706, 104, "A third of it is fresh", HAND, 62, "#FFE08A", width=400)
        chalk(im, 706, 178, a["total"], FAT, 54, width=400); chalk(im, 708, 208, "tonnes of cheese in 2024, in all", SMALL, 19, width=400)
        chalk(im, 40, 50, f"Extra hard {a['shares'][5]:.1%}", SMALL, 13); chalk(im, 40, 72, f"Not published {a['shares'][6]:.1%}", SMALL, 13)
        stroke(im, [(190, 67), (262, 74), (cx - .145 * R, cy - R * 1.13)], 1.4)
        knife(im, 662, 520, 330, 24); grapes(im, 62, 612, 15); fig(im, 590, 672, 27); leaf(im, 28, 588, 9, 15, -1.2)
    elif active == "people":
        lay(im, 14, 12, 1116, 696, slab(14, 12, 1116, 696, 0, 3.4, 8), rock, 12, 2, 4)
        w = letters(im, 722, 178, a["kilos"], 168, holes=((752, 70, 9), (790, 150, 7), (836, 148, 11), (900, 72, 8), (918, 160, 6)))
        chalk(im, 722 + w + 16, 96, "kilos for", HAND, 44, "#FFE08A", width=1112 - 738 - w); chalk(im, 722 + w + 16, 142, "each Dane", HAND, 44, "#FFE08A", width=1112 - 738 - w); chalk(im, 722 + w + 18, 172, "Denmark, 2024", SMALL, 14, width=1112 - 738 - w)
        for i, (n, c) in enumerate(a["legend"]):
            y = 60 + i * 26; m = Image.new("L", im.size); ImageDraw.Draw(m).ellipse((38 * S, (y - 7) * S, 52 * S, (y + 7) * S), fill=255); rub(im, m, c, 1); chalk(im, 62, y, n, SMALL, 14, anchor="lm")
    elif active == "holes":
        lay(im, 14, 12, 1116, 696, slab(14, 12, 1116, 696, 0, 3.4, 5), rock, 12, 2, 4)
        body = lambda q, p: q.polygon([p(34, 30), p(700, 30), p(764, 64), p(778, 420), p(762, 692), p(34, 692)], fill=255)
        lay(im, 34, 30, 744, 662, body, cheese("#D98324", .07, 7, 9), 20, 3, 5)
        lay(im, 34, 30, 732, 654, lambda q, p: q.polygon([p(34, 30), p(696, 30), p(755, 68), p(768, 420), p(753, 683), p(34, 683)], fill=255), cheese("#F7C64E", .035, 9, 15), 1, 2, 4, ((742, 90, 4), (52, 660, 5), (738, 640, 7), (54, 420, 4), (716, 664, 4), (52, 54, 5)))
        ink(im, 72, 92, "Every hole is a country", HAND, 56, BROWN, width=600)
        ink(im, 74, 122, "The eleven largest makers of 2024, and Czechia, Sweden and Croatia at the ends of the scale.", SMALL, 12.5, BROWN, width=640)
        fig(im, 1086, 660, 30); leaf(im, 1010, 690, 9, 15, -.25)
        chalk(im, 806, 92, f"{a['low']} to {a['high']}", FAT, 58, "#FFE08A", width=300); chalk(im, 808, 124, "kilos of whole milk", SMALL, 20, width=300); chalk(im, 808, 150, "in a kilo of cheese, 2024", SMALL, 20, width=300)
    elif active == "animals":
        cx, cy, R = a["cow"]; ink(im, 34, 84, "Cows, and a few others", HAND, 64, BROWN, width=600)
        ink(im, 38, 114, "All cheese of 2024. The four rounds are drawn to scale.", SMALL, 15, "#5A3B22", width=590)
        lay(im, cx - R, cy - R, 2 * R, 2 * R, disc(cx, cy, R, .8, 2), cheese("#C6731D", .06), 22, 3, 5)
        lay(im, cx - R, cy - R, 2 * R, 2 * R, disc(cx, cy, R - 9, .8, 2), cheese("#F6C24C", .035, 8, 4), 1, 2, 4)
        ink(im, cx, cy - 12, a["cow_pct"], FAT, 74, BROWN, "mm"); ink(im, cx, cy + 44, "cow's milk only", SMALL, 20, BROWN, "mm")
        for (n, p_, r, y), c, rind in zip(a["others"], ("#F7E9C0", "#8F8E8C", "#FFFDF6"), ("#D8B878", "#5E5D5D", "#E9E2D2")):
            x = 566; lay(im, x - r, y - r, 2 * r, 2 * r, disc(x, y, r, .5, 3), cheese(rind, .1), 9, 2, 5); lay(im, x - r, y - r, 2 * r, 2 * r, disc(x, y, r - 3.5, .5, 3), cheese(c, .09, 4, 9), 1, 1.5, 5, (), .8)
            ink(im, x, y + r + 25, p_, FAT, 21, BROWN, "mm"); ink(im, x, y + r + 46, n, SMALL, 13.5, BROWN, "mm")
        lay(im, 676, 18, 446, 682, slab(676, 18, 446, 682, 0, 3, 14), rock, 13, 2, 4); leaf(im, 26, 690, 10, 16, -.35)
    elif active == "seasons":
        lay(im, 452, 18, 668, 300, slab(452, 18, 668, 300, 0, 3, 21), rock, 12, 2, 4)
        lay(im, 24, 340, 1096, 364, slab(24, 340, 1096, 364, 2), paper(), 6, 1, 3)
        ink(im, 32, 92, "Ireland nearly skips", HAND, 72, BROWN, width=400); ink(im, 32, 158, "January", HAND, 84, RED, width=400)
    else:
        lay(im, 14, 12, 1116, 696, slab(14, 12, 1116, 696, 0, 3.4, 9), rock, 12, 2, 4); lay(im, 34, 100, 1078, 592, slab(34, 100, 1078, 592, 2), paper(), 6, 1, 3)
        chalk(im, 40, 78, {"details": "Every number on the board", "about": "What is on this board"}.get(active, title), HAND, 58, "#FFE08A", width=760)
        fig(im, 1070, 56, 26); leaf(im, 900, 78, 10, 15, -.25)
    flags(im, d, st, keys, active)
