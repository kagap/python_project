"""A red mountain railway on a stone viaduct below snowy peaks; the pages are blue station signs hanging in the arches (Swiss stations)."""
from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#17375E"
RED = "#D7262B"
STYLE = dict(tabs=dict(x=24, y=78, w=152, h=30, dx=177, dy=0), top=130, font="Segoe UI", NAVY=NAVY, TEAL="#1F6FC4", ACCENT=RED, INK="#1D2B3A", MUTED="#5A6B7B", BG="#EAF3E4", CARD="#FFFFFF", EDGE="#C3D6B8", nav_text="#FFFFFF", nav_active_text="#D7262B", radius=6, border=1,
             dark=False, title_card=False, top_slicers=False, callout="ACCENT", heat=("#FFFFFF", "#FFE08A", "#F2745F"), heat_text="ink", donut_bottom=True, series=["#1F6FC4", "#19A974", "#F2A900", "#D7262B", "#8C6BB1", "#E46BA0", "#0FA3B1", "#8A5A2B", "#6BA539", "#6B7C8F"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#7CC4EE", "#E4F4FB")
    for q, k in ((560, 1.0), (655, .7), (1185, .9)):                                          # clouds
        for a, b, r in ((0, 0, 7), (9, -3, 9), (20, 0, 7)):
            oval(d, q + a * k, 13 + b * k, r * k, "#FFFFFF")
    far = ((0, 78), (90, 44), (170, 62), (280, 40), (380, 60), (500, 30), (590, 52), (690, 16), (760, 38), (850, 6), (930, 34), (1010, 12), (1090, 40), (1170, 10), (1280, 44), (1280, 118), (0, 118))
    poly(d, far, "#8FA9C4")
    for x, y, a in ((690, 16, 24), (850, 6, 30), (1010, 12, 27), (1170, 10, 29), (500, 30, 20)):          # snow on the peaks
        poly(d, ((x, y), (x + a, y + a * .5), (x + a * .55, y + a * .42), (x + a * .2, y + a * .62), (x - a * .2, y + a * .42), (x - a * .5, y + a * .6), (x - a, y + a * .5)), "#FFFFFF")
    poly(d, ((0, 84), (200, 66), (420, 78), (640, 60), (860, 74), (1060, 58), (1280, 72), (1280, 118), (0, 118)), "#6FB05A")
    poly(d, ((0, 96), (300, 84), (620, 96), (940, 82), (1280, 94), (1280, 118), (0, 118)), "#4F9545")
    box(d, 0, 54, W, 64, "#C9B79A")                                                           # the viaduct: stone with an arch round each sign
    for i, y in enumerate((60, 68, 76, 84, 92, 100, 108)):
        for x in range(-10 + (i % 2) * 11, W, 22):
            box(d, x, y, 20.5, 6.6, ("#BFAC8D", "#D3C3A8", "#C5B394")[(x + i) % 3])
    t = st["tabs"]
    for i in range(7):
        x = t["x"] + i * t["dx"] - 6
        for c, k in (("#A08C6C", 3), ("#CFE9D0", 0)):
            d.pieslice(((x - k) * S, (62 - k) * S, (x + t["w"] + 12 + k) * S, (62 + 62 + k) * S), 180, 360, fill=c)
            box(d, x - k, 92, t["w"] + 12 + 2 * k, 26, c)
        poly(d, ((x, 112), (x + 50, 105), (x + 110, 110), (x + t["w"] + 12, 104), (x + t["w"] + 12, 118), (x, 118)), "#7DBB66")
    box(d, 0, 50, W, 5, "#8D7A5C")
    box(d, 0, 48.6, W, 1.4, "#3C3C3C")
    x = 640                                                                                   # the train
    for c in range(5):
        w = 112
        box(d, x, 25, w, 21, RED, 4)
        box(d, x, 40, w, 2, "#FFFFFF")
        if c in (0, 4):
            poly(d, ((x - 5, 46), (x + 1, 27), (x + 9, 25), (x + 9, 46)) if c == 0 else ((x + w + 5, 46), (x + w - 1, 27), (x + w - 9, 25), (x + w - 9, 46)), RED)
            poly(d, ((x - 1, 37), (x + 2, 29), (x + 9, 29), (x + 9, 37)) if c == 0 else ((x + w + 1, 37), (x + w - 2, 29), (x + w - 9, 29), (x + w - 9, 37)), "#17375E")
        for j in range(6):
            box(d, x + 14 + j * 15, 29, 11, 8, "#17375E" if (c * 6 + j) % 4 else "#FFE08A", 1)
        for j in (16, 28, w - 28, w - 16):
            oval(d, x + j, 46.6, 2.6, "#2B2B2B")
        if c in (1, 3):
            d.line([((x + 50) * S, 25 * S), ((x + 57) * S, 18 * S), ((x + 64) * S, 25 * S)], fill="#3C3C3C", width=S)
        x += w + 3
    d.line((0, 17.5 * S, W * S, 17.5 * S), fill="#5B6B78", width=S // 2)                      # the wire
    f = fit(d, title, "segoeuib.ttf,tahomabd.ttf", 27, 590)
    box(d, 14, 7, d.textlength(title, font=f) / S + 24, 37, "#FFFFFF", 5, RED, 2)
    write(d, 26, 25, title, f, NAVY)
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        for e in (x + 28, x + w - 28):
            d.line((e * S, 66 * S, e * S, y * S), fill="#3C3C3C", width=S)
        box(d, x + 1.5, y + 2, w, h, "#4C6B4B", 3)
        box(d, x, y, w, h, "#FFFFFF" if on else "#1C4FA0", 3, RED if on else "#FFFFFF", 2.5 if on else 1.2)
    box(d, 0, 118, W, H, st["BG"])
