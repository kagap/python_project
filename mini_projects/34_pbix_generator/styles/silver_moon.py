"""Black and silver: one huge Moon on each page, lit from real crater positions (silver_moon.dat, written by prep_MoonCraters.py); the pages are the phases of the Moon in a vertical arc."""
import math
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

from pbiart_scenes import H, S, W, box, fit, font, tabs, write

INK, DIM, LINE = "#F1F3F5", "#A9AFB6", "#4A4F55"
THIN, TECH = "segoeuil.ttf", "bahnschrift.ttf"
MOONS = [(1150 + round(34 * math.sin(math.pi * i / 6)), 96 + i * 88) for i in range(7)]                    # the arc of the phases
STYLE = dict(tab_boxes=[[x - 47, y + 19, 94, 20] for x, y in MOONS], tab_size=9, body=[130, 130, 940, 560], font="Bahnschrift", NAVY="#000000", TEAL="#C9CED3", ACCENT="#FFFFFF", INK=INK, MUTED=DIM, BG="#000000", CARD="#0B0C0E", EDGE="#000000",
             nav_text=DIM, nav_active_text="#FFFFFF", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#111315", "#7B828A", "#FFFFFF"), heat_text="ink", donut_bottom=True, series=["#E3E6E9", "#8D949B", "#C2C7CC", "#6C737A", "#FFFFFF", "#A6ACB2", "#555B61", "#D3D7DB"])
_ART = {}


def art():
    if not _ART:
        b = zlib.decompress((Path(__file__).parent / "silver_moon.dat").read_bytes())
        n = struct.unpack("<I", b[:4])[0]
        c = np.frombuffer(b, "<i2", n * 3, 4).reshape(n, 3)
        g = np.log(np.frombuffer(b, "<u2", 90 * 180, 4 + n * 6).reshape(90, 180).astype(float) + 1)
        for _ in range(3):                                          # a soft picture of the crater density: the lava plains have few craters and stay dark
            g = (g + np.roll(g, 1, 1) + np.roll(g, -1, 1) + np.vstack([g[1:], g[-1:]]) + np.vstack([g[:1], g[:-1]])) / 5
        lo, hi = np.percentile(g, [4, 88])
        _ART.update(c=c, g=np.clip((g - lo) / (hi - lo), 0, 1))
    return _ART["c"], _ART["g"]


def moon(im, cx, cy, r, lon0, light, lat0=0, gain=1.0, floor=0.0):
    """Paint the Moon with its middle at cx, cy; light = direction of the Sun (right, up, to the viewer)."""
    c, g = art()
    x0, y0, x1, y1 = (max(0, int((cx - r) * S)), max(0, int((cy - r) * S)), min(W * S, int((cx + r) * S) + 1), min(H * S, int((cy + r) * S) + 1))
    R = r * S
    xs, ys = (np.arange(x0, x1) - cx * S) / R, (cy * S - np.arange(y0, y1)) / R
    X, Y = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))
    q = X * X + Y * Y
    on = q < 1
    Z = np.sqrt(np.clip(1 - q, 0, 1))
    a = math.radians(lat0)
    lat = np.degrees(np.arcsin(np.clip(Y * math.cos(a) + Z * math.sin(a), -1, 1)))
    lon = (np.degrees(np.arctan2(X, Z * math.cos(a) - Y * math.sin(a))) + lon0 + 180) % 360 - 180
    fy, fx = np.clip((lat + 90) / 2 - 0.5, 0, 88.99), ((lon + 180) / 2 - 0.5) % 180
    iy, ix = fy.astype(int), fx.astype(int) % 180
    ty, tx, jx = fy - iy, fx - np.floor(fx), (ix + 1) % 180
    base = (g[iy, ix] * (1 - tx) + g[iy, jx] * tx) * (1 - ty) + (g[iy + 1, ix] * (1 - tx) + g[iy + 1, jx] * tx) * ty
    h = np.zeros_like(X)                                              # relief in units of the radius
    la, lo, d = np.radians(c[:, 0] / 300), np.radians(c[:, 1] / 180 - lon0), c[:, 2] / 10 / 2 / 1737.4
    px, u, v = np.cos(la) * np.sin(lo), np.sin(la), np.cos(la) * np.cos(lo)
    py, pz = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
    for x, y, z, k in zip(px, py, pz, d):
        if z < 0.03 or k * R < 2 or k > 0.16:
            continue
        m = 1.5 * k
        i0, i1, j0, j1 = np.searchsorted(-ys, [-(y + m), -(y - m)]).tolist() + np.searchsorted(xs, [x - m, x + m]).tolist()
        if i1 - i0 < 3 or j1 - j0 < 3:
            continue
        dx, dy, rr = X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y, math.hypot(x, y) + 1e-6
        t = np.hypot((dx * x + dy * y) / rr / max(z, 0.12), (dy * x - dx * y) / rr) / k
        deep = 0.17 * min(k, 0.0062 + 0.12 * k)
        h[i0:i1, j0:j1] += deep * np.where(t < 1, np.clip((t * t - 0.35) / 0.65, 0, 1) * 1.35 - 1, 0.35 * np.clip((1.5 - t) / 0.5, 0, 1) ** 2)
    gy, gx = np.gradient(h, 1 / R)
    nx, ny, nz = X - gx * 2.2, Y + gy * 2.2, Z
    s = np.sqrt(nx * nx + ny * ny + nz * nz)
    L = np.array(light, float) / np.linalg.norm(light)
    lit = np.clip((nx * L[0] + ny * L[1] + nz * L[2]) / s, 0, None) ** 0.75
    val = np.clip(((0.36 + 0.64 * base) * lit * gain + floor) * 238, 0, 250)
    edge = np.clip((1 - np.sqrt(q)) * R / 2.5, 0, 1)
    px8 = (val * edge * on)[..., None] * np.array([0.985, 0.995, 1.0])
    old = np.asarray(im.crop((x0, y0, x1, y1)), float) * (1 - (edge * on))[..., None]
    im.paste(Image.fromarray(np.clip(px8 + old, 0, 255).astype("uint8")), (x0, y0))


