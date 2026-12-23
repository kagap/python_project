"""A brass orrery on a museum shelf: painted planets on arms around a lamp, an old star chart behind; the pages are enamel plates (names on planets and moons)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, tabs, write

COL = ["#E8A33D", "#D9573F", "#C2497D", "#7A5CC4", "#2F7FC1", "#1F9E8F", "#7C9A2E"]
STYLE = dict(tabs=dict(x=24, y=74, w=158, h=34, dx=177, dy=0), top=130, font="Georgia", NAVY="#173B45", TEAL="#1F7A8C", ACCENT="#B8472F", INK="#22333B", MUTED="#6A6656", BG="#F6EFDD", CARD="#FFFDF6",
             EDGE="#D9C79A", nav_text="#FFFFFF", nav_active_text="#22333B", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFDF6", "#F1CB7A", "#E58A5B"), heat_text="ink", donut_bottom=True,
             series=["#D9573F", "#2F7FC1", "#E8A33D", "#7A5CC4", "#1F9E8F", "#C2497D", "#7C9A2E", "#8C6B4F"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 122, "#12343D", "#1E5A66")
    rnd = random.Random(5)
    pts = [(rnd.uniform(560, W), rnd.uniform(4, 64)) for _ in range(46)]                               # the engraved chart
    for (a, b), (c, e) in zip(pts[::3], pts[1::3]):
        if math.hypot(a - c, b - e) < 190:
            d.line((a * S, b * S, c * S, e * S), fill="#3B7480", width=S)
    for x, y in pts:
        oval(d, x, y, rnd.uniform(0.7, 1.7), "#CFE3DE")
    cx, cy = 960, 36
    for r in (62, 106, 150, 196, 246):                                                                  # brass rings, seen from the side
        d.ellipse(((cx - r) * S, (cy - r * 0.15) * S, (cx + r) * S, (cy + r * 0.15) * S), outline="#D4A849", width=round(1.8 * S))
    box(d, cx - 3, cy, 6, 34, "#B98A2E")
    oval(d, cx, cy, 17, "#FFD766")
    oval(d, cx, cy, 11, "#FFF3C4")
    for r, a, k, c in ((62, 200, 6, "#C9B79C"), (106, 335, 9, "#E9B872"), (150, 150, 9.5, "#4FA3D9"), (196, 25, 8, "#D9573F"), (246, 195, 15, "#E8C48A")):
        x, y = cx + r * math.cos(math.radians(a)), cy + r * 0.15 * math.sin(math.radians(a))
        d.line((x * S, y * S, x * S, (y - 6) * S), fill="#D4A849", width=round(2 * S))
        if k == 15:
            d.ellipse(((x - 26) * S, (y - 12) * S, (x + 26) * S, (y - 2) * S), outline="#F6E3B0", width=round(3 * S))
        oval(d, x, y - 7, k, c)
        oval(d, x - k * 0.3, y - 7 - k * 0.3, k * 0.35, "#FFF6E0")
    write(d, 26, 34, title, fit(d, title, "georgiab.ttf,georgia.ttf", 27, 660), "#FBEFCF")
    box(d, 0, 66, W, 52, "#7A4A2B")                                                                     # the wooden shelf
    box(d, 0, 66, W, 3, "#B57A48")
    for y in (80, 91, 104):
        d.line((0, y * S, W * S, (y + 3) * S), fill="#6B3F24", width=S)
    box(d, 0, 117, W, 3, "#4E2C18")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x + 2, y + 3, w, h, "#4E2C18", 5)
        dark = {"#E8A33D": "#B5701A", "#D9573F": "#B5432D", "#C2497D": "#A83A69", "#7A5CC4": "#6447AE", "#2F7FC1": "#2368A3", "#1F9E8F": "#17786D", "#7C9A2E": "#5F7820"}[c]
        box(d, x, y, w, h, "#FBEFCF" if on else dark, 5, "#D4A849", 2.4)
        for sx in (x + 8, x + w - 8):
            oval(d, sx, y + h / 2, 2.4, "#8A6420" if on else "#F0D48A")
    box(d, 0, 120, W, H, st["BG"])
