"""A repair shop in the evening: cars in bright paint on their lifts under hanging lamps, tools on the wall; every page is a number plate with four bolts (car recalls)."""
import math

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FF4D6D", "#FFD53D", "#35B7FF", "#4ADE80", "#FF8A1F", "#B388FF", "#2DD4BF"]
STYLE = dict(tabs=dict(x=24, y=84, w=158, h=32, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#10141A", TEAL="#35B7FF", ACCENT="#FF8A1F", INK="#F6F3EC", MUTED="#B3BDC9", BG="#1A2029", CARD="#252E3A",
             EDGE="#3C4959", nav_text="#10141A", nav_active_text="#10141A", radius=8, border=1, dark=True, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#252E3A", "#2F6F9F", "#D9542B"), heat_text="ink", donut_bottom=True, series=["#35B7FF", "#FF8A1F", "#4ADE80", "#FF4D6D", "#B388FF", "#FFD53D", "#2DD4BF", "#FF9EC4"])


def car(d, x, y, c, k=1.0, kind=0):
    """x, y = the lower left corner between the wheels."""
    q = lambda *p: [(x + a * k, y - b * k) for a, b in p]
    if kind == 0:                                                                              # a saloon
        poly(d, q((0, 0), (0, 10), (12, 13), (22, 23), (48, 23), (59, 13), (74, 10), (76, 0)), c)
        poly(d, q((17, 13), (24, 21), (34, 21), (34, 13)), "#BFE6FF")
        poly(d, q((37, 13), (37, 21), (47, 21), (54, 13)), "#BFE6FF")
    elif kind == 1:                                                                            # a pickup
        poly(d, q((0, 0), (0, 14), (34, 14), (36, 25), (54, 25), (61, 14), (77, 12), (78, 0)), c)
        poly(d, q((39, 14), (40, 23), (52, 23), (57, 14)), "#BFE6FF")
    else:                                                                                      # a small van
        poly(d, q((0, 0), (0, 25), (4, 28), (52, 28), (66, 14), (75, 11), (76, 0)), c)
        for a in (6, 21, 36):
            poly(d, q((a, 15), (a, 25), (a + 12, 25), (a + 12, 15)), "#BFE6FF")
    box(d, x + 72 * k, y - 8 * k, 5 * k, 3 * k, "#FFF3B0", 1)
    box(d, x - 1 * k, y - 8 * k, 4 * k, 3 * k, "#FF4D6D", 1)
    for a in (15, 61):
        oval(d, x + a * k, y + 1 * k, 7.4 * k, "#0B0E12")
        oval(d, x + a * k, y + 1 * k, 3.6 * k, "#C9D3DE")


def wrench(d, x, y, n, c):
    box(d, x - 1.4, y, 2.8, n, c, 1)
    for e in (y, y + n):
        oval(d, x, e, 4, c)
        oval(d, x, e + (-2.4 if e == y else 2.4), 1.9, "#33404F")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 122, "#3A4757", "#222B36")
    for y in range(6, 66, 12):                                                                 # the brick wall
        for x in range(-20 if y % 24 else -4, W, 32):
            box(d, x, y, 30, 10, None, 0, "#42505F", 1)
    glow = Image.new("RGBA", (W * S, 122 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    lamps = (772, 938, 1104)
    for x in lamps:
        g.polygon([((x - 9) * S, 8 * S), ((x + 9) * S, 8 * S), ((x + 74) * S, 72 * S), ((x - 74) * S, 72 * S)], fill=(255, 226, 140, 74))
    glow = glow.filter(ImageFilter.GaussianBlur(6 * S))
    im.paste(glow, (0, 0), glow)
    box(d, 0, 70, W, 60, "#151A21")
    for x in range(0, W, 24):                                                                  # the edge of the floor
        poly(d, ((x, 74), (x + 12, 74), (x + 6, 70), (x - 6, 70)), "#FFD53D")
    box(d, 622, 8, 66, 50, "#33404F", 3, "#5A6B7E", 1)                                         # the tool board
    for i, (n, c) in enumerate(((30, "#FF4D6D"), (26, "#FFD53D"), (22, "#4ADE80"), (18, "#35B7FF"), (14, "#FF8A1F"))):
        wrench(d, 633 + i * 11, 17, n, c)
    for i, (x, c, up) in enumerate(((734, "#FF4D6D", 14), (900, "#35B7FF", 6), (1066, "#FFD53D", 12))):
        for e in (x - 10, x + 84):
            box(d, e, 20, 4, 50, "#8493A3")
        box(d, x - 10, 70 - up, 98, 3, "#FF8A1F")
        car(d, x, 62 - up, c, 1.0, i)
    for x in lamps:
        box(d, x - 0.7, 0, 1.4, 5, "#8493A3")
        poly(d, ((x - 4, 4), (x + 4, 4), (x + 11, 11), (x - 11, 11)), "#4ADE80")
        box(d, x - 7, 11, 14, 2, "#FFF3B0", 1)
    for i in range(3):                                                                         # a stack of tires and a red tool chest
        box(d, 1184, 58 - i * 11, 30, 11, "#0B0E12", 5, "#5A6B7E", 1)
    box(d, 1226, 26, 42, 42, "#E5383B", 3)
    for i in range(4):
        box(d, 1229, 30 + i * 9, 36, 7, "#B3262A", 1)
        box(d, 1241, 33 + i * 9, 12, 1.6, "#F6F3EC")
    write(d, 24, 34, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 28, 580), "#F6F3EC")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x + 1.5, y + 2, w, h, "#05070A", 6)
        box(d, x, y, w, h, "#FFFFFF" if on else c, 6)
        box(d, x + 3, y + 3, w - 6, h - 6, None, 4, c if on else "#10141A", 2.4 if on else 1)
        for a in (x + 13, x + w - 13):
            for b in (y + 9, y + h - 9):
                oval(d, a, b, 2.1, "#5A6B7E")
    box(d, 0, 122, W, H, st["BG"])
