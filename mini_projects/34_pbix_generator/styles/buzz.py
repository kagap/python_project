"""A swamp at dusk: mosquitoes dance round a glowing lamp over the reeds, and the pages are jars with a lid (mosquitoes)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FFC23C", "#8BE05A", "#FF7A59", "#4FC3F7", "#E58BFF", "#5FE3C0", "#FFE58A"]
STYLE = dict(tabs=dict(x=24, y=79, w=158, h=31, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#17122B", TEAL="#8BE05A", ACCENT="#FFC23C", INK="#FBF6E9", MUTED="#C4BBD6", BG="#1D1A33", CARD="#2C2749",
             EDGE="#514A7C", nav_text="#17122B", nav_active_text="#FFFFFF", radius=12, border=1, dark=True, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#2C2749", "#3F7D5C", "#D9622B"), heat_text="ink", donut_bottom=True, series=["#FF9F45", "#8BE05A", "#4FC3F7", "#E58BFF", "#FFE066", "#FF6B81", "#5FE3C0", "#B9A7FF"])


def line(d, pts, c, w):
    d.line([(x * S, y * S) for x, y in pts], fill=c, width=max(1, round(w * S)), joint="curve")


def mosquito(d, x, y, k, f=1, c="#120D22", wing="#D9D2F2"):
    """A mosquito from the side, f = -1 looks to the left."""
    p = lambda *q: [(x + f * a * k, y + b * k) for a, b in q]
    poly(d, p((-2, -3), (-19, -17), (-22, -13), (-5, -1)), wing)
    poly(d, p((0, -3), (-9, -21), (-13, -19), (-3, -1)), wing)
    line(d, p((-3, 0), (-12, 3), (-21, 9)), c, 3.2 * k)                 # abdomen
    for a, b in ((-9, 1.6), (-14, 4.4), (-18, 7)):
        line(d, p((a, b - 1.6), (a - 1, b + 2.2)), "#FFC23C", 1.1 * k)
    oval(d, x, y - k, 4.2 * k, c)
    oval(d, x + f * 6 * k, y + 0.6 * k, 2.7 * k, c)
    line(d, p((7, 2), (17, 10)), c, 1.1 * k)                            # the needle
    line(d, p((7, -1), (13, -5)), c, 0.8 * k)
    for a, b, g, h in ((-2, 9, -9, 20), (1, 10, 0, 21), (3, 8, 9, 18)):
        line(d, p((a * 0.6, 2), (a * 2, b), (g, h)), c, 0.9 * k)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 62, "#3A2A6B", "#F08A4B")
    glow = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    lx, ly = 968, 32
    for r, a in ((72, 60), (46, 90), (26, 150)):
        g.ellipse([(lx - r) * S, (ly - r) * S, (lx + r) * S, (ly + r) * S], fill=(255, 226, 120, a))
    glow = glow.filter(ImageFilter.GaussianBlur(9 * S))
    im.paste(glow, (0, 0), glow)
    rnd = random.Random(8)
    for i in range(34):                                                 # the far trees
        x, h = 560 + i * 22, rnd.uniform(9, 22)
        poly(d, [(x - 9, 60), (x, 60 - h), (x + 9, 60)], "#4B2F63")
    gradient(im, 0, 58, W, 60, "#7A4468", "#1D1A33")
    for _ in range(46):                                                 # light on the water
        x, y = rnd.uniform(0, W), rnd.uniform(61, 76)
        line(d, [(x, y), (x + rnd.uniform(8, 30), y)], rnd.choice(["#C9704F", "#A45866", "#E8A05A"]), 0.8)
    for x, y, r in ((640, 66, 13), (772, 69, 10), (1090, 67, 14), (1210, 70, 10)):          # water lilies
        d.pieslice([(x - r) * S, (y - r * 0.28) * S, (x + r) * S, (y + r * 0.28) * S], 25, 335, fill="#3E8F55")
        oval(d, x - 2, y - 2, 2.3, "#FFB3D1")
    box(d, lx - 2, 0, 4, 14, "#17122B")                                 # the lamp
    poly(d, [(lx - 13, 20), (lx - 6, 12), (lx + 6, 12), (lx + 13, 20)], "#17122B")
    box(d, lx - 9, 20, 18, 24, "#FFE88C", 3, "#17122B", 1.6)
    oval(d, lx, 32, 5, "#FFFFFF")
    box(d, lx - 12, 44, 24, 4, "#17122B", 1)
    for x0 in (588, 700, 838, 1056, 1150, 1262):                        # reeds and cattails
        for j in range(6):
            x, h, b = x0 + j * 5 - 12, rnd.uniform(20, 48), rnd.uniform(-7, 7)
            line(d, [(x, 72), (x + b * 0.4, 72 - h * 0.6), (x + b, 72 - h)], rnd.choice(["#1F4D3A", "#2C6B45", "#173B33"]), 1.7)
            if j % 2 == 0:
                box(d, x + b - 2, 72 - h - 7, 4, 11, "#6B3A1E", 2)
    for x, y, k, f in ((906, 22, 0.95, 1), (1022, 20, 0.85, -1), (1010, 50, 0.55, -1), (926, 52, 0.5, 1), (760, 26, 0.8, 1), (1108, 30, 0.75, -1), (1206, 22, 0.7, -1), (654, 30, 0.6, 1)):
        mosquito(d, x, y, k, f)
    write(d, 24, 30, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 27, 530), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i]
        box(d, x, y, w, h + 3, "#17122B" if on else c, 9, c, 2.4 if on else 1)
        box(d, x + 14, y - 8, w - 28, 8, c if on else "#D8D2E6", 2)       # the lid with its grooves
        for q in range(int(x + 20), int(x + w - 18), 7):
            line(d, [(q, y - 6.5), (q, y - 1.5)], "#17122B" if on else "#8A80A8", 0.9)
        if not on:
            line(d, [(x + 6, y + 8), (x + 6, y + h - 8)], "#FFFFFF", 2.4)
        mosquito(d, x + w - 17, y + h / 2 + 1, 0.5, -1, c if on else "#17122B", "#FFFFFF" if not on else "#8A80A8")
    box(d, 0, 118, W, H, st["BG"])
