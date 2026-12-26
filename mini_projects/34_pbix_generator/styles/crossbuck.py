"""A level crossing on the prairie: an American locomotive with its cars, a barrier and flashing lights, and the pages are crossing signs (accidents at level crossings)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

INK, RED, YEL = "#1F2430", "#D7263D", "#FFC72C"
STYLE = dict(tabs=dict(x=24, y=72, w=158, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=INK, TEAL="#1F7A8C", ACCENT=RED, INK=INK, MUTED="#6A6257", BG="#F8EFDD", CARD="#FFFFFF", EDGE="#E3D3B4", nav_text=INK,
             nav_active_text="#FFFFFF", radius=6, border=1, dark=False, title_card=False, top_slicers=False, callout="ACCENT", heat=("#FFFFFF", "#FFD66B", "#F0703F"), heat_text="ink", donut_bottom=True,
             series=["#1F7A8C", "#F08A24", "#D7263D", "#6A4C93", "#5B9A3C", "#F2B705", "#2F5DA8", "#C2559D", "#8A6B4F", "#7C8894"])


def wheels(d, x, y, n):
    for i in range(n):
        oval(d, x + i * 9, y, 4, INK)
        oval(d, x + i * 9, y, 1.7, "#9AA3AE")


def loco(d, x, y):
    """The nose looks to the left, to the crossing."""
    p = lambda c, *q: poly(d, [(x + a, y + b) for a, b in q], c)
    p("#E8641B", (3, -20), (14, -23), (14, -6), (3, -6))                                      # nose
    p("#1D3F72", (14, -33), (38, -33), (38, -6), (14, -6))                                    # cab
    p("#BFE6F5", (16, -30), (22, -30), (22, -23), (15.5, -23))
    p("#BFE6F5", (26, -30), (34, -30), (34, -22), (26, -22))
    p("#E8641B", (38, -27), (168, -27), (168, -6), (38, -6))                                  # long hood
    p("#FFC72C", (38, -15), (168, -15), (168, -12), (38, -12))
    p("#1D3F72", (128, -32), (168, -32), (173, -27), (173, -20), (128, -20))                  # radiator
    for i in range(9):
        box(d, x + 44 + i * 9, y - 24.5, 5.5, 6, "#C24D0E")
    for i in range(6):
        box(d, x + 133 + i * 6, y - 29.5, 3, 7, "#5E82B8")
    box(d, x + 70, y - 31, 12, 4, INK)
    box(d, x, y - 6, 176, 4, INK)                                                             # frame
    box(d, x + 68, y - 2, 40, 6, "#3B4252", 2)                                                # tank
    wheels(d, x + 22, y + 4, 4)
    wheels(d, x + 122, y + 4, 4)
    oval(d, x + 5, y - 14, 2.4, "#FFF6C2")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 64, "#7CC6E6", "#FCE7B8")
    oval(d, 655, 34, 14, "#FFF3C4")
    for x, w, h in ((470, 300, 16), (700, 360, 22), (980, 340, 15)):                          # hills
        d.pieslice((x * S, (62 - h) * S, (x + w) * S, (62 + h) * S), 180, 360, fill="#D9A86C")
    box(d, 0, 58, W, 66, "#B7A26A")
    box(d, 0, 62, W, 56, "#8E8373")                                                           # ballast under the signs
    for i in range(0, W, 13):
        box(d, i, 57, 7, 4, "#5D4632")
    box(d, 0, 55.5, W, 2.2, "#6D7480")
    loco(d, 700, 48)
    x = 882
    for i, c in enumerate(("#2F8F6B", "#D7263D", "#6A4C93", "#F2B705")):                      # cars of four kinds
        w = 94
        box(d, x - 5, 44, 6, 2, INK)
        if i % 2 == 0:
            box(d, x, 18, w, 26, c, 1)
            box(d, x + 33, 21, 26, 23, "#1C6B4E" if i == 0 else "#523A75")
            for q in (8, 16, 24, 70, 78, 86):
                box(d, x + q, 20, 1.2, 22, "#1C6B4E" if i == 0 else "#523A75")
        elif i == 1:
            box(d, x, 23, w, 19, c, 9)
            box(d, x + 41, 17, 12, 7, c, 2)
            box(d, x + 8, 31, w - 16, 3, "#FFFFFF")
        else:
            poly(d, ((x, 20), (x + w, 20), (x + w, 34), (x + w - 14, 44), (x + 14, 44), (x, 34)), c)
            for q in range(10, 90, 14):
                box(d, x + q, 21, 1.5, 21, "#C48E00")
        box(d, x, 43, w, 3, INK)
        wheels(d, x + 11, 51, 2)
        wheels(d, x + w - 20, 51, 2)
        x += w + 5
    px = 612                                                                                  # the signal with the crossbuck
    box(d, px - 2, 8, 4, 60, "#E9ECEF")
    for s in (1, -1):
        a, b = 16, 10
        n = math.hypot(a, b)
        u, v = -b * s / n * 3, a / n * 3
        poly(d, ((px - a + u, 13 - b * s + v), (px + a + u, 13 + b * s + v), (px + a - u, 13 + b * s - v), (px - a - u, 13 - b * s - v)), "#FFFFFF")
        d.line(((px - a) * S, (13 - b * s) * S, (px + a) * S, (13 + b * s) * S), fill=RED, width=round(1.2 * S))
    box(d, px - 13, 30, 26, 2.5, INK)
    for q, c in ((-11, "#FF2E3F"), (11, "#7A1420")):
        oval(d, px + q, 31, 6, INK)
        oval(d, px + q, 31, 4, c)
    box(d, px - 5, 46, 10, 10, "#7C8894", 1)
    for i in range(7):                                                                        # the barrier
        box(d, px + 5 + i * 11, 48.5, 11, 4.5, RED if i % 2 == 0 else "#FFFFFF")
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,tahomabd.ttf", 27, 545), INK)
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        for q in (x + 30, x + w - 34):
            box(d, q, y + h - 2, 4, 14, "#DDE1E6")
        shape = lambda m: ((x + m, y + h / 2), (x + 13 + m / 2, y + m), (x + w - 13 - m / 2, y + m), (x + w - m, y + h / 2), (x + w - 13 - m / 2, y + h - m), (x + 13 + m / 2, y + h - m))
        poly(d, shape(0), INK)
        poly(d, shape(1.8), RED if on else YEL)
        for q, c in ((x + 15, "#FFF3C4" if on else "#A31621"), (x + w - 15, "#FFF3C4" if on else "#A31621")):
            oval(d, q, y + h / 2, 5.4, INK)
            oval(d, q, y + h / 2, 3.8, c)
    box(d, 0, 118, W, H, st["BG"])
