"""A summer meadow: butterflies of all colours over flowers, every page button in the colour of another wing (butterflies)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FF8A1F", "#3FA7F5", "#FFD21F", "#F25C9A", "#5CC85A", "#B58BFF", "#FFFFFF"]
STYLE = dict(tabs=dict(x=22, y=68, w=160, h=36, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#3B1C5A", TEAL="#C2410C", ACCENT="#2F7DD1", INK="#2C1E3F", MUTED="#6E6080", BG="#FFF9E3", CARD="#FFFFFF",
             EDGE="#F1DC9C", nav_text="#2C1E3F", nav_active_text="#FFFFFF", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
             callout="INK", heat=("#FFFDF2", "#FFD21F", "#FF7F50"), heat_text="ink", donut_bottom=True,
             series=["#F27A0B", "#2F8FE6", "#D9A800", "#E0457F", "#3EA83C", "#8E5BE0", "#1FA8A0", "#B5482F"])


def fly(d, x, y, r, a, b, tilt=0.0):
    """A butterfly: two big and two small wings with spots, seen from above."""
    def spot(dx, dy, q, c):
        oval(d, x + (dx * math.cos(tilt) - dy * math.sin(tilt)) * r, y + (dx * math.sin(tilt) + dy * math.cos(tilt)) * r, q * r, c)

    def wing(pts, c):
        poly(d, [(x + (p * math.cos(tilt) - q * math.sin(tilt)) * r, y + (p * math.sin(tilt) + q * math.cos(tilt)) * r) for p, q in pts], c)
    for s in (-1, 1):
        wing([(0, 0), (s * 0.5, -1.0), (s * 1.35, -1.1), (s * 1.4, -0.5), (s * 0.9, 0.1)], "#2C1E3F")
        wing([(0, 0), (s * 0.55, -0.88), (s * 1.22, -0.98), (s * 1.25, -0.5), (s * 0.85, 0.0)], a)
        spot(s * 0.62, 0.45, 0.52, "#2C1E3F")
        spot(s * 0.62, 0.43, 0.42, b)
        spot(s * 0.95, -0.68, 0.16, "#FFFFFF")
        spot(s * 0.66, 0.48, 0.15, "#2C1E3F")
    for q in (-0.35, -0.1, 0.15, 0.4):
        spot(0, q, 0.12, "#2C1E3F")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#FFE36E", "#BDEB8A")
    rnd = random.Random(3)
    for x in range(0, W, 5):
        h = rnd.uniform(8, 24)
        d.line([(x * S, 118 * S), ((x + rnd.uniform(-5, 5)) * S, (118 - h) * S)], fill=rnd.choice(["#3E9B3A", "#66BC46", "#2F8032"]), width=round(1.8 * S))
    pal = ["#F25C9A", "#FFFFFF", "#8E5BE0", "#FF5A36", "#3FA7F5"]
    for i, x in enumerate(range(14, W, 44)):
        y, c = rnd.uniform(107, 114), pal[i % 5]
        for a in range(6):
            oval(d, x + 4.6 * math.cos(a * math.pi / 3), y + 4.6 * math.sin(a * math.pi / 3), 3.2, c)
        oval(d, x, y, 2.8, "#FFB300")
    for x, y, r, a, b, t in ((860, 34, 17, "#FF8A1F", "#FFD21F", -0.3), (938, 24, 12, "#3FA7F5", "#BFE3FF", 0.4), (1006, 38, 15, "#F25C9A", "#FFC2DA", -0.15), (1080, 24, 13, "#FFFFFF", "#D9F2C4", 0.3), (1150, 36, 18, "#8E5BE0", "#3FA7F5", -0.25), (1232, 26, 14, "#FF5A36", "#FFB300", 0.35)):
        fly(d, x, y, r, a, b, t)
    write(d, 24, 34, title, fit(d, title, "seguibl.ttf,segoeuib.ttf,arialbd.ttf", 28, 790), "#3B1C5A")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x, y, w, h, "#3B1C5A" if on else c, 10, c if on else "#3B1C5A", 3 if on else 1.3)
    box(d, 0, 118, W, H, st["BG"])
