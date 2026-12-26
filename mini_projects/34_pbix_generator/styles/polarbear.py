"""Polar dawn: a pink sky over a dark sea, a white bear with a cub on the ice, a red icebreaker, and every page is a cracked, sharp-edged floe on the water (sea ice)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#0B2239"
COL = ["#D9432E", "#1F4FB5", "#0E8494", "#B86A00", "#8E44AD", "#2F8A3E", "#D6337F"]
STYLE = dict(tabs=dict(x=22, y=82, w=166, h=34, dx=177, dy=0), top=130, font="Segoe UI", NAVY=NAVY, TEAL="#1F4FB5", ACCENT="#C93A26", INK="#0B2239", MUTED="#55697D", BG="#EDF2F8", CARD="#FFFFFF",
             EDGE="#C3D2E2", nav_text="#0B2239", nav_active_text="#FFFFFF", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#F58A6C", "#FFF3D6", "#8CCBEA"), heat_text="ink", donut_bottom=True, series=["#1F4FB5", "#E8503A", "#12A5B8", "#F2A100", "#8E44AD", "#3FA34D", "#D6337F", "#5DB4E5", "#A3123A", "#6B7C93"])


def bear(d, x, y, k=1.0, f=1):
    """A walking bear seen from the side; (x, y) is the ground under the belly; f = -1 looks to the left."""
    e = lambda cx, cy, rx, ry, c: d.ellipse([(x + f * cx * k - rx * k) * S, (y + (cy - ry) * k) * S, (x + f * cx * k + rx * k) * S, (y + (cy + ry) * k) * S], fill=c)
    p = lambda c, *q: poly(d, [(x + f * a * k, y + b * k) for a, b in q], c)
    fur, dim = "#FFFDF6", "#DCD6C6"
    p(dim, (-13, -14), (-6, -14), (-7, 0), (-13, 0))
    p(dim, (9, -14), (15, -14), (17, 0), (11, 0))
    e(-7, -17, 14, 9.5, fur)
    e(8, -17, 11, 8.5, fur)
    p(fur, (-20, -16), (-12, -12), (-15, 0), (-22, 0))
    p(fur, (4, -14), (12, -14), (10, 0), (3, 0))
    p(fur, (10, -24), (24, -25), (24, -17), (12, -11))
    e(25, -21.5, 6, 4.8, fur)
    p(fur, (27, -24.5), (36, -20.5), (35, -17.6), (26, -17))
    e(35.4, -19.6, 1.5, 1.3, "#1B2631")
    e(28, -22.6, 0.9, 0.9, "#1B2631")
    e(22, -26, 1.9, 1.9, dim)


def ship(d, x, y, k=1.0):
    p = lambda c, *q: poly(d, [(x + a * k, y + b * k) for a, b in q], c)
    p("#C62828", (0, -13), (92, -15), (80, 6), (8, 6))
    p("#7F1616", (6, 1), (84, 1), (80, 6), (8, 6))
    p("#FFFFFF", (12, -27), (52, -27), (55, -13), (12, -13))
    p("#FFFFFF", (24, -37), (48, -37), (50, -27), (24, -27))
    p("#F2A100", (13, -40), (21, -40), (21, -27), (13, -27))
    p(NAVY, (13, -40), (21, -40), (21, -37), (13, -37))
    for i in range(5):
        box(d, x + (15 + i * 7.4) * k, y - 22 * k, 4.4 * k, 4 * k, "#1F4FB5")
    box(d, x + 27 * k, y - 34 * k, 20 * k, 3.6 * k, "#0B2239")
    box(d, x + 36 * k, y - 48 * k, 1.6 * k, 11 * k, NAVY)
    d.line([(x + 62 * k) * S, (y - 14 * k) * S, (x + 76 * k) * S, (y - 32 * k) * S], fill="#F2A100", width=int(2 * S))
    box(d, x + 60 * k, y - 20 * k, 6 * k, 6 * k, "#F2A100")


def floe(rnd, x, y, w, h):
    top = [(x + w * i / 7 + rnd.uniform(-6, 6) * (0 < i < 7), y + rnd.uniform(0, 4)) for i in range(8)]
    low = [(x + w * i / 6 + rnd.uniform(-6, 6) * (0 < i < 6), y + h - rnd.uniform(0, 5)) for i in range(6, -1, -1)]
    return top + [(x + w + 5, y + h * 0.45)] + low + [(x - 5, y + h * 0.6)]


def scene(im, d, st, keys, active, title, data):
    rnd = random.Random(5)
    gradient(im, 0, 0, W, 34, "#7E6BC4", "#F49AA8")
    gradient(im, 0, 34, W, 24, "#F49AA8", "#FFD9A0")
    oval(d, 1010, 54, 17, "#FFF1C9")
    x = 520
    while x < W + 40:                                                                         # far ridges of ice
        w, h = rnd.randint(40, 90), rnd.randint(7, 20)
        poly(d, ((x - w / 2, 59), (x - w * 0.1, 59 - h), (x + w * 0.15, 59 - h * 0.7), (x + w / 2, 59)), rnd.choice(["#C9B8E4", "#DCC6E6", "#B5A9DD"]))
        x += w * 0.6
    gradient(im, 0, 58, W, 66, "#2B7FA8", "#0D3B66")
    for _ in range(60):                                                                       # glitter and small pieces of ice
        q, r = rnd.uniform(0, W), rnd.uniform(62, 122)
        box(d, q, r, rnd.uniform(6, 20), 1.1, rnd.choice(["#6FB9D6", "#F7B7A8", "#4E9CC2"]))
    sheet = [(560, 68), (575, 61), (640, 58), (720, 60), (800, 57), (862, 62), (880, 69), (850, 76), (700, 78), (590, 76)]
    poly(d, [(a, b + 5) for a, b in sheet], "#8CC6DE")
    poly(d, sheet, "#FFFFFF")
    d.line([(690 * S, 59 * S), (704 * S, 66 * S), (698 * S, 77 * S)], fill="#8CC6DE", width=int(1.4 * S))
    bear(d, 640, 68, 1.35)
    bear(d, 742, 69, 0.75)
    poly(d, ((1235, 70), (1280, 66), (1280, 79), (1090, 79), (1130, 73)), "#EAF6FB")
    ship(d, 1120, 66, 1.0)
    write(d, 24, 27, title, fit(d, title, "segoeuib.ttf,trebucbd.ttf", 27, 490), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, r = k == active, random.Random(i + 11)
        f = floe(r, x, y, w, h)
        poly(d, [(a + 1, b + 5) for a, b in f], "#07284A" if on else COL[i])                  # the part under the water has the colour of the page
        poly(d, f, COL[i] if on else "#FFFFFF")
        if not on:
            for q in (0.13, 0.9):
                a = x + w * q
                d.line([(a * S, (y + 3) * S), ((a + 5) * S, (y + h * 0.4) * S), ((a - 2) * S, (y + h * 0.75) * S)], fill="#A9D3E6", width=int(1.3 * S))
    box(d, 0, 122, W, H, st["BG"])
