"""A toy shelf: letter blocks, a rubber duck, a stacking ring and a ball under a string of flags; the pages are wooden bricks (recalled products)."""
import math

from pbiart_scenes import H, S, W, box, fit, font, gradient, oval, poly, tabs, write

COL = ["#FFD23F", "#FF8C42", "#FF7B9C", "#C08BF0", "#5DB8FF", "#4FD1B5", "#A5D65A"]
DEEP = ["#D9A400", "#D9661C", "#D94F76", "#9560CC", "#2F8AD6", "#259C84", "#7BAB34"]
STYLE = dict(tabs=dict(x=20, y=72, w=160, h=36, dx=178, dy=0), top=130, font="Trebuchet MS", NAVY="#1D3F72", TEAL="#1976D2", ACCENT="#E03E3E", INK="#1F2A44", MUTED="#5F6C86", BG="#EFF8FF", CARD="#FFFFFF",
             EDGE="#CFE3F5", nav_text="#1F2A44", nav_active_text="#1F2A44", radius=16, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#F5FBFF", "#FFE08A", "#FF9A6B"), heat_text="ink", donut_bottom=True,
             series=["#E03E3E", "#1976D2", "#FFB400", "#2EAD6B", "#9560CC", "#FF7B9C", "#19B5C9", "#F47B20"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 116, "#8AD4FF", "#D8F2FF")
    n = 26
    for i in range(n):                                                                                  # the string of flags
        x, y = i * W / n, 2 + 5 * math.sin(i * math.pi / 4.3) ** 2
        poly(d, [(x + 4, y), (x + W / n - 4, y), (x + W / n / 2, y + 12)], COL[i % 7])
    write(d, 24, 40, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 720), "#1D3F72")
    f = font("trebucbd.ttf,arialbd.ttf", 19)
    for (x, y), t, c in zip(((800, 34), (834, 34), (868, 34)), "ABC", ("#E03E3E", "#1976D2", "#2EAD6B")):   # letter blocks
        box(d, x, y, 32, 32, c, 4)
        box(d, x + 4, y + 4, 24, 24, "#FFF8E1", 3)
        write(d, x + 16, y + 16, t, f, c, "mm")
    oval(d, 960, 53, 14, "#FFD23F")                                                                     # the duck
    poly(d, [(936, 44), (948, 56), (956, 66), (978, 66), (984, 50), (960, 48)], "#FFD23F")
    oval(d, 980, 37, 10, "#FFD23F")
    poly(d, [(988, 35), (1001, 39), (988, 43)], "#FF8C42")
    oval(d, 983, 34, 1.8, "#1F2A44")
    for k, (w, c) in enumerate(((54, "#E03E3E"), (45, "#FF8C42"), (36, "#FFD23F"), (27, "#2EAD6B"))):  # the stacking rings
        box(d, 1052 - w / 2, 57 - k * 9, w, 9, c, 4.5)
    oval(d, 1052, 25, 5, "#1976D2")
    oval(d, 1124, 49, 17, "#FFFFFF")                                                                    # the ball
    for a, c in ((0, "#E03E3E"), (120, "#1976D2"), (240, "#FFD23F")):
        d.pieslice(((1124 - 17) * S, 32 * S, (1124 + 17) * S, 66 * S), a, a + 60, fill=c)
    poly(d, [(1204, 28), (1228, 66), (1180, 66)], "#E03E3E")                                            # the warning sign
    poly(d, [(1204, 36), (1221, 62), (1187, 62)], "#FFFFFF")
    write(d, 1204, 53, "!", font("trebucbd.ttf,arialbd.ttf", 17), "#E03E3E", "mm")
    box(d, 0, 66, W, 50, "#F2C48D")                                                                     # the shelf
    box(d, 0, 66, W, 3, "#FFE3BC")
    box(d, 0, 113, W, 5, "#C98F52")
    for (x, y, w, h), k, c, e in zip(tabs(st, len(keys)), keys, COL, DEEP):
        on = k == active
        for j in range(4):                                                                              # the studs of the brick
            box(d, x + 20 + j * 36, y - 4, 16, 6, "#FFFFFF" if on else e, 2)
        box(d, x, y + 3, w, h, e, 6)
        box(d, x, y, w, h, "#FFFFFF" if on else c, 6, e, 2.6 if on else 1)
    box(d, 0, 118, W, H, st["BG"])
