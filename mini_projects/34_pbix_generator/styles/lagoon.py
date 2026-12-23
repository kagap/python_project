"""A reef under clear water: corals in every colour grow from the sand, fish swim by and the pages are bright bubbles (heat stress of coral reefs)."""
import math
import random

from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FF6B6B", "#FFD23F", "#FF8FC7", "#7CE577", "#FF9F45", "#C3A6FF", "#FFFFFF"]
STYLE = dict(tabs=dict(x=22, y=62, w=160, h=36, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#064663", TEAL="#0083A3", ACCENT="#FF6B6B", INK="#0B3142", MUTED="#50707E", BG="#E3F8F8", CARD="#FFFFFF",
             EDGE="#A9E0E3", nav_text="#0B3142", nav_active_text="#FFFFFF", radius=16, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#EAFBFA", "#FFD23F", "#FF6B6B"), heat_text="ink", donut_bottom=True,
             series=["#0091B3", "#FF6B6B", "#F2A900", "#8A5BD6", "#2FA866", "#F25FA6", "#FF8C32", "#3F6FD9"])


def branch(d, x, y, an, ln, wd, col, rnd, deep):
    ex, ey = x + ln * math.cos(an), y - ln * math.sin(an)
    d.line([(x * S, y * S), (ex * S, ey * S)], fill=col, width=round(wd * S))
    oval(d, ex, ey, wd / 2, col)
    if deep:
        for q in (-0.5, 0.45):
            branch(d, ex, ey, an + q + rnd.uniform(-0.15, 0.15), ln * 0.72, wd * 0.8, col, rnd, deep - 1)


def fish(d, x, y, r, a, b):
    poly(d, ((x + r * 1.0, y), (x + r * 2.0, y - r * 0.8), (x + r * 2.0, y + r * 0.8)), b)
    d.ellipse(((x - r * 1.4) * S, (y - r * 0.85) * S, (x + r * 1.3) * S, (y + r * 0.85) * S), fill=a)
    for q in (-0.35, 0.45):
        d.line([((x + q * r) * S, (y - r * 0.72) * S), ((x + q * r) * S, (y + r * 0.72) * S)], fill=b, width=round(r * 0.28 * S))
    oval(d, x - r * 0.9, y - r * 0.18, r * 0.17, "#0B3142")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#0079A1", "#12A9B8")
    rays = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(rays)
    for x in range(80, W, 190):
        g.polygon([(x * S, 0), ((x + 46) * S, 0), ((x - 30) * S, 118 * S), ((x - 110) * S, 118 * S)], fill=(255, 255, 255, 20))
    im.paste(rays, (0, 0), rays)
    rnd = random.Random(21)
    poly(d, [(0, 120)] + [(x, 111 + 3 * math.sin(x / 47)) for x in range(0, W + 1, 10)] + [(W, 120)], "#FBE3A6")
    pal = ["#FF6B6B", "#FFD23F", "#FF8FC7", "#8A5BD6", "#FF9F45", "#7CE577"]
    for i, x in enumerate(range(8, W, 59)):
        c = pal[(i * 5 + i // 6) % 6]
        if i % 3 == 0:
            branch(d, x, 118, math.pi / 2, 9, 3.4, c, rnd, 3)
        elif i % 3 == 1:
            for j in range(-3, 4):
                oval(d, x + j * 4.4, 114 - (9 - abs(j) * 2), 5, c)
        else:
            for j in (-7, 0, 7):
                q = rnd.uniform(12, 24)
                box(d, x + j - 2.6, 118 - q, 5.4, q, c, 2.6)
    for x, y, r, a, b in ((948, 22, 11, "#FFD23F", "#0B3142"), (1006, 42, 8, "#FF9F45", "#FFFFFF"), (1072, 20, 9, "#FF8FC7", "#8A5BD6"), (1128, 42, 11, "#FF6B6B", "#FFD23F"), (1196, 22, 8, "#7CE577", "#064663"), (1240, 44, 6, "#FFD23F", "#FF6B6B")):
        fish(d, x, y, r, a, b)
    write(d, 24, 31, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 890), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x, y, w, h, "#064663" if on else c, 18, c if on else "#FFFFFF", 2.6 if on else 1.4)
    box(d, 0, 118, W, H, st["BG"])
