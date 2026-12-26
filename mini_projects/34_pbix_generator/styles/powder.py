"""Deep snow: a white slope with curved tracks, skiers in bright jackets, a rescue dog, and the pages are piste markers (avalanches)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#1B2A49"
COL = ["#1C75D8", "#D62839", "#2B2B3A", "#F2B90C", "#12936A", "#8E44AD", "#F26B21"]
STYLE = dict(tabs=dict(x=24, y=68, w=158, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=NAVY, TEAL="#1C75D8", ACCENT="#D62839", INK="#1B2A49", MUTED="#5B6B88", BG="#E6EEF9", CARD="#FFFFFF", EDGE="#BCCDE6", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#FFFFFF", "#1B2A49", "#FFFFFF", "#FFFFFF", "#1B2A49"],
             nav_active_text="#1B2A49", radius=12, border=1, dark=False, title_card=False, top_slicers=False, callout="ACCENT", heat=("#FFFFFF", "#9FD0F5", "#F58A8F"), heat_text="ink", donut_bottom=True,
             series=["#1C75D8", "#D62839", "#F2B90C", "#12936A", "#8E44AD", "#F26B21", "#1AB0C9", "#E2559B", "#7A8699", "#8A5A2B"])


def tree(d, x, y, k):
    box(d, x - 1.2 * k, y - 3 * k, 2.4 * k, 5 * k, "#6B4A2F")
    for j, w in enumerate((9, 7, 5)):
        t = y - 3 * k - j * 6 * k
        poly(d, ((x - w * k, t), (x + w * k, t), (x, t - 10 * k)), "#1F6B4F")
        poly(d, ((x - w * k * .45, t - 5.5 * k), (x + w * k * .45, t - 5.5 * k), (x, t - 10 * k)), "#FFFFFF")


def skier(d, x, y, jacket, pants, k=1.0):
    p = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    ln = lambda q, c, w: d.line([(a * S, b * S) for a, b in p(*q)], fill=c, width=round(w * k * S), joint="curve")
    ln(((-15, 1), (12, 9), (16, 8)), "#1B2A49", 1.6)                                          # skis, legs, body, arm and pole, head
    ln(((-1, 5), (4, -2), (-3, -8)), pants, 4.2)
    ln(((-3, -8), (3, -17)), jacket, 6.5)
    ln(((2, -14), (10, -10)), jacket, 3)
    ln(((10, -11), (3, 5)), "#5B6B88", 1)
    oval(d, x + 6 * k, y - 21 * k, 3.7 * k, "#F0C3A0")
    d.pieslice(((x + 2 * k) * S, (y - 25.4 * k) * S, (x + 10 * k) * S, (y - 17.4 * k) * S), 170, 360, fill=pants)


def dog(d, x, y, k=1.0):
    p = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    fur, dark = "#C9782E", "#6E3F1B"
    poly(d, p((-24, -14), (-34, -24), (-31, -26), (-20, -18)), fur)                           # tail, legs, body, vest, head, ear, nose
    for a in (-20, -14, 8, 14):
        box(d, x + a * k, y - 10 * k, 5 * k, 11 * k, "#FFFFFF" if a > 0 else fur, 1.5 * k)
    box(d, x - 24 * k, y - 22 * k, 44 * k, 15 * k, fur, 7 * k)
    box(d, x - 12 * k, y - 23 * k, 21 * k, 16 * k, "#F26B21", 2 * k)
    box(d, x - 3.4 * k, y - 20.5 * k, 3.8 * k, 11 * k, "#FFFFFF")
    box(d, x - 7 * k, y - 17 * k, 11 * k, 3.8 * k, "#FFFFFF")
    oval(d, x + 22 * k, y - 25 * k, 8.5 * k, fur)
    box(d, x + 23 * k, y - 26 * k, 14 * k, 8 * k, "#FFFFFF", 3.5 * k)
    oval(d, x + 36 * k, y - 24.5 * k, 2 * k, "#1B1B1B")
    oval(d, x + 25 * k, y - 28 * k, 1.3 * k, "#1B1B1B")
    poly(d, p((14, -31), (20, -33), (20, -19), (14, -17)), dark)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#4FA3E8", "#D9EDFC")
    poly(d, ((0, 50), (110, 40), (260, 48), (430, 36), (560, 46), (660, 10), (720, 30), (800, 2), (880, 30), (960, 8), (1040, 26), (1130, 4), (1210, 24), (1280, 6), (1280, 118), (0, 118)), "#A9C8E8")
    for a, b in (((660, 10), (690, 44)), ((800, 2), (842, 48)), ((960, 8), (990, 44)), ((1130, 4), (1170, 46))):          # the side in the shade
        poly(d, (a, (a[0] + 52, a[1] + 24), b, (a[0] - 6, 60)), "#7FA9D3")
    slope = lambda x: 58 - 4 * math.sin(x / 190) - (x - 560) * .004
    d.polygon([(0, H)] + [(x * S, slope(x) * S) for x in range(0, W + 1, 4)] + [(W * S, 118 * S), (0, 118 * S)], fill="#FFFFFF")
    for a, c in ((0, "#C9DCF0"), (5, "#C9DCF0"), (22, "#DCE8F6"), (27, "#DCE8F6")):           # the tracks in the snow
        d.line([(x * S, (slope(x) + 7 + a * .55 + 2.4 * math.sin(x / 13)) * S) for x in range(560, W, 3)], fill=c, width=S)
    for x, k in ((588, .9), (606, 1.15), (757, .8), (905, .95), (922, .75), (1062, 1.0), (1262, 1.1)):
        tree(d, x, slope(x) + 2, k)
    for x, a, b in ((672, "#F2B90C", "#1C75D8"), (835, "#E2559B", "#1B2A49"), (990, "#12936A", "#D62839")):
        skier(d, x, slope(x) - 3, a, b, 1.05)
    dog(d, 1165, slope(1165) + 3, 1.15)
    write(d, 24, 26, title, fit(d, title, "trebucbd.ttf,tahomabd.ttf", 27, 535), NAVY)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):                    # a pole and an arrow for each page
        on, c = k == active, COL[i]
        box(d, x + 10, y - 7, 5, 118 - y + 7, "#8A6B4A")
        box(d, x + 10, y - 7, 5, 4, "#D62839")
        arrow = lambda e: ((x - e, y - e), (x + w - 12, y - e), (x + w + 4 + e, y + h / 2), (x + w - 12, y + h + e), (x - e, y + h + e))
        poly(d, [(a + 2, b + 2.5) for a, b in arrow(0)], "#A9BEDA")
        poly(d, arrow(0), c)
        if on:
            poly(d, arrow(-3), "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])
