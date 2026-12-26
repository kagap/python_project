"""Collection day: a street with houses, a row of coloured bins and a rubbish lorry; every page is a wheeled bin with a lid (waste and recycling)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

DARK = "#173B2F"
COL = ["#2E9E4F", "#2F80ED", "#F2B705", "#8C5A2B", "#E5533D", "#6C7A89", "#7D4FC4"]
STYLE = dict(tabs=dict(x=24, y=76, w=158, h=31, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=DARK, TEAL="#2F80ED", ACCENT="#2E9E4F", INK="#1B2E27", MUTED="#5A7067", BG="#EEF6E9", CARD="#FFFFFF",
             EDGE="#C5DBBE", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#1B2E27", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"], nav_active_text="#173B2F", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFE08A", "#7CC98A"), heat_text="ink", donut_bottom=True, series=["#2F80ED", "#2E9E4F", "#F2B705", "#E5533D", "#8C5A2B", "#7D4FC4", "#17A2A2", "#6C7A89"])


def arrows(d, x, y, r, c, line=2):
    """Three chasing arrows."""
    for k in range(3):
        a = k * 120 - 90
        d.arc(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), a + 12, a + 92, fill=c, width=int(line * S))
        e = math.radians(a + 104)
        p = lambda rr, t: (x + rr * math.cos(t), y + rr * math.sin(t))
        poly(d, [p(r - 1.7 * line, e - .3), p(r + .7 * line, e - .3), p(r - line / 2, e + .28)], c)


def wheelie(d, x, y, c, k=1.0):
    """A bin that stands on y."""
    poly(d, [(x + 1.5 * k, y - 24 * k), (x + 18.5 * k, y - 24 * k), (x + 16.5 * k, y - 2 * k), (x + 3.5 * k, y - 2 * k)], c)
    box(d, x, y - 27 * k, 20 * k, 4 * k, DARK, 1.5)
    oval(d, x + 14 * k, y - 2 * k, 2.6 * k, "#20262B")
    arrows(d, x + 10 * k, y - 13.5 * k, 4.6 * k, "#FFFFFF", 1.3)


def lorry(d, x, y):
    box(d, x, y - 36, 78, 28, "#2E9E4F", 4)
    poly(d, [(x - 9, y - 30), (x + 3, y - 36), (x + 3, y - 8), (x - 5, y - 8)], "#1F7A3B")
    box(d, x + 4, y - 33, 70, 2, "#7CD08F")
    arrows(d, x + 39, y - 20, 8.5, "#FFFFFF", 2.6)
    box(d, x + 80, y - 30, 26, 22, "#F2B705", 3)
    box(d, x + 92, y - 27, 12, 10, "#CFEBFA", 2)
    box(d, x + 84, y - 34, 6, 4, "#E5533D", 1)
    box(d, x - 4, y - 9, 111, 4, "#3A4650")
    for q in (12, 28, 92):
        oval(d, x + q, y - 4.5, 6, "#20262B")
        oval(d, x + q, y - 4.5, 2.6, "#C9D2D8")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 58, "#BDE6F7", "#F1FBF2")
    for x, y, r in ((610, 14, 9), (622, 11, 11), (635, 15, 8), (985, 10, 8), (996, 8, 10), (1008, 11, 7)):
        oval(d, x, y, r, "#FFFFFF")
    for i, (x, w, h) in enumerate(((560, 44, 26), (610, 36, 32), (652, 48, 24), (708, 38, 34), (752, 46, 27), (1000, 42, 30), (1048, 50, 25), (1104, 38, 33), (1148, 46, 26), (1200, 40, 31), (1246, 40, 25))):
        c = ("#F7D9A8", "#F4B8A5", "#CFE3F3", "#E6D3F0", "#FBE9A9")[i % 5]
        box(d, x, 57 - h, w, h, c)
        poly(d, [(x - 3, 57 - h), (x + w + 3, 57 - h), (x + w / 2, 57 - h - 11)], ("#C75B45", "#7A5C99", "#4F7CA8")[i % 3])
        for q in range(2):
            box(d, x + 6 + q * (w - 20), 57 - h + 6, 8, 7, "#5E86A0")
        box(d, x + w / 2 - 3.5, 46, 7, 11, "#7B4A2E")
    box(d, 0, 57, W, 63, "#7A868F")                                                         # the road
    box(d, 0, 57, W, 4, "#C9CFCB")
    lorry(d, 868, 60)
    for i, c in enumerate(COL[:6]):
        wheelie(d, 672 + i * 26, 60, c)
    for i, c in enumerate((COL[4], COL[1], COL[2], COL[0], COL[6])):
        wheelie(d, 1056 + i * 26, 60, c)
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,tahomabd.ttf", 27, 520), DARK)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i]
        f = "#FFFFFF" if on else c
        for q in (x + 18, x + w - 18):
            oval(d, q, y + h + 2, 5, "#20262B")
            oval(d, q, y + h + 2, 2, "#C9D2D8")
        poly(d, [(x, y), (x + w, y), (x + w - 6, y + h), (x + 6, y + h)], f)
        if on:
            poly(d, [(x + 5, y + h - 4), (x + w - 5, y + h - 4), (x + w - 6, y + h), (x + 6, y + h)], c)
        ly = y - 9 if on else y - 4                                                         # the lid of the page you read is open
        box(d, x - 3, ly, w + 6, 5, c if on else DARK, 2)
        arrows(d, x + 19, y + h / 2, 7, c if on else ("#1B2E27" if i == 2 else "#FFFFFF"), 2)
    box(d, 0, 118, W, H, st["BG"])
