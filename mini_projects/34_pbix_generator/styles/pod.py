"""A sunset over a warm sea with a pod of whales: the pages are coloured buoys on the waves (whales and dolphins)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#1D6FE0", "#FF5A5F", "#8E44EC", "#F5A300", "#00A878", "#E0389A", "#12B5CB"]
STYLE = dict(tabs=dict(x=22, y=70, w=152, h=36, dx=180, dy=0), top=130, font="Trebuchet MS", NAVY="#3B1C6B", TEAL="#1D6FE0", ACCENT="#FF5A5F", INK="#241A3D", MUTED="#6B6285", BG="#EAF7FA", CARD="#FFFFFF",
             EDGE="#C3E2EA", nav_text="#241A3D", nav_active_text="#241A3D", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFF6D6", "#FFB36B", "#F0689A"), heat_text="ink", donut_bottom=True, series=["#1D6FE0", "#FF5A5F", "#8E44EC", "#F5A300", "#00A878", "#E0389A", "#12B5CB", "#8BB800"])


def whale(d, x, y, k, c):
    """A whale back with a fluke, k = size."""
    pts = [(x + k * a, y - k * 0.34 * math.sin(math.pi * min(1, a / 1.55) ** 0.75)) for a in [i / 20 * 1.55 for i in range(21)]]
    poly(d, pts + [(x + 1.55 * k, y + 0.1 * k), (x, y + 0.1 * k)], c)
    tx, ty = x + 1.95 * k, y - 0.3 * k
    poly(d, [(tx - 0.07 * k, y + 0.1 * k), (tx - 0.05 * k, ty), (tx - 0.36 * k, ty - 0.22 * k), (tx - 0.1 * k, ty - 0.2 * k), (tx, ty - 0.1 * k), (tx + 0.1 * k, ty - 0.2 * k), (tx + 0.36 * k, ty - 0.22 * k), (tx + 0.05 * k, ty), (tx + 0.07 * k, y + 0.1 * k)], c)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 60, "#5B2A9D", "#FF7A6B")
    gradient(im, 0, 44, W, 26, "#FF7A6B", "#FFC46B")
    oval(d, 1010, 60, 32, "#FFF0B8")
    for x, y, k, c in ((760, 62, 44, "#3B1C6B"), (1100, 62, 58, "#2A1452"), (900, 62, 26, "#6A2F8F")):
        whale(d, x, y, k, c)
    for j, (dx, dy) in enumerate(((-9, -13), (-4, -19), (3, -20), (9, -14))):
        oval(d, 1117 + dx, 45 + dy, 2.2, "#FFF0B8")
    for i, c in enumerate(("#18B7C9", "#0E93B8", "#0B6FA4")):                                  # three rows of waves
        y0 = 62 + i * 17
        poly(d, [(x, y0 + 4 * math.sin(x / (26 + 7 * i) + i * 2)) for x in range(0, W + 1, 4)] + [(W, 122), (0, 122)], c)
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 700), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x + 2, y + 4, w, h, "#085983", h / 2)
        box(d, x, y, w, h, "#FFFFFF" if not on else "#FFE36B", h / 2, c, 3.2)
        oval(d, x + 18, y + h / 2, 6, c)
    box(d, 0, 118, W, H, st["BG"])
