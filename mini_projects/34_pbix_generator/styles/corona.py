"""Totality: a black Sun with its corona over dark hills with a glow on the horizon; every page carries a small Sun, and the Moon moves across it from page to page (solar eclipses)."""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FFD23F", "#FFB52E", "#FF8A3D", "#FF6B4A", "#FF6FC8", "#B78CFF", "#4CB8FF"]
STYLE = dict(tabs=dict(x=22, y=78, w=166, h=34, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#0A0B1E", TEAL="#FFD23F", ACCENT="#FF6B4A", INK="#F7F5FF", MUTED="#B4B6DA", BG="#0D0F26", CARD="#191C3D",
             EDGE="#3A3F75", nav_text="#F7F5FF", nav_active_text="#14152E", radius=14, border=1, dark=True, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#191C3D", "#8A3FA0", "#FF8A3D"), heat_text="ink", donut_bottom=True,
             series=["#FFD23F", "#FF6B4A", "#FF6FC8", "#4CB8FF", "#5FE08A", "#B78CFF", "#FFB52E", "#34E0C2"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 74, "#070818", "#2A1B52")
    gradient(im, 0, 44, W, 30, "#2A1B52", "#E8743B")                                                 # sunset all around the horizon
    rnd = random.Random(12)
    for _ in range(75):
        oval(d, rnd.uniform(715, W), rnd.uniform(1, 40), rnd.uniform(0.35, 1.1), rnd.choice(["#FFFFFF", "#FFE9B8", "#BFD8FF", "#FFC4DE"]))
    cx, cy, r = 1010, 33, 17
    glow = Image.new("L", (W * S, 74 * S), 0)
    g = ImageDraw.Draw(glow)
    for i in range(150):                                                                              # streamers of the corona, long at the equator of the Sun
        a = i / 150 * 2 * math.pi
        n = r * (1.35 + 2.6 * abs(math.cos(a - 0.25)) ** 5 * rnd.uniform(0.5, 1) + rnd.uniform(0, 0.55))
        w = 0.055
        g.polygon([((cx + r * math.cos(a - w)) * S, (cy + r * math.sin(a - w)) * S), ((cx + n * math.cos(a)) * S, (cy + n * math.sin(a)) * S), ((cx + r * math.cos(a + w)) * S, (cy + r * math.sin(a + w)) * S)], fill=rnd.randint(120, 230))
    soft = Image.new("L", glow.size, 0)
    ImageDraw.Draw(soft).ellipse([(cx - 1.7 * r) * S, (cy - 1.7 * r) * S, (cx + 1.7 * r) * S, (cy + 1.7 * r) * S], fill=190)
    mask = ImageChops.lighter(glow.filter(ImageFilter.GaussianBlur(1.2 * S)), soft.filter(ImageFilter.GaussianBlur(6 * S)))
    im.paste(Image.new("RGB", glow.size, "#FFF6E0"), (0, 0), mask)
    oval(d, cx, cy, r + 0.7, "#FF7FA8")                                                               # the pink rim
    oval(d, cx, cy, r, "#05060F")
    oval(d, cx + r * 0.72, cy - r * 0.72, 2.6, "#FFFFFF")                                             # the diamond
    for k in range(4):
        a = k * math.pi / 4 + 0.2
        for q in (1, -1):
            d.line([((cx + r * 0.72) * S, (cy - r * 0.72) * S), ((cx + r * 0.72 + q * 8 * math.cos(a)) * S, (cy - r * 0.72 + q * 8 * math.sin(a)) * S)], fill="#FFFFFF", width=round(0.7 * S))
    for x, c, s in ((800, "#BFD8FF", 1.7), (1160, "#FFE9B8", 2.1)):                                    # planets come out
        oval(d, x, 22 if x < 900 else 18, s, c)
    for base, amp, c, f in ((62, 7, "#3B1F4E", 0.011), (69, 5, "#17122F", 0.019)):                     # hills
        poly(d, [(0, 124)] + [(x, base - amp * math.sin(x * f + base) - amp * 0.5 * math.sin(x * f * 2.7)) for x in range(0, W + 8, 8)] + [(W, 124)], c)
    for x, h in ((1106, 7), (1114, 6), (1120, 7.5), (1240, 6.5), (1247, 7.5)):                         # people who watch
        y = 69 - 5 * math.sin(x * 0.019 + 69) - 2.5 * math.sin(x * 0.0513)
        oval(d, x, y - h, 1.7, "#17122F")
        box(d, x - 1.6, y - h + 1.2, 3.2, h, "#17122F", 1.4)
    write(d, 24, 32, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 28, 700), "#FFFFFF")
    for i, ((x, y, w, h), k, c) in enumerate(zip(tabs(st, len(keys)), keys, COL)):
        on = k == active
        box(d, x, y, w, h, c if on else "#1D1F45", h / 2, c, 1.6)
        sx, sy, sr = x + 18, y + h / 2, 10.5
        disc = Image.new("L", (round(2 * sr * S), round(2 * sr * S)), 0)
        e = ImageDraw.Draw(disc)
        e.ellipse([0, 0, disc.width - 1, disc.height - 1], fill=255)
        q = (i - 3) * 0.56 * sr * S                                                                    # the Moon from the right to the left
        e.ellipse([-q, 0, disc.width - 1 - q, disc.height - 1], fill=0)
        back = "#14152E" if on else "#070818"
        oval(d, sx, sy, sr + 1.2, back)
        if i == 3:
            oval(d, sx, sy, sr, "#FFFFFF")
            oval(d, sx, sy, sr - 2.2, back)
        else:
            im.paste(Image.new("RGB", disc.size, "#FFD23F"), (round((sx - sr) * S), round((sy - sr) * S)), disc)
    box(d, 0, 118, W, H, st["BG"])
