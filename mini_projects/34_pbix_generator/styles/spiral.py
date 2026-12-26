"""The deep sky: a glowing spiral galaxy seen at an angle, nebulae in pink, violet and turquoise; every page is a small nebula cloud (galaxies)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, tabs, write

COL = ["#FF7EC2", "#5FE0D0", "#FFD166", "#B79BFF", "#6FC3FF", "#FF9E7A", "#A8E88A"]
STYLE = dict(tabs=dict(x=26, y=76, w=152, h=32, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#0B0620", TEAL="#5FE0D0", ACCENT="#FF7EC2", INK="#F6F1FF", MUTED="#B9ABDD", BG="#130A2E", CARD="#211446",
             EDGE="#49317F", nav_text="#160B33", nav_active_text="#160B33", radius=14, border=1, dark=True, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#211446", "#6A3FB5", "#D6409F"), heat_text="ink", donut_bottom=True,
             series=["#4DB8FF", "#FF6B6B", "#FFE066", "#5FE0C8", "#C98BFF", "#FFB86B", "#FF4FA3", "#8FE3A0"])
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 122, "#0A0420", "#2A1156")
    rnd = random.Random(22)
    fog = Image.new("RGBA", (W * S, 122 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(fog)
    for cx, cy, c, k in ((640, 30, "#D6409F", 60), (720, 60, "#7A3FE0", 70), (1130, 24, "#12B5B0", 70), (1220, 60, "#3F6BE0", 70), (1185, 20, "#D6409F", 34), (420, 90, "#7A3FE0", 60), (120, 100, "#12B5B0", 46)):        # nebulae
        for _ in range(16):
            x, y, r = cx + rnd.gauss(0, k * 0.55), cy + rnd.gauss(0, k * 0.24), rnd.uniform(k * 0.16, k * 0.5)
            g.ellipse([(x - r) * S, (y - r * 0.7) * S, (x + r) * S, (y + r * 0.7) * S], fill=rgb(c) + (46,))
    fog = fog.filter(ImageFilter.GaussianBlur(9 * S))
    im.paste(fog, (0, 0), fog)
    for _ in range(240):                                                                       # stars
        oval(d, rnd.uniform(0, W), rnd.uniform(1, 118), rnd.choice((0.5, 0.6, 0.8, 1.2)), rnd.choice(("#FFFFFF", "#CFE8FF", "#FFE3B8", "#FFC4E4")))
    cx, cy, tilt = 930, 36, math.radians(-9)
    halo = Image.new("RGBA", (W * S, 122 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(halo)
    for r, c, a in ((170, "#7A5CFF", 60), (110, "#FF7EC2", 70), (52, "#FFD9A0", 150), (24, "#FFF6DC", 255)):
        g.ellipse([(cx - r) * S, (cy - r * 0.3) * S, (cx + r) * S, (cy + r * 0.3) * S], fill=rgb(c) + (a,))
    halo = halo.filter(ImageFilter.GaussianBlur(7 * S))
    im.paste(halo, (0, 0), halo)
    for arm in range(2):                                                                       # two arms of stars
        for i in range(1500):
            t = rnd.random() ** 0.8 * 3.5 * math.pi
            r = 13 * math.exp(0.235 * t)
            a = t + arm * math.pi + rnd.gauss(0, 0.17)
            r *= 1 + rnd.gauss(0, 0.06)
            x, y = r * math.cos(a), r * math.sin(a) * 0.27
            x, y = cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)
            c = rnd.choice(("#FFE9C2", "#FFD9A0", "#FFFFFF")) if r < 45 else rnd.choice(("#8FD0FF", "#C9B5FF", "#FFFFFF", "#6FC3FF", "#FF8CCB", "#7FF0E0"))
            if y < 116:
                oval(d, x, y, rnd.choice((0.5, 0.7, 0.9, 1.4)), c)
    oval(d, cx, cy, 8, "#FFFBEA")
    write(d, 26, 34, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 28, 600), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):                     # clouds
        on, c = k == active, COL[i]
        q = random.Random(i)
        puffs = [(x + w * (j + 0.5) / 9, y + (3 if j % 2 else 5) + q.uniform(-1, 1), q.uniform(8, 12)) for j in range(9)] + [(x + w * (j + 0.5) / 8, y + h - 5 + q.uniform(-1, 1), q.uniform(7, 10)) for j in range(8)]
        fill = "#FFFFFF" if on else c
        if on:                                                                                 # the open page glows
            glow = Image.new("RGBA", (W * S, 124 * S), (0, 0, 0, 0))
            e = ImageDraw.Draw(glow)
            e.rounded_rectangle([(x - 12) * S, (y - 10) * S, (x + w + 12) * S, (y + h + 8) * S], 20 * S, fill=rgb(c) + (255,))
            glow = glow.filter(ImageFilter.GaussianBlur(5 * S))
            im.paste(glow, (0, 0), glow)
        for px, py, r in puffs:
            oval(d, px, py, r, fill)
        box(d, x - 6, y + 2, w + 12, h - 4, fill, 14)
        for j in range(5):
            oval(d, x + q.uniform(2, w - 2), y + q.choice((-1, h + 1)), 1.1, c if on else "#FFFFFF")
    box(d, 0, 122, W, H, st["BG"])
