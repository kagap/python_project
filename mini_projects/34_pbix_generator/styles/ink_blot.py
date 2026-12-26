"""White paper and one enormous glossy blot of oil, another shape on every page, with an iridescent rim; the pages are drops of oil at the lower left."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, write

OIL = "#0B0B0E"
DROPS = [(48 + 70 * i, 676 + (6 if i % 2 else -6)) for i in range(6)]
SANS, HEAVY = "framd.ttf,arial.ttf", "ariblk.ttf"
STYLE = dict(tab_boxes=[[x - 34, y - 11, 68, 24] for x, y in DROPS], tab_size=9, body=[40, 118, 1200, 500], font="Arial", NAVY=OIL, TEAL="#1AA6A6", ACCENT="#C8329F", INK=OIL, MUTED="#55565E", BG="#FFFFFF", CARD="#FFFFFF", EDGE="#FFFFFF",
             nav_text="#FFFFFF", nav_active_text="#6FF0E6", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#B9E9E6", "#8B6CF6"), heat_text="ink", donut_bottom=True, series=["#FFFFFF", "#2FD3CF", "#FF62C8", "#F4C430", "#9B7BFF", "#7CE38B", "#8A8F98", "#1AA6A6"])
PETROL = np.array([(255, 255, 255), (250, 214, 96), (255, 120, 170), (190, 90, 230), (70, 110, 240), (40, 200, 215), (90, 225, 150), (250, 214, 96), (225, 70, 180), (60, 40, 120), (11, 11, 14)], float)


def blot(im, shapes, blur=16, rim=0.42, seed=1):
    """shapes = [("o", cx, cy, rx, ry), ("p", [(x, y), ...])] on the page grid; they melt together like a liquid."""
    m = Image.new("L", (W, H), 0)
    q, rnd = ImageDraw.Draw(m), random.Random(seed)
    for s in shapes:
        if s[0] == "o":
            q.ellipse((s[1] - s[3], s[2] - s[4], s[1] + s[3], s[2] + s[4]), fill=255)
        else:
            q.polygon(s[1], fill=255)
    f, r = np.asarray(m, float) / 255, 3 * blur                                  # a soft blur in real numbers, with the edges of the page repeated
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / blur) ** 2)
    for axis in (0, 1):
        p = np.pad(f, [(r, r) if i == axis else (0, 0) for i in (0, 1)], mode="edge")
        f = sum(w * np.take(p, range(j, j + m.size[1 - axis]), axis=axis) for j, w in enumerate(g / g.sum()))
    f = np.asarray(Image.fromarray(f.astype(np.float32)).resize(im.size, Image.BICUBIC), float)
    yy, xx = np.mgrid[0:im.size[1], 0:im.size[0]] / S
    a, b = rnd.random() * 6, rnd.random() * 6
    f = f + 0.035 * np.sin(xx / 71 + a) * np.sin(yy / 53 + b) * (f > 0.02) * (f < 0.98)
    width = rim * (0.75 + 0.45 * np.sin(xx / 137 + b) * np.cos(yy / 101 + a))
    width = np.minimum(width, 0.45)                                            # keep the paper clean
    u = np.clip((f - (0.5 - width)) / width, 0, 1) * (len(PETROL) - 1)          # 0 = paper, 1 = oil
    i = np.minimum(u.astype(int), len(PETROL) - 2)
    t = (u - i)[..., None]
    col = PETROL[i] * (1 - t) + PETROL[i + 1] * t
    gy, gx = np.gradient(f)
    n = np.sqrt(gx * gx + gy * gy) + 1e-6
    light = np.clip((gx + gy) / n / 1.414, 0, 1) ** 10                         # a gleam on the edge that faces the upper left
    band = np.exp(-(((f - 0.86) / 0.05) ** 2))
    col += ((light * band)[..., None]) * (np.array([235, 245, 255]) - col) * 0.85
    paper = np.asarray(im, float)
    on = (u > 0.02)[..., None]
    im.paste(Image.fromarray(np.where(on, col, paper).clip(0, 255).astype("uint8")), (0, 0))


def drops(im, d, keys, active):
    for (x, y), k in zip(DROPS, keys):
        r = 31
        if k == active:
            for j, c in enumerate(("#FAD660", "#FF78AA", "#466EF0", "#28C8D7")):
                q = r + 7 - 1.8 * j
                d.ellipse(((x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S), fill=c)
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=OIL)
        d.arc(((x - 24) * S, (y - 25) * S, (x + 24) * S, (y + 23) * S), 200, 262, fill="#E8F2FA", width=2 * S)


SHAPES = {
    "map": [("o", 1170, 260, 110, 190), ("o", 460, 110, 130, 90), ("o", 800, 320, 440, 285), ("o", 560, 200, 200, 170), ("o", 1080, 420, 210, 200), ("o", 480, 470, 130, 120), ("o", 1010, 130, 210, 110), ("o", 930, 590, 170, 80), ("o", 340, 560, 22, 22), ("o", 620, 672, 30, 26), ("o", 1240, 96, 26, 26), ("o", 1130, 676, 16, 16)],
    "size": [("p", [(-60, -60), (1340, -60), (1340, 500), (-60, 470)]), ("o", 90, 480, 60, 90), ("o", 250, 470, 90, 50), ("o", 420, 500, 45, 80), ("o", 560, 470, 90, 40), ("o", 1010, 480, 120, 40), ("o", 1200, 520, 56, 130), ("o", 1200, 690, 16, 20), ("o", 420, 610, 11, 14)],
    "fuel": [("o", 250, 470, 200, 105), ("o", 640, 420, 620, 175), ("o", 260, 390, 230, 160), ("o", 1040, 440, 230, 190), ("o", 700, 330, 330, 120), ("o", 760, 620, 60, 26), ("o", 1180, 180, 26, 20), ("o", 1236, 206, 11, 10)],
    "whales": [("o", 610, 400, 420, 180), ("o", 400, 400, 260, 172), ("p", [(820, 260), (1010, 330), (1130, 270), (1160, 200), (1190, 205), (1150, 340), (1010, 470), (820, 540)]), ("p", [(1165, 225), (1050, 130), (1010, 90), (1110, 96), (1172, 150), (1230, 84), (1290, 90), (1262, 140), (1195, 225)]),
               ("p", [(440, 540), (560, 550), (640, 640), (650, 690), (540, 650)])],
    "details": [("o", 1240, -10, 190, 88), ("o", 1080, 14, 90, 40), ("o", 960, 34, 12, 12)],
    "about": [("o", 1180, 700, 230, 80), ("o", 980, 710, 130, 36), ("o", 820, 690, 14, 12)],
}


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, "#FFFFFF")
    blot(im, SHAPES.get(active, []), seed=len(active), blur=11 if active == "whales" else 18)
    d = ImageDraw.Draw(im)
    if active == "map":
        write(d, 28, 78, "4,953", fit(d, "4,953", HEAVY, 100, 272), OIL)
        write(d, 32, 148, "calls about spills", font(SANS, 24), OIL)
        write(d, 32, 176, "and other trouble", font(SANS, 24), OIL)
    elif active == "size":
        write(d, 44, 50, "Most spills are small.", font(SANS, 34), "#FFFFFF")
        write(d, 44, 88, "A few are giants.", font(SANS, 34), "#6FF0E6")
        write(d, 640, 584, "3,500", fit(d, "3,500", HEAVY, 130, 330), OIL)
    elif active == "fuel":
        write(d, 30, 92, "Diesel", font(HEAVY, 130), OIL)
        write(d, 580, 66, "leads the log, ahead of crude oil", font(SANS, 26), OIL)
    elif active == "whales":
        write(d, 28, 92, "54", font(HEAVY, 130), OIL)
        write(d, 250, 62, "calls were about", font(SANS, 30), OIL)
        write(d, 250, 100, "a whale", font(SANS, 30), "#C8329F")
        d.ellipse((222 * S, 356 * S, 238 * S, 372 * S), fill="#FFFFFF")
        d.ellipse((227 * S, 361 * S, 234 * S, 368 * S), fill=OIL)
    else:
        write(d, 40, 62, "The log" if active == "details" else "What is counted", font(HEAVY, 44), OIL)
    drops(im, d, keys, active)
