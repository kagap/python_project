"""An August night on the hills: shooting stars fly out of one point of the sky, a small camera under a dome watches, and every page is a falling star with a tail (meteors)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FFD93D", "#2EE6C0", "#FF8A3D", "#4CC9F0", "#FF86C8", "#B78CFF", "#8CF08C"]
STYLE = dict(tabs=dict(x=22, y=78, w=166, h=30, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#0A0E2A", TEAL="#2EE6C0", ACCENT="#FFD93D", INK="#F4F6FF", MUTED="#AEB9DE", BG="#0D1233", CARD="#171E4A",
             EDGE="#37418A", nav_text="#0A0E2A", nav_active_text="#FFFFFF", radius=10, border=1, dark=True, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#171E4A", "#5A3FB0", "#E0527A"), heat_text="ink", donut_bottom=True,
             series=["#FFB061", "#E6EAFF", "#8CF08C", "#4CC9F0", "#FFD93D", "#FF5C5C", "#B78CFF", "#2EE6C0", "#FF86C8", "#5B8CFF", "#FF8A3D", "#5661B0"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#0B0F33", "#3B2A78")
    rnd = random.Random(12)
    for _ in range(120):
        oval(d, rnd.uniform(660, W), rnd.uniform(0, 72), rnd.uniform(0.3, 1.1), rnd.choice(["#FFFFFF", "#BFD0FF", "#FFE9B0"]))
    cx, cy = 905, 24                                                                            # the point they all fly out of
    glow = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    streaks = ((202, 70, 150, 0), (184, 90, 200, 1), (168, 55, 120, 2), (150, 40, 60, 4), (-6, 80, 190, 2), (8, 70, 160, 3), (-14, 200, 330, 0), (17, 120, 205, 4), (28, 45, 90, 5), (3, 230, 345, 1), (196, 205, 280, 5))
    for a, r0, r1, c in streaks:
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a)) * 0.75
        rgb = tuple(int(COL[c][i:i + 2], 16) for i in (1, 3, 5))
        g.line([((cx + u * r0) * S, (cy + v * r0) * S), ((cx + u * r1) * S, (cy + v * r1) * S)], fill=rgb + (150,), width=5 * S)
    glow = glow.filter(ImageFilter.GaussianBlur(3 * S))
    im.paste(glow, (0, 0), glow)
    for a, r0, r1, c in streaks:
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a)) * 0.75
        for q in range(12):                                                                     # thin at the start, thick at the head
            p0, p1 = r0 + (r1 - r0) * q / 12, r0 + (r1 - r0) * (q + 1) / 12
            d.line([((cx + u * p0) * S, (cy + v * p0) * S), ((cx + u * p1) * S, (cy + v * p1) * S)], fill=COL[c] if q > 3 else "#7D74B8", width=max(1, round((0.4 + q * 0.16) * S)))
        oval(d, cx + u * r1, cy + v * r1, 2.2, "#FFFFFF")
    star = [(880, 10), (893, 18), (905, 24), (914, 34), (921, 45), (935, 50), (902, 38), (890, 47), (881, 52)]          # stars like Perseus, not to scale
    for p, q in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 7), (7, 8)):
        d.line([(star[p][0] * S, star[p][1] * S), (star[q][0] * S, star[q][1] * S)], fill="#8FA0E8", width=S)
    for x, y in star:
        oval(d, x, y, 1.9, "#FFFFFF")
    for base, amp, c, k in ((74, 11, "#2A2263", 0.011), (86, 9, "#1B1A4C", 0.017), (100, 6, "#0D1233", 0.023)):                                  # hills
        poly(d, [(0, 119)] + [(x, base - amp * math.sin(x * k + base) - amp * 0.4 * math.sin(x * k * 2.7)) for x in range(0, W + 9, 8)] + [(W, 119)], c)
    x, y = 1262, 58                                                                             # the camera under its dome on a post
    box(d, x - 1.5, y, 3, 17, "#8E99C9")
    box(d, x - 11, y - 3, 22, 5, "#C9D2F5", 2)
    d.pieslice([(x - 9) * S, (y - 14) * S, (x + 9) * S, (y + 6) * S], 180, 360, fill="#5C73D6")
    oval(d, x - 2, y - 7, 2.6, "#0A0E2A")
    oval(d, x - 2.8, y - 7.8, 0.8, "#FFFFFF")
    write(d, 24, 33, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 28, 620), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on, m = k == active, y + h / 2
        body = [(x + h / 2, y), (x + w - 34, y + 1), (x + w + 4, m), (x + w - 34, y + h - 1), (x + h / 2, y + h)]
        f = "#0A0E2A" if on else c
        oval(d, x + h / 2, m, h / 2, f)
        poly(d, body, f)
        if on:
            d.line([(p * S, q * S) for p, q in body], fill=c, width=2 * S, joint="curve")
            d.arc([x * S, y * S, (x + h) * S, (y + h) * S], 90, 270, fill=c, width=2 * S)
        r = [(x + 14 + (7.5 if i % 2 == 0 else 3.2) * math.sin(i * math.pi / 5), m - (7.5 if i % 2 == 0 else 3.2) * math.cos(i * math.pi / 5)) for i in range(10)]
        poly(d, r, c if on else "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])
