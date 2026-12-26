"""A still lake in the morning: pines and their reflection, a wooden jetty, a big red canoe with a paddle, and every page is a canoe (lakes)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#12383F"
COL = ["#D42A2A", "#0B8F87", "#E98A15", "#2478C8", "#5C9A2E", "#A8387F", "#6A4FC0"]
STYLE = dict(tabs=dict(x=24, y=80, w=160, h=32, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=NAVY, TEAL="#0B8F87", ACCENT="#D42A2A", INK="#12383F", MUTED="#547077", BG="#EAF5F1", CARD="#FFFFFF",
             EDGE="#BCDAD2", nav_text="#FFFFFF", nav_active_text="#12383F", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFE08A", "#63C7BD"), heat_text="ink", donut_bottom=True, series=["#0B8F87", "#D42A2A", "#F58A3C", "#2478C8", "#5BAA3A", "#C2428F", "#F6C445", "#6F55C9"])


def hull(x, y, w, h, g=0):
    """A canoe from the side: both ends are high, the bottom is round; g makes it bigger on all sides."""
    top = [(x + w * i / 24, y + h * 0.2 * math.sin(math.pi * i / 24) ** 0.6 - g) for i in range(25)]
    low = [(x + w - w * i / 24 + (g if i == 0 else -g if i == 24 else 0), y + h * (0.12 + 0.88 * math.sin(math.pi * i / 24) ** 0.33) + g) for i in range(25)]
    return [(x - g, y - g)] + top + [(x + w + g, y - g)] + low


def pine(d, x, y, h, c, f=1):
    """A pine that stands on y; f = -1 is its reflection."""
    box(d, x - 1, min(y, y - f * h * 0.2), 2, h * 0.2, "#6B4A2E")
    for i in range(4):
        b, r = y - f * h * (0.14 + i * 0.2), h * (0.27 - i * 0.052)
        poly(d, [(x - r, b), (x, b - f * h * 0.34), (x + r, b)], c)


def scene(im, d, st, keys, active, title, data):
    shore = 50
    gradient(im, 0, 0, W, shore, "#FFE3A6", "#FFF6E0")
    gradient(im, 0, shore, W, 70, "#9ED9D2", "#1F7F8C")
    oval(d, 1010, 30, 15, "#FF9F5A")
    poly(d, [(540, shore), (620, 30), (700, 38), (790, 20), (880, 36), (960, shore)], "#A8CDBB")
    poly(d, [(930, shore), (1040, 34), (1120, 22), (1220, 30), (W, 16), (W, shore)], "#8FBFAE")
    rnd = random.Random(8)
    for side in ((560, 800, 30), (1130, W, 21)):                                                # two woods with their reflection
        for i in range(side[2]):
            x, h = rnd.uniform(side[0], side[1]), rnd.uniform(18, 40)
            c = rnd.choice(["#1F6B4A", "#2F8456", "#17553F", "#3F9A5C"])
            pine(d, x, shore + 1, h * 0.55, "#5FB3A6", -1)
            pine(d, x, shore + 1, h, c)
    for i, y in enumerate(range(56, 118, 6)):                                                    # light on the water
        for q in range(12):
            x = (q * 113 + i * 47) % W
            box(d, x, y, 20 + (q * 7 + i * 5) % 26, 1.1, ("#C9F0EA", "#7CCBC9")[i % 2])
    for i in range(6):
        box(d, 1010 - 11 + i * 1.5, 53 + i * 4, 22 - i * 3, 1.6, "#FFB67A")
    for i in range(9):                                                                           # the jetty
        box(d, 1158 + i * 14, 57, 12.6, 6, ("#B57B45", "#C98D55", "#A56C39")[i % 3])
    for q in (1164, 1204, 1244, 1276):
        box(d, q, 53, 3.4, 20, "#7A4E28")
    box(d, 1156, 62.5, 130, 2, "#7A4E28")
    poly(d, [(a, 138 - b) for a, b in hull(846, 52, 236, 20)], "#6FB4B4")                        # the big red canoe
    poly(d, hull(846, 48, 236, 21), "#D42A2A")
    poly(d, hull(856, 58.5, 216, 3.4), "#FFD9A0")
    for q in (906, 962, 1018):
        box(d, q, 50.4, 15, 2.4, "#8A5A30")
    d.line([(938 * S, 36 * S), (1012 * S, 62 * S)], fill="#E9B872", width=round(2.6 * S))        # the paddle
    poly(d, [(938, 34), (916, 25), (908, 27), (911, 34), (933, 39)], "#F6C445")
    x, y = 1108, 60                                                                              # a loon
    d.ellipse([(x - 13) * S, (y - 5) * S, (x + 11) * S, (y + 4) * S], fill="#16242B")
    poly(d, [(x + 5, y - 2), (x + 8, y - 13), (x + 12, y - 13), (x + 12, y)], "#16242B")
    oval(d, x + 11, y - 13, 3.4, "#16242B")
    poly(d, [(x + 13, y - 14.5), (x + 21, y - 12.5), (x + 13, y - 11.5)], "#4A5B63")
    oval(d, x + 12, y - 13.6, 0.9, "#E0453A")
    box(d, x + 7.4, y - 8, 4.6, 2, "#FFFFFF")
    for i in range(6):
        oval(d, x - 9 + i * 3, y - 2 + (i % 2) * 2, 0.8, "#FFFFFF")
    write(d, 24, 28, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 520), NAVY)
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):                               # the canoes of the pages
        on = k == active
        box(d, x + 14, y + h + 1, w - 28, 2, "#14606B", 1)
        poly(d, hull(x, y, w, h, 2), c if on else "#FFF6E0")
        poly(d, hull(x, y, w, h), "#FFF6E0" if on else c)
        for q in (x + 3, x + w - 9):
            box(d, q, y + 3, 6, 3, c if on else "#FFF6E0", 1)
    box(d, 0, 118, W, H, st["BG"])
