"""Dusk in Los Angeles: palms, a low skyline, cars in every colour parked at the meters, and the pages are blocks of a painted kerb (parking tickets)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NIGHT = "#1B1230"
COL = ["#FF4D5E", "#FFB03A", "#37D0C0", "#4DA8FF", "#B58CFF", "#8FD14F", "#FF86B8"]
STYLE = dict(tabs=dict(x=24, y=84, w=162, h=30, dx=177, dy=0), top=130, font="Segoe UI", NAVY=NIGHT, TEAL="#37D0C0", ACCENT="#FF4D5E", INK="#FFF6EC", MUTED="#C6B5DB", BG="#1B1230", CARD="#2A1E47",
             EDGE="#4C3A78", nav_text="#1B1230", nav_active_text="#FFFFFF", radius=8, border=1, dark=True, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#2A1E47", "#8A2F78", "#FF7A3C"), heat_text="ink", donut_bottom=True, series=["#FFB03A", "#37D0C0", "#FF4D5E", "#B58CFF", "#4DA8FF", "#FF86B8", "#8FD14F", "#F4E04D", "#FF7A3C", "#A9A3C4"])


def palm(d, x, y, h, c):
    for i in range(14):                                                        # a slightly bent trunk
        t = i / 13
        oval(d, x + 5 * math.sin(t * 1.4), y - h * t, 1.7 - 0.6 * t, c)
    cx, cy = x + 5 * math.sin(1.4), y - h
    for a in (-170, -140, -110, -70, -40, -10, 15, 165):
        r = math.radians(a)
        px, py = cx + 13 * math.cos(r), cy + 8 * math.sin(r) + 4
        mx, my = cx + 8 * math.cos(r), cy + 9 * math.sin(r) - 3
        poly(d, [(cx, cy - 1), (mx, my - 1.4), (px, py), (mx, my + 1.8), (cx, cy + 1.4)], c)


def car(d, x, y, c):
    """A parked car from the side; x, y = the ground under the back bumper."""
    poly(d, [(x + 9, y - 13), (x + 17, y - 22), (x + 37, y - 22), (x + 47, y - 13)], c)
    box(d, x, y - 14, 60, 10, c, 4)
    poly(d, [(x + 13, y - 13.5), (x + 18.5, y - 20), (x + 26, y - 20), (x + 26, y - 13.5)], "#CFE8F5")
    poly(d, [(x + 28, y - 13.5), (x + 28, y - 20), (x + 36, y - 20), (x + 43, y - 13.5)], "#CFE8F5")
    for q in (x + 13, x + 46):
        oval(d, q, y - 4, 5.2, "#120B22")
        oval(d, q, y - 4, 2.3, "#C9C3D6")
    box(d, x + 56.5, y - 12, 3.5, 3, "#FFF2A8", 1)
    box(d, x, y - 12, 2.5, 3, "#FF4D5E", 1)


def post(d, x, y, on):
    """A parking meter; the little window is green or red."""
    box(d, x - 1.2, y - 24, 2.4, 24, "#D5CDE6")
    d.pieslice(((x - 6) * S, (y - 39) * S, (x + 6) * S, (y - 27) * S), 180, 360, fill="#EDE8F7")
    box(d, x - 6, y - 33.2, 12, 10, "#EDE8F7", 2)
    d.pieslice(((x - 4) * S, (y - 37) * S, (x + 4) * S, (y - 29) * S), 180, 360, fill="#37C871" if on else "#FF3B4E")
    box(d, x - 2.5, y - 30, 5, 1.4, NIGHT)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 38, "#3B1C6B", "#D6487A")
    gradient(im, 0, 38, W, 30, "#D6487A", "#FFB25E")
    oval(d, 905, 52, 26, "#FFE08A")
    x = 560
    for i in range(56):                                                        # the city
        w = 9 + (i * 7) % 10
        h = 5 + (i * 5) % 9 + (22 if 27 <= i <= 34 else 0) * (0.6 + (i * 3 % 5) / 8)
        box(d, x, 66 - h, w, h + 2, ("#6E2A6E", "#5D2468", "#7D3172")[i % 3])
        for j in range(int(h // 6)):
            box(d, x + 2 + (j * 3) % 5, 66 - h + 3 + j * 5, 1.6, 1.6, "#FFD98A")
        x += w + 0.8
    for q, h in ((596, 44), (640, 34), (790, 42), (1012, 36), (1060, 48), (1218, 40), (1264, 30)):
        palm(d, q, 68, h, "#2A1247")
    box(d, 0, 66, W, 12, "#3A2C5E")                                            # the street
    for i, (q, c) in enumerate(((662, "#FFFFFF"), (748, "#37D0C0"), (834, "#FF4D5E"), (920, "#C9CED8"), (1006, "#4DA8FF"), (1092, "#FFB03A"), (1178, "#8FD14F"))):
        car(d, q, 74, c)
        post(d, q + 72, 76, i % 3)
    write(d, 26, 32, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 29, 540), "#FFFFFF")
    box(d, 0, 78, W, 40, "#8B84A0")                                            # the pavement
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        light = "#FFFFFF" if on else "#" + "".join(f"{(int(c[i:i + 2], 16) + 255) // 2:02X}" for i in (1, 3, 5))
        poly(d, [(x + 5, y - 5), (x + w + 5, y - 5), (x + w, y), (x, y)], light)
        poly(d, [(x + w, y), (x + w + 5, y - 5), (x + w + 5, y + h - 5), (x + w, y + h)], "#51496B")
        box(d, x, y, w, h, NIGHT if on else c, 0, c, 3 if on else 1)
    box(d, 0, 118, W, H, st["BG"])
