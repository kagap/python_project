"""A scrapyard: cars pressed into cubes and stacked like bricks, rust and faded paint, a crane claw over the page, sprayed stencil letters; the pages are the number plates left in the lowest row."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, gradient, oval, tabs, write

RUST, CREAM, INK, YELLOW, SKY = "#A4451F", "#F3E9D2", "#231A17", "#F2C230", "#A9CBC6"
PAINT = ["#6F9FB4", "#D3A034", "#B13A2A", "#7F9A72", "#DCCFB0", "#7B2A2F", "#9A9C97", "#2F5F73", "#C96F35", "#4E6B57"]
PLATES = [[44 + i * 171, 681, 128, 26] for i in range(7)]
STYLE = dict(tab_boxes=[[x + 12, y, w - 14, h] for x, y, w, h in PLATES], tab_size=12, body=[176, 128, 928, 496], font="Bahnschrift", NAVY=INK, TEAL="#2F5F73", ACCENT=RUST, INK=INK, MUTED="#4A3A33", BG=SKY, CARD=CREAM, EDGE="#CDBE9C",
             nav_text=INK, nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(CREAM, "#E0A36A", RUST), heat_text="ink", donut_bottom=True, series=[RUST, "#2F5F73", "#D3A034", "#7B2A2F", "#7F9A72", "#6F9FB4", "#4A3A33", "#C96F35"])
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
CW, CH = 92, 50                                                        # one pressed car on the page


def noise(gen, a, b, w, h):
    return np.asarray(Image.fromarray((gen.random((max(2, a), max(2, b))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255


@lru_cache(None)
def cube(n):
    """One pressed car from the side: folds of sheet metal, dents, rust, dark gaps."""
    gen = np.random.default_rng(900 + n); w, h = CW * S, CH * S
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    wave = (noise(gen, 3, 5, w, h) - .5) * h * .42 + (noise(gen, 5, 13, w, h) - .5) * h * .16
    v = (yy + wave) / h
    cuts = np.sort(gen.random(int(gen.integers(6, 10)))) * 1.3 - .15
    band = np.searchsorted(cuts, v.ravel()).reshape(h, w)
    edge = np.concatenate([[-.4], cuts, [1.4]]); lo, hi = edge[band], edge[band + 1]
    t = np.clip((v - lo) / np.maximum(hi - lo, .02), 0, 1)
    main = PAINT[n % len(PAINT)]; layers = []
    for i in range(len(edge)):
        q = gen.random()
        layers.append(rgb(main) * gen.uniform(.86, 1.08) if q < .72 else rgb("#8D8B84") if q < .8 else rgb("#6B3019") if q < .9 else rgb(PAINT[int(gen.integers(10))]) * .9)
    px = np.array(layers)[band]
    light = .60 + .62 * np.exp(-((t - .24) / .26) ** 2) - .42 * np.clip((t - .72) / .28, 0, 1)
    pts = gen.random((46, 2)) * [w, h]; tilt = gen.normal(0, .13, 46)            # dents: flat facets
    dist = np.stack([np.hypot((xx - p[0]) * .7, yy - p[1]) for p in pts]); two = np.partition(dist, 1, axis=0)
    light = light + tilt[dist.argmin(0)] - .16 * np.clip(1 - (two[1] - two[0]) / 5, 0, 1)
    rust = np.clip((noise(gen, 6, 10, w, h) * .55 + noise(gen, 26, 44, w, h) * .45 - .56) * 9, 0, 1)[..., None] * .85
    px = px * (1 - rust) + (rgb("#8A3E1C") * (.75 + .5 * noise(gen, 40, 70, w, h))[..., None]) * rust
    gap = np.clip(1 - np.minimum(t * (hi - lo), 1) * h / 3.2, 0, 1) * (noise(gen, 2, 9, w, h) > .42)
    px = px * np.clip(light, .16, 1.35)[..., None] * (1 - .85 * gap[..., None])
    im = Image.fromarray(np.clip(px, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    rnd = random.Random(n)
    if n % 3 == 0:                                                      # a flat tyre with its rim
        x, y = rnd.uniform(.2, .8) * w, rnd.uniform(.62, .78) * h
        for r, c in ((25, "#161415"), (21, "#2A2728"), (13, "#8E9092"), (10, "#5C5E60"), (4, "#1D1B1B")):
            d.ellipse((x - r * 1.35, y - r, x + r * 1.35, y + r), fill=c)
    if n % 4 == 1:                                                      # a lamp
        x, y = rnd.uniform(.08, .8) * w, rnd.uniform(.2, .7) * h
        d.rounded_rectangle((x, y, x + 34, y + 17), 5, fill="#3A3230"); d.rounded_rectangle((x + 3, y + 3, x + 31, y + 14), 4, fill=rnd.choice(["#F1E6BE", "#C23A22", "#E3922B"]))
        d.line((x + 6, y + 5, x + 22, y + 5), fill="#FFF8E0", width=2)
    if n % 4 == 2:                                                      # a chrome strip
        y = rnd.uniform(.25, .7) * h; p = [(x, y + math.sin(x / 31 + n) * 7) for x in range(int(w * .1), int(w * .9), 6)]
        d.line([(a, b + 3) for a, b in p], fill="#2A2422", width=6); d.line(p, fill="#C9CDCC", width=5); d.line([(a, b - 1) for a, b in p], fill="#FFFFFF", width=1)
    k = lambda a, b: noise(gen, a, b, w, h)
    off = 9 * noise(gen, 2, 14, w, h) + 4 * noise(gen, 12, 40, w, h)          # the rough outline
    m = (xx > off) & (xx < w - off[:, ::-1]) & (yy > off * .7) & (yy < h - 1 - off[::-1] * .35)
    return im, Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8))


def put(im, x, y, n, k=1.0, deg=0):
    c, m = cube(n % 40)
    if (n // 40) % 2:
        c, m = c.transpose(Image.FLIP_LEFT_RIGHT), m.transpose(Image.FLIP_LEFT_RIGHT)
    if k != 1:
        q = (round(c.width * k), round(c.height * k)); c, m = c.resize(q, Image.LANCZOS), m.resize(q, Image.LANCZOS)
    if deg:
        c, m = c.rotate(deg, Image.BICUBIC, expand=True), m.rotate(deg, Image.BICUBIC, expand=True)
    at = (round(x * S), round(y * S))
    im.paste(Image.new("RGB", c.size, "#1B1210"), (at[0] + 4, at[1] + 6), m.point(lambda v: v * 6 // 10)); im.paste(c, at, m)


def wall(im, heights, base=720, x0=-18, seed=1):
    """Columns of cubes; `heights` counts the cubes of each column. The gaps between them are dark."""
    rnd = random.Random(seed); d = ImageDraw.Draw(im)
    for i, n in enumerate(heights):
        if n:
            box(d, x0 + i * (CW - 3) + 4, base - n * (CH - 2) + 8, CW - 6, n * (CH - 2) - 4, "#1C1311")
    for i, n in enumerate(heights):
        for j in range(n):
            put(im, x0 + i * (CW - 3) + rnd.uniform(-3, 3), base - (j + 1) * (CH - 2) + rnd.uniform(-1, 1), rnd.randrange(80))


def spray(im, x, y, text, size, colour=CREAM, anchor="lm", width=None, seed=1, drips=0, fnt="STENCIL.TTF"):
    """Stencil letters from a spray can: soft edge, a cloud of fine drops, a few runs."""
    d = ImageDraw.Draw(im); f = font(fnt, size)
    while width and d.textlength(text, font=f) > width * S:
        size -= 1; f = font(fnt, size)
    b = d.textbbox((x * S, y * S), text, font=f, anchor=anchor); p = 54
    w, h = int(b[2] - b[0]) + 2 * p, int(b[3] - b[1]) + 2 * p; m = Image.new("L", (w, h)); q = ImageDraw.Draw(m)
    q.text((x * S - b[0] + p, y * S - b[1] + p), text, font=f, fill=255, anchor=anchor)
    rnd, gen = random.Random(seed), np.random.default_rng(seed); a = np.asarray(m)
    for _ in range(drips):
        for _ in range(60):
            cx, cy = rnd.randrange(p, w - p), rnd.randrange(h // 2, h - p)
            if a[cy, cx] and not a[min(h - 1, cy + 8), cx]:
                e = cy + rnd.randrange(24, 90); q.line((cx, cy - 4, cx, e), fill=230, width=5); q.ellipse((cx - 4, e - 4, cx + 4, e + 5), fill=240); break
    s = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6)), float) * (.86 + .14 * noise(gen, h // 5, w // 5, w, h))
    halo = np.asarray(m.filter(ImageFilter.GaussianBlur(15)), float) * (gen.random((h, w)) > .62) * .34
    im.paste(Image.new("RGB", (w, h), colour), (round(b[0]) - p, round(b[1]) - p), Image.fromarray(np.clip(np.maximum(s, halo), 0, 255).astype("uint8")))


def primer(im, x, y, w, h, colour, seed=3, alpha=.9):
    """A patch rolled over the wall, so that small letters can be read."""
    gen = np.random.default_rng(seed); a, b = round(w * S), round(h * S); yy, xx = np.mgrid[0:b, 0:a]
    e = 26 * noise(gen, b // 40 + 2, a // 14, a, b) + 10
    m = np.clip(np.minimum(np.minimum(xx, a - xx) - e * 1.3, np.minimum(yy, b - yy) - e * .55) / 7, 0, 1) * (alpha + .1 * noise(gen, b // 4, a // 40 + 2, a, b)) * 255
    im.paste(Image.new("RGB", (a, b), colour), (round(x * S), round(y * S)), Image.fromarray(np.clip(m, 0, 255).astype("uint8")))


def sheet(im, x, y, w, h, colour=CREAM, seed=5, chains=True):
    """A flat painted panel that hangs on two chains; the charts sit on it."""
    d = ImageDraw.Draw(im); gen = np.random.default_rng(seed); a, b = round(w * S), round(h * S)
    if chains:
        for cx in (x + 46, x + w - 46):
            for i, cy in enumerate(range(-6, int(y) + 12, 11)):
                d.ellipse(((cx - (4 if i % 2 else 2)) * S, cy * S, (cx + (4 if i % 2 else 2)) * S, (cy + 14) * S), outline="#2B2523", width=5)
    sh = Image.new("L", (a + 90, b + 90)); ImageDraw.Draw(sh).rounded_rectangle((40, 48, a + 44, b + 52), 40, fill=150)
    im.paste(Image.new("RGB", sh.size, "#120C0A"), (round(x * S) - 40, round(y * S) - 36), sh.filter(ImageFilter.GaussianBlur(13)))
    m = Image.new("L", (a, b)); ImageDraw.Draw(m).rounded_rectangle((0, 0, a - 1, b - 1), 14 * S, fill=255)
    px = np.repeat(rgb(colour)[None, None] * (1 + .035 * (noise(gen, 4, 6, a, b) - .5))[..., None], 1, 2)
    yy, xx = np.mgrid[0:b, 0:a]; edge = np.minimum(np.minimum(xx, a - xx), np.minimum(yy, b - yy)) / S
    r = np.clip((noise(gen, h // 9 + 2, w // 9 + 2, a, b) * .6 + noise(gen, h // 3, w // 3, a, b) * .4 - .40 - edge / 30) * 8, 0, 1)[..., None]
    px = px * (1 - r) + rgb("#8F4420") * (.8 + .4 * noise(gen, h // 2, w // 2, a, b))[..., None] * r
    im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")), (round(x * S), round(y * S)), m); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x * S + 2, y * S + 2, (x + w) * S - 3, (y + h) * S - 3), 14 * S, outline="#5B3A2A", width=4)
    for cx, cy in ((x + 16, y + 16), (x + w - 16, y + 16), (x + 16, y + h - 16), (x + w - 16, y + h - 16)):
        oval(d, cx, cy, 5, "#5B4A42"); oval(d, cx - .8, cy - .8, 3.6, "#B7AFA2"); d.line(((cx - 2.6) * S, (cy + 1.6) * S, (cx + 2.6) * S, (cy - 1.6) * S), fill="#4A3C36", width=4)


def claw(im, cx, y, n=None, k=1.0, wide=1.0):
    """The grab of the crane; it may hold a cube."""
    d = ImageDraw.Draw(im); T = lambda *p: [((cx + a * k) * S, (y + b * k) * S) for a, b in p]
    d.line(((cx - 3 * k) * S, 0, (cx - 3 * k) * S, y * S), fill="#1E1917", width=round(6 * k)); d.line(((cx + 4 * k) * S, 0, (cx + 4 * k) * S, y * S), fill="#1E1917", width=round(6 * k))
    if n is not None:
        put(im, cx - CW * k * .62, y + 88 * k, n, 1.25 * k, 4)
    for s in (-1, 1):
        g = wide
        arm = [(8, 40), (62 * g, 62), (86 * g, 118), (54 * g, 176), (62 * g, 120), (46 * g, 84), (8, 62)]
        d.polygon(T(*[(s * a, b) for a, b in arm]), fill="#C98A1C", outline="#4B2E0B", width=5)
        d.line(T((s * 14, 46), (s * 58 * g, 66), (s * 78 * g, 116)), fill="#F0BC4A", width=round(8 * k), joint="curve")
        for a, b in ((60 * g, 72), (12, 52)):
            oval(d, cx + s * a * k, y + b * k, 7 * k, "#3A2A20"); oval(d, cx + s * a * k, y + b * k, 3 * k, "#B9AFA3")
    d.polygon(T((-5, 60), (5, 60), (7, 150), (0, 178), (-7, 150)), fill="#A66F12", outline="#4B2E0B", width=5)
    d.polygon(T((-24, 0), (24, 0), (30, 50), (18, 66), (-18, 66), (-30, 50)), fill="#D99A25", outline="#4B2E0B", width=5)
    d.rectangle(T((-22, 20), (22, 32)), fill="#2A211D"); d.rectangle(T((-16, 5), (-10, 60)), fill="#F0BC4A")


def plates(im, keys, active):
    d = ImageDraw.Draw(im)
    for i, ((x, y, w, h), k) in enumerate(zip(PLATES, keys)):
        on = k == active
        box(d, x - 3, y - 1, w + 8, h + 6, "#17100E", 5); box(d, x - 2, y - 3, w + 4, h + 5, YELLOW if on else "#F4F2EA", 4, "#221B19", 1.4)
        box(d, x, y - 1, 11, h + 1, "#3A5F8C" if not on else INK, 3)
        for a in (x + 5.5,):
            oval(d, a, y + 5, 2, "#E9E3D3")
        oval(d, x + w - 5, y + 3, 1.7, "#8A837A")


def ground(im, y, top="#8B6A4C", bottom="#5C4030", seed=2):
    gradient(im, 0, y, W, H - y, top, bottom); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(700):
        a, b, q = r.uniform(0, W), r.uniform(y, H), r.uniform(.6, 2.2)
        d.ellipse(((a - q * 2) * S, (b - q * .6) * S, (a + q * 2) * S, (b + q * .6) * S), fill=r.choice(["#4A3226", "#A5815E", "#6E503B", "#3C2820"]))


def hazard(d, x, y, w, h, step=36):
    box(d, x, y, w, h, YELLOW)
    a = x - h
    im = d._image; m = Image.new("L", (round(w * S), round(h * S))); q = ImageDraw.Draw(m)
    for i in range(int(w / step) + 4):
        p = (i - 1) * step; q.polygon([(p * S, h * S), ((p + step / 2) * S, h * S), ((p + step / 2 + h) * S, 0), ((p + h) * S, 0)], fill=255)
    im.paste(Image.new("RGB", m.size, "#1D1715"), (round(x * S), round(y * S)), m)


def tyre(d, x, y, r, seed):
    g = random.Random(seed).uniform(.85, 1.15); c = lambda v: tuple(int(q * g) for q in v)
    oval(d, x, y, r, "#0D0C0C"); oval(d, x, y, r - 1.6, c((46, 43, 43)))
    for i in range(30):
        a = i * math.pi / 15; d.line(((x + math.cos(a) * (r - 1) * 1) * S, (y + math.sin(a) * (r - 1)) * S, (x + math.cos(a) * (r - 6)) * S, (y + math.sin(a) * (r - 6)) * S), fill="#141212", width=5)
    oval(d, x, y, r * .78, c((58, 54, 53))); oval(d, x, y, r * .74, c((38, 35, 35))); oval(d, x, y, r * .52, c((24, 22, 22))); oval(d, x, y, r * .48, "#0A0909")


def scene(im, d, st, keys, active, title, data):
    if active == "vanished":
        gradient(im, 0, 0, W, 592, "#8FC0C0", "#EAD9B4")
        for x, y, w in ((880, 92, 200), (1130, 60, 150), (720, 40, 120)):
            box(d, x, y, w, 7, "#CFE0D6", 3); box(d, x + 30, y - 11, w * .55, 7, "#CFE0D6", 3)
        ground(im, 590)
        wall(im, [15, 15, 15, 14, 12, 11, 7, 3, 2, 2, 1, 1, 1, 1, 1], seed=4)
        primer(im, 2, 72, 492, 402, "#2A1D19", 3, .80)
        spray(im, 246, 198, "987", 236, CREAM, "mm", 452, 5, 7)
        spray(im, 40, 342, "Cavaliers left", 50, YELLOW, width=462, seed=7)
        spray(im, 40, 392, "on British roads, June 2026.", 25, CREAM, width=462, seed=8, fnt="STENCIL.TTF")
        spray(im, 40, 430, "1994: 1,231,963 of them.", 30, CREAM, width=462, seed=9)
        claw(im, 582, 36, 22, .92)
    elif active == "crusher":
        px = np.linspace(0, 1, W * S)[None, :, None]; im.paste(Image.new("RGB", im.size, "#3B1510"))
        gradient(im, 0, 150, W, 500, "#2A100C", "#7A2A18")
        gradient(im, 0, 0, W, 132, "#8E9693", "#59605F"); hazard(d, 0, 132, W, 24)
        gen = np.random.default_rng(5)
        for i in range(10):                                             # the teeth of the press
            x = i * 128; d.polygon([(x * S, 156 * S), ((x + 128) * S, 156 * S), ((x + 64) * S, 184 * S)], fill="#4C5352"); d.polygon([(x * S, 156 * S), ((x + 64) * S, 156 * S), ((x + 64) * S, 184 * S)], fill="#7D8583")
        for x in (24, 1256):
            for y in (24, 108):
                oval(d, x, y, 9, "#3B4140"); oval(d, x - 1, y - 1, 6.5, "#A7AEAB")
        spray(im, 640, 48, "199 of 935 models are nearly gone", 60, INK, "mm", 1180, 4)
        spray(im, 640, 100, "Under one car in a hundred is left of their best year", 27, "#5E130B", "mm", 1100, 5)
        wall(im, [2] * 15, seed=11); sheet(im, 40, 206, 640, 408, CREAM, 6, False); sheet(im, 706, 206, 534, 408, "#C7D5D0", 7, False)
    elif active == "makes":
        gradient(im, 0, 0, W, 720, "#E2A33A", "#F1D79A"); oval(d, 1172, 132, 78, "#F7E7BC")
        ground(im, 640, "#7A5236", "#4B2E20", 7)
        P = lambda a, b: (a * S, b * S)                                  # the belt climbs to the right
        for x in (980, 1130, 1240):
            y = 742 - .42 * (x - 120) + 10; d.polygon([P(x - 7, y), P(x + 7, y), P(x + 22, 660), P(x + 6, 660)], fill="#3A2A22")
        d.polygon([P(560, 660), P(1290, 330), P(1290, 356), P(560, 690)], fill="#2B211D"); d.line([P(560, 660), P(1290, 330)], fill="#6F5A4C", width=10)
        for i in range(17):
            x = 575 + i * 44; y = 660 - (x - 560) * 330 / 730 + 13; oval(d, x, y, 9, "#6B625B"); oval(d, x, y, 4, "#251C19")
        for i, n in enumerate((2, 15, 30, 3, 18, 5)):
            x = 640 + i * 112; put(im, x - 6, 660 - (x + 46 - 560) * 330 / 730 - 78, n, 1.0, 24.3)
        wall(im, [1] * 15, seed=21)
        spray(im, 40, 64, "Rover went", 84, "#7B1F14", width=520, seed=3); spray(im, 40, 140, "BMW came", 84, "#1F4A5B", width=520, seed=4)
        sheet(im, 30, 212, 760, 408, CREAM, 8, False)
    elif active == "fuels":
        im.paste(Image.new("RGB", im.size, "#D8CDB6")); gradient(im, 0, 0, W, 720, "#CFC4AC", "#E9DFC8")
        r = 41; n = 0
        for row in range(10):
            for col in range(6):
                x, y = col * 80 + (40 if row % 2 else 0) - 6, 690 - row * 70
                if col <= 4 - (row > 5) - (row > 7) - 0:
                    tyre(d, x, y, r, n)
                n += 1
        for i in range(8):
            tyre(d, 440 + i * 80 + 24, 690, r, 200 + i)
        for i in range(4):
            tyre(d, 1050 + i * 80, 690, r, 300 + i)
        wall(im, [1] * 15, seed=31)
        spray(im, 448, 62, "Diesel came and went", 74, INK, width=800, seed=4)
        spray(im, 448, 118, "7% in 1994, 40% in 2017, 28% in 2026", 34, RUST, width=800, seed=5)
        sheet(im, 14, 372, 398, 262, CREAM, 9, False)
    elif active == "garages":
        im.paste(Image.new("RGB", im.size, "#B9694A")); gen = np.random.default_rng(3); r = random.Random(3)
        for j in range(0, 45):                                          # brick
            for i in range(-1, 28):
                c = rgb("#B0603F") * r.uniform(.84, 1.1); box(d, i * 48 + (24 if j % 2 else 0), j * 16, 46.5, 14.6, tuple(int(min(255, v)) for v in c))
        box(d, 0, 0, W, 14, "#4A3A33"); box(d, 0, 14, W, 5, "#2B211D")
        for x, w, c, up in ((30, 730, "#7FA3A6", 1), (800, 450, "#C9B27A", 1)):
            box(d, x - 12, 176, w + 24, 480, "#E8DEC6"); box(d, x, 188, w, 470, "#1F1715")
            for i in range(3):                                          # the shutter, rolled up
                box(d, x, 188 + i * 13, w, 12, c); box(d, x, 198 + i * 13, w, 2, "#3F3B36")
            box(d, x + w / 2 - 22, 214, 44, 6, "#3A3330", 3)
        spray(im, 34, 66, "3.7 million cars asleep", 84, CREAM, width=1000, seed=6, drips=3)
        spray(im, 34, 132, "declared off the road in June 2026, one for nine on it", 32, INK, width=960, seed=7)
        claw(im, 1160, -14, 8, .74)
        box(d, 0, 656, W, 64, "#4A3A33"); wall(im, [1] * 15, seed=41)
    else:
        gradient(im, 0, 0, W, 720, "#8FC0C0" if active == "details" else "#D9A34C", "#EAD9B4"); ground(im, 640)
        wall(im, [13, 9, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 4, 7, 11] if active == "details" else [5, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 9, 12, 14], seed=51)
        x, y, w, h = st["body"]; sheet(im, x - 18, y - 16, w + 36, h + 26, CREAM, 9)
        spray(im, 640, 62, "Every car in the yard" if active == "details" else "How the cars were counted", 60, INK, "mm", 800, 7)
    plates(im, keys, active)
