"""A nursery in the morning: striped wallpaper, a mobile with stars, a moon and clouds, a cradle; the pages are soft pillows on a shelf (first names)."""
import math

from pbiart_scenes import H, S, W, box, fit, oval, poly, tabs, write

PLUM = "#40305E"
COL = ["#E8577E", "#F5BF2E", "#2B8FC9", "#2FA88F", "#F28C38", "#8E5BD0", "#5FC6D8"]
STYLE = dict(tabs=dict(x=26, y=72, w=156, h=36, dx=178, dy=0), top=130, font="Segoe UI", NAVY=PLUM, TEAL="#2FA88F", ACCENT="#D63F69", INK="#372A50", MUTED="#74688C", BG="#FFF7EA", CARD="#FFFFFF",
             EDGE="#F0DCC0", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#372A50", "#FFFFFF", "#FFFFFF", "#372A50", "#FFFFFF", "#372A50"], nav_active_text="#372A50", radius=16, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFE08A", "#F49AAE"), heat_text="ink", donut_bottom=True, series=["#2B8FC9", "#E8577E", "#F5BF2E", "#2FA88F", "#F28C38", "#8E5BD0", "#D85FC0", "#5FC6D8", "#8CC152", "#A9714B"])


def star(d, x, y, r, c):
    poly(d, [(x + (r if i % 2 == 0 else r * 0.48) * math.sin(math.pi * i / 5), y - (r if i % 2 == 0 else r * 0.48) * math.cos(math.pi * i / 5)) for i in range(10)], c)


def cloud(d, x, y, k, c):
    for a, b, r in ((-9, 2, 5.5), (-3, -3, 7), (5, -1, 6), (10, 3, 4.5)):
        oval(d, x + a * k, y + b * k, r * k, c)
    box(d, x - 14 * k, y + 1 * k, 28 * k, 6.5 * k, c, 3 * k)


def moon(d, x, y, r, c, back):
    oval(d, x, y, r, c)
    oval(d, x + r * 0.5, y - r * 0.22, r * 0.82, back)


def pillow(x, y, w, h, b=3.2):
    """A rectangle with sides that bend in and corners that stick out."""
    n = 16
    p = [(x + w * i / n, y + b * math.sin(math.pi * i / n)) for i in range(n + 1)]
    p += [(x + w - b * math.sin(math.pi * i / n), y + h * i / n) for i in range(n + 1)]
    p += [(x + w * (1 - i / n), y + h - b * math.sin(math.pi * i / n)) for i in range(n + 1)]
    return p + [(x + b * math.sin(math.pi * i / n), y + h * (1 - i / n)) for i in range(n + 1)]


def scene(im, d, st, keys, active, title, data):
    wall = "#CDEBEA"
    box(d, 0, 0, W, 118, wall)
    for i, x in enumerate(range(0, W, 26)):                                                    # wallpaper
        box(d, x, 0, 13, 118, "#D9F1EF")
        if i % 2:
            star(d, x + 6.5, 14 + (i * 23) % 44, 2.2, "#FFFFFF")
    d.line([(690 * S, 5 * S), (1040 * S, 5 * S)], fill="#A9714B", width=3 * S)                  # the mobile
    for i, x in enumerate(range(700, 1040, 47)):
        y = (30, 40, 27, 43, 31, 39, 28, 41)[i]
        d.line([(x * S, 5 * S), (x * S, (y - 6) * S)], fill="#8A7A9E", width=S)
        c = COL[i % 7]
        if i % 3 == 0:
            star(d, x, y, 11, c)
        elif i % 3 == 1:
            cloud(d, x, y, 0.95, "#FFFFFF" if i == 4 else c)
        else:
            moon(d, x, y, 10, c, wall)
    wood, dark = "#C98A54", "#A9714B"                                                           # the cradle
    d.arc((1096 * S, 6 * S, 1232 * S, 66 * S), 25, 155, fill=dark, width=5 * S)
    poly(d, [(1100, 26), (1228, 26), (1214, 56), (1114, 56)], wood)
    for i in range(1, 9):
        a = 1100 + i * 14.2
        d.line([(a * S, 28 * S), ((1164 + (a - 1164) * 0.79) * S, 54 * S)], fill="#FFE9C9", width=round(2.4 * S))
    box(d, 1096, 22, 136, 6, dark, 3)
    poly(d, [(1104, 22), (1124, 7), (1150, 12), (1176, 7), (1204, 11), (1224, 22)], "#E8577E")  # the blanket
    for i, x in enumerate(range(1122, 1212, 15)):
        oval(d, x, 17, 2, ("#FFFFFF", "#F5BF2E")[i % 2])
    write(d, 26, 33, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 28, 640), PLUM)
    box(d, 0, 106, W, 12, "#E2B27C")                                                            # the shelf
    box(d, 0, 114, W, 4, "#C98A54")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        poly(d, pillow(x + 1.5, y + 2.5, w, h), "#B98A5E")
        poly(d, pillow(x, y, w, h), c)
        if on:
            poly(d, pillow(x + 3, y + 3, w - 6, h - 6, 2.6), "#FFFFFF")
        for a, b in ((x + 3, y + 3), (x + w - 3, y + 3), (x + 3, y + h - 3), (x + w - 3, y + h - 3)):      # tassels
            oval(d, a, b, 3.4, PLUM if on else "#FFFFFF")
        q = "#FFFFFF" if not on else c
        for e in (x + 14, x + w - 14):
            star(d, e, y + h / 2, 4.6, q)
    box(d, 0, 118, W, H, st["BG"])