def phase(d, x, y, r, k, n, on):
    """A small moon: phase k of n, from new to full and back."""
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill="#24272A")
    f = (k + 1) / (n + 1)                                             # 0 new, 0.5 full, 1 new
    pts = []
    for i in range(61):
        t = math.pi * i / 60 - math.pi / 2
        pts.append((x + r * math.cos(t) * (1 if f <= 0.5 else math.cos(2 * math.pi * f) * -1), y + r * math.sin(t)))
    for i in range(60, -1, -1):
        t = math.pi * i / 60 - math.pi / 2
        pts.append((x + r * math.cos(t) * (math.cos(2 * math.pi * f) if f <= 0.5 else -1), y + r * math.sin(t)))
    d.polygon([(p * S, q * S) for p, q in pts], fill="#F4F6F8" if on else "#A4AAB0")
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline="#F4F6F8" if on else "#7B828A", width=S)
    if on:
        d.ellipse([(x - r - 5) * S, (y - r - 5) * S, (x + r + 5) * S, (y + r + 5) * S], outline="#F4F6F8", width=2)


def hair(d, *p, fill=LINE):
    d.line([v * S for v in p], fill=fill, width=2)


def scene(im, d, st, keys, active, title, data):
    if active == "near":
        moon(im, 717.5, 362, 333, 0, (-0.55, 0.45, 0.7), gain=0.5)
        write(d, 40, 70, "The near side", font(THIN, 40), INK)
        write(d, 40, 112, "THE MOON DRAWN BY ITS CRATERS", font(TECH, 12), DIM)
        hair(d, 40, 142, 330, 142)
        hair(d, 40, 372, 330, 372)
        for y in range(60, 661, 50):
            hair(d, 1070, y, 1080 if (y - 60) % 100 else 1090, y)
        hair(d, 1070, 60, 1070, 660)
    elif active == "far":
        moon(im, 330, -330, 660, 180, (0.55, -0.5, 0.62), gain=1.25)
        write(d, 1080, 176, "The far side", font(THIN, 54), INK, "rm")
        write(d, 1080, 222, "TOOK TWICE AS MANY BIG HITS", font(TECH, 15), DIM, "rm")
        hair(d, 740, 250, 1080, 250)
    elif active == "depth":
        moon(im, 420, 372, 400, 0, (-1, 0.12, -0.8), gain=2.6)
        write(d, 1080, 66, "Bowls and plates", font(THIN, 46), INK, "rm")
        hair(d, 700, 100, 1080, 100)
        hair(d, 850, 330, 1080, 330)
    elif active == "age":
        write(d, 440, 70, "Old scars, few new ones", font(THIN, 46), INK)
        hair(d, 440, 106, 1080, 106)
        moon(im, 0, 360, 346, 0, (0.7, 0.3, 0.75), gain=0.42)
    elif active == "names":
        moon(im, 520, 1636, 1130, 180, (-0.75, 0.66, 0.35), lat0=-34, gain=1.3)
        write(d, 40, 62, "Two rounds of names", font(THIN, 46), INK)
        write(d, 1080, 72, "BY TELESCOPE IN 1935, BY SPACECRAFT IN 1970", font(TECH, 14), DIM, "rm")
        hair(d, 40, 100, 1080, 100)
    else:
        moon(im, -480, 360, 580, 0 if active == "details" else 180, (0.75, 0.4, 0.4), gain=1.1)
        write(d, 134, 64, title, fit(d, title, THIN, 36, 900), INK)
        hair(d, 134, 100, 1070, 100)
    b = tabs(st, len(keys))
    for (x0, y0, w, _), (x1, y1, *_r) in zip(b, b[1:]):                 # the arc between the moons
        hair(d, x0 + w / 2, y0 + 22, x1 + w / 2, y1 - 40)
    for i, (x, y, w, _) in enumerate(b):
        d.rectangle([(x + 6) * S, (y - 1) * S, (x + w - 6) * S, (y + 19) * S], fill="#000000")
        phase(d, x + w / 2, y - 19, 15, i, len(keys), keys[i] == active)
