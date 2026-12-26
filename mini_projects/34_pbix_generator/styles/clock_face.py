"""A 24-hour dial that is larger than the page: its rim runs off three edges and turns from page to page, so that the open page stands at its hour; 2.5 degrees are ten minutes. The colours are those of the sky."""
import math

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, gradient, oval, tabs, write

INK, CX, CY, R0, R1 = "#1E2A56", 560, 360, 590, 694
SKY = [(0, "#17224F"), (4, "#26357A"), (5.5, "#6D5AA6"), (7, "#F0A3B4"), (9, "#FBCFA4"), (12, "#FFD84D"), (15, "#FFE394"), (18, "#F7A45C"), (20, "#C8587E"), (22, "#4A3A86"), (24, "#17224F")]
HOUR = dict(day=12, morning=7, work=14, evening=21, details=9, about=16)          # what the clock shows on each page
SLOT = [(-25 + 10 * i) for i in range(6)]                                      # degrees below the three o'clock point, 40 minutes apart
BOX = [[round(CX + 646 * math.cos(math.radians(a)) - 46, 1), round(CY + 646 * math.sin(math.radians(a)) - 8, 1), 92, 28] for a in SLOT]
STYLE = dict(tab_boxes=BOX, tab_size=12, body=[70, 118, 990, 500], font="Candara", NAVY=INK, TEAL="#2B3F87", ACCENT="#D6456B", INK=INK, MUTED="#4C5578", BG="#FFF6E6", CARD="#FFFFFF", EDGE="#E9E2D6",
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True, heat=("#FFFFFF", "#FBCFA4", "#D6456B"), heat_text="ink", donut_bottom=True,
             series=["#2B3F87", "#D6456B", "#F6B32C", "#3FA796", "#7A4B9A", "#F08A3C", "#8CC6EC", "#8A90A6"])
SOFT, MID = "Candaral.ttf,segoeuil.ttf", "Candara.ttf,segoeui.ttf"
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def sky(hours):
    at = np.array([h for h, _ in SKY], float)
    col = np.array([rgb(c) for _, c in SKY])
    return np.stack([np.interp(hours % 24, at, col[:, k]) for k in range(3)], -1)


def dial(im, cx, cy, r0, r1, hour_at, angle_at, light=0.0):
    """Paint the sky as a ring: the hour `hour_at` stands at `angle_at` (degrees, clockwise from three o'clock); 15 degrees are an hour."""
    y, x = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    a = np.degrees(np.arctan2(y / S - cy, x / S - cx))
    c = sky(hour_at + (a - angle_at) / 15)
    c = c + (255 - c) * light
    r = np.hypot(y / S - cy, x / S - cx)
    im.paste(Image.fromarray(c.round().astype("uint8")), (0, 0), Image.fromarray(((r >= r0) & (r <= r1)).astype("uint8") * 255))


def rim(im, d, st, keys, active):
    i = keys.index(active)
    y, x = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    im.paste((23, 34, 79), (0, 0), Image.fromarray((np.hypot(y / S - CY, x / S - CX) > R1).astype("uint8") * 255))
    dial(im, CX, CY, R0, R1, HOUR[active], SLOT[i])
    for k in range(144):
        a = math.radians(SLOT[i] + k * 2.5)
        big = k % 6 == 0
        p, q = R0 + 3, R0 + (20 if big else 11)
        d.line([(CX + p * math.cos(a)) * S, (CY + p * math.sin(a)) * S, (CX + q * math.cos(a)) * S, (CY + q * math.sin(a)) * S], fill="#FFFFFF", width=round((2.4 if big else 1.2) * S))
    for j, (bx, by, bw, bh) in enumerate(tabs(st, len(keys))):
        on = j == i
        box(d, bx, by - 3, bw, bh, INK if on else "#FFFFFF", 14)
        m = round((HOUR[active] * 60 + (j - i) * 40) % 1440)
        box(d, bx + 24, by - 22, 44, 16, "#FFFFFF" if on else INK, 8)
        write(d, bx + 46, by - 14, f"{m // 60:02d}:{m % 60:02d}", font("Candarab.ttf", 11), INK if on else "#FFFFFF", "mm")


def day(im, d):
    dial(im, 400, 360, 0, 2000, 12, -90, .12)
    oval(d, 400, 360, 350, "#FFFDF8")
    for h in range(24):
        a = math.radians(h * 15 - 270)
        if h % 3 == 0:
            write(d, 400 + 338 * math.cos(a), 360 + 338 * math.sin(a), f"{h}", font("Candarab.ttf", 13), INK, "mm")
        else:
            oval(d, 400 + 338 * math.cos(a), 360 + 338 * math.sin(a), 1.6, "#9AA0B8")
    write(d, 400, 338, "24", font(SOFT, 104), INK, "mm")
    write(d, 400, 404, "hours", font(SOFT, 38), INK, "mm")
    # a calm field for the words, inside the rim
    lay = Image.new("L", im.size, 0)
    ld = ImageDraw.Draw(lay)
    ld.ellipse(((CX - R0) * S, (CY - R0) * S, (CX + R0) * S, (CY + R0) * S), fill=255)
    ld.ellipse((38 * S, -2 * S, 762 * S, 722 * S), fill=0)
    ramp = np.clip((np.arange(W * S) / S - 470) / 300, 0, 1)[None, :]                       # the sky fades into it
    lay = Image.fromarray((np.asarray(lay) * ramp).astype("uint8"))
    im.paste(Image.new("RGB", im.size, "#FFF1D6"), (0, 0), lay)


def morning(im, d):
    gradient(im, 0, 0, W, H, "#F6B9C6", "#FFE9CF")
    oval(d, 230, 760, 330, "#FBD3B4"); oval(d, 230, 760, 260, "#FCDFB0"); oval(d, 230, 760, 190, "#FFEBA8")
    write(d, 96, 110, "7:00", font(SOFT, 128), INK)


def work(im, d):
    gradient(im, 0, 0, W, H, "#FFD84D", "#FFE795")
    oval(d, 700, 380, 400, "#FFE68A"); oval(d, 700, 380, 330, "#FFF1B8")
    write(d, 92, 96, "Her day, his day", font(SOFT, 76), INK)


def evening(im, d):
    gradient(im, 0, 0, W, H, "#1B2657", "#7A3F7E")
    oval(d, 930, 130, 88, "#FFE9B0"); oval(d, 895, 108, 82, "#222B5E")
    for x, y, r in ((700, 60, 2), (770, 190, 1.5), (1010, 250, 2), (560, 30, 1.6), (850, 250, 1.6), (660, 150, 1.4)):
        oval(d, x, y, r, "#FFFFFF")
    write(d, 92, 92, "The evening glows", font(SOFT, 72), "#FFFFFF")


def calm(im, d, active):
    gradient(im, 0, 0, W, H, "#FFFDF8", "#FFF1DC")
    t = "Every number of the day" if active == "details" else "How the day was measured"
    write(d, 120, 72, t, fit(d, t, SOFT, 54, 860), INK)


def scene(im, d, st, keys, active, title, data):
    {"day": day, "morning": morning, "work": work, "evening": evening}.get(active, lambda a, b: calm(a, b, active))(im, d)
    rim(im, d, st, keys, active)
