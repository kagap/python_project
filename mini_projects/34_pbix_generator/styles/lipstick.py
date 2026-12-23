"""A dressing table: a mirror with bulbs, perfume, powder, a brush and nail polish; every page is a lipstick lying on the table (cosmetics)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

WINE = "#4A1033"
GOLD, LIGHT = "#D9A441", "#FBE3A6"
COL = ["#E5257F", "#FF7A2F", "#B5179E", "#D62839", "#7A4FD0", "#17A7C4", "#8B4A2B"]
STYLE = dict(tabs=dict(x=22, y=74, w=164, h=32, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=WINE, TEAL="#E5257F", ACCENT="#C2185B", INK="#3B1530", MUTED="#8A5F78", BG="#FFF0F5", CARD="#FFFFFF",
             EDGE="#F6C9DA", nav_text="#FFFFFF", nav_active_text="#3B1530", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD7A8", "#F78FB6"), heat_text="ink", donut_bottom=True, series=["#E5257F", "#FF7A2F", "#F2B705", "#17A7C4", "#8CBF26", "#7A4FD0", "#8B4A2B", "#5C6B8A", "#2A9D6F", "#3E7BFA"])


def polish(d, x, y, c):
    """A bottle of nail polish; y is the table."""
    box(d, x - 5, y - 36, 10, 18, "#2B1B2E", 2)
    box(d, x - 11, y - 20, 22, 20, c, 5)
    box(d, x - 7, y - 16, 3, 11, "#FFFFFF", 1.5)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 66, "#FF9CC2", "#FFD6E4")
    for i in range(9):                                                                          # soft lights on the wall
        oval(d, 640 + i * 84, 12 + (i * 29) % 34, 3 + i % 4, "#FFE6EF")
    cx, cy = 962, 60                                                                            # the mirror
    d.pieslice([(cx - 86) * S, (cy - 58) * S, (cx + 86) * S, (cy + 58) * S], 180, 360, fill=GOLD)
    d.pieslice([(cx - 76) * S, (cy - 49) * S, (cx + 76) * S, (cy + 49) * S], 180, 360, fill="#E9F7FC")
    poly(d, [(cx - 40, cy), (cx - 8, cy - 47), (cx + 10, cy - 48), (cx - 20, cy)], "#FFFFFF")
    for i in range(1, 10):
        a = math.pi * i / 10
        oval(d, cx - 81 * math.cos(a), cy - 53.5 * math.sin(a), 3.6, "#FFF9DC")
    box(d, 0, 60, W, 60, "#8E2A5B")                                                             # the table
    box(d, 0, 60, W, 3, "#C65A8C")
    box(d, 700, 30, 40, 30, "#C9A6F5", 6)                                                       # perfume
    box(d, 705, 40, 30, 16, "#A877EA", 4)
    box(d, 713, 20, 14, 11, GOLD, 2)
    oval(d, 720, 15, 6, LIGHT)
    oval(d, 748, 22, 6, "#E5257F")
    d.line([(720 * S, 21 * S), (744 * S, 22 * S)], fill="#E5257F", width=2 * S)
    for i, c in enumerate(("#D62839", "#FF7A2F", "#17A7C4", "#F2B705")):
        polish(d, 776 + i * 27, 61, c)
    box(d, 1074, 44, 66, 16, "#2B1B2E", 6)                                                      # powder and its puff
    box(d, 1079, 38, 56, 9, "#F6C7A0", 4)
    oval(d, 1107, 31, 11, "#FFFFFF")
    oval(d, 1107, 28, 7, "#FFE0EA")
    poly(d, [(1160, 60), (1166, 60), (1172, 30), (1156, 30)], "#2B1B2E")                        # brush
    box(d, 1155, 24, 18, 8, GOLD, 1)
    d.pieslice([1150 * S, 2 * S, 1178 * S, 44 * S], 180, 360, fill="#F4A6C0")
    box(d, 1192, 34, 18, 26, "#2B1B2E", 2)                                                      # an open lipstick
    box(d, 1194, 24, 14, 11, GOLD, 1)
    poly(d, [(1195.5, 24), (1206.5, 24), (1206.5, 5), (1195.5, 12)], "#D62839")
    polish(d, 1238, 61, "#8CBF26")
    write(d, 24, 32, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 650), WINE)
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):                              # a lipstick on its side: tube, golden ring, slanted tip
        on = k == active
        box(d, x + 2, y + h - 2, w - 6, 5, "#6B1C43", 2.5)
        t = w - 26
        body = "#FFFFFF" if on else c
        poly(d, [(x + t, y + 3), (x + w - 9, y + 3), (x + w + 2, y + h - 3), (x + t, y + h - 3)], c if on else "#FFB3CF" if i_light(c) else "#FF5C93")
        box(d, x, y, t, h, body, 4, c if on else None, 2)
        box(d, x + t - 8, y + 0.5, 12, h - 1, GOLD, 1)
        box(d, x + t - 8, y + 5, 12, 3, LIGHT)
        if not on:
            box(d, x + 5, y + 3.5, t - 18, 2.4, "#FFFFFF", 1.2)
    box(d, 0, 118, W, H, st["BG"])


def i_light(c):
    return c in ("#E5257F", "#D62839")
