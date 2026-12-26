"""An International Style poster: one leaning axis, a white slab that slides down from page to page over red or over a grainy black and white mountain, strict type in two sizes; the pages are a plain column of words on the axis."""
import math

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import FONTS, H, S, W, box, font, poly, tabs

INK, RED, PAPER = "#0B0B0B", "#E2001A", "#FFFFFF"
LEAN = 0.14                                               # the lean of the axis: x falls by this much for each step of y
ANGLE = math.degrees(math.atan(LEAN))
AXIS = lambda y: 1130 - LEAN * y
BIG, SMALL = 74, 17
TABS = [[AXIS(262 + i * 36) + 16, 248 + i * 36, 124, 30] for i in range(7)]
STYLE = dict(tab_boxes=TABS, tab_size=12, body=[40, 112, 980, 580], font="Arial", NAVY=INK, TEAL=INK, ACCENT=RED, INK=INK, MUTED="#3C3C3C", BG=PAPER, CARD=PAPER, EDGE=PAPER,
             nav_text=PAPER, nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#F4A3A8", "#E2001A"), heat_text="ink", series=[RED, INK, "#8C8C8C", "#C4C4C4", "#5A5A5A", "#F08A90", "#2E2E2E", "#E0E0E0"])


def noise(rng, n, cells):
    """Smooth random hills on a square of n points."""
    g = rng.random((cells + 1, cells + 1))
    t = np.linspace(0, cells, n, endpoint=False)
    i = t.astype(int)
    f = t - i
    f = f * f * f * (f * (f * 6 - 15) + 10)
    a, b = g[i][:, i], g[i][:, i + 1]
    c, e = g[i + 1][:, i], g[i + 1][:, i + 1]
    fx, fy = f[None, :], f[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + e * fx) * fy


def mountain(seed=5, n=2048, w=1920, h=1080):
    """A drawn mountain range that looks like a hard black and white photograph: ridges from noise, light from the left, snow, rock and grain."""
    rng = np.random.default_rng(seed)
    z, amp, last = np.zeros((n, n)), 1.0, 1.0
    for cells in (5, 10, 20, 40, 80, 160, 320, 640):
        r = (1 - np.abs(2 * noise(rng, n, cells) - 1)) ** 1.3
        z += amp * r * last
        last, amp = np.clip(r * 1.5, 0, 1), amp * 0.46
    near = np.clip((n - 40 - np.arange(n)) / 1050, 0, 1)[:, None]                 # the ground falls away in front of the camera
    z = (z - z.min()) / (z.max() - z.min()) * 560 * near ** 0.8
    gy, gx = np.gradient(z)
    size = np.sqrt(gx ** 2 + gy ** 2 + 1)
    light = np.clip((gx * 0.75 + gy * 0.10 + 0.52) / size, 0, 1)                 # from the left, low
    rock = np.clip((np.hypot(gx, gy) - 1.25 - 0.5 * noise(rng, n, 400)) / 0.5, 0, 1)
    tone = (0.10 + 1.10 * light) * (1 - 0.55 * rock)
    x = np.arange(w)
    out, top = np.full((h, w), -1.0), np.full(w, float(h))
    rows = np.arange(h)[:, None]
    for dist in np.geomspace(620, 2000, 1500):
        px, py = n / 2 + (x - w / 2) / w * dist * 1.02, np.full(w, n + 560 - dist)
        a, b = np.clip(px.astype(int), 0, n - 2), int(np.clip(py[0], 0, n - 2))
        u, v = px - a, py[0] - b
        mixed = lambda q: (q[b, a] * (1 - u) + q[b, a + 1] * u) * (1 - v) + (q[b + 1, a] * (1 - u) + q[b + 1, a + 1] * u) * v
        level = h * 0.36 + (390 - mixed(z)) * 1750 / dist
        far = (dist - 620) / 1380
        shade = np.clip(mixed(tone), 0, 1.1) * (1 - 0.25 * far) + 0.12 * far
        lo, hi = int(max(level.min(), 0)), int(min(top.max(), h)) + 1
        if lo < hi:
            q = rows[lo:hi]
            out[lo:hi] = np.where((q >= level) & (q < top), shade, out[lo:hi])
        top = np.minimum(top, level)
    sky = out < 0
    out = np.where(sky, 0.045, np.clip((out - 0.07) * 1.3, 0, 1) ** 0.95) + rng.normal(0, 0.06, (h, w))
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert("RGB")


def photo(im, seed, down):
    """The mountain, moved down by some points, to the left of the axis; the rest of the page is red."""
    im.paste(Image.new("RGB", im.size, "#0C0C0C"), (0, 0))
    im.paste(mountain(seed).resize((W * S, H * S), Image.BICUBIC), (0, down * S))
    poly(ImageDraw.Draw(im), [(AXIS(0), 0), (W, 0), (W, H), (AXIS(H), H)], RED)


def slab(d, top, bottom, left=None):
    """The white slab between two lines that stand square on the axis."""
    x0 = (lambda y: -10) if left is None else (lambda y: left - LEAN * y)
    a = lambda y0, x: (y0 + LEAN * x)
    pts = []
    for y0, right in ((top, False), (top, True), (bottom, True), (bottom, False)):
        x = 0
        for _ in range(8):                                # the corner where the two lines meet
            x = AXIS(a(y0, x)) if right else x0(a(y0, x))
        pts.append((x, a(y0, x)))
    poly(d, pts, PAPER)


def lean(im, x, y, lines, size, fill, step=1.0, face="arialbd.ttf", tight=0.0):
    """Lines of type that stand square on the axis; x, y is the start of the first base line."""
    f = font(face, size)
    lay = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(lay)
    for i, line in enumerate(lines):
        px = x * S
        for ch in line:
            d.text((px, (y + i * size * step) * S), ch, font=f, fill=255, anchor="ls")
            px += d.textlength(ch, font=f) - tight * size * S
    im.paste(Image.new("RGB", im.size, fill), (0, 0), lay.rotate(-ANGLE, Image.BICUBIC, center=(x * S, y * S)))


def scene(im, d, st, keys, active, title, data):
    big = lambda x, y, lines, fill: lean(im, x, y, lines, BIG, fill, 0.94, tight=0.045)
    small = lambda x, y, lines, fill: lean(im, x, y, lines, SMALL, fill, 1.3)
    if active == "survival":
        photo(im, 21, 300)
        slab(d, -400, 440)
        big(44, 84, ["45%"], RED)
        small(48, 112, ["of the people who were caught alone", "and fully buried died."], INK)
        big(44, 252, ["2%"], INK)
        small(48, 280, ["died when they were caught alone", "and not fully buried."], INK)
        small(48, 356, ["All accidents, 1970 to 2025"], INK)
    elif active == "overview":
        box(d, 0, 0, W, H, RED)
        slab(d, -80, 556)
        big(44, 634, ["4,868 accidents"], PAPER)
    elif active == "compass":
        photo(im, 40, 180)
        slab(d, -400, 1200, 420)
        big(40, 78, ["Shaded", "slopes"], PAPER)
    elif active == "winters":
        box(d, 0, 0, W, H, RED)
        slab(d, 168, 1200)
        big(44, 84, ["99 deaths in one winter"], PAPER)
        small(48, 118, ["1950/51. In all, 58 of them died in buildings."], PAPER)
    elif active == "danger":
        photo(im, 33, 10)
        slab(d, 236, 1200)
        big(44, 84, ["Level 3 of 5"], PAPER)
        small(48, 118, ["Six in ten accidents with a known danger level", "happened at level 3, considerable."], PAPER)
    else:
        box(d, 0, 0, W, H, RED)
        slab(d, -400, 1200)
        big(44, 74, ["Details" if active == "details" else "About"], INK)
    x, y, w, h = tabs(st, len(keys))[keys.index(active)]
    poly(d, [(AXIS(y), y), (AXIS(y) + w + 14, y), (AXIS(y + h) + w + 14, y + h), (AXIS(y + h), y + h)], PAPER)
