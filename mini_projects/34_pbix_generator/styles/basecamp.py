"""Sunrise at a base camp: a great peak with a glowing face, prayer flags, small tents with light inside, and every page is a big tent (mountains)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#2B1B4D"
COL = ["#E4432D", "#F2A900", "#12909E", "#D6246E", "#3D5BD9", "#2E9E5B", "#8E3CC7"]
STYLE = dict(tabs=dict(x=24, y=86, w=160, h=30, dx=177, dy=0), top=130, font="Verdana", NAVY=NAVY, TEAL="#3D5BD9", ACCENT="#D6246E", INK="#2B1B4D", MUTED="#6B5B84", BG="#FBEFE9", CARD="#FFFFFF",
             EDGE="#E9CFC6", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#2B1B4D", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"], nav_active_text="#2B1B4D", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD48A", "#F48FB0"), heat_text="ink", donut_bottom=True, series=["#2E9E5B", "#8CBF26", "#F2C230", "#F58A1F", "#E4432D", "#D6246E", "#8E3CC7", "#3D5BD9", "#12B0CC"])


def tent(d, x, y, w, h, c, dark, glow="#FFE9A8"):
    """A small ridge tent that stands on y, with an open door full of light."""
    poly(d, [(x, y), (x + w * 0.36, y - h), (x + w, y)], c)
    poly(d, [(x + w * 0.36, y - h), (x + w * 0.74, y - h * 0.92), (x + w * 1.22, y - 1), (x + w, y)], dark)
    poly(d, [(x + w * 0.24, y), (x + w * 0.37, y - h * 0.68), (x + w * 0.58, y)], glow)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 78, "#FFC27D", "#FFE9D6")
    oval(d, 742, 50, 20, "#FFF3C2")
    for pts, c in (([(560, 92), (640, 46), (690, 62), (752, 36), (820, 66), (880, 44), (960, 92)], "#D9A5C0"), ([(1040, 92), (1110, 40), (1164, 60), (1222, 30), (W, 54), (W, 92)], "#D9A5C0")):
        poly(d, pts, c)                                                                         # far ranges
    peak = [(800, 100), (860, 72), (905, 50), (938, 38), (974, 8), (990, 4), (1012, 20), (1046, 34), (1090, 62), (1140, 78), (1180, 100)]
    poly(d, peak, "#7E5AA6")                                                                    # the great peak: shade, then the side in the sun
    poly(d, [(800, 100), (860, 72), (905, 50), (938, 38), (974, 8), (990, 4), (982, 26), (994, 42), (970, 62), (986, 100)], "#F27B5E")
    poly(d, [(905, 50), (938, 38), (974, 8), (990, 4), (982, 26), (966, 32), (956, 44), (938, 46), (926, 56)], "#FFE3D0")
    poly(d, [(990, 4), (1012, 20), (1046, 34), (1034, 42), (1016, 36), (1004, 46), (994, 30), (982, 26)], "#C9B8E8")
    for a, b in (((930, 60), (904, 92)), ((958, 50), (944, 92)), ((1024, 46), (1052, 88)), ((1070, 58), (1104, 88))):
        d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill="#5F4189" if a[0] > 990 else "#D65B4A", width=2 * S)
    ground = [(0, 82)] + [(x, 71 + 2.4 * math.sin(x / 61) + 2 * math.sin(x / 23)) for x in range(0, W + 1, 12)] + [(W, 120), (0, 120)]
    poly(d, ground, "#8B6C8E")
    rnd = random.Random(4)
    for _ in range(90):
        x = rnd.uniform(0, W)
        oval(d, x, rnd.uniform(86, 116), rnd.uniform(0.8, 2.2), rnd.choice(["#A588A6", "#6F5274", "#BFA3B8"]))
    for x, y, w, h, c, k in ((q, y - 6, w, h, c, k) for q, y, w, h, c, k in ((604, 76, 34, 21, "#F2A900", "#C98600"), (668, 79, 28, 17, "#12909E", "#0B6872"), (1126, 77, 34, 21, "#E4432D", "#AE2C1B"), (1186, 80, 28, 17, "#2E9E5B", "#1E7340"), (1232, 76, 32, 20, "#3D5BD9", "#2A41A6"))):
        tent(d, x, y, w, h, c, k)
    poly(d, [(822, 80), (823.5, 80), (823.5, 38), (822, 38)], NAVY)                             # the pole of the prayer flags
    for p, q in (((823, 39), (618, 48)), ((823, 39), (900, 70))):
        n = 16 if q[0] < p[0] else 7
        pt = [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n + 9 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        d.line([(a * S, b * S) for a, b in pt], fill=NAVY, width=S)
        for i, ((a, b), (e, f)) in enumerate(zip(pt, pt[1:])):
            u, v = a + (e - a) * 0.12, a + (e - a) * 0.88
            poly(d, [(u, b), (v, f), (v, f + 7), (u, b + 7)], ["#3D5BD9", "#FFFFFF", "#E4432D", "#2E9E5B", "#F2C230"][i % 5])
    write(d, 24, 32, title, fit(d, title, "verdanab.ttf,arialbd.ttf", 25, 560), NAVY)
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):                              # the big tents
        on = k == active
        dome = lambda g: [(x - g, y + h + g * 0.3), (x + 7 - g, y + 13), (x + 20, y + 3 - g), (x + 42, y - 1 - g), (x + w - 42, y - 1 - g), (x + w - 20, y + 3 - g), (x + w - 7 + g, y + 13), (x + w + g, y + h + g * 0.3)]
        for q, f in ((x - 7, 1), (x + w + 7, -1)):                                              # guy lines
            d.line([(q * S, (y + h) * S), ((q + f * 17) * S, (y + 8) * S)], fill="#F6E4D8", width=S)
        poly(d, dome(2.6), "#FFFFFF" if not on else c)
        poly(d, dome(0), "#FFF6DC" if on else c)
        poly(d, [(x + w * 0.5 - 7, y - 1), (x + w * 0.5, y - 6), (x + w * 0.5 + 7, y - 1)], c)
        for q in (x + 11, x + w - 11):
            d.line([(q * S, (y + h - 1) * S), ((q + (9 if q < x + 50 else -9)) * S, (y + 3) * S)], fill=c if on else "#FFFFFF", width=S)
        box(d, x, y + h - 3, w, 3, c)
    box(d, 0, 118, W, H, st["BG"])
