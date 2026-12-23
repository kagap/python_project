"""The deep blue at night: sharks glide through light from above and glowing jellyfish; every page is a neon panel with a shark fin on top (sharks)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FF5D73", "#FFC83D", "#34E0C2", "#FF8A3D", "#4CB8FF", "#B78CFF", "#A6E84B"]
STYLE = dict(tabs=dict(x=22, y=76, w=162, h=32, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#031322", TEAL="#34E0C2", ACCENT="#FF5D73", INK="#F1FAFF", MUTED="#9FBFD1", BG="#062238", CARD="#0B3350",
             EDGE="#1D5A80", nav_text="#031322", nav_active_text="#FFFFFF", radius=12, border=1, dark=True, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#0B3350", "#0F8A9D", "#E0457F"), heat_text="ink", donut_bottom=True,
             series=["#4CB8FF", "#FF5D73", "#FFC83D", "#34E0C2", "#B78CFF", "#FF8A3D", "#A6E84B", "#FF86C8"])


def shark(d, x, y, r, a, b, f=1):
    """A shark from the side, r = half of its length, f = -1 looks to the left."""
    q = lambda pts: [(x + f * p * r, y + s * r) for p, s in pts]
    poly(d, q([(-0.72, -0.02), (-1.12, -0.42), (-0.92, 0.0), (-1.05, 0.26)]), a)                                   # tail
    poly(d, q([(-0.06, -0.2), (0.0, -0.56), (0.3, -0.2)]), a)                                                       # back fin
    top = [(-0.8 + i * 0.09, -0.27 * math.sin(math.pi * min(1, i / 20) ** 0.8)) for i in range(21)]
    low = [(1.0 - i * 0.09, 0.2 * math.sin(math.pi * (i / 20) ** 0.8)) for i in range(21)]
    poly(d, q(top + low), a)
    poly(d, q([(0.94, 0.02)] + [(1.0 - i * 0.09, 0.2 * math.sin(math.pi * (i / 20) ** 0.8)) for i in range(2, 19)] + [(-0.5, 0.05), (0.3, 0.07)]), b)
    poly(d, q([(0.34, 0.1), (0.02, 0.48), (0.1, 0.12)]), a)                                                         # side fin
    oval(d, x + f * 0.72 * r, y - 0.06 * r, max(0.9, 0.045 * r), "#031322")
    for i in range(3):
        d.line([((x + f * (0.44 - i * 0.06) * r) * S, (y - 0.08 * r) * S), ((x + f * (0.42 - i * 0.06) * r) * S, (y + 0.08 * r) * S)], fill="#031322", width=round(max(0.6, 0.02 * r) * S))


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#0B6FA8", "#041A2E")
    glow = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for x in range(560, W + 60, 88):
        g.polygon([(x * S, 0), ((x + 30) * S, 0), ((x - 40) * S, 118 * S), ((x - 120) * S, 118 * S)], fill=(160, 235, 255, 34))
    jelly = ((672, 30, 9, "#FF86C8"), (884, 50, 7, "#B78CFF"), (1108, 24, 8, "#A6E84B"), (1254, 52, 7, "#FFC83D"))
    for x, y, r, c in jelly:
        rgb = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        g.ellipse([(x - 2.2 * r) * S, (y - 2.2 * r) * S, (x + 2.2 * r) * S, (y + 2.2 * r) * S], fill=rgb + (80,))
    glow = glow.filter(ImageFilter.GaussianBlur(5 * S))
    im.paste(glow, (0, 0), glow)
    rnd = random.Random(5)
    for _ in range(80):
        oval(d, rnd.uniform(500, W), rnd.uniform(2, 70), rnd.uniform(0.5, 1.5), rnd.choice(["#8FE3FF", "#34E0C2", "#FFC83D", "#FF86C8"]))
    for x, y, r, c in jelly:
        d.pieslice([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], 180, 360, fill=c)
        for j in range(-2, 3):
            d.line([((x + j * r * 0.38 + 1.4 * math.sin(k * 0.9 + j)) * S, (y + k * r * 0.22) * S) for k in range(8)], fill=c, width=round(1.1 * S))
    for x, y, r, a, b, f in ((770, 34, 58, "#7FB2CC", "#EAF6FB", 1), (986, 42, 44, "#FF8A3D", "#FFE0B8", 1), (1186, 32, 52, "#34E0C2", "#E2FFF7", 1)):
        shark(d, x, y, r, a, b, f)
    write(d, 24, 33, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 28, 640), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        fx = x + w - 48
        poly(d, [(fx, y + 3), (fx + 9, y - 6), (fx + 20, y - 13), (fx + 30, y - 15), (fx + 26, y - 6), (fx + 29, y + 3)], c)
        box(d, x, y, w, h, "#031322" if on else c, 9, c, 2.4 if on else 1)
    box(d, 0, 118, W, H, st["BG"])
