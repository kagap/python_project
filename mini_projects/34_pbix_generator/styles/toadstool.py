"""A fairy-tale forest at sunset: toadstools of every colour in the moss, the caps with white spots are the pages (mushrooms)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#E63946", "#F4A300", "#8E4FD0", "#2A9D6F", "#E0558F", "#2F86C9", "#B5651D"]
STYLE = dict(tabs=dict(x=24, y=72, w=158, h=29, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#3A1F4D", TEAL="#C62F3B", ACCENT="#2A9D6F", INK="#38233F", MUTED="#7B6A80", BG="#FBF3EC", CARD="#FFFFFF",
             EDGE="#EBD5C8", nav_text="#FFFFFF", nav_active_text="#38233F", radius=16, border=1, dark=False, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#FFFAF3", "#FFC271", "#E8636B"), heat_text="ink", donut_bottom=True,
             series=["#B5651D", "#E63946", "#F4A300", "#2A9D6F", "#8E4FD0", "#E0558F", "#2F86C9", "#17A6A0", "#9AA0A6"])


def toadstool(d, x, y, r, cap, spots=True, stem="#FFF3DC"):
    """A mushroom that stands on y; r = half of the width of its cap."""
    poly(d, [(x - r * 0.26, y), (x - r * 0.18, y - r * 1.1), (x + r * 0.18, y - r * 1.1), (x + r * 0.26, y)], stem)
    top = y - r * 1.05
    d.pieslice([(x - r) * S, (top - r * 0.95) * S, (x + r) * S, (top + r * 0.95) * S], 180, 360, fill=cap)
    d.ellipse([(x - r) * S, (top - r * 0.16) * S, (x + r) * S, (top + r * 0.16) * S], fill="#F6DDBB")
    poly(d, [(x - r * 0.3, top + r * 0.1), (x + r * 0.3, top + r * 0.1), (x + r * 0.2, top + r * 0.34), (x - r * 0.2, top + r * 0.34)], "#EBD0AA")
    if spots:
        for a, b, q in ((-0.55, 0.3, 0.12), (-0.12, 0.62, 0.15), (0.38, 0.4, 0.13), (0.05, 0.25, 0.09), (0.7, 0.2, 0.08), (-0.35, 0.72, 0.07)):
            oval(d, x + a * r, top - b * r, q * r, "#FFFFFF")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#6A3FA0", "#FF9E6D")
    oval(d, 700, 60, 40, "#FFC58A")
    oval(d, 700, 60, 29, "#FFE3B0")
    rnd = random.Random(17)
    for c, lo, hi, step in (("#54308A", 10, 20, 44), ("#3F2470", 18, 34, 70)):                                                # trunks of two rows
        for x in range(520, W + 20, step):
            q = rnd.uniform(5, 9) if lo == 10 else rnd.uniform(9, 14)
            xx = x + rnd.uniform(-12, 12)
            if abs(xx - 700) > 46:
                poly(d, [(xx - q / 2, 0), (xx + q / 2, 0), (xx + q * 0.8, 100), (xx - q * 0.8, 100)], c)
    for x in range(500, W + 30, 26):                                                                                         # leaves over the header
        oval(d, x, rnd.uniform(-6, 2), rnd.uniform(12, 19), rnd.choice(["#E4572E", "#F4A300", "#D93A6A", "#C9462C", "#7FA83B"]))
    for _ in range(26):
        x, y = rnd.uniform(520, W), rnd.uniform(18, 62)
        poly(d, [(x - 3, y), (x, y - 2), (x + 3.4, y + 1), (x, y + 2.4)], rnd.choice(["#FFD166", "#FF7B54", "#FFB3C6", "#E9F5A1"]))
    poly(d, [(0, 120)] + [(x, 78 + 5 * math.sin(x / 95)) for x in range(0, W + 1, 8)] + [(W, 120)], "#4F8F3A")
    poly(d, [(0, 120)] + [(x, 98 + 4 * math.sin(x / 60 + 2)) for x in range(0, W + 1, 8)] + [(W, 120)], "#376F2C")
    for x, y, r, c, s in ((790, 72, 25, "#E63946", 1), (838, 73, 15, "#F4A300", 0), (900, 72, 20, "#8E4FD0", 1), (952, 73, 13, "#E63946", 1), (1010, 72, 27, "#2F86C9", 1), (1066, 73, 16, "#E0558F", 0), (1118, 72, 22, "#F4A300", 1), (1168, 73, 14, "#17A6A0", 1), (1226, 72, 27, "#E63946", 1)):
        toadstool(d, x, y, r, c, bool(s))
    write(d, 24, 33, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 640), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x + w / 2 - 17, y + h - 3, 34, 20, "#FFF3DC", 4)
        face = "#FFF3DC" if on else c
        d.pieslice([x * S, (y - 6) * S, (x + w) * S, (y + 2 * h + 6) * S], 180, 360, fill=c)
        if on:
            d.pieslice([(x + 4) * S, (y - 3) * S, (x + w - 4) * S, (y + 2 * h + 3) * S], 180, 360, fill=face)
        box(d, x, y + h - 5, w, 8, c, 4)
        for a, b, q in ((0.1, 0.72, 3.0), (0.17, 0.38, 3.8), (0.27, 0.16, 2.4), (0.76, 0.18, 3.2), (0.85, 0.46, 3.8), (0.92, 0.74, 2.6)):
            oval(d, x + a * w, y + b * h, q, c if on else "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])
