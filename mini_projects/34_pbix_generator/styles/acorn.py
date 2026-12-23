"""An autumn park in bright colours: round trees, a squirrel on the meadow and the pages as acorns with coloured caps (squirrels)."""
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#EF3E5B", "#F26B21", "#F7B500", "#4F9D3A", "#12A5A5", "#3D6FD9", "#7B4DDB"]
STYLE = dict(tabs=dict(x=22, y=70, w=156, h=38, dx=180, dy=0), top=130, font="Trebuchet MS", NAVY="#2B2540", TEAL="#F26B21", ACCENT="#7B4DDB", INK="#2B2540", MUTED="#6E6784", BG="#FFF7E3", CARD="#FFFFFF",
             EDGE="#F0DDB0", nav_text="#2B2540", nav_active_text="#2B2540", radius=14, border=1, dark=False, title_card=False, top_slicers=False, tab_low=True,
             callout="ACCENT", heat=("#FFFBEF", "#FFD166", "#F58A4B"), heat_text="ink", donut_bottom=True, series=["#12A5A5", "#7B4DDB", "#EF3E5B", "#F7B500", "#3D6FD9", "#4F9D3A", "#F26B21", "#D64FB5"])


def squirrel(d, x, y, k, c, belly):
    """A sitting squirrel looking left; x, y = the feet, k = size."""
    for a, b, r in ((14, -7, 7), (18, -15, 8), (17, -25, 8), (11, -31, 5.5)):                   # the tail
        oval(d, x + a * k, y + b * k, r * k, c)
    d.ellipse(((x - 7 * k) * S, (y - 21 * k) * S, (x + 11 * k) * S, y * S), fill=c)
    d.ellipse(((x - 7 * k) * S, (y - 16 * k) * S, (x + 1 * k) * S, (y - 3 * k) * S), fill=belly)
    oval(d, x - 5 * k, y - 23 * k, 6.2 * k, c)
    poly(d, [(x - 5 * k, y - 28 * k), (x - 2 * k, y - 34 * k), (x, y - 26 * k)], c)
    oval(d, x - 7.4 * k, y - 24 * k, 1.1 * k, "#1B1530")
    oval(d, x - 10 * k, y - 12 * k, 2.6 * k, "#8A4B1E")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 70, "#4CC3E8", "#C9F0E4")
    rnd = random.Random(19)
    for i, x in enumerate(range(620, 1290, 34)):
        r, y = rnd.uniform(17, 25), rnd.uniform(28, 38)
        d.line([(x * S, y * S), (x * S, 66 * S)], fill="#6B4226", width=round(4 * S))
        c = COL[(i * 3 + 1) % 7]
        oval(d, x, y, r, c)
        for _ in range(7):
            oval(d, x + rnd.uniform(-0.6, 0.6) * r, y + rnd.uniform(-0.6, 0.6) * r, 1.8, COL[(i * 3 + 2) % 7])
    d.ellipse((-80 * S, 52 * S, 760 * S, 160 * S), fill="#8CCB4B")
    d.ellipse((520 * S, 54 * S, 1400 * S, 170 * S), fill="#6DB845")
    write(d, 24, 32, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 29, 520), "#2B2540")
    for x, k, c, b in ((560, 0.95, "#F26B21", "#FFE3C2"), (596, 0.75, "#7A8CA8", "#F1F3F8"), (1262, 0.95, "#2B2540", "#8A7FA8")):
        squirrel(d, x, 64, k, c, b)
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x + 2, y + 3, w, h, "#4B8A2E", 17)
        box(d, x, y, w, h, "#FFE9A8" if on else "#FFFDF5", 17, "#2B2540" if on else c, 2.4 if on else 1.2)
        box(d, x, y - 4, w, 15, c, 7.5)                                                       # the cap
        box(d, x + w / 2 - 3, y - 10, 6, 8, "#6B4226", 2)
        for j in range(10, w - 6, 9):
            d.line([((x + j) * S, (y - 2) * S), ((x + j + 6) * S, (y + 9) * S)], fill="#FFFFFF", width=S)
    box(d, 0, 118, W, H, st["BG"])
