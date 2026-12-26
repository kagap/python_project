"""Total night: a lighthouse at the left edge, one beam that sweeps the black page at another angle on every page; the pages are the lit windows up the tower."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

NIGHT, PALE, DIM, GOLD, DARK = "#04060A", "#F4F1E6", "#A7B0BF", "#FFD85E", "#151005"
THIN, BOLD = "AGENCYR.TTF", "AGENCYB.TTF"
LX, LY = 78, 232                                                          # the lamp
# page: lower and upper edge of the beam as slopes, light at the lamp, light far away
BEAM = dict(coast=(-0.262, -0.082, 0.95, 0.10), built=(0.0, 0.76, 1.0, 0.80), reach=(-0.52, 0.215, 1.0, 0.80), nations=(-0.285, -0.085, 1.0, 0.72), giants=(-0.305, 0.43, 1.0, 0.80))
STYLE = dict(tab_boxes=[[LX - 42, 292 + i * 58, 84, 30] for i in range(7)], tab_size=11, body=[190, 120, 1060, 575], font="DIN", NAVY=NIGHT, TEAL="#E0A92E", ACCENT=GOLD, INK=PALE, MUTED=DIM, BG=NIGHT, CARD="#0A0E15", EDGE=NIGHT,
             nav_text="#FFE7A3", nav_active_text="#0A0702", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#0B0F16", "#54400F", "#B0740E"), heat_text="ink", donut_bottom=True, series=["#1A1204", "#5FB7E5", "#FF7A45", "#7BE0B5", "#D7A6FF", "#F4F1E6", "#E0A92E", "#8FA3C4"])


def beam(im, lo, hi, near, far):
    """Light of a lamp between two slopes, soft at the edges, weaker with the distance."""
    w, h = W, H
    y, x = np.mgrid[0:h, 0:w].astype(float)
    dx, dy = x - LX, y - LY
    r, a = np.hypot(dx, dy) + 1e-6, np.arctan2(dy, dx)
    a0, a1 = math.atan(lo), math.atan(hi)
    edge = np.clip(np.minimum(a - a0, a1 - a) * r / 5 + 0.5, 0, 1)
    t = np.clip(r / 1250, 0, 1)
    core = (near + (far - near) * t ** 0.8) * edge
    haze = 0.55 * np.exp(-r / 60) + 0.10 * np.exp(-np.clip(np.maximum(a0 - a, a - a1), 0, None) * 11) * np.exp(-r / 700) * (edge < 1)
    k = np.clip(np.maximum(core, haze), 0, 1)[..., None]
    warm = np.array([255, 243, 200]) * (1 - t[..., None]) + np.array([246, 204, 92]) * t[..., None]
    px = np.array([4, 6, 10]) * (1 - k) + warm * k
    im.paste(Image.fromarray(px.astype("uint8")).resize((W * S, H * S), Image.BICUBIC), (0, 0))


def tower(d, st, keys, active):
    p = lambda q: [(x * S, y * S) for x, y in q]
    d.polygon(p([(0, 706), (30, 690), (128, 692), (170, 712), (185, 720), (0, 720)]), fill="#0B111A")
    d.polygon(p([(LX - 46, 270), (LX + 46, 270), (LX + 62, 700), (LX - 62, 700)]), fill="#161E2B")
    d.polygon(p([(LX + 30, 270), (LX + 46, 270), (LX + 62, 700), (LX + 46, 700)]), fill="#222D3F")
    box(d, LX - 56, 262, 112, 9, "#2C394E")
    for i in range(9):
        box(d, LX - 54 + i * 13.3, 246, 1.6, 17, "#2C394E")
    box(d, LX - 55, 245, 110, 2, "#2C394E")
    box(d, LX - 25, 204, 50, 58, "#FFF6D2")
    for i in range(4):
        box(d, LX - 26 + i * 16.7, 204, 2, 58, "#1B2433")
    oval(d, LX, LY, 11, "#FFFFFF")
    d.polygon(p([(LX - 34, 206), (LX - 22, 188), (LX - 6, 179), (LX + 6, 179), (LX + 22, 188), (LX + 34, 206)]), fill="#222D3F")
    box(d, LX - 1.2, 158, 2.4, 24, "#2C394E")
    for k, (x, y, w, h) in zip(keys, tabs(st, len(keys))):
        on = k == active
        box(d, x - 3, y - 9, w + 6, h + 13, "#0A0E15", 13)
        box(d, x, y - 6, w, h + 7, "#FFD85E" if on else "#4B390F", 11)


def words(d, x, y, text, size, fill, f=THIN):
    write(d, x, y, text, font(f, size), fill)


def tilted(im, x, y, text, size, fill, deg):
    f = font(BOLD, size)
    w = f.getbbox(text)[2] + 20
    lay = Image.new("L", (w, round(size * S * 1.5)), 0)
    ImageDraw.Draw(lay).text((8, lay.height // 2), text, font=f, fill=255, anchor="lm")
    lay = lay.rotate(deg, expand=True, resample=Image.BICUBIC)
    im.paste(Image.new("RGB", lay.size, fill), (round(x * S), round(y * S)), lay)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, NIGHT)
    if active in BEAM:
        beam(im, *BEAM[active])
    else:                                                                 # the lamp looks out to sea: the page stays dark
        beam(im, 0, 0.0001, 0.0, 0.0)
        g = Image.new("L", im.size, 0)
        ImageDraw.Draw(g).polygon([(LX * S, LY * S), (0, 150 * S), (0, 262 * S)], fill=215)
        im.paste(Image.new("RGB", im.size, "#FFE9A6"), (0, 0), g.filter(ImageFilter.GaussianBlur(4)))
    tower(d, st, keys, active)
    if active == "coast":
        words(d, 196, 652, "9,616", 112, GOLD)
        words(d, 440, 628, "LIGHTHOUSES DRAW THE COASTS.", 33, PALE)
        words(d, 440, 672, "MORE THAN ONE IN FOUR IS SWEDISH.", 33, PALE)
        for i, (c, t) in enumerate((("#3F86D9", "1 light"), ("#35C7B0", "2 to 4"), ("#FF9A3D", "5 to 14"), ("#FF3B2F", "15 or more"))):
            oval(d, 1000 + (i % 2) * 120, 630 + (i // 2) * 26, 4.5, c)
            words(d, 1012 + (i % 2) * 120, 630 + (i // 2) * 26, t, 17, PALE)
        words(d, 1000, 684, "in a square of 1.5 degrees", 15, DIM)
    elif active == "built":
        words(d, 190, 66, "HALF OF THEM WERE", 62, PALE)
        words(d, 190, 146, "BUILT BY 1915", 92, GOLD)
    elif active == "reach":
        words(d, 190, 520, "THE HIGHER THE LAMP,", 58, PALE)
        words(d, 190, 590, "THE FURTHER IT SHINES", 58, GOLD)
    elif active == "nations":
        tilted(im, 358, 33, "SWEDEN BUILT 1,927 IN A SINGLE CENTURY", 44, DARK, 10.5)
    elif active == "giants":
        words(d, 190, 52, "137 METRES", 72, GOLD)
    else:
        words(d, 190, 72, title.upper(), 58, GOLD)
