"""Thick wet paint on a white gallery canvas: the bars are paint that runs down, a wheel of dabs, knife smears, a blue flood; the pages are squeezed paint tubes at the right edge."""
import colorsys
import math

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, tabs, write

INK, WALL = "#1B1B1F", "#F8F7F3"
RED, ORANGE, YELLOW, GREEN, TURQ, BLUE, PURPLE, PINK = HUES = ["#D62828", "#F77F00", "#F2C400", "#3FA34D", "#17A2B8", "#4361EE", "#7B2CBF", "#E83E8C"]
NAMES = ["Red", "Orange", "Yellow", "Green", "Turquoise", "Blue", "Purple", "Pink"]
TUBE = [ORANGE, PINK, GREEN, BLUE, YELLOW, "#9A9AA6", RED]
STYLE = dict(tab_boxes=[[1172, 41 + i * 96, 100, 30] for i in range(7)], tab_size=11, body=[40, 116, 1050, 580], font="Arial", NAVY=INK, TEAL=TURQ, ACCENT=RED, INK=INK, MUTED="#55555E", BG=WALL, CARD=WALL, EDGE=WALL,
             nav_text=INK, nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#FFD9A6", ORANGE), heat_text="ink", donut_bottom=True, series=HUES)
F, FB = "framd.ttf,arial.ttf", "arialbd.ttf"


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def blur(a, r):
    """A soft blur: three running means along each side."""
    r = max(1, int(r))
    for ax in (0, 1):
        for _ in range(3):
            p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge").cumsum(axis=ax, dtype=np.float64)
            n = p.shape[ax]
            a = ((np.take(p, range(2 * r + 1, n), ax) - np.take(p, range(0, n - 2 * r - 1), ax)) / (2 * r + 1)).astype(np.float32)
    return a


def grain(shape, rng, along, across):
    """Bristle marks: noise that is long in one direction and fine in the other, from -1 to 1."""
    h, w = shape
    small = rng.random((max(2, int(h / across) + 2), max(2, int(w / along) + 2))).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, np.float32) / 127.5 - 1


def paint(im, mask, colour, thick=9, bristle=None, rough=0.25, shadow=0.34, gloss=0.75, seed=1):
    """Lay wet paint where the mask is white. colour = "#hex" or an array of the size of the page; bristle = marks (-1 to 1) of the size of the page."""
    b = mask.getbbox()
    if not b:
        return
    pad = 14 * S
    x0, y0, x1, y1 = max(0, b[0] - pad), max(0, b[1] - pad), min(W * S, b[2] + pad), min(H * S, b[3] + pad)
    m = np.asarray(mask.crop((x0, y0, x1, y1)), np.float32) / 255
    base = np.asarray(im.crop((x0, y0, x1, y1)), np.float32)
    hgt = (blur(m, thick * S * 0.22) + blur(m, thick * S * 0.6)) * thick * S * 0.62
    if bristle is not None:
        g = bristle[y0:y1, x0:x1]
        hgt = hgt + blur(g, 1) * rough * thick * S * 0.35 * m
    gy, gx = np.gradient(hgt)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    lit = (-gx * -0.45 - gy * -0.68 + 0.58) * n                     # light from the upper left
    lit = blur(lit, 1)
    c = colour[y0:y1, x0:x1] if isinstance(colour, np.ndarray) else rgb(colour)[None, None]
    body = c * np.clip(0.5 + 0.86 * lit, 0.45, 1.25)[..., None]
    sp = np.clip((lit - 0.86) / 0.14, 0, 1) ** 2 * gloss
    body = body + (255 - body) * sp[..., None]
    dx, dy = 3 * S, 5 * S
    sh = np.zeros_like(m)
    sh[dy:, dx:] = m[:-dy, :-dx]
    base = base * (1 - blur(sh, 3 * S) * shadow)[..., None]
    out = base * (1 - m[..., None]) + body * m[..., None]
    im.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (x0, y0))


def new():
    m = Image.new("L", (W * S, H * S), 0)
    return m, ImageDraw.Draw(m)


def blob(d, x, y, rx, ry=None, fill=255):
    ry = ry or rx
    d.ellipse(((x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S), fill=fill)


def poly(d, pts, fill=255):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def drip(d, x, y0, y1, w, neck=None):
    """One run of paint: from y0 down to a round drop that ends at y1."""
    r, neck = w / 2, (neck or w) / 2
    y1 = max(y1, y0 + r)
    pts = [(x - neck - 10 * (1 - t) ** 3, y0 + t * (y1 - r - y0)) for t in np.linspace(0, 1, 20)]
    pts += [(2 * x - a, b) for a, b in reversed(pts)]
    poly(d, pts)
    blob(d, x, y1 - r, r)


def smear(d, x, y, w, h, rng, right=70, left=30):
    """A stroke of the palette knife with torn ends."""
    n = 26
    ys = np.linspace(y, y + h, n)
    a, b = np.cumsum(rng.normal(0, 1, n)), np.cumsum(rng.normal(0, 1, n))
    a, b = (a - a.min()) / (np.ptp(a) + 1e-6), (b - b.min()) / (np.ptp(b) + 1e-6)
    poly(d, [(x - left * q, yy) for q, yy in zip(a, ys)] + [(x + w + right * q, yy) for q, yy in zip(b[::-1], ys[::-1])])


def canvas(im):
    """White cotton, hardly visible."""
    rng = np.random.default_rng(3)
    a = np.asarray(im, np.float32)
    yy, xx = np.mgrid[0:H * S, 0:W * S]
    weave = (np.sin(xx * 2 * np.pi / 9) * np.sin(yy * 2 * np.pi / 9)) * 1.6
    light = 4 - 9 * ((xx / (W * S) - 0.3) ** 2 + (yy / (H * S) - 0.2) ** 2)
    a = a + (weave + light + rng.normal(0, 1.2, weave.shape))[..., None]
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))


