"""Art: a white canvas with thick strokes and drops of paint, the pages are strokes of the brush in seven colours."""
import math
import random

from pbiart_scenes import S, H, W, box, fit, gradient, oval, poly, tabs, write

C = ["#D62828", "#C2500A", "#8A6A00", "#2B7A3D", "#0B7285", "#3451C6", "#9C2C9C"]
STYLE = dict(tabs=dict(x=22, y=72, w=162, h=38, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#22223B", TEAL="#D62828", ACCENT="#3451C6", INK="#22223B", MUTED="#6B6B80", BG="#FAF8F3", CARD="#FFFFFF", EDGE="#E2DDD0",
             nav_text="#FFFFFF", nav_active_text="#FFFFFF", radius=4, border=1, dark=False, title_card=False, top_slicers=False, callout="TEAL", heat=("#FFFFFF", "#FFE08A", "#FF8FA3"), heat_text="ink", donut_bottom=True,
             series=["#D62828", "#F77F00", "#F2C400", "#3FA34D", "#17A2B8", "#4361EE", "#B5179E", "#8A8798"])


def stroke(d, x, y, w, h, fill, seed):
    """A brush stroke: ragged ends and a few dry bristles."""
    r = random.Random(seed)
    n = 9
    left = [(x + r.uniform(-7, 3), y + h * i / n) for i in range(n + 1)]
    right = [(x + w + r.uniform(-3, 7), y + h * i / n) for i in range(n, -1, -1)]
    poly(d, left + right, fill)
    for _ in range(5):
        yy, a = y + r.uniform(3, h - 3), r.uniform(6, 20)
        d.line([((x + w) * S, yy * S), ((x + w + a * 0.6) * S, yy * S)], fill=fill, width=round(1.5 * S))


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#FFFFFF", "#F3EEE2")
    rnd = random.Random(5)
    bright = ["#D62828", "#F77F00", "#FCBF49", "#3FA34D", "#17A2B8", "#4361EE", "#B5179E"]
    for i, c in enumerate(bright):                                            # one arc of seven brush lines
        pts = [(720 + t * 5.7, 14 + i * 6.6 + 12 * math.sin(t / 15 + 0.4) * (1 - t / 170)) for t in range(0, 101)]
        for a, b in zip(pts, pts[1:]):
            d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=c, width=round(7 * S))
    for _ in range(46):                                                      # drops
        x, y = rnd.uniform(690, W), rnd.uniform(3, 66)
        oval(d, x, y, rnd.choice((1.2, 2, 3, 4.6)), rnd.choice(bright))
    write(d, 24, 34, title, fit(d, title, "seguibl.ttf,segoeuib.ttf,arialbd.ttf", 28, 660), "#22223B")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        stroke(d, x, y, w, h, "#22223B" if on else C[i % 7], i + 3)
        if on:
            for j, c in enumerate(bright):
                box(d, x + 8 + j * (w - 16) / 7, y + h - 6, (w - 16) / 7, 4, c)
    box(d, 0, 118, W, H, st["BG"])
