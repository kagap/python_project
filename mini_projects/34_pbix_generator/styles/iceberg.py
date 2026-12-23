"""The Southern Ocean cut open: icebergs above and below the water, a crowd of small penguins on the ice, and every page is a drifting ice floe (penguins)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#0C2D48"
COL = ["#1F6FD0", "#E4572E", "#C47A00", "#7A3DB8", "#00937B", "#D6337F", "#12A0C4"]
STYLE = dict(tabs=dict(x=22, y=78, w=164, h=32, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=NAVY, TEAL="#1F6FD0", ACCENT="#E4572E", INK="#0C2D48", MUTED="#4F6E86", BG="#DCEFF7", CARD="#FFFFFF",
             EDGE="#A9D0E3", nav_text="#0C2D48", nav_active_text="#FFFFFF", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#A8DCF2", "#FFC27A"), heat_text="ink", donut_bottom=True, series=["#1F6FD0", "#E4572E", "#7A3DB8", "#F2A100", "#00937B", "#D6337F", "#12B5B0", "#93A6B5"])


def penguin(d, x, y, k=1.0, kind=0, f=1):
    """A penguin standing at (x, y); kind 0 Adelie, 1 chinstrap, 2 gentoo, 3 emperor; f = -1 looks to the left."""
    e = lambda cx, cy, rx, ry, c: d.ellipse([(x + (cx - rx) * k) * S, (y + (cy - ry) * k) * S, (x + (cx + rx) * k) * S, (y + (cy + ry) * k) * S], fill=c)
    black = "#14202E"
    for q in (-2, 2):
        e(q, -0.6, 1.9, 0.9, "#F2A100" if kind != 1 else "#E79A8B")
    e(0, -8.5, 5, 8.2, black)
    e(1.1 * f, -7.8, 3.6, 7, "#FFFFFF")
    e(0.4 * f, -17.6, 3.6, 3.5, black)
    if kind == 1:
        e(1.4 * f, -16.6, 2.5, 2.4, "#FFFFFF")
        e(0.4 * f, -18.6, 3.2, 2.2, black)
    if kind == 3:
        e(-0.8 * f, -15.6, 1.5, 1.8, "#FFC83D")
    if kind == 2:
        e(0.6 * f, -19.4, 1.8, 0.9, "#FFFFFF")
    poly(d, [(x + 3.4 * f * k, y - 18.6 * k), (x + 6.8 * f * k, y - 17.3 * k), (x + 3.4 * f * k, y - 16.6 * k)], "#E4572E" if kind == 2 else "#2A2A2A" if kind == 1 else "#C4562E")
    e(1.5 * f, -18, 1, 1, "#FFFFFF")
    e(1.7 * f, -18, 0.55, 0.55, "#000000")
    poly(d, [(x - 4.2 * f * k, y - 13 * k), (x - 7.2 * f * k, y - 6 * k), (x - 4.4 * f * k, y - 7.6 * k)], black)


def scene(im, d, st, keys, active, title, data):
    sea = 56
    gradient(im, 0, 0, W, sea, "#FFD9C2", "#DDF3FB")
    gradient(im, 0, sea, W, 119, "#2FA4CF", "#0B4C7C")
    oval(d, 1262, 26, 10, "#FFF3C4")
    for pts, c in (([(560, sea), (590, 34), (640, 40), (668, 26), (720, 44), (770, sea)], "#C5E4F0"), ([(1010, sea), (1050, 36), (1096, 42), (1130, 30), (1200, 46), (1240, sea)], "#C5E4F0")):
        poly(d, pts, c)                                                                         # far mountains
    for top, side, low, deep in (                                                               # icebergs: light side, shadow, and the big part under the water
            ([(690, sea), (700, 30), (742, 24), (760, 31), (838, 31), (858, sea)], [(690, sea), (700, 30), (742, 24), (730, sea)], [(684, sea), (864, sea), (846, 82), (806, 104), (766, 112), (722, 94), (698, 76)], [(684, sea), (736, sea), (742, 92), (766, 112), (722, 94), (698, 76)]),
            ([(930, sea), (938, 38), (962, 14), (984, 6), (1000, 22), (1022, 34), (1030, sea)], [(930, sea), (938, 38), (962, 14), (984, 6), (972, sea)], [(922, sea), (1038, sea), (1020, 88), (992, 114), (966, 108), (940, 86)], [(922, sea), (974, sea), (984, 112), (966, 108), (940, 86)]),
            ([(1104, sea), (1110, 36), (1150, 33), (1226, 34), (1236, sea)], [(1104, sea), (1110, 36), (1150, 33), (1142, sea)], [(1098, sea), (1242, sea), (1226, 78), (1180, 98), (1130, 88)], [(1098, sea), (1146, sea), (1154, 93), (1130, 88)])):
        poly(d, low, "#7CCDE6")
        poly(d, deep, "#5BB6D6")
        poly(d, top, "#FFFFFF")
        poly(d, side, "#CBE8F5")
    rnd = random.Random(3)
    for _ in range(46):
        oval(d, rnd.uniform(560, W), rnd.uniform(62, 76), rnd.uniform(0.5, 1.5), "#A7E3F4")
    for i, x in enumerate((752, 768, 783, 800, 814, 828)):
        penguin(d, x, 33, 0.92 if i % 3 else 1.1, (0, 0, 2, 0, 1, 0)[i], 1 if i % 2 else -1)
    for i, x in enumerate((1128, 1146, 1158, 1176, 1192, 1208)):
        penguin(d, x, 36, 1.28 if i in (0, 3) else 0.9, (3, 1, 2, 3, 2, 1)[i], -1 if i % 2 else 1)
    for x, f in ((884, 1), (1066, -1)):                                                           # two that dive
        d.ellipse([(x - 9) * S, 65 * S, (x + 9) * S, 72 * S], fill="#14202E")
        d.ellipse([(x - 7) * S, 68.5 * S, (x + 8) * S, 72 * S], fill="#FFFFFF")
        poly(d, [(x + 9 * f, 67), (x + 13 * f, 68.5), (x + 9 * f, 70)], "#E4572E")
        poly(d, [(x - 8 * f, 68), (x - 14 * f, 65), (x - 13 * f, 71)], "#14202E")
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 590), NAVY)
    for (x, y, w, h), k, c, j in zip(tabs(st, len(keys)), keys, COL, range(9)):
        on = k == active
        a = (j * 37) % 5
        floe = [(x + 7, y + 2 + a * 0.4), (x + w * 0.3, y - 1), (x + w * 0.62, y + 2), (x + w - 10, y - 1 + a * 0.5), (x + w, y + h * 0.45), (x + w - 9, y + h - 4), (x + w * 0.55, y + h - 1), (x + 12, y + h - 3), (x, y + h * 0.5)]
        poly(d, [(p, q + 6) for p, q in floe], "#083A60")
        poly(d, [(p, q + 4) for p, q in floe], c)
        poly(d, floe, c if on else "#F7FCFF")
        if not on:
            oval(d, x + 14, y + h / 2 - 1, 4, c)
    box(d, 0, 118, W, H, st["BG"])