def tubes(im, st, keys, active):
    """Metal tubes that lie on the right edge; the open page is the one that is being squeezed."""
    d = ImageDraw.Draw(im)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on, c = keys[i] == active, TUBE[i % 7]
        cy = y + h / 2
        m, q = new()
        if on:
            rng = np.random.default_rng(i)
            for t in np.linspace(0, 1, 60):                       # a worm of fresh paint
                blob(q, 1146 - 34 * t, cy + 9 * math.sin(t * 9) + 4 * t, 10 + 5 * t)
            blob(q, 1108, cy + 7, 20, 17)
        else:
            blob(q, 1149, cy + 2, 6, 7)
        paint(im, m, c, 7)
        m, q = new()
        poly(q, [(1152, cy - 7), (1160, cy - 8), (1170, cy - 25), (W + 20, cy - 21), (W + 20, cy + 21), (1170, cy + 25), (1160, cy + 8), (1152, cy + 7)])
        paint(im, m, "#FFFFFF" if on else "#E3E3E6", 9, shadow=0.42, gloss=0.5)
        poly(d, [(1169, cy - 23), (1177, cy - 23), (1177, cy + 23), (1169, cy + 23)], c)
        box(d, 1177, cy + 16, W, 3, c)


def lines(d, x, y, text, size, fill=INK, step=1.12, names=F):
    for i, t in enumerate(text.split("\n")):
        write(d, x, y + i * size * step, t, font(names, size), fill)


