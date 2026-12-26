"""Burnt paper: a night-black sheet with holes that fire has eaten into it. Behind the holes it is bright, and the chart lies in the bright part; the rim of a hole still glows. Wide thin capitals.
The pages are the sparks of one falling trajectory along the right edge."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, font, write

CHAR, PALE, EMBER, SOOT = "#0E0B0C", "#FFE3B0", "#FF7A1F", "#24100A"
THIN = "GOTHIC.TTF,segoeuil.ttf"
PATH = [(1152 - 62 * (i / 5) ** 1.7, 72 + i * 112) for i in range(6)]                                        # the sparks; the labels stand to their right
STYLE = dict(tab_boxes=[[x + 22, y - 13, 78, 26] for x, y in PATH], tab_size=11, body=[70, 128, 950, 520], font="Century Gothic", NAVY=SOOT, TEAL="#8F2B0C", ACCENT="#C8400E", INK=SOOT, MUTED="#5A3320", BG="#FFE3B0", CARD="#FFE9C2", EDGE="#E9B873",
             nav_text="#D9B48A", nav_active_text="#FFF3D6", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFE9C2", "#F39A3D", "#8F2B0C"), heat_text="ink", donut_bottom=True, series=["#8F2B0C", SOOT, "#C8400E", "#E0741A", "#6B4A38", "#A8641C", "#3F1A10", "#B98A5A"])
N = 2                                                                                                       # the fire is computed at twice the grid
YY, XX = np.mgrid[0:H * N, 0:W * N].astype("float32") / N
# for each page the holes: (left, top, width, height, roundness of the corners, wildness of the rim)
HOLES = dict(sky=[(32, 136, 1054, 552, 120, 15), (1030, 40, 46, 30, 15, 5)],
             one=[(50, 560, 1034, 114, 46, 7), (672, 26, 74, 600, 34, 8), (84, 206, 500, 262, 80, 12), (820, 470, 22, 17, 8, 4), (906, 420, 15, 13, 6, 3)],
             depth=[(40, 34, 690, 652, 170, 18), (786, 312, 300, 338, 80, 11), (752, 262, 20, 26, 9, 4)],
             years=[(40, 168, 1050, 292, 110, 15), (150, 506, 880, 176, 74, 11), (84, 560, 30, 38, 13, 5)],
             details=[(34, 100, 1022, 584, 70, 9)], about=[(34, 100, 1022, 584, 70, 9)])


def noise(rng, cells, octaves=4):
    out, k = np.zeros_like(XX), 1.0
    for _ in range(octaves):
        a = Image.fromarray((rng.random((max(2, cells * 9 // 16), cells)) * 255).astype("uint8")).resize((W * N, H * N), Image.BICUBIC)
        out += (np.asarray(a, dtype="float32") / 127.5 - 1) * k
        cells, k = cells * 2, k * 0.55
    return out


def burn(im, holes, seed):
    rng = np.random.default_rng(seed)
    coarse, fine = noise(rng, 16, 5), noise(rng, 90, 3)
    far = np.full_like(XX, 9999.0)
    for x, y, w, h, r, wild in holes:
        r = min(r, w / 2, h / 2)
        qx, qy = np.abs(XX - x - w / 2) - w / 2 + r, np.abs(YY - y - h / 2) - h / 2 + r
        d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r         # below 0 = inside the hole
        far = np.minimum(far, d + coarse * wild * 0.62 + fine * min(wild, 9) * 0.16)
    inside = np.clip(-far, 0, 400)
    ramp = lambda v, at, cols: np.stack([np.interp(v, at, [int(c[i:i + 2], 16) for c in cols]) for i in (1, 3, 5)], -1)
    light = ramp(inside + fine * 1.5, [0, 2.2, 6, 13, 30, 62, 140], ["#FFF6CF", "#FFC23A", "#FF7A1F", "#F7973F", "#FBC67C", "#FFDDA2", "#FFE8BF"])
    ash = 13 + fine * 2.4 + coarse * 2.2 + rng.normal(0, 1.3, XX.shape)                                      # the paper: black, with a grain
    vein = np.abs(noise(rng, 26, 4))
    sheet = np.stack([ash + 2, ash - 1, ash], -1)
    heat = np.exp(-np.clip(far, 0, None) / 17)[..., None] * np.array([150, 44, 6]) + np.exp(-np.clip(far, 0, None) / 4)[..., None] * np.array([110, 40, 4])
    crack = (np.clip(1 - vein / 0.045, 0, 1) * np.exp(-np.clip(far, 0, None) / 26))[..., None] * np.array([235, 96, 14])
    sheet = sheet + heat + crack
    a = np.clip(0.5 - far * N, 0, 1)[..., None]
    im.paste(Image.fromarray(np.clip(sheet * (1 - a) + light * a, 0, 255).astype("uint8")).resize((W * S, H * S), Image.LANCZOS))


def caps(d, x, y, text, size, fill, gap=0.22, names=THIN):
    f = font(names, size)
    for c in text:
        d.text((x * S, y * S), c, font=f, fill=fill, anchor="ls")
        x += d.textlength(c, font=f) / S + size * gap
    return x


def spark(im, items):
    lay = Image.new("RGB", (W, H))
    g = ImageDraw.Draw(lay)
    for x, y, r, c in items:
        g.ellipse((x - r * 2, y - r * 2, x + r * 2, y + r * 2), fill=c)
    lay = lay.filter(ImageFilter.GaussianBlur(7)).resize(im.size, Image.BICUBIC)
    im.paste(Image.fromarray(np.minimum(np.asarray(im, dtype="int16") + np.asarray(lay, dtype="int16"), 255).astype("uint8")))


def scene(im, d, st, keys, active, title, data):
    burn(im, HOLES.get(active, HOLES["about"]), 11 + keys.index(active))
    now = keys.index(active)
    spark(im, [(*PATH[now], 11, "#FF7A1F")] + [(x, y, 3, "#7A300A") for x, y in PATH])
    d = ImageDraw.Draw(im)
    for i in range(240):                                                                                     # the trajectory, brighter towards the open page
        t = i / 40
        if t > 5:
            break
        x, y = 1152 - 62 * (t / 5) ** 1.7, 72 + t * 112
        k = math.exp(-abs(t - now) * 0.9)
        r = 0.7 + 1.1 * k
        c = tuple(round(70 + (b - 70) * k) for b in (255, 150, 60))
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=c if k > 0.05 else (74, 50, 40))
    for i, (x, y) in enumerate(PATH):
        r = 7.5 if i == now else 3.4
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill="#FFF3D6" if i == now else "#E07A2C")
    if active == "sky":
        caps(d, 56, 104, "1,074 FIREBALLS", 74, PALE, 0.13)
        caps(d, 772, 104, "SINCE 1988, IN ALL", 15, "#F0A050", 0.22)
    elif active == "one":
        caps(d, 60, 92, "ONE OF THEM", 54, PALE, 0.2)
        caps(d, 60, 140, "WAS CHELYABINSK", 28, "#F0A050", 0.24)
    elif active == "depth":
        caps(d, 780, 92, "HOW", 58, PALE, 0.26)
        caps(d, 780, 152, "DEEP", 58, PALE, 0.26)
    elif active == "years":
        caps(d, 56, 104, "ANY YEAR, ANY HOUR", 60, PALE, 0.14)
    else:
        caps(d, 52, 72, title.upper(), 34, PALE, 0.2)
