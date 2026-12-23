"""An arctic night: curtains of green, turquoise, violet and pink light over a line of firs; every page has a colour of the aurora (geomagnetic storms)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#3DF5A0", "#2FE0D0", "#4DB8FF", "#9D8CFF", "#D77BFF", "#FF7AC8", "#FFC94D"]
STYLE = dict(tabs=dict(x=22, y=68, w=162, h=36, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#070B22", TEAL="#3DF5A0", ACCENT="#FF7AC8", INK="#F2F5FF", MUTED="#A9B3D6", BG="#0B1030", CARD="#141B45",
             EDGE="#33407F", nav_text="#0B1030", nav_active_text="#0B1030", radius=12, border=1, dark=True, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#141B45", "#0E7C66", "#8A35C9"), heat_text="ink", donut_bottom=True,
             series=["#3DF5A0", "#4DB8FF", "#D77BFF", "#FFC94D", "#FF7AC8", "#2FE0D0", "#9D8CFF", "#FF8F5C"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#050822", "#1B2A6B")
    rnd = random.Random(8)
    for _ in range(150):
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 80), rnd.uniform(0.3, 1.0), "#C9D4FF")
    light = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(light)
    for band in range(3):
        for x in range(400, W, 2):
            t = (x - 400) / (W - 400)
            c = COL[min(int(t * 6 + band * 0.7), 6)]
            rgb = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
            base = 78 - band * 20 + 11 * math.sin(x / 58 + band * 2) + 5 * math.sin(x / 23 + band)
            tall = 40 + 16 * math.sin(x / 31 + band * 3) + 6 * math.sin(x / 7)
            for k in range(6):
                g.line([(x * S, (base - tall * k / 6) * S), (x * S, (base - tall * (k + 1) / 6) * S)], fill=rgb + (int(min(1, t * 5) * (255 - k * 40)),), width=3 * S)
    light = light.filter(ImageFilter.GaussianBlur(1.3 * S))
    im.paste(light, (0, 0), light)
    x = 0
    while x < W:                                                                      # firs on the horizon
        h = rnd.uniform(12, 34)
        for j in range(3):
            poly(d, ((x - 8 + j * 2, 118 - h * j / 3.4), (x + 8 - j * 2, 118 - h * j / 3.4), (x, 118 - h * (j + 1.3) / 3)), "#050822")
        x += rnd.uniform(7, 16)
    write(d, 24, 34, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 760), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        if on:
            box(d, x - 4, y - 4, w + 8, h + 8, "#0B1030", 22, c, 2)
        box(d, x, y, w, h, "#FFFFFF" if on else c, 18)
    box(d, 0, 118, W, H, st["BG"])
