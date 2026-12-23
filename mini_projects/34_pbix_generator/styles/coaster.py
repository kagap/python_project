"""A fairground at sunset: a coaster with a hill and a loop on wooden trestles, a big wheel; the pages are the cars of one train (roller coasters)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NIGHT = "#2B1055"
CARS = ["#E5305F", "#FF8A1F", "#F2C230", "#3FA34D", "#12A594", "#2F6FED", "#8B4FE0"]
STYLE = dict(tabs=dict(x=30, y=70, w=152, h=32, dx=176, dy=0), top=130, font="Trebuchet MS", NAVY=NIGHT, TEAL="#2F6FED", ACCENT="#D81E56", INK="#2A1A4A", MUTED="#6C5F8A", BG="#F6F0FC", CARD="#FFFFFF",
             EDGE="#DCCDF0", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#2B1055", "#2B1055", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"], nav_active_text="#2B1055", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD79A", "#FF7FA0"), heat_text="ink", donut_bottom=True, series=["#E5305F", "#2F6FED", "#FF8A1F", "#3FA34D", "#8B4FE0", "#12A594", "#C79A00", "#D94FB5"])


def line(d, pts, c, w):
    d.line([(x * S, y * S) for x, y in pts], fill=c, width=round(w * S), joint="curve")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 62, "#5B2A9D", "#FF8E6E")
    oval(d, 640, 50, 24, "#FFD36B")
    ground = 62
    cx, cy = 1190, 33                                                             # the big wheel
    for a in range(0, 360, 30):
        x, y = cx + 25 * math.cos(math.radians(a)), cy + 25 * math.sin(math.radians(a))
        line(d, ((cx, cy), (x, y)), "#FFE9D6", 1)
        oval(d, x, y, 3.6, CARS[a // 30 % 7])
    d.ellipse(((cx - 25) * S, (cy - 25) * S, (cx + 25) * S, (cy + 25) * S), outline="#FFE9D6", width=round(1.6 * S))
    line(d, ((cx, cy), (cx - 14, ground)), NIGHT, 2)
    line(d, ((cx, cy), (cx + 14, ground)), NIGHT, 2)
    hill = lambda x: 58 - 46 * math.exp(-((x - 770) / 46) ** 2) - 24 * math.exp(-((x - 890) / 30) ** 2) - 15 * math.exp(-((x - 1105) / 26) ** 2)
    xs = list(range(660, 1160, 2))
    for i, x in enumerate(range(676, 1150, 12)):                                  # trestles
        y, z = hill(x), hill(x + 12)
        line(d, ((x, y), (x, ground)), "#6B3FA0", 1.3)
        if ground - y > 9:
            line(d, ((x, y + 1), (x + 12, ground)), "#8258B5", 0.8)
            line(d, ((x + 12, z + 1), (x, ground)), "#8258B5", 0.8)
    line(d, [(x, hill(x)) for x in xs], "#FFFFFF", 3.4)
    line(d, [(x, hill(x)) for x in xs], "#E5305F", 1.6)
    lx, ly, r = 1000, 34, 24                                                      # the loop
    ring = [(lx + r * math.sin(math.radians(a)) * (1 if a < 180 else 1), ly + r * math.cos(math.radians(a))) for a in range(0, 361, 6)]
    line(d, ring, "#FFFFFF", 3.4)
    line(d, ring, "#E5305F", 1.6)
    for i in range(4):                                                            # a train on its way down the first hill
        x = 792 + i * 11
        y, s = hill(x), hill(x + 9)
        n = math.hypot(9, s - y)
        ux, uy = 9 / n, (s - y) / n
        q = lambda a, b: (x + ux * a + uy * b, y + uy * a - ux * b)
        poly(d, (q(0, 1.5), q(9.5, 1.5), q(9.5, 7), q(0, 8)), CARS[i])
        oval(d, *q(4.5, 10), 2.4, "#FFE0C2")
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 590), "#FFFFFF")
    box(d, 0, 62, W, 58, NIGHT)
    for x in range(0, W, 16):                                                     # the station track
        box(d, x, 109, 5, 8, "#7A5BB0")
    box(d, 0, 107, W, 3, "#FFFFFF")
    cells = tabs(st, len(keys))
    for (x, y, w, h) in cells[:-1]:
        box(d, x + w, y + 20, 26, 4, "#C9B8E8")
    for i, ((x, y, w, h), k) in enumerate(zip(cells, keys)):
        on = k == active
        c = "#FFFFFF" if on else CARS[i]
        for j, e in enumerate((x + 16, x + 34)):                                  # two riders with their arms up
            line(d, ((e - 4, y - 7), (e, y)), "#FFE0C2", 1.8)
            line(d, ((e + 4, y - 7), (e, y)), "#FFE0C2", 1.8)
            oval(d, e, y - 2, 3.8, "#FFE0C2")
        poly(d, ((x, y - 5), (x + 7, y - 5), (x + 9, y + 2), (x + w - 40, y + 2), (x + w - 14, y + 4), (x + w, y + 17), (x + w, y + h), (x + 5, y + h), (x, y + h - 6)), c)
        box(d, x + 4, y + h - 7, w - 4, 4, CARS[i] if on else "#FFFFFF")
        for e in (x + 22, x + w - 22):
            oval(d, e, y + h + 1, 5.5, "#FFFFFF")
            oval(d, e, y + h + 1, 3.2, NIGHT)
    box(d, 0, 118, W, H, st["BG"])
