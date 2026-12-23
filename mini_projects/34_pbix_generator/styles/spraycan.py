"""A concrete wall with fresh paint: every page is a sprayed patch that still drips, and seven spray cans stand on the kerb (cars by colour)."""
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, oval, tabs, write

COL = ["#E0218A", "#FF7A00", "#FFC800", "#17A34A", "#0A8FD8", "#7A3FF2", "#E53935"]
STYLE = dict(tabs=dict(x=24, y=64, w=156, h=34, dx=177, dy=0), top=130, font="Verdana", NAVY="#22242B", TEAL="#0A6FB0", ACCENT="#C4166F", INK="#22242B", MUTED="#5E636E", BG="#E9EAEC", CARD="#FFFFFF",
             EDGE="#CBCED4", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#22242B", "#22242B", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"], nav_active_text="#FFFFFF", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD84D", "#FF8FC4"), heat_text="ink", donut_bottom=True, series=["#0A8FD8", "#E0218A", "#FF7A00", "#17A34A", "#7A3FF2", "#E5B100", "#E53935", "#5E636E"])


def scene(im, d, st, keys, active, title, data):
    rnd = random.Random(4)
    box(d, 0, 0, W, 122, "#D3D5D9")
    for _ in range(1500):                                                                     # the grain of the concrete
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 118), rnd.uniform(0.3, 1.0), rnd.choice(("#C3C6CB", "#DFE1E4", "#B9BCC2")))
    mist = Image.new("RGBA", (W * S, 122 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(mist)
    for i, c in enumerate(COL):                                                               # clouds of colour behind the cans
        x, rgb = 800 + i * 70, tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
        g.ellipse(((x - 46) * S, -30 * S, (x + 46) * S, 52 * S), fill=rgb + (150,))
    mist = mist.filter(ImageFilter.GaussianBlur(11 * S))
    im.paste(mist, (0, 0), mist)
    for i, c in enumerate(COL):
        for _ in range(26):
            oval(d, 800 + i * 70 + rnd.gauss(0, 26), rnd.uniform(1, 50), rnd.uniform(0.5, 1.7), c)
        x = 789 + i * 70
        box(d, x + 7, 5, 8, 7, "#22242B", 2)
        box(d, x + 2, 11, 18, 7, "#F4F5F7", 3)
        box(d, x, 17, 22, 37, c, 3)
        box(d, x, 28, 22, 12, "#FFFFFF")
        oval(d, x + 11, 34, 4, c)
        box(d, x + 3, 19, 2.5, 34, "#FFFFFF80")
    box(d, 0, 0, 740, 54, "#22242B")
    for i in range(16):                                                                       # a brushed end of the black strip
        box(d, 730, i * 3.4, rnd.uniform(8, 34), 3.6, "#22242B", 1)
    write(d, 24, 28, title, fit(d, title, "ariblk.ttf,verdanab.ttf", 25, 700), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i]
        r = random.Random(20 + i)
        col = "#22242B" if on else c
        for q in range(5):                                                                    # drips
            dx, n = 14 + q * 31 + r.uniform(-6, 6), r.uniform(3, 15)
            box(d, x + dx, y + h - 8, 5, 8 + n, col, 2.4)
        for _ in range(46):                                                                   # overspray
            oval(d, x + r.choice((-1, 1)) * r.uniform(0, 7) + r.choice((0, w)), y + r.uniform(2, h - 2), r.uniform(0.5, 1.6), col)
        box(d, x, y, w, h, col, 11)
        if on:
            box(d, x + 12, y + h - 7, w - 24, 3.4, c, 1.7)
    box(d, 0, 119, W, H, st["BG"])
