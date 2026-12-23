"""A ride along the waterfront at sunrise: five bicycles in many colours, and the pages are the links of one long bicycle chain (bike share)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

DARK = "#1F2A44"
COL = ["#FF6B4A", "#3D5AFE", "#FFB400", "#00A59B", "#8E5BD0", "#E8418C", "#6FAF00"]
STYLE = dict(tabs=dict(x=30, y=77, w=150, h=32, dx=176, dy=0), top=130, font="Trebuchet MS", NAVY=DARK, TEAL="#00A59B", ACCENT="#E8418C", INK="#1F2A44", MUTED="#5E6785", BG="#FFF6E9", CARD="#FFFFFF",
             EDGE="#F2DCBB", nav_text="#FFFFFF", nav_texts=["#1F2A44", "#FFFFFF", "#1F2A44", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#1F2A44"], nav_active_text="#1F2A44", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFF6E9", "#FFC55C", "#FF6B4A"), heat_text="ink", donut_bottom=True, series=["#FF6B4A", "#3D5AFE", "#FFB400", "#00A59B", "#8E5BD0", "#E8418C", "#6FAF00", "#17A2D8", "#8A92AD", "#B5651D"])


def line(d, a, b, c, w):
    d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=c, width=max(1, round(w * S)))
    oval(d, *a, w / 2, c)
    oval(d, *b, w / 2, c)


def ring(d, x, y, r, c, w):
    d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), outline=c, width=round(w * S))


def bike(d, x, y, c, shirt, skin):
    """A bicycle with a rider; x, y = the ground under the back wheel."""
    r, a, b = 10.5, (x, y - 10.5), (x + 33, y - 10.5)
    for q in (a, b):
        for i in range(5):
            t = i * math.pi / 5
            line(d, (q[0] - r * math.cos(t), q[1] - r * math.sin(t)), (q[0] + r * math.cos(t), q[1] + r * math.sin(t)), "#B9BED0", 0.5)
        ring(d, *q, r, DARK, 1.7)
    crank, seat, head = (x + 14, y - 11), (x + 9.5, y - 25), (x + 28, y - 26)
    for p, q in ((a, crank), (crank, seat), (a, seat), (seat, head), (crank, head), (head, b)):
        line(d, p, q, c, 2.1)
    line(d, (seat[0] - 3, seat[1] - 1.5), (seat[0] + 3.5, seat[1] - 1.5), DARK, 2)
    line(d, head, (head[0] - 1, head[1] - 5), DARK, 1.5)
    line(d, (head[0] - 1, head[1] - 5), (head[0] + 4, head[1] - 5), DARK, 1.6)
    hip, neck = (x + 10, y - 28), (x + 18, y - 41)
    line(d, hip, (x + 20, y - 22), DARK, 3.4)                                   # leg
    line(d, (x + 20, y - 22), (x + 16, y - 8), DARK, 2.8)
    line(d, hip, neck, shirt, 5.5)
    line(d, (neck[0], neck[1] + 1), (head[0] + 1, head[1] - 6), shirt, 2.6)      # arm
    oval(d, neck[0] + 3, neck[1] - 4.5, 3.6, skin)
    d.pieslice(((neck[0] - 1.6) * S, (neck[1] - 9.8) * S, (neck[0] + 7.8) * S, (neck[1] - 0.6) * S), 175, 362, fill=c)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 62, "#FFB58A", "#FFF0CF")
    oval(d, 1180, 40, 23, "#FFD24D")
    x = 612
    for i in range(42):                                                         # the other bank
        w = 10 + (i * 5) % 9
        h = 6 + (i * 11) % 17 + (9 if i in (14, 15, 31) else 0)
        box(d, x, 46 - h, w, h, ("#F39C86", "#EE8C82", "#F7AE92")[i % 3])
        x += w + 1
    box(d, 0, 46, W, 12, "#7CC8D8")
    for i in range(40):
        box(d, i * 34 + (i * 13) % 11, 49 + (i % 3) * 2.4, 14, 1, "#C9EEF2")
    box(d, 0, 58, W, 14, "#F5D9A8")
    box(d, 0, 58, W, 1.6, "#C99B5C")
    for i in range(0, W, 46):
        box(d, i, 64.5, 24, 1.5, "#FFFFFF")
    for i, q in enumerate((636, 756, 876, 996, 1116, 1236)):
        bike(d, q, 66, COL[(i * 3) % 7], COL[(i * 3 + 2) % 7], ("#8D5A3B", "#F1C7A3", "#C68B62")[i % 3])
    write(d, 26, 30, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 560), DARK)
    box(d, 0, 72, W, 46, "#38445F")
    t = tabs(st, len(keys))
    mid = t[0][1] + t[0][3] / 2
    box(d, 0, mid - 4.5, W, 9, "#AEB6C8", 4)                                       # the chain behind the links
    for q in range(4, W, 14):
        oval(d, q, mid, 2.4, "#5A6582")
    for (x, y, w, h), k, c in zip(t, keys, COL):
        on = k == active
        box(d, x - 3, y - 3, w + 6, h + 6, "#FFFFFF" if on else "#232D45", 19)
        box(d, x, y, w, h, "#FFFFFF" if on else c, h / 2)
        if on:
            box(d, x, y, w, h, None, h / 2, c, 3)
        for e in (x + 14, x + w - 14):                                          # the pins of the link
            oval(d, e, mid, 6.5, "#DDE2EC")
            oval(d, e, mid, 2.8, "#38445F")
    box(d, 0, 118, W, H, st["BG"])
