"""Dinosaurs: a hot sunset over coloured rock layers, a long-neck and a horned one walk past, the pages are speckled eggs of different colours."""
import math
import random

from pbiart_scenes import S, H, W, box, fit, gradient, oval, poly, tabs, write

EGGS = ["#C2410C", "#0F766E", "#7C3AED", "#B91C5C", "#1D4ED8", "#3F7D20", "#92400E"]
STYLE = dict(tabs=dict(x=22, y=72, w=162, h=38, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#3B1C4A", TEAL="#C2410C", ACCENT="#0F766E", INK="#2C1B36", MUTED="#75617E", BG="#FFF4DF", CARD="#FFFFFF", EDGE="#F2D9AE",
             nav_text="#FFFFFF", nav_active_text="#3B1C4A", radius=14, border=1, dark=False, title_card=False, top_slicers=False, callout="TEAL", heat=("#FFFDF5", "#FFD166", "#F9844A"), heat_text="ink", donut_bottom=True,
             series=["#E4572E", "#17A398", "#8E5BD9", "#F2A900", "#D6336C", "#2F7FD6", "#6AA329", "#9A7B5B"])


def limb(d, pts, w0, w1, fill):
    """A thick line that gets thinner, for necks, tails and legs."""
    out = []
    for (a, b), (c, e) in zip(pts, pts[1:]):
        out += [(a + (c - a) * t / 12, b + (e - b) * t / 12) for t in range(12)]
    out.append(pts[-1])
    for i, (x, y) in enumerate(out):
        oval(d, x, y, (w0 + (w1 - w0) * i / len(out)) / 2, fill)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 64, "#FF7B54", "#FFD56B")
    oval(d, 846, 40, 27, "#FFF3B8")
    poly(d, ((905, 64), (960, 16), (984, 16), (1046, 64)), "#A23B72")
    poly(d, ((955, 20), (960, 16), (984, 16), (990, 21), (980, 30), (972, 22), (964, 33)), "#FFB000")
    for i, r in enumerate((6, 8, 11)):
        oval(d, 976 + i * 13, 9 - i * 2, r, "#C9708F")
    rnd = random.Random(7)
    for k, (y, c) in enumerate(((58, "#6A994E"), (68, "#F4A259"), (80, "#E76F51"), (92, "#B5487A"), (105, "#5B3A8C"))):           # rock layers
        poly(d, [(x, y + 3 * math.sin(x / (90 + 17 * k) + k * 2)) for x in range(0, W + 1, 8)] + [(W, 118), (0, 118)], c)
    n = "#1F6F5C"                                                                                                               # the long-neck
    limb(d, ((1130, 37), (1160, 30), (1180, 12), (1196, 7)), 13, 6, n)
    limb(d, ((1092, 38), (1066, 44), (1040, 57)), 14, 2, n)
    d.ellipse((1082 * S, 25 * S, 1142 * S, 54 * S), fill=n)
    for x in (1094, 1105, 1121, 1132):
        limb(d, ((x, 44), (x, 61)), 8, 7, n)
    d.ellipse((1190 * S, 2 * S, 1207 * S, 11 * S), fill=n)
    t = "#7A2E8E"                                                                                                               # the horned one
    d.ellipse((1216 * S, 35 * S, 1256 * S, 57 * S), fill=t)
    limb(d, ((1252, 46), (1270, 56)), 9, 2, t)
    for x in (1224, 1232, 1245, 1251):
        limb(d, ((x, 50), (x, 61)), 6, 6, t)
    poly(d, ((1222, 30), (1212, 26), (1208, 44), (1220, 50)), "#F2A900")
    d.ellipse((1196 * S, 38 * S, 1220 * S, 53 * S), fill=t)
    poly(d, ((1206, 40), (1196, 27), (1211, 38)), "#FFF3D6")
    poly(d, ((1199, 42), (1192, 36), (1203, 40)), "#FFF3D6")
    write(d, 24, 31, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 780), "#3B1C4A")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        box(d, x + 2, y + 3, w, h, "#3B1C4A", 19)
        box(d, x, y, w, h, "#FFF3B8" if on else EGGS[i % 7], 19, "#FFFFFF", 2)
        for _ in range(9):
            side = rnd.choice((rnd.uniform(9, 26), rnd.uniform(w - 26, w - 9)))
            oval(d, x + side, y + rnd.uniform(9, h - 9), rnd.uniform(1.2, 2.8), EGGS[_ % 7] if on else "#FFE9B0")
    box(d, 0, 118, W, H, st["BG"])
