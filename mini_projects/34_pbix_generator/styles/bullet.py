"""A summer day in the fields: poppies, lavender and sunflowers fly past, and the pages are the carriages of one long high speed train (fast trains)."""
from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

DEEP = "#14305C"
COL = ["#C2185B", "#F2711C", "#F6B40E", "#1FA055", "#17B3C1", "#0A7BC2", "#7A6FF0"]
STYLE = dict(tabs=dict(x=20, y=68, w=163, h=36, dx=166, dy=0), top=130, font="Segoe UI", NAVY=DEEP, TEAL="#0A7BC2", ACCENT="#C2185B", INK="#1B2B45", MUTED="#5A6B80", BG="#F1F6E4", CARD="#FFFFFF", EDGE="#CBD9AE",
             nav_text="#14305C", nav_texts=["#14305C"] * 7, nav_active_text="#FFFFFF", radius=12, border=1, dark=False, title_card=False, top_slicers=False, callout="ACCENT", heat=("#FFFFFF", "#FFE08A", "#7CCB8B"), heat_text="ink", donut_bottom=True,
             series=["#7A6FF0", "#F2711C", "#C2185B", "#1FA055", "#0A7BC2", "#F6B40E", "#17B3C1", "#E85AA0"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 62, "#7CC8F2", "#EAF7FF")
    for x, y, r in ((610, 18, 9), (624, 14, 12), (640, 19, 9), (905, 13, 8), (918, 10, 10), (932, 14, 8)):                         # clouds
        oval(d, x, y, r, "#FFFFFF")
    oval(d, 1216, 20, 13, "#FFD23F")
    poly(d, ((520, 62), (680, 38), (860, 52), (1010, 34), (1160, 48), (W, 36), (W, 62)), "#B6D98A")
    for x in (760, 1075, 1130):                                                                                                    # windmills
        box(d, x - 1, 22, 2, 28, "#FFFFFF")
        for a, b in ((0, -13), (11, 7), (-11, 7)):
            d.line((x * S, 22 * S, (x + a) * S, (22 + b) * S), fill="#FFFFFF", width=2 * S)
    box(d, 0, 52, W, 70, "#8CC152")
    for i, c in enumerate(("#9B6BD3", "#F4C430", "#E8503A", "#A5D65A", "#9B6BD3", "#F4C430", "#E8503A", "#A5D65A", "#9B6BD3")):       # strips of flowers, leaning with the speed
        x = i * 150 - 20
        poly(d, ((x + 30, 52), (x + 180, 52), (x + 150, 68), (x, 68)), c)
        for q in range(12):
            oval(d, x + 14 + q * 12.4, 58 + (q % 3) * 3, 1.5, "#FFFFFF" if c == "#A5D65A" else "#5C3A8C" if c == "#9B6BD3" else "#8A4B08" if c == "#F4C430" else "#FFD9CF")
    write(d, 24, 29, title, fit(d, title, "segoeuib.ttf,arialbd.ttf", 27, 560), DEEP)
    ts = tabs(st, len(keys))
    box(d, 0, 108, W, 10, "#A08C74")
    for q in range(0, W, 16):
        box(d, q, 111, 8, 4, "#6E5D4B")
    box(d, 0, 109, W, 2, "#E9ECEF")
    x0, (lx, y, w, h) = ts[0][0], ts[-1]
    e = lx + w
    poly(d, ((e - 4, y), (e + 24, y + 3), (e + 60, y + 16), (e + 78, y + 29), (e + 78, y + h), (e - 4, y + h)), "#EEF2F6")            # the nose
    poly(d, ((e + 24, y + 5), (e + 40, y + 9), (e + 54, y + 16), (e + 28, y + 16)), DEEP)
    box(d, e - 4, y + h - 7, 82, 5, COL[len(keys) - 1])
    oval(d, e + 68, y + 25, 2.4, "#FFE680")
    for i, ((x, y, w, h), k) in enumerate(zip(ts, keys)):
        on, c = k == active, COL[i % 7]
        for q in (x + 20, x + 32, x + w - 32, x + w - 20):
            oval(d, q, y + h + 2, 4, "#2C3440")
        box(d, x + w - 2, y + 4, 8, h - 8, "#46505E")
        box(d, x, y, w, h, DEEP if on else "#EEF2F6", 5)
        for q in range(9):                                                                                                         # windows
            box(d, x + 9 + q * 16.6, y + 3.5, 12, 5.5, "#FFE680" if on else "#4C7FA8", 1.5)
        box(d, x, y + h - 7, w, 5, c)
    box(d, 0, 118, W, H, st["BG"])