def scene(im, d, st, keys, active, title, data):
    canvas(im)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7)
    side = grain((H * S, W * S), rng, 150 * S, 2.2 * S)            # brush marks that run sideways
    if active == "drips":
        down = grain((H * S, W * S), rng, 5 * S, 160 * S)
        x0, step = st["drip"]["x0"], st["drip"]["step"]
        # the load of paint at the top, one colour runs into the next
        c = np.zeros((H * S, W * S, 3), np.float32)
        xs = np.arange(W * S) / S
        pos = np.clip((xs - x0) / step, 0, 7)
        for ch in range(3):
            c[..., ch] = np.interp(np.clip(np.floor(pos) + np.clip((pos - np.floor(pos) - 0.5) * 7 + 0.5, 0, 1), 0, 7), range(8), [rgb(h)[ch] for h in HUES])[None]
        c = c * (1 + 0.07 * np.where(np.arange(H * S)[:, None] < 100 * S, side, down))[..., None]
        for i, n in enumerate(st["drip"]["len"]):                 # the light on the drop, under the number
            y = st["drip"]["top"] + n * st["drip"]["scale"]
            a, b = round((x0 + (i - 0.5) * step) * S), round((x0 + (i + 0.5) * step) * S)
            t = np.clip((np.arange(H * S) / S - y + 2) / 6, 0, 1)[:, None, None] * 0.62
            c[:, a:b] = c[:, a:b] * (1 - t) + 255 * t
        m, q = new()
        smear(q, -20, -20, 1104, 122, rng, 34, 0)
        for i in range(8):
            drip(q, x0 + i * step, 60, st["drip"]["top"] + st["drip"]["len"][i] * st["drip"]["scale"] + 26, st["drip"]["w"], st["drip"]["w"] + 8)
        paint(im, m, c, 15, np.where(np.arange(H * S)[:, None] < 100 * S, side * 0.7, down * 0.8).astype(np.float32), 0.6)
        for i, n in enumerate(NAMES):
            write(d, x0 + i * step, 88, n, font(FB, 15), INK if i in (1, 2) else "#FFFFFF", "mm")
        lines(d, 40, 186, "Art in\ncolour", 50)
        lines(d, 610, 456, "For one purple work\nthere are 261 in orange.", 36)
        lines(d, 612, 548, "Each run of paint is as long as the number of works\nwhose key colour it is. All periods, strong colours only.\nThe drops mark the count of the whole collection.", 15, "#55555E", 1.35)
    elif active == "wheel":
        cx, cy, r0, r1 = 352, 362, 288, 336
        yy, xx = np.mgrid[0:H * S, 0:W * S]
        dx, dy = xx / S - cx, yy / S - cy
        rad, ang = np.hypot(dx, dy), (np.degrees(np.arctan2(-dy, dx)) % 360)
        table = np.array([[v * 255 for v in colorsys.hsv_to_rgb(a / 360, 0.86, 0.95)] for a in range(361)], np.float32)
        marks = np.random.default_rng(5).random(90) * 2 - 1
        ring = np.interp((rad - 270) * 1.1, range(90), marks) + 0.5 * np.sin(np.radians(ang * 24) + rad / 9)
        wob = 5 * np.sin(np.radians(ang * 7)) + 3 * np.sin(np.radians(ang * 17 + 40))
        m = Image.fromarray((np.clip((rad - r0 - wob * 0.4) * S, 0, 1) * np.clip((r1 + wob - rad) * S, 0, 1) * 255).astype(np.uint8))
        paint(im, m, table[ang.astype(int)], 13, ring.astype(np.float32), 0.9)
        for n, a in (("Red", 0), ("Orange", 33), ("Yellow", 58), ("Green", 115), ("Turquoise", 180), ("Blue", 228), ("Purple", 275), ("Pink", 322)):
            write(d, cx + 313 * math.cos(math.radians(a)), cy - 313 * math.sin(math.radians(a)), n, font(FB, 14), INK if n in ("Yellow", "Orange", "Green", "Turquoise") else "#FFFFFF", "mm")
        lines(d, 742, 60, "Orange everywhere,\nhardly any purple", 36)
        lines(d, 744, 148, "A dot is a tone. The further from the middle,\nthe purer the colour. Greys sit in the centre.", 15, "#55555E", 1.35)
    elif active == "time":
        m, q = new()
        smear(q, 24, 26, 560, 92, rng, 90, 10)
        paint(im, m, ORANGE, 12, side, 0.55)
        lines(d, 50, 74, "Orange fades out", 54)
        lines(d, 712, 42, "Of the works in a strong colour, orange had 67% in the\n16th century and has 21% since 2001. Turquoise\nand blue together rose from 6% to 20%.", 15, "#55555E", 1.35)
        for i in range(11):                                       # the end of each stroke
            m, q = new()
            smear(q, st["bars"]["x1"] - 6, st["bars"]["y0"] + i * st["bars"]["step"], 14, st["bars"]["h"], np.random.default_rng(20 + i), 26, 0)
            paint(im, m, PINK if i not in (0, 1) else BLUE, 7, side, 1.0)
    elif active == "kinds":
        m, q = new()
        poly(q, [(-20, -20), (1096, -20), (1090, 560), (-20, 560)])
        r2 = np.random.default_rng(12)
        x = 6
        while x < 1080:
            w = r2.uniform(26, 58)
            drip(q, x + w / 2, 500, r2.choice([r2.uniform(575, 610), r2.uniform(610, 690)]), w * 0.8, w * 0.8)
            x += w
        down = grain((H * S, W * S), rng, 7 * S, 220 * S)
        paint(im, m, "#2B49D8", 13, down, 0.35)
        lines(d, 40, 62, "Graphic design shouts,", 50, "#FFFFFF")
        lines(d, 40, 118, "photographs whisper", 50, "#FFFFFF")
    elif active == "artists":
        r2 = np.random.default_rng(31)
        for c, x, y, r in ((PINK, 1010, 92, 74), (TURQ, 838, 84, 42), (YELLOW, 1046, 236, 34), (RED, 868, 206, 24)):      # thrown paint
            m, q = new()
            blob(q, x, y, r, r * 0.92)
            for _ in range(15):
                a, t = r2.uniform(0, 6.283), r2.uniform(1.1, 1.75)
                e = r2.uniform(3, 11) * r / 70
                px, py = x + r * t * math.cos(a), y + r * t * math.sin(a)
                blob(q, px, py, e)
                if t < 1.45:
                    q.line((x * S, y * S, px * S, py * S), fill=255, width=int(e * 0.9 * S))
            paint(im, m, c, 13)
        lines(d, 40, 60, "No colour, all colour", 50)
        lines(d, 42, 112, "James Gillray's prints: 99% in a strong colour. Ansel Adams' photographs: none.", 16, "#55555E")
    else:
        m, q = new()
        smear(q, -20, 18, 640, 74, rng, 90, 0)
        paint(im, m, RED if active == "about" else "#9A9AA6", 11, side, 0.5)
        lines(d, 44, 56, "About" if active == "about" else "Details", 44, "#FFFFFF")
    tubes(im, st, keys, active)


# where Power BI draws the columns and bars (measured on a photograph), so that the paint meets them; len = works of the whole collection by colour
STYLE["drip"] = dict(x0=273.0, step=114.6, w=63, top=127.5, scale=0.02558, len=[9058, 20878, 11277, 874, 2585, 3510, 80, 682])
STYLE["bars"] = dict(x1=1087, y0=164.3, step=30.4, h=14.4)
