"""A ridge at night with the fire behind it: the pages are glowing embers in the colours of a flame, over a dark forest (wildfires)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FFD23F", "#FFA62B", "#FF7A3D", "#FF5C6C", "#F36BC0", "#B98CFF", "#5CC8FF"]
STYLE = dict(tabs=dict(x=22, y=70, w=158, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#160E1C", TEAL="#FFB23F", ACCENT="#FF7A3D", INK="#FFF4E6", MUTED="#CDB9BF", BG="#1C1324", CARD="#2A1D35",
             EDGE="#553A5C", nav_text="#1C1324", nav_active_text="#1C1324", radius=9, border=1, dark=True, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#2A1D35", "#A6341F", "#E07A00"), heat_text="ink", donut_bottom=True, series=["#FFB23F", "#FF5C6C", "#5CC8FF", "#B98CFF", "#6FD08C", "#F36BC0", "#FFD23F", "#FF8A4C"])


def flame(d, x, y, h, c, lean=0.0):
    pts = []
    for i in range(33):
        t = i / 32 * 2 * math.pi
        v = (1 + math.cos(t)) / 2                                                             # 1 at the tip, 0 at the foot
        r = h * 0.3 * 2.6 * math.sqrt(v) * (1 - v)
        pts.append((x + (r if t < math.pi else -r) + lean * h * v ** 2, y - h * v))
    poly(d, pts, c)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 120, "#2B1240", "#D9481C")
    rnd = random.Random(11)
    glow = Image.new("RGBA", (W * S, 120 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for x in range(740, W + 40, 60):
        g.ellipse(((x - 60) * S, 30 * S, (x + 60) * S, 140 * S), fill=(255, 176, 46, 190))
    glow = glow.filter(ImageFilter.GaussianBlur(16 * S))
    im.paste(glow, (0, 0), glow)
    x = 800
    while x < W + 10:                                                                         # the front of the fire
        h, lean = rnd.uniform(26, 56), rnd.uniform(0.02, 0.22)
        for k, c in ((1, "#E8391D"), (0.72, "#FF8A1F"), (0.42, "#FFE066")):
            flame(d, x, 74, h * k, c, lean)
        x += rnd.uniform(17, 27)
    for _ in range(90):                                                                       # sparks
        oval(d, rnd.uniform(560, W), rnd.uniform(2, 60), rnd.uniform(0.4, 1.4), rnd.choice(("#FFD23F", "#FF9A3D", "#FFE9B0")))
    poly(d, [(0, 120)] + [(q, 63 + 6 * math.sin(q / 90) + 3 * math.sin(q / 31)) for q in range(0, W + 1, 8)] + [(W, 120)], "#160E1C")
    x = 0
    while x < W:                                                                              # the forest
        h = rnd.uniform(9, 22) if x > 760 else rnd.uniform(5, 11)
        b = 66 + 6 * math.sin(x / 90) + 3 * math.sin(x / 31)
        for j in range(3):
            poly(d, ((x - 5 + j * 1.3, b - h * j / 3.4), (x + 5 - j * 1.3, b - h * j / 3.4), (x, b - h * (j + 1.3) / 3)), "#160E1C")
        x += rnd.uniform(6, 13)
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 720), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x, y, w, h, "#FFFFFF" if on else c, 17, "#160E1C", 1)
        flame(d, x + 19, y + h - 7, 21, "#E8391D" if on else "#160E1C", 0.06)
        flame(d, x + 19, y + h - 7, 11, "#FFD23F" if on else c, 0.06)
    box(d, 0, 118, W, H, st["BG"])
