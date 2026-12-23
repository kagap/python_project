"""A sunny harbour: the skyline, small ferries in many colours, and the pages are signal flags on one line (ferries)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#0B2A5B"
COL = ["#E4002B", "#0072CE", "#F5B700", "#00843D", "#FF6A13", "#8031A7", "#00A3AD"]
STYLE = dict(tabs=dict(x=24, y=66, w=158, h=36, dx=177, dy=0), top=130, font="Tahoma", NAVY=NAVY, TEAL="#0072CE", ACCENT="#C8102E", INK="#0F2747", MUTED="#54688A", BG="#E3F3FA", CARD="#FFFFFF",
             EDGE="#B4D5E6", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#0F2747", "#FFFFFF", "#0F2747", "#FFFFFF", "#0F2747"], nav_active_text="#0F2747", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFE58A", "#6CCBE8"), heat_text="ink", donut_bottom=True, series=["#0072CE", "#E4002B", "#F5B700", "#00843D", "#FF6A13", "#8031A7", "#00A3AD", "#E0569B", "#6B7C93", "#8DB600"])


def ferry(d, x, y, c, k=1.0):
    p = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    poly(d, p((0, 0), (62, 0), (55, 11), (5, 11)), c)
    poly(d, p((6, -9), (47, -9), (54, 0), (6, 0)), "#FFFFFF")
    poly(d, p((14, -17), (38, -17), (43, -9), (14, -9)), "#FFFFFF")
    for i in range(6):
        box(d, x + (10 + i * 6) * k, y - 6.5 * k, 4 * k, 3.6 * k, NAVY)
    for i in range(3):
        box(d, x + (18 + i * 7) * k, y - 14.5 * k, 4.5 * k, 3.4 * k, NAVY)
    box(d, x + 20 * k, y - 23 * k, 4 * k, 6 * k, c)
    box(d, x + 4 * k, y + 3 * k, 50 * k, 1.8 * k, "#FFFFFF")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 60, "#8FD3F4", "#E9F8FD")
    oval(d, 1230, 18, 11, "#FFD54A")
    x = 560
    for i, h in enumerate((12, 18, 14, 24, 20, 30, 16, 26, 38, 22, 28, 18, 34, 24, 44, 26, 20, 32, 18, 24, 14, 28, 20, 16, 22, 30, 18, 12, 20, 14)):       # towers
        w = 16 + (i * 7) % 11
        box(d, x, 50 - h, w, h + 4, ("#A9CBE3", "#93BBD8", "#BCD8EA")[i % 3])
        if h > 36:
            box(d, x + w / 2 - 1, 50 - h - 8, 2, 9, "#93BBD8")
        x += w + 1.5
    box(d, 0, 50, W, 70, "#1590C4")
    for j, c in enumerate(("#38A9D6", "#0F7CB0")):                                            # waves
        for q in range(0, W, 26):
            d.arc(((q + j * 13) * S, (100 + j * 7) * S, (q + 26 + j * 13) * S, (110 + j * 7) * S), 180, 360, fill=c, width=2 * S)
    for i, (q, k) in enumerate(((700, 0.85), (800, 1.0), (915, 0.8), (1010, 1.05), (1125, 0.85), (1210, 0.7))):
        ferry(d, q, 47, COL[(i * 2 + 1) % 7], k)
    write(d, 24, 28, title, fit(d, title, "tahomabd.ttf,trebucbd.ttf", 27, 525), NAVY)
    sag = lambda q: 64 + 3 * math.sin((q % 177) / 177 * math.pi)
    d.line([(q * S, sag(q) * S) for q in range(0, W + 1, 4)], fill=NAVY, width=2 * S)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i]
        box(d, x + 1.5, y + 2, w, h, "#0A5F8A")
        box(d, x, y, w, h, "#FFFFFF" if on else c)
        a = c if on else "#FFFFFF"                                                            # each flag has its own sign at both ends
        for e in (x, x + w - 22):
            if i % 4 == 0:
                box(d, e, y + h / 3, 22, h / 3, a)
            elif i % 4 == 1:
                poly(d, ((e, y + h / 2), (e + 11, y + 4), (e + 22, y + h / 2), (e + 11, y + h - 4)), a)
            elif i % 4 == 2:
                box(d, e, y, 11, h / 2, a)
                box(d, e + 11, y + h / 2, 11, h / 2, a)
            else:
                oval(d, e + 11, y + h / 2, 7, a)
        if on:
            box(d, x, y, w, h, None, 0, NAVY, 2)
    box(d, 0, 118, W, H, st["BG"])
