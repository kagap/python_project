"""A dark laboratory: a white beam of starlight goes through a glass prism and opens into a rainbow; the pages are pieces of a spectrum with dark lines in them (colours of stars)."""
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#B07BFF", "#5B9DFF", "#3FD9E8", "#5FE08A", "#FFE04A", "#FF9A3C", "#FF5C6C"]
STYLE = dict(tabs=dict(x=22, y=75, w=168, h=33, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#07060F", TEAL="#FFE04A", ACCENT="#FF5C6C", INK="#F6F4FF", MUTED="#B4AFCF", BG="#0E0C1D", CARD="#1A1730",
             EDGE="#3A3560", nav_text="#0E0C1D", nav_active_text="#FFFFFF", radius=4, border=1, dark=True, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#1A1730", "#4B3FA8", "#C93F78"), heat_text="ink", donut_bottom=True,
             series=["#A56BFF", "#4F9BFF", "#8FE6FF", "#F7F3D0", "#FFE04A", "#FF9A3C", "#FF4F5E", "#5FE08A"])
LINES = [(0.09, 0.8), (0.16, 1.6), (0.83, 1.2), (0.89, 0.7), (0.94, 1.8)]                          # the dark lines at the ends of a tab, away from its text


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#05040C", "#17132C")
    rnd = random.Random(12)
    for _ in range(170):
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 116), rnd.uniform(0.3, 1.1), rnd.choice(["#FFFFFF", "#BFD4FF", "#FFE9A8", "#FFB9A0"]))
    ax, bx, top, low = 812, 892, 5, 66                                                             # the prism: apex in the middle
    mid = (ax + bx) / 2
    light = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(light)
    g.polygon([(690 * S, 50 * S), (690 * S, 54 * S), (834 * S, 38 * S), (834 * S, 34 * S)], fill=(255, 255, 255, 235))
    n = 90
    for i in range(n):                                                                              # the fan of colours, red on top
        t = i / (n - 1) * 6
        a, b = COL[::-1][int(min(t, 5.999))], COL[::-1][min(int(t) + 1, 6)]
        f = t - int(min(t, 5.999))
        rgb = tuple(round(int(a[j:j + 2], 16) * (1 - f) + int(b[j:j + 2], 16) * f) for j in (1, 3, 5))
        y0, y1, q0, q1 = 30 + 10 * i / n, 30 + 10 * (i + 1.4) / n, 2 + 64 * i / n, 2 + 64 * (i + 1.4) / n
        g.polygon([(868 * S, y0 * S), (868 * S, y1 * S), (W * S, q1 * S), (W * S, q0 * S)], fill=rgb + (255,))
        g.line([(834 * S, 36 * S), (868 * S, y0 * S)], fill=rgb + (150,), width=S)
    halo = light.filter(ImageFilter.GaussianBlur(6 * S))
    im.paste(halo, (0, 0), halo)
    im.paste(light, (0, 0), light)
    for x, w in ((960, 1.6), (1004, 0.8), (1050, 2.4), (1096, 1.0), (1108, 1.0), (1162, 1.8), (1204, 0.8), (1238, 2.2)):      # dark lines across the rainbow
        d.line((x * S, 0, x * S, 68 * S), fill="#0B0918", width=max(1, round(w * S)))
    glass = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glass)
    g.polygon([(mid * S, top * S), (bx * S, low * S), (ax * S, low * S)], fill=(190, 215, 255, 60))
    g.polygon([(mid * S, top * S), ((mid + 9) * S, low * S), (ax * S, low * S)], fill=(255, 255, 255, 28))
    im.paste(glass, (0, 0), glass)
    d.line([(mid * S, top * S), (bx * S, low * S), (ax * S, low * S), (mid * S, top * S)], fill="#E6EEFF", width=round(1.8 * S), joint="curve")
    for r, c in ((9, "#FFF3B8"), (5, "#FFFFFF")):                                                   # the star that sends the beam
        poly(d, [(690 - r * 2, 52), (690 - r * 0.4, 52 - r * 0.4), (690, 52 - r * 2), (690 + r * 0.4, 52 - r * 0.4), (690 + r * 2, 52), (690 + r * 0.4, 52 + r * 0.4), (690, 52 + r * 2), (690 - r * 0.4, 52 + r * 0.4)], c)
    write(d, 24, 34, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 28, 620), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x, y, w, h, "#0E0C1D" if on else c, 2, c, 2.4 if on else 1)
        for t, q in LINES:
            box(d, x + t * w, y + 1, q * 1.4, h - 2, c if on else "#0E0C1D")
        if on:
            box(d, x, y + h + 2, w, 4, c)
    box(d, 0, 118, W, H, st["BG"])
