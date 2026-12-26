"""A show stage at night: coloured spotlights, a mirror ball, glitter in the air and a microphone on its stand; the pages are glowing disco lamps (music styles)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FF3D81", "#FFB800", "#00D4C8", "#8C6BFF", "#FF7A2F", "#45C4FF", "#A6E22E"]
STYLE = dict(tabs=dict(x=24, y=68, w=156, h=36, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#2A1458", TEAL="#0FA3A3", ACCENT="#D6246E", INK="#24143F", MUTED="#6B5C8C", BG="#F3EEFC", CARD="#FFFFFF",
             EDGE="#D9CBF5", nav_text="#1C0B3A", nav_active_text="#1C0B3A", radius=16, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFC2DC", "#B79BFF"), heat_text="ink", donut_bottom=True, series=["#D6246E", "#0FA3A3", "#F2A100", "#7A55E8", "#F0672A", "#2E8FE0", "#6DAE1F", "#A23BB5"])


def mix(a, b, t):
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(p, q))


def star(d, x, y, r, c):
    poly(d, [(x + (r if i % 2 == 0 else r * 0.25) * math.cos(i * math.pi / 4), y + (r if i % 2 == 0 else r * 0.25) * math.sin(i * math.pi / 4)) for i in range(8)], c)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 120, "#1B0B3D", "#4A1C7C")
    for x0, x1, c in ((640, 560, COL[0]), (735, 790, COL[1]), (850, 760, COL[2]), (1130, 1215, COL[3]), (1220, 1130, COL[5]), (1040, 1010, COL[4])):        # the beams
        for k in range(5):
            w = 44 - k * 9
            poly(d, ((x0 - 3, 0), (x0 + 3, 0), (x1 + w, 60), (x1 - w, 60)), mix("#38166A", c, 0.10 + 0.10 * k))
        box(d, x0 - 9, 0, 18, 6, "#0E0523", 2)
        oval(d, x0, 7, 4, c)
    cx, cy, r = 960, 32, 25                                                                    # the mirror ball
    box(d, cx - 1, 0, 2, 8, "#C9BFE8")
    oval(d, cx, cy, r, "#EDE7FF")
    rnd = random.Random(7)
    for j in range(-4, 5):
        y = cy + j * 5.4
        half = math.sqrt(max(0, r * r - (y - cy) ** 2))
        n = max(2, round(half / 3.1))
        for i in range(n):
            a = cx + half * math.sin((i + 0.5) / n * math.pi - math.pi / 2)
            w = half * math.pi / n * math.cos((i + 0.5) / n * math.pi - math.pi / 2)
            box(d, a - w * 0.42, y - 2.2, max(1.2, w * 0.84), 4.4, rnd.choice(COL + ["#FFFFFF", "#CFC4F2", "#A995E0", "#CFC4F2"]))
    for i in range(130):                                                                        # glitter
        x, y = rnd.uniform(560, W), rnd.uniform(2, 58)
        if abs(x - cx) > 32:
            (star if i % 6 == 0 else oval)(d, x, y, rnd.uniform(2.6, 4.6) if i % 6 == 0 else rnd.uniform(0.6, 1.5), rnd.choice(COL + ["#FFFFFF"]))
    box(d, 1087, 26, 3, 36, "#D8D2EA")                                                          # the microphone
    poly(d, ((1083, 24), (1094, 24), (1091, 40), (1086, 40)), "#2B2140")
    oval(d, 1088.5, 17, 9, "#E9E4F7")
    for k in (-5, 0, 5):
        d.line(((1080.5 * S, (17 + k * 0.8) * S), (1096.5 * S, (17 + k * 0.8) * S)), fill="#8F84B5", width=S)
        d.line(((1088.5 + k) * S, 9 * S, (1088.5 + k) * S, 25 * S), fill="#8F84B5", width=S)
    box(d, 1079, 24, 19, 3, COL[1], 1)
    box(d, 0, 60, W, 52, "#160830")                                                             # the front of the stage
    box(d, 0, 60, W, 2.5, COL[0])
    write(d, 24, 30, title, fit(d, title, "seguibl.ttf,segoeuib.ttf", 27, 560), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        for g in range(4):                                                                      # the glow
            box(d, x - 5 + g, y - 5 + g, w + 10 - 2 * g, h + 10 - 2 * g, mix("#160830", "#FFFFFF" if on else c, 0.12 + 0.10 * g), 22 - g)
        box(d, x, y, w, h, "#FFFFFF" if on else c, 18, c, 3 if on else 1)
        oval(d, x + 17, y + h / 2, 6, c if on else mix(c, "#FFFFFF", 0.75))
        oval(d, x + 15.5, y + h / 2 - 1.8, 2, "#FFFFFF")
    for i in range(0, W, 14):                                                                   # the row of bulbs at the edge
        oval(d, i + 7, 115.5, 2.6, COL[(i // 14) % 7])
    box(d, 0, 120, W, H, st["BG"])
