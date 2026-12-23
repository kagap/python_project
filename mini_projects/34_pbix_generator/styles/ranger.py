"""A big sunrise over canyons, peaks and firs with a geyser; the pages are painted trail signs, each in another colour (US national parks)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#2FA36B", "#F2A51E", "#2E8BD8", "#E4572E", "#8A5CD0", "#17A2A2", "#D9447F"]
STYLE = dict(tabs=dict(x=22, y=70, w=164, h=34, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#3A2618", TEAL="#C8501E", ACCENT="#2E8BD8", INK="#33251A", MUTED="#7A6856", BG="#FBF4E4", CARD="#FFFFFF",
             EDGE="#E8D3A8", nav_text="#FFFFFF", nav_active_text="#33251A", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#FFF9EA", "#FFC95C", "#F07B3F"), heat_text="ink", donut_bottom=True,
             series=["#3E7CB8", "#E4572E", "#2FA36B", "#D9447F", "#17A2A2", "#F2A51E", "#8A5CD0", "#8C6A4A"])


def fir(d, x, y, h, c):
    for k in range(3):
        t = y - h + k * h * 0.24
        q = h * (0.15 + 0.09 * k)
        poly(d, [(x, t), (x - q, t + h * 0.42), (x + q, t + h * 0.42)], c)
    box(d, x - h * 0.03, y - h * 0.1, h * 0.06, h * 0.12, "#5A3A22")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#FF8A5B", "#FFE08A")
    for r, c in ((62, "#FFC26B"), (48, "#FFD884"), (35, "#FFF1B8")):
        oval(d, 1010, 58, r, c)
    poly(d, [(560, 118), (680, 52), (720, 70), (800, 20), (846, 48), (880, 38), (980, 92), (1040, 118)], "#8A5CD0")          # the peaks
    for a, b in ((680, 52), (800, 20)):
        poly(d, [(a, b), (a - 20, b + 12), (a - 8, b + 10), (a, b + 17), (a + 7, b + 10), (a + 18, b + 11)], "#FFFFFF")
    for i, (x, w, y) in enumerate(((1060, 74, 40), (1146, 46, 28), (1200, 100, 48))):                                         # red buttes in layers
        for j, c in enumerate(("#E4572E", "#F07B3F", "#C8401E", "#F2A51E", "#B5371A")):
            box(d, x - j * 5, y + j * 15, w + j * 10, 16, c, 0)
    poly(d, [(0, 120)] + [(x, 76 + 10 * math.sin(x / 130 + 1) + 4 * math.sin(x / 41)) for x in range(0, W + 1, 8)] + [(W, 120)], "#4BAF6F")
    poly(d, [(0, 120)] + [(x, 94 + 6 * math.sin(x / 90)) for x in range(0, W + 1, 8)] + [(W, 120)], "#2E8B57")
    for j, (dx, r) in enumerate(((0, 5), (-4, 6), (5, 7), (-8, 8), (3, 9), (10, 7))):                                         # a geyser
        oval(d, 930 + dx, 66 - j * 8, r, "#FFFFFF")
    poly(d, [(926, 84), (934, 84), (936, 56), (924, 56)], "#DDF4FF")
    rnd = random.Random(12)
    for x in list(range(556, 760, 19)) + list(range(1040, W, 23)):
        fir(d, x + rnd.uniform(-5, 5), 88 + rnd.uniform(-3, 5), rnd.uniform(24, 40), rnd.choice(["#1F6B45", "#17573A", "#2A7D50"]))
    write(d, 24, 33, title, fit(d, title, "rockb.ttf,georgiab.ttf", 28, 610), "#3A1D0E")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        for q in (x + 24, x + w - 40):
            box(d, q, y + h - 4, 6, 20, "#6B4426")
        tip = [(x, y), (x + w - 14, y), (x + w, y + h / 2), (x + w - 14, y + h), (x, y + h)]
        poly(d, [(a + 2, b + 3) for a, b in tip], "#1B4D33")
        poly(d, tip, "#FFFFFF")
        poly(d, [(x + 2.2, y + 2.2), (x + w - 15, y + 2.2), (x + w - 3, y + h / 2), (x + w - 15, y + h - 2.2), (x + 2.2, y + h - 2.2)], "#FFF1B8" if on else c)
        if on:
            box(d, x + 2.2, y + 2.2, 7, h - 4.4, c)
    box(d, 0, 118, W, H, st["BG"])
