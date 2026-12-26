"""A flight control console of the 1960s: grey-green enamel sheets with screws and engraved letters, dark glass with lit traces, counting drums, needle meters, a chart recorder and one big round window. The pages are square push-buttons; the open one is lit."""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

INK, ENAMEL, GLASS, AMBER, GREEN, RED, CYAN, CREAM = "#18211D", "#A3B2A0", "#0B1613", "#FFB52E", "#7DF2A6", "#FF6A4A", "#8FDDF0", "#F3ECD6"
CAP = "TCCB____.TTF"
KEYS = [[974 + i % 4 * 73, 607 + i // 4 * 53, 66, 40] for i in range(7)]
STYLE = dict(tab_boxes=KEYS, tab_size=13, body=[40, 100, 1200, 470], font="DIN", NAVY=INK, TEAL="#2E6B57", ACCENT="#C2410C", INK=INK, MUTED="#3D4842", BG=ENAMEL, CARD=CREAM, EDGE="#C9C2A8",
             nav_text=INK, nav_active_text="#2A1500", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(CREAM, "#FFD98A", AMBER), heat_text="ink", donut_bottom=True, series=[AMBER, GREEN, RED, CYAN, CREAM, "#B7A2FF", "#93A79D", "#FFE27A"])


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mask(im, draw):
    m = Image.new("L", im.size, 0); draw(ImageDraw.Draw(m)); return m


def dark(im, m, blur, k, colour="#08100D"):
    im.paste(Image.new("RGB", im.size, colour), (0, 0), m.filter(ImageFilter.GaussianBlur(blur * S)).point(lambda v: int(v * k)))


def noise(h, w, cell, seed):
    q = np.random.default_rng(seed).random((max(3, h // cell + 2), max(3, w // cell + 2)))
    return np.asarray(Image.fromarray(np.uint8(q * 255)).resize((w, h), Image.BICUBIC), np.float32) / 255 - .5


def screw(d, x, y, r=5, turn=30):
    oval(d, x, y + 1, r + 1.4, "#6E7C6D"); oval(d, x, y, r, "#D9DED2"); oval(d, x, y, r - 1.4, "#B4BDB0")
    a = math.radians(turn); c, s = math.cos(a) * (r - 1), math.sin(a) * (r - 1)
    d.line(((x - c) * S, (y - s) * S, (x + c) * S, (y + s) * S), fill="#4B564C", width=round(1.5 * S))


def sheet(im, x, y, w, h, tone=ENAMEL, seed=1, screws=True):
    """One sheet of enamelled steel with a soft shadow, a lit upper edge and a screw in each corner."""
    r = (x * S, y * S, (x + w) * S - 1, (y + h) * S - 1)
    dark(im, mask(im, lambda q: q.rounded_rectangle((r[0] + 3, r[1] + 6, r[2] + 6, r[3] + 12), 6 * S, fill=255)), 3, .55)
    a = noise(h * S, w * S, 260, seed) * 9 + noise(h * S, w * S, 7, seed + 1) * 5 + np.linspace(6, -7, h * S)[:, None]
    t = Image.fromarray(np.uint8(np.clip(np.array(rgb(tone), np.float32) + a[..., None], 0, 255)))
    m = Image.new("L", t.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), 6 * S, fill=255)
    im.paste(t, (x * S, y * S), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(r, 6 * S, outline="#7C8B7A", width=S)
    d.line((r[0] + 6 * S, r[1] + S, r[2] - 6 * S, r[1] + S), fill="#D3DCCD", width=2 * S)
    if screws:
        for i, (a, b) in enumerate(((11, 11), (w - 11, 11), (11, h - 11), (w - 11, h - 11))):
            screw(d, x + a, y + b, 4.5, 25 + 47 * i + seed * 13)


def sunk(im, shape, tone, grid=None):
    """Dark glass in an opening: a black rubber edge, light in the middle, a faint graticule and a shine."""
    m = mask(im, lambda q: shape(q, 0))
    d = ImageDraw.Draw(im)
    rim = mask(im, lambda q: shape(q, 9))
    im.paste(Image.new("RGB", im.size, "#DDE4D8"), (0, 0), mask(im, lambda q: shape(q, 11)))
    im.paste(Image.new("RGB", im.size, "#222B27"), (0, 0), rim)
    im.paste(Image.new("RGB", im.size, tone), (0, 0), m)
    glow = ImageChops.multiply(mask(im, lambda q: shape(q, -34)).filter(ImageFilter.GaussianBlur(26 * S // 2)), m)
    im.paste(Image.new("RGB", im.size, "#2C5A4A"), (0, 0), glow.point(lambda v: int(v * .30)))
    if grid:
        g = Image.new("L", im.size, 0); q = ImageDraw.Draw(g)
        x0, y0, x1, y1, n = grid
        for x in range(x0, x1 + 1, n):
            q.line((x * S, y0 * S, x * S, y1 * S), fill=26, width=S)
        for y in range(y0, y1 + 1, n):
            q.line((x0 * S, y * S, x1 * S, y * S), fill=26, width=S)
        im.paste(Image.new("RGB", im.size, "#9FE8C4"), (0, 0), ImageChops.multiply(g, m))
    return m


def glass(im, x, y, w, h, tone=GLASS, grid=36, r=16):
    return sunk(im, lambda q, k: q.rounded_rectangle(((x - k) * S, (y - k) * S, (x + w + k) * S, (y + h + k) * S), max(4, r + k) * S, fill=255), tone, (x, y, x + w, y + h, grid) if grid else None)


def ring(im, cx, cy, r, wide=20, bolts=16):
    """The steel ring of a round window or a round screen."""
    dark(im, mask(im, lambda q: q.ellipse(((cx - r - wide + 3) * S, (cy - r - wide + 7) * S, (cx + r + wide + 4) * S, (cy + r + wide + 10) * S), fill=255)), 5, .6)
    d = ImageDraw.Draw(im)
    for i in range(wide * S):                                  # turned metal: light above, dark below
        k = r + wide - i / S; t = i / (wide * S)
        v = 214 - 70 * abs(t - .35)
        d.ellipse(((cx - k) * S, (cy - k) * S, (cx + k) * S, (cy + k) * S), fill=(int(v), int(v + 5), int(v - 6)))
    d.arc(((cx - r - wide) * S, (cy - r - wide) * S, (cx + r + wide) * S, (cy + r + wide) * S), 20, 160, fill="#6B7869", width=3 * S)
    d.ellipse(((cx - r - 2) * S, (cy - r - 2) * S, (cx + r + 2) * S, (cy + r + 2) * S), fill="#1D2622")
    for i in range(bolts):
        a = 2 * math.pi * (i + .5) / bolts
        x, y = cx + (r + wide * .55) * math.cos(a), cy + (r + wide * .55) * math.sin(a)
        oval(d, x, y + .8, wide * .2 + 1, "#59665A"); oval(d, x, y, wide * .2, "#E4E9DE")


def scope(im, cx, cy, r, grid=42):
    ring(im, cx, cy, r)
    m = mask(im, lambda q: q.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=255))
    im.paste(Image.new("RGB", im.size, GLASS), (0, 0), m)
    core = mask(im, lambda q: q.ellipse(((cx - r * .7) * S, (cy - r * .7) * S, (cx + r * .7) * S, (cy + r * .7) * S), fill=255)).filter(ImageFilter.GaussianBlur(r * .22 * S))
    im.paste(Image.new("RGB", im.size, "#2C5A4A"), (0, 0), ImageChops.multiply(core, m).point(lambda v: int(v * .38)))
    g = Image.new("L", im.size, 0); q = ImageDraw.Draw(g)
    for k in range(-8, 9):
        q.line(((cx + k * grid) * S, 0, (cx + k * grid) * S, H * S), fill=24, width=S); q.line((0, (cy + k * grid) * S, W * S, (cy + k * grid) * S), fill=24, width=S)
    for a in range(0, 360, 6):                                  # marks round the edge, like on a compass
        n = r - (14 if a % 30 == 0 else 7); c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q.line(((cx + c * n) * S, (cy + s * n) * S, (cx + c * (r - 2)) * S, (cy + s * (r - 2)) * S), fill=120, width=2 * S)
    im.paste(Image.new("RGB", im.size, "#9FE8C4"), (0, 0), ImageChops.multiply(g, m))
    shine(im, cx, cy, r)


def shine(im, cx, cy, r, k=.13):
    a = mask(im, lambda q: q.ellipse(((cx - r * .95) * S, (cy - r * .95) * S, (cx + r * .95) * S, (cy + r * .95) * S), fill=255))
    b = mask(im, lambda q: q.ellipse(((cx - r * .80) * S, (cy - r * .76) * S, (cx + r * 1.2) * S, (cy + r * 1.24) * S), fill=255))
    im.paste(Image.new("RGB", im.size, "#FFFFFF"), (0, 0), ImageChops.subtract(a, b).filter(ImageFilter.GaussianBlur(3 * S)).point(lambda v: int(v * k)))


def engrave(im, x, y, text, size, width=1200, anchor="ls", fill=INK, f=CAP):
    d = ImageDraw.Draw(im); q = fit(d, text, f, size, width)
    d.text((x * S + 3, y * S + 4), text, font=q, fill="#D5DFCF", anchor=anchor); d.text((x * S, y * S), text, font=q, fill=fill, anchor=anchor)


def drums(im, x, y, text, h):
    """A mechanical counter: a cream figure on each black drum."""
    d = ImageDraw.Draw(im); w = h * .66; f = font("TCCB____.TTF", h * .98)
    total = sum(w + 4 if c.isdigit() else h * .3 for c in text)
    d.rounded_rectangle(((x - 9) * S, (y - 9) * S, (x + total + 5) * S, (y + h + 9) * S), 7 * S, fill="#DDE4D8"); d.rounded_rectangle(((x - 7) * S, (y - 7) * S, (x + total + 3) * S, (y + h + 7) * S), 6 * S, fill="#0D1210")
    for c in text:
        if not c.isdigit():
            write(d, x + h * .12, y + h * .86, c, font(CAP, h * .8), CREAM, "ms"); x += h * .3; continue
        n = round(h * S); t = np.linspace(-1, 1, n)[:, None, None]
        im.paste(Image.fromarray(np.uint8(np.broadcast_to(np.array([58, 64, 60]) * np.sqrt(1 - .94 * t * t), (n, round(w * S), 3)))), (round(x * S), round(y * S)))
        d = ImageDraw.Draw(im); write(d, x + w / 2, y + h * .53, c, f, CREAM, "mm")
        d.line((x * S, (y + h * .5) * S, (x + w) * S, (y + h * .5) * S), fill="#202623", width=S)
        x += w + 4
    return x


def key(im, x, y, w, h, on, dead=False):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(((x - 3) * S, (y - 3) * S, (x + w + 3) * S, (y + h + 3) * S), 5 * S, fill="#1A221E")
    if on:
        m = mask(im, lambda q: q.rounded_rectangle(((x - 5) * S, (y - 5) * S, (x + w + 5) * S, (y + h + 5) * S), 8 * S, fill=255)).filter(ImageFilter.GaussianBlur(7 * S))
        im.paste(Image.new("RGB", im.size, "#FFC24A"), (0, 0), m.point(lambda v: int(v * .75))); d = ImageDraw.Draw(im)
    face = "#FFB52E" if on else "#4A5750" if dead else "#E2E0CC"
    d.rounded_rectangle((x * S, y * S, (x + w) * S, (y + h) * S), 4 * S, fill=face)
    d.rounded_rectangle(((x + 3) * S, (y + 3) * S, (x + w - 3) * S, (y + h - 3) * S), 3 * S, fill="#FFD166" if on else "#54625A" if dead else "#EDEBDA")
    d.line(((x + 4) * S, (y + 1.5) * S, (x + w - 4) * S, (y + 1.5) * S), fill="#FFF3CF" if on else "#76847B" if dead else "#FFFFFF", width=S)


def keypad(im, st, keys, active):
    sheet(im, 960, 588, 310, 122, "#8D9E8C", 9, False)
    for k, (x, y, w, h) in zip(keys, tabs(st, len(keys))):
        key(im, x, y - 6, w, h + 6, k == active)
    key(im, 974 + 3 * 73, 654, 66, 46, False, True)


AFRICA = [(-6, 36), (3, 37), (10, 37), (11, 33), (20, 31), (25, 32), (32, 31), (35, 28), (37, 21), (43, 12), (51, 12), (48, 5), (41, -2), (39, -7), (41, -15), (35, -20), (35, -24), (32, -28), (27, -34), (19, -35), (15, -27), (12, -17), (13, -9), (9, -1), (9, 4), (4, 6), (-4, 5), (-8, 4), (-13, 8), (-17, 14), (-17, 21), (-10, 30)]
LANDS = [AFRICA, [(35, 28), (43, 13), (52, 16), (59, 22), (56, 26), (50, 29), (48, 30), (58, 26), (66, 25), (72, 20), (77, 8), (80, 15), (90, 22), (100, 40), (60, 60), (10, 60), (-2, 48), (-9, 43), (-9, 37), (-2, 37), (3, 42), (9, 44), (16, 38), (13, 45), (20, 40), (23, 37), (26, 41), (36, 37)], [(44, -16), (50, -15), (47, -25), (44, -24)]]


def earth(im, cx, cy, r, lon0=30, lat0=-18, ex=0, ey=0, er=None):
    """The Earth in the window (r = the window): Africa under white clouds and the ice in the south. The outlines are only a rough drawing."""
    er = er or r * .93; n = round(r * S); yy, xx = np.mgrid[-n:n, -n:n].astype(np.float32) / S
    x, y = (xx - ex) / er, -(yy - ey) / er; q = x * x + y * y; inside = q < 1
    z = np.sqrt(np.clip(1 - q, 0, 1)); a = math.radians(lat0)
    lat = np.degrees(np.arcsin(np.clip(y * math.cos(a) + z * math.sin(a), -1, 1))); lon = lon0 + np.degrees(np.arctan2(x, z * math.cos(a) - y * math.sin(a)))
    flat = Image.new("L", (3600, 1800), 0); fd = ImageDraw.Draw(flat)
    for p in LANDS:
        fd.polygon([((u + 180) * 10, (90 - v) * 10) for u, v in p], fill=255)
    flat = np.asarray(flat.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    wob = [noise(1800, 3600, c, 40 + c) for c in (160, 60, 24, 10)]
    iy, ix = np.clip((90 - lat) * 10, 0, 1799).astype(int), ((lon + 180) * 10).astype(int) % 3600
    rough = (wob[0] * .3 + wob[1] * .35 + wob[2] * .3 + wob[3] * .2)
    land = np.clip((flat + rough * .55 - .42) * 9, 0, 1)[iy, ix][..., None]
    dry = np.clip(1 - np.abs(np.abs(lat) - 23) / 13, 0, 1)[..., None]
    sea = np.array([18, 66, 122]) * (.75 + .5 * z[..., None]); soil = np.array([62, 104, 58]) * (1 - dry) + np.array([205, 150, 88]) * dry
    c = sea * (1 - land) + soil * land
    tilt = np.roll(rough, 0)
    yv, xv = np.mgrid[0:1800, 0:3600]
    sw = rough[(yv + 90 * np.sin(xv / 170)).astype(int) % 1800, (xv + 150 * np.sin(yv / 90)).astype(int) % 3600]      # drawn-out bands
    band = .10 * np.exp(-((lat + 48) / 14) ** 2) + .05 * np.exp(-((lat - 2) / 8) ** 2) - .05 * np.exp(-((np.abs(lat) - 24) / 9) ** 2)
    cloud = np.clip((sw[iy, ix] + band - .035) * 6, 0, .95)[..., None]
    ice = np.clip((-lat - 68 + 14 * tilt[iy, ix]) / 3, 0, 1)[..., None]
    c = c * (1 - ice) + np.array([236, 243, 247]) * ice; c = c * (1 - cloud) + np.array([248, 250, 250]) * cloud
    lit = np.clip(.30 + .95 * np.clip(x * -.42 + y * .38 + z * .82, 0, 1), 0, 1.08)[..., None]
    edge = np.clip((q - .80) / .20, 0, 1)[..., None] ** 2
    c = (c * (1 - .55 * edge) + np.array([120, 190, 240]) * .55 * edge) * lit
    halo = np.exp(-np.clip(np.sqrt(q) - 1, 0, None) * 26)[..., None]
    back = np.array([5, 7, 10]) + np.array([80, 140, 200]) * halo * .55
    soft = np.clip((1 - np.sqrt(q)) * er * S + .5, 0, 1)[..., None]
    out = Image.fromarray(np.uint8(np.clip(c * soft + back * (1 - soft), 0, 255)))
    m = Image.new("L", out.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * n - 1, 2 * n - 1), fill=255)
    im.paste(out, (round(cx * S) - n, round(cy * S) - n), m)
    inner = ImageChops.subtract(mask(im, lambda g: g.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=255)), mask(im, lambda g: g.ellipse(((cx - r + 3) * S, (cy - r + 9) * S, (cx + r + 1) * S, (cy + r + 5) * S), fill=255)))
    dark(im, inner, 3, .7)


def limb(d, pts, w, c="#ECEDE6", shade="#A9B2AF"):
    for col, k, off in ((shade, w, 0), (c, w * .78, -w * .09)):
        p = [((x + off) * S, (y + off) * S) for x, y in pts]
        d.line(p, fill=col, width=round(k * S), joint="curve")
        for x, y in p:
            d.ellipse((x - k * S / 2, y - k * S / 2, x + k * S / 2, y + k * S / 2), fill=col)


def walker(im, cx, cy, k=1.0):
    """An astronaut on a line, seen through the window."""
    d = ImageDraw.Draw(im); p = lambda x, y: (cx + x * k, cy + y * k)
    rope = [p(-235 + t * 2.1, 118 - 62 * math.sin(t / 26) - t * .55 + 14 * math.sin(t / 9)) for t in range(0, 100)]
    d.line([(x * S, y * S) for x, y in rope], fill="#D9A441", width=round(4 * S), joint="curve")
    x, y = p(20, -52); box(d, x, y, 74 * k, 104 * k, "#8E9995", 12 * k); box(d, x, y, 66 * k, 98 * k, "#C9CECA", 12 * k)      # pack
    limb(d, [p(8, 44), p(-14, 92), p(18, 132)], 40 * k); limb(d, [p(40, 46), p(58, 96), p(98, 118)], 40 * k)
    limb(d, [p(18, 132), p(2, 141)], 30 * k, "#5B6662", "#3C4642"); limb(d, [p(98, 118), p(110, 104)], 30 * k, "#5B6662", "#3C4642")
    limb(d, [p(22, -26), p(28, 40)], 78 * k)
    limb(d, [p(-2, -30), p(-48, -8), p(-86, -46)], 31 * k); limb(d, [p(54, -26), p(92, 6), p(78, 48)], 31 * k)
    limb(d, [p(-86, -46), p(-95, -56)], 26 * k, "#D9643A", "#9C3F20"); limb(d, [p(78, 48), p(73, 60)], 26 * k, "#D9643A", "#9C3F20")
    x, y = p(-10, -8); box(d, x, y, 46 * k, 30 * k, "#7D8985", 5 * k)
    for i, c in enumerate((RED, AMBER, GREEN)):
        oval(d, x + (10 + 13 * i) * k, y + 11 * k, 4 * k, c)
    box(d, x + 6 * k, y + 19 * k, 34 * k, 5 * k, "#39433F", 2)
    x, y = p(14, -88); oval(d, x, y, 47 * k, "#A9B2AF"); oval(d, x - 2 * k, y - 2 * k, 44 * k, "#F1F2EB")
    v = Image.new("RGB", im.size, "#8A5410"); vd = ImageDraw.Draw(v); vx, vy = x - 9 * k, y + 1 * k
    for i in range(60):
        t = i / 59; q = 33 * k * (1 - t); oval(vd, vx - 10 * k * t, vy - 11 * k * t, q, tuple(round(a + (b - a) * t) for a, b in zip((138, 84, 16), (255, 226, 140))))
    im.paste(v, (0, 0), mask(im, lambda g: g.ellipse(((vx - 32 * k) * S, (vy - 27 * k) * S, (vx + 32 * k) * S, (vy + 28 * k) * S), fill=255)))


def meter(im, x, y, w, h, value, top, label, colour):
    """A needle meter with a cream dial."""
    d = ImageDraw.Draw(im); box(d, x - 5, y - 5, w + 10, h + 10, "#1F2824", 8); box(d, x, y, w, h, CREAM, 5)
    cx, cy, r = x + w / 2, y + h * .78, h * .52
    for i in range(0, 61):
        a = math.radians(205 + 130 * i / 60); n = r - (13 if i % 10 == 0 else 6)
        d.line(((cx + math.cos(a) * n) * S, (cy + math.sin(a) * n) * S, (cx + math.cos(a) * r) * S, (cy + math.sin(a) * r) * S), fill=INK, width=round((2 if i % 10 == 0 else 1) * S))
        if i % 20 == 0:
            write(d, cx + math.cos(a) * (r + 13), cy + math.sin(a) * (r + 11), str(round(top * i / 60)), font("bahnschrift.ttf", 13), INK, "mm")
    a = math.radians(205 + 130 * value / top)
    d.line((cx * S, cy * S, (cx + math.cos(a) * (r - 3)) * S, (cy + math.sin(a) * (r - 3)) * S), fill=colour, width=4 * S); oval(d, cx, cy, 9, INK)
    write(d, x + 12, y + h - 12, label, font(CAP, 21), INK, "ls"); write(d, x + w - 12, y + h - 10, str(round(value)), font(CAP, 36), colour, "rs")


def recorder(im, x, y, w, h):
    """Paper from the chart recorder: holes along both long edges and a fine green grid."""
    dark(im, mask(im, lambda q: q.rectangle(((x + 2) * S, (y + 5) * S, (x + w + 5) * S, (y + h + 8) * S), fill=255)), 4, .5)
    box(ImageDraw.Draw(im), x, y, w, h, CREAM); d = ImageDraw.Draw(im)
    for i in range(0, w, 13):
        d.line(((x + i) * S, (y + 20) * S, (x + i) * S, (y + h - 20) * S), fill="#D3DEC6" if i % 65 else "#BACDAF", width=S)
    for j in range(20, h - 19, 13):
        d.line((x * S, (y + j) * S, (x + w) * S, (y + j) * S), fill="#DCE4D0", width=S)
    for i in range(12, w, 22):
        for j in (10, h - 10):
            oval(d, x + i, y + j, 4, "#4C5A50")


def window(im, x, y, w, h):
    d = ImageDraw.Draw(im); box(d, x - 3, y - 3, w + 6, h + 6, "#DDE4D8", 6); box(d, x, y, w, h, "#0D1512", 5)


def scene(im, d, st, keys, active, title, data):
    im.paste(Image.new("RGB", im.size, "#4E5C52"))
    say = lambda x, y, t, size, w=1200, c=INK, a="ls": engrave(im, x, y, t, size, w, a, c)
    if active == "overview":
        sheet(im, 6, 6, 382, 704, ENAMEL, 1); sheet(im, 394, 6, 880, 500, "#94A593", 2); sheet(im, 394, 512, 560, 198, ENAMEL, 3); sheet(im, 960, 512, 310, 70, ENAMEL, 4, False)
        ring(im, 197, 194, 160, 24, 18); earth(im, 197, 194, 160); shine(im, 197, 194, 160, .2)
        glass(im, 26, 402, 342, 290)
        glass(im, 416, 28, 836, 456, "#0A100E", None); q = ImageDraw.Draw(im)
        for i in range(66):                                     # the lamps that are off, under the dots of the chart
            for j in range(70):
                oval(q, 455.2 + 11.6386 * i, 443.4 - 5.62 * j, 1.5, "#2C4339")
        end = drums(im, 422, 540, "1,610", 82)
        say(end + 26, 581, "SEATS TO SPACE", 46, 222); say(end + 26, 616, "IN ALL, SINCE GAGARIN", 27, 222)
        window(im, 972, 523, 84, 48); window(im, 1120, 523, 78, 48)
        say(1064, 554, "PEOPLE", 17, 46); say(1207, 554, "FLIGHTS", 17, 60)
    elif active == "countries":
        sheet(im, 6, 6, 428, 704, ENAMEL, 11); sheet(im, 440, 6, 830, 236, "#8D9E8C", 12); sheet(im, 440, 248, 830, 334, ENAMEL, 13); sheet(im, 440, 588, 514, 122, ENAMEL, 14)
        say(26, 78, "3 TIMES THE", 76, 390); say(26, 142, "PEOPLE,", 76, 390); say(26, 206, "FEWER DAYS", 76, 390)
        glass(im, 26, 236, 388, 456); glass(im, 460, 268, 790, 294)
        meter(im, 466, 30, 236, 188, 253.1, 300, "RUSSIA / USSR", "#1E7A4C"); meter(im, 722, 30, 236, 188, 63.8, 300, "USA", "#C2410C")
        say(980, 74, "DAYS IN SPACE", 40, 270); say(980, 108, "FOR EACH TRAVELLER", 29, 270)
    elif active == "stays":
        sheet(im, 6, 6, 1264, 704, ENAMEL, 21, False)
        for q in ((22, 22), (22, 694), (690, 22), (690, 694), (1254, 22)):
            screw(ImageDraw.Draw(im), *q, 6)
        scope(im, 354, 358, 322)
        say(716, 116, "11.6", 132, 260); say(948, 70, "PEOPLE IN SPACE", 44, 300); say(948, 112, "ON AN AVERAGE DAY OF 2024", 34, 300)
        glass(im, 722, 186, 530, 380)
        window(im, 722, 604, 104, 62); say(840, 632, "YEARS LIVED", 23, 108); say(840, 658, "IN SPACE", 23, 108)
    elif active == "walks":
        sheet(im, 6, 6, 762, 362, ENAMEL, 31); sheet(im, 774, 6, 496, 576, "#8D9E8C", 32); sheet(im, 6, 374, 948, 336, "#7C8D7D", 33, False)
        end = drums(im, 32, 34, "5,925", 92)
        say(end + 26, 82, "HOURS OUTSIDE", 60, 370); say(end + 26, 120, "ALL WALKS AND ALL WALKERS ADDED UP", 27, 370)
        glass(im, 28, 160, 718, 188)
        ring(im, 1022, 294, 220, 28, 20); earth(im, 1022, 294, 220, 20, -10, -40, 330, 330); walker(im, 1030, 250, .98); shine(im, 1022, 294, 220, .16)
        recorder(im, 20, 386, 920, 312)
    elif active == "crews":
        sheet(im, 6, 6, 540, 540, ENAMEL, 41); sheet(im, 552, 6, 718, 318, "#8D9E8C", 42); sheet(im, 552, 330, 718, 216, ENAMEL, 43); sheet(im, 6, 552, 948, 158, "#94A593", 44)
        sheet(im, 960, 552, 310, 30, "#8D9E8C", 45, False); q = ImageDraw.Draw(im)
        for i in range(23):
            box(q, 978 + i * 12, 560, 6, 14, "#2A342F", 3)
        scope(im, 276, 276, 236)
        glass(im, 574, 28, 674, 274); glass(im, 574, 350, 674, 176)
        say(30, 625, "NO WOMAN IN THE 1970s,", 68, 560); say(30, 688, "ALMOST 1 SEAT IN 4 NOW", 68, 560)
    else:                                                       # the flight plan lies on the desk of the console
        sheet(im, 6, 6, 1264, 576, ENAMEL, 51); sheet(im, 6, 588, 948, 122, "#94A593", 52)
        say(40, 72, "EVERY SEAT SINCE 1961" if active == "details" else "THE FLIGHT PLAN", 60, 900)
        q = ImageDraw.Draw(im); dark(im, mask(im, lambda g: g.rectangle((32 * S, 98 * S, 1252 * S, 580 * S), fill=255)), 3, .4); box(q, 28, 90, 1224, 484, CREAM, 3)
        for i in range(14):                                     # a row of dimmers and a loudspeaker
            x = 52 + i * 41; box(q, x, 612, 9, 74, "#222B27", 4); box(q, x - 8, 620 + (i * 37 % 50), 25, 13, "#E2E0CC", 3)
        for i in range(24):
            for j in range(7):
                oval(q, 660 + i * 11.6, 614 + j * 11.6, 3, "#2A342F")
    keypad(im, st, keys, active)
