"""Dusk over a village: one great comet with a white and a blue tail above the roofs, a telescope on the hill, and every page is a star that pulls a tail (comets)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#1D2A5C"
COL = ["#FFC93C", "#FF6B6B", "#3EC1D3", "#9BDE7E", "#FF9A3C", "#C79BFF", "#7FB2FF"]
STYLE = dict(tabs=dict(x=24, y=79, w=164, h=32, dx=177, dy=0), tab_indent="   ", top=130, font="Verdana", NAVY=NAVY, TEAL="#0F8B9D", ACCENT="#D6336C", INK="#1D2A5C", MUTED="#5D6890", BG="#EEF0FB", CARD="#FFFFFF",
             EDGE="#C9CFEE", nav_text="#1D2A5C", nav_active_text="#1D2A5C", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD97A", "#F78CA2"), heat_text="ink", donut_bottom=True, series=["#E63946", "#F4A300", "#0F8B9D", "#3A6FD8", "#7B4FC9", "#2E9E5B", "#E0569B", "#8A94B8", "#FF7F3F", "#17B3A3"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 78, "#26337A", "#F2A0A6")
    rnd = random.Random(8)
    for _ in range(70):
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 34), rnd.uniform(0.4, 1.1), rnd.choice(["#FFFFFF", "#FFE9B0", "#CFE0FF"]))
    hx, hy = 716, 47                                                                                 # the head; both tails point away from the sun, which has just set on the left
    for blur, parts in ((5, (((1.0, -0.150), 330, 26, (255, 236, 200, 120)), ((1.0, -0.045), 290, 9, (120, 200, 255, 150)))), (1.6, (((1.0, -0.150), 270, 13, (255, 247, 225, 190)), ((1.0, -0.045), 250, 3.4, (170, 225, 255, 210))))):
        g = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
        q = ImageDraw.Draw(g)
        for (u, v), n, wide, c in parts:
            for i in range(60):                                                                       # it gets wider and fainter
                a, b = n * i / 60, n * (i + 1) / 60
                bend = lambda z: -0.00022 * z * z if wide > 10 else 0
                s0, s1 = 3 + wide * i / 60, 3 + wide * (i + 1) / 60
                q.polygon([((hx + u * a) * S, (hy + v * a + bend(a) * -0.55 - s0) * S), ((hx + u * b) * S, (hy + v * b + bend(b) * -0.55 - s1) * S), ((hx + u * b) * S, (hy + v * b + bend(b) * -0.55 + s1) * S), ((hx + u * a) * S, (hy + v * a + bend(a) * -0.55 + s0) * S)], fill=c[:3] + (round(c[3] * (1 - i / 60)),))
        for r, al in ((13, 90), (8, 190)):
            q.ellipse([(hx - r) * S, (hy - r) * S, (hx + r) * S, (hy + r) * S], fill=(255, 244, 210, al))
        g = g.filter(ImageFilter.GaussianBlur(blur * S))
        im.paste(g, (0, 0), g)
    oval(d, hx, hy, 5.2, "#FFFFFF")
    poly(d, [(560, 120), (560, 74), (680, 70), (800, 73), (930, 66), (1040, 71), (1130, 56), (1190, 50), (1240, 54), (W, 62), (W, 120)], "#3C3A78")           # the hill
    for x, w, h, wall, roof in ((800, 24, 13, "#FFE3B8", "#C8553D"), (828, 20, 17, "#F7C6A3", "#8E3B5E"), (854, 28, 12, "#FFF1D6", "#D9773C"), (912, 24, 14, "#FFD9A8", "#A8434B"), (940, 21, 18, "#FBE7C6", "#5E4B9B"), (966, 28, 12, "#F7C6A3", "#C8553D"), (1000, 22, 14, "#FFF1D6", "#8E3B5E")):
        box(d, x, 74 - h, w, h + 4, wall)
        poly(d, [(x - 3, 75 - h), (x + w / 2, 75 - h - w * 0.45), (x + w + 3, 75 - h)], roof)
        for i in range(2):
            box(d, x + 4 + i * (w - 13), 78 - h, 5, 5, "#FFB627")
    box(d, 888, 47, 14, 31, "#FFF1D6")                                                                # the church
    poly(d, [(885, 48), (895, 25), (905, 48)], "#5E4B9B")
    box(d, 894.2, 18, 1.6, 8, "#FFF1D6")
    box(d, 892, 20, 6, 1.6, "#FFF1D6")
    oval(d, 895, 55, 3.2, "#FFB627")
    x, y = 1196, 33                                                                                   # the telescope on its three legs, and a person beside it
    for q in (-13, 1, 13):
        d.line([x * S, (y + 2) * S, (x + q) * S, (y + 19) * S], fill="#141B3F", width=round(2.2 * S))
    tube = lambda a, b, r, c: poly(d, [(x + u * q - v * s * r, y + v * q + u * s * r) for q, s in ((a, -1), (b, -1), (b, 1), (a, 1))], c)
    u, v = math.cos(math.radians(198)), math.sin(math.radians(198))
    tube(-20, 26, 5, "#F4F6FF")
    tube(20, 31, 6.6, "#D6336C")
    tube(-28, -19, 2.8, "#FFC93C")
    oval(d, x, y + 2, 3.2, "#FFC93C")
    box(d, 1229, 38, 8, 15, "#D6336C", 3)
    oval(d, 1233, 33, 4.2, "#FFD9B5")
    box(d, 1229.5, 50, 3, 7, "#141B3F")
    box(d, 1233.8, 50, 3, 7, "#141B3F")
    for x, r in ((1060, 9), (1078, 12), (1100, 8), (590, 9), (612, 12), (636, 8)):                       # trees
        box(d, x - 1.2, 66, 2.4, 11, "#3A2A3F")
        oval(d, x, 68 - r * 0.6, r, "#2F6B62" if r > 8 else "#3F8571")
    box(d, 0, 74, W, 46, "#2B2F6B")
    write(d, 24, 32, title, fit(d, title, "verdanab.ttf,arialbd.ttf", 27, 640), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on, cx, cy = k == active, x + 17, y + h / 2
        f = "#FFFFFF" if on else c
        for i, (dy, ln) in enumerate(((-h / 2, w - 16), (-h / 6, w), (h / 6, w - 7))):                  # a tail of three ribbons
            poly(d, [(cx, cy + dy), (x + ln - 9, cy + dy), (x + ln, cy + dy + h / 6), (x + ln - 9, cy + dy + h / 3 + 0.5), (cx, cy + dy + h / 3 + 0.5)], f)
        star = [(cx + (21 if i % 2 == 0 else 10) * math.sin(i * math.pi / 5), cy + 1 - (21 if i % 2 == 0 else 10) * math.cos(i * math.pi / 5)) for i in range(10)]
        poly(d, star, "#2B2F6B")
        poly(d, [(cx + (a - cx) * 0.84, cy + 1 + (b - cy - 1) * 0.84) for a, b in star], c if on else "#FFFFFF")
    box(d, 0, 119, W, H, st["BG"])
