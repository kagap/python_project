"""Road works by day: a cracked road with holes, cones and a yellow roller; every page is a road sign (potholes)."""
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FFB81C", "#F26A21", "#2E9E5B", "#1E88C9", "#D7263D", "#7A4FB5", "#13A8A0"]
STYLE = dict(tabs=dict(x=24, y=74, w=160, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#2B2D33", TEAL="#1E88C9", ACCENT="#D9480F", INK="#25272D", MUTED="#5F636E", BG="#F3EFE6", CARD="#FFFFFF",
             EDGE="#D8CDB8", nav_text="#FFFFFF", nav_texts=["#25272D", "#25272D", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#25272D"], nav_active_text="#25272D", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD36B", "#F0743A"), heat_text="ink", donut_bottom=True, series=["#1E88C9", "#F26A21", "#2E9E5B", "#D7263D", "#7A4FB5", "#E0A100", "#13A8A0", "#E0569B"])


def cone(d, x, y, k=1.0):
    poly(d, [(x - 3 * k, y - 24 * k), (x + 3 * k, y - 24 * k), (x + 9 * k, y), (x - 9 * k, y)], "#FF6B1A")
    poly(d, [(x - 4.8 * k, y - 17 * k), (x + 4.8 * k, y - 17 * k), (x + 6.4 * k, y - 10.5 * k), (x - 6.4 * k, y - 10.5 * k)], "#FFFFFF")
    box(d, x - 12 * k, y - 2 * k, 24 * k, 4 * k, "#C94A08", 1)


def hole(d, x, y, r):
    for q, c in ((1.0, "#8C8F98"), (0.8, "#1C1D21")):
        d.ellipse([(x - r * q) * S, (y - r * 0.3 * q) * S, (x + r * q) * S, (y + r * 0.3 * q) * S], fill=c)


def roller(d, x, y):
    box(d, x + 22, y - 25, 58, 15, "#FFB81C", 3)
    box(d, x + 30, y - 45, 30, 4, "#2B2D33", 1)
    for q in (x + 32, x + 55):
        box(d, q, y - 43, 3, 19, "#2B2D33")
    box(d, x + 36, y - 40, 18, 15, "#BDE6FA")
    box(d, x + 64, y - 34, 4, 10, "#2B2D33")
    for q in range(4):
        poly(d, [(x + 26 + q * 13, y - 16), (x + 33 + q * 13, y - 16), (x + 29 + q * 13, y - 11), (x + 22 + q * 13, y - 11)], "#2B2D33")
    oval(d, x + 14, y - 14, 15, "#6D717C")
    oval(d, x + 14, y - 14, 11, "#9DA2AE")
    oval(d, x + 14, y - 14, 3, "#2B2D33")
    oval(d, x + 78, y - 12, 13, "#25272D")
    oval(d, x + 78, y - 12, 6, "#FFB81C")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 52, "#7CCBF2", "#FFF1CF")
    rnd = random.Random(9)
    x = 560
    while x < W:                                                                   # the city far away
        w, h = rnd.randint(14, 30), rnd.randint(10, 34)
        box(d, x, 48 - h, w, h, rnd.choice(["#A9C6D8", "#BCD3DF", "#98B9CE"]))
        x += w + rnd.randint(1, 5)
    box(d, 0, 46, W, 72, "#53565F")
    box(d, 0, 45, W, 3, "#C9C2B2")
    for _ in range(900):
        box(d, rnd.uniform(0, W), rnd.uniform(49, 117), 1.2, 0.9, rnd.choice(["#666A75", "#454850", "#747885"]))
    for q in range(10, W, 88):
        box(d, q, 66, 48, 2.6, "#F6F1E4")
    for x in (610, 705, 820, 990, 1240):                                          # cracks
        pts = [(x, 49)]
        while pts[-1][1] < 72:
            pts.append((pts[-1][0] + rnd.uniform(-13, 13), pts[-1][1] + rnd.uniform(3, 6)))
        d.line([(a * S, b * S) for a, b in pts], fill="#1C1D21", width=round(1.6 * S))
        a, b = pts[2]
        d.line([(a * S, b * S), ((a + 15) * S, (b + 3) * S), ((a + 24) * S, (b + 1) * S)], fill="#1C1D21", width=round(1.1 * S))
    for x, y, r in ((655, 57, 26), (765, 62, 20), (900, 56, 30), (1212, 60, 18)):
        hole(d, x, y, r)
    for x, y, k in ((612, 59, 1.0), (700, 62, 1.1), (850, 59, 1.0), (952, 62, 1.1), (1180, 60, 0.9)):
        cone(d, x, y, k)
    box(d, 1022, 50, 150, 12, "#25272D", 2)                                       # fresh asphalt under the roller
    roller(d, 1060, 58)
    write(d, 24, 23, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 530), "#25272D")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c, m = k == active, COL[i], y + h / 2
        sign = lambda e: [(x + 12 - e, y - e), (x + w - 12 + e, y - e), (x + w + e * 1.3, m), (x + w - 12 + e, y + h + e), (x + 12 - e, y + h + e), (x - e * 1.3, m)]
        for q in (x + 40, x + w - 43):
            box(d, q, y + h, 3, 10, "#B9BDC8")
        poly(d, sign(2.5), "#25272D" if on else "#FFFFFF")
        poly(d, sign(0), "#FFFFFF" if on else c)
        for e in (x + 11, x + w - 11):
            oval(d, e, m, 2.6, c if on else "#25272D")
    box(d, 0, 118, W, H, st["BG"])
