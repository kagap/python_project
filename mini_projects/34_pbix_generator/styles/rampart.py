"""A fairy castle country at sunset: painted castles on hills under big flags; every page is a piece of a wall with battlements (castles)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#3A1D4D"
COL = ["#C8324A", "#E08A1E", "#3C8D5A", "#2F6DB5", "#7A4BB0", "#B5486F", "#54708A"]
STYLE = dict(tabs=dict(x=24, y=80, w=160, h=36, dx=177, dy=0), top=132, font="Georgia", NAVY=NAVY, TEAL="#2F6DB5", ACCENT="#B3243C", INK="#33203F", MUTED="#6F5C78", BG="#FBF1E4", CARD="#FFFDF9",
             EDGE="#E3CDB2", nav_text="#FFFFFF", nav_active_text="#33203F", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFF8EC", "#F9C76B", "#E8788A"), heat_text="ink", donut_bottom=True,
             series=["#C8324A", "#2F6DB5", "#E8A21E", "#3C8D5A", "#7A4BB0", "#E0703A", "#2BA3A8", "#D770A4", "#8A6B4F", "#54708A"])


def merlons(d, x, y, w, c, n=5, h=4):
    s = w / (2 * n - 1)
    for i in range(n):
        box(d, x + 2 * i * s, y - h, s, h + 1, c)


def flag(d, x, y, c, f=1, k=1.0):
    box(d, x - 0.7, y - 16 * k, 1.4, 16 * k, NAVY)
    poly(d, [(x, y - 16 * k), (x + f * 15 * k, y - 13 * k), (x + f * 10 * k, y - 11 * k), (x + f * 15 * k, y - 7.5 * k), (x, y - 7 * k)], c)


def tower(d, x, base, w, h, wall, shade, roof=None, c="#C8324A"):
    box(d, x, base - h, w, h, wall)
    box(d, x + w * 0.66, base - h, w * 0.34, h, shade)
    if roof:
        poly(d, [(x - 3, base - h), (x + w + 3, base - h), (x + w / 2, base - h - w * 1.35)], roof)
        flag(d, x + w / 2, base - h - w * 1.35 + 1, c, 1, 0.6)
    else:
        box(d, x - 2, base - h, w + 4, 3, shade)
        merlons(d, x - 2, base - h, w + 4, wall, 3)
    for i in range(int(h // 13)):
        box(d, x + w * 0.4, base - h + 6 + i * 12, 2.4, 5, NAVY)


def castle(d, x, base, k, wall, shade, roof, c):
    tower(d, x + 24 * k, base, 17 * k, 44 * k, wall, shade, roof, c)
    box(d, x, base - 20 * k, 92 * k, 20 * k, wall)
    merlons(d, x, base - 20 * k, 92 * k, wall, 10, 3.4 * k)
    tower(d, x - 5 * k, base, 14 * k, 30 * k, wall, shade)
    tower(d, x + 80 * k, base, 15 * k, 34 * k, wall, shade, roof, c)
    tower(d, x + 50 * k, base, 12 * k, 33 * k, wall, shade, roof, c)
    box(d, x + 40 * k, base - 9 * k, 10 * k, 9 * k, NAVY)
    oval(d, x + 45 * k, base - 9 * k, 5 * k, NAVY)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 88, "#FFC27A", "#FFE9D2")
    oval(d, 1008, 40, 25, "#FFF3C4")
    for x, y, r in ((560, 16, 8), (572, 13, 10), (586, 17, 8), (850, 12, 7), (861, 9, 9), (873, 13, 7), (1236, 20, 8), (1248, 16, 10), (1262, 21, 8)):
        oval(d, x, y, r, "#FFF6EC")
    hill = lambda a, b, y0, c, p: poly(d, [(0, 125)] + [(x, y0 - a * math.sin(x / b + p)) for x in range(0, W + 9, 8)] + [(W, 125)], c)
    hill(9, 70, 66, "#C9A0C8", 0.4)
    hill(8, 95, 73, "#8FBF8A", 2.0)
    castle(d, 610, 74, 0.95, "#F7DDE3", "#DFA9B8", "#C8324A", "#E8A21E")
    castle(d, 775, 78, 0.8, "#FFE7B0", "#E7B85C", "#2F6DB5", "#C8324A")
    castle(d, 925, 76, 1.05, "#E4ECF7", "#A9C0DD", "#7A4BB0", "#3C8D5A")
    castle(d, 1100, 78, 0.85, "#DDF0DC", "#9BCB9E", "#E0703A", "#2F6DB5")
    hill(3, 40, 80, "#5DA36A", 1.0)
    for i, x in enumerate(range(704, W, 21)):                                             # trees between the castles
        if (i * 5) % 7 < 3:
            poly(d, [(x - 5, 80), (x + 5, 80), (x, 65)], ("#2E7D4F", "#3F9460", "#256B45")[i % 3])
    box(d, 0, 90, W, 32, "#CDB79B")                                                        # the long wall behind the tabs
    for j in range(3):
        for i in range(-1, W // 30 + 1):
            box(d, i * 30 + (15 if j % 2 else 0), 91 + j * 10, 28.5, 8.6, ("#D9C6AC", "#D2BD9F", "#E0CFB7")[(i * 3 + j) % 3])
    write(d, 24, 36, title, fit(d, title, "georgiab.ttf,arialbd.ttf", 27, 565), NAVY)
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        a = "#FFFDF9" if on else c
        box(d, x, y, w, h, a)
        for i in range(6):
            box(d, x + i * w / 5.6, y - 7, w / 9.4, 8, c)
        if on:
            box(d, x, y, w, 3, c)
            box(d, x, y, 3, h, c)
            box(d, x + w - 3, y, 3, h, c)
        for e, f in ((x + 14, 1), (x + w - 14, -1)):                                         # a shield at both ends
            poly(d, [(e - 6, y + 10), (e + 6, y + 10), (e + 6, y + 18), (e, y + 27), (e - 6, y + 18)], c if on else "#FFFFFF")
            box(d, e - 1, y + 11, 2, 12, a)
            box(d, e - 5, y + 14, 10, 2, a)
    box(d, 0, 118, W, H, st["BG"])
