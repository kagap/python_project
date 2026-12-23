"""A sheet of drawing paper with scribbles of a child, and the pages are wax crayons in their paper sleeves (colour names)."""
import math

from pbiart_scenes import H, S, W, box, fit, poly, tabs, write

COL = ["#e50000", "#f97306", "#ffc512", "#15b01a", "#0343df", "#7e1e9c", "#c20078"]
DARK = ["#9e0000", "#b34f00", "#b88a00", "#0c7511", "#02298a", "#521266", "#850052"]
STYLE = dict(tabs=dict(x=24, y=70, w=162, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#2B2440", TEAL="#0343df", ACCENT="#c20078", INK="#2B2440", MUTED="#6B6278", BG="#FFF9EA", CARD="#F3EDE0", EDGE="#D9CCB2", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#2B2440", "#2B2440", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"], nav_active_text="#2B2440", radius=12, border=1, dark=False,
             title_card=False, top_slicers=False, callout="ACCENT", heat=("#FFFFFF", "#FFD84D", "#FF7FB5"), heat_text="ink", donut_bottom=True, series=["#0343df", "#e50000", "#15b01a", "#f97306", "#7e1e9c", "#ffc512", "#c20078", "#029386", "#ff81c0", "#653700"])


def wax(d, pts, c, w):
    """A crayon line: a thick stroke with thin rough ones along it."""
    d.line([(x * S, y * S) for x, y in pts], fill=c, width=round(w * S), joint="curve")
    for k in (-0.55, 0.5):
        d.line([(x * S, (y + w * k + math.sin(i * 2.3 + k) * 0.7) * S) for i, (x, y) in enumerate(pts)], fill=c, width=S)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, st["BG"])
    for i, c in enumerate(COL[:6]):                                                         # a rainbow
        r = 74 - i * 7
        wax(d, [(1220 + r * math.cos(math.radians(a)), 68 - r * 0.82 * math.sin(math.radians(a))) for a in range(0, 181, 5)], c, 5)
    x0 = 560
    for i, c in enumerate(("#ff81c0", "#75bbfd", "#96f97b", "#ffff14", "#bf77f6", "#ff796c", "#029386", "#fac205", "#0343df", "#e50000", "#15b01a", "#c20078")):          # zigzag samples of colour
        x = x0 + i * 46
        wax(d, [(x + (j % 2) * 30 + j * 0.6, 12 + j * 4.3 + (i % 3) * 2) for j in range(9)], c, 3.4)
    write(d, 24, 32, title, fit(d, title, "trebucbd.ttf,segoeuib.ttf", 28, 515), st["INK"])
    wax(d, [(26 + q * 10, 55 + math.sin(q * 0.8) * 2) for q in range(48)], "#c20078", 3)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c, e = k == active, COL[i % 7], DARK[i % 7]
        poly(d, ((x + w - 16, y + 4), (x + w - 4, y + h / 2 - 5), (x + w - 4, y + h / 2 + 5), (x + w - 16, y + h - 4)), c)          # the tip
        box(d, x, y, w - 14, h, c, 4)
        box(d, x, y + h - 7, w - 14, 7, e, 3)
        box(d, x + 9, y, w - 36, h, "#FFFFFF" if on else c)                                 # the paper sleeve
        for q in (x + 9, x + w - 31):
            box(d, q, y, 3, h, e)
        if on:
            box(d, x + 14, y + 3, w - 47, 2.4, c)
            box(d, x + 14, y + h - 5.4, w - 47, 2.4, c)
    box(d, 0, 118, W, H, st["BG"])
