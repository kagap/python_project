"""One wide sky for each page, another hour of the day each time (dawn, noon, dusk, night), a low horizon, and white wind turbines drawn to scale; the pages are words along the horizon."""
import json
import math
import random
from pathlib import Path

from pbiart_scenes import S, H, W, box, fit, font, gradient, oval, tabs, write

THIN, SEMI = "segoeuil.ttf", "segoeuisl.ttf"
SKY = dict(height=("#8E8FC4", "#FFD3B0"), where=("#2F86CC", "#D5ECF8"), feet=("#3A1D4F", "#F58A4B"), night=("#050B1F", "#243B66"), details=("#DCE8EE", "#F4F1EA"), about=("#DCE8EE", "#F4F1EA"))
LAND = dict(height="#3E3355", where="#1F5B4A", feet="#1E0F2A", night="#02050E", details="#40596A", about="#40596A")
MAP = [366, 78, 896, 565]                                    # place of the map visual
PLOT = [375.7, 95.2, 874, 538]                                   # its plot area, measured on a picture
KM = [[-2400, 2300], [-1400, 1563]]
DOT = {"1 Under 10": "#7FB4DC", "2 10 to 49": "#2F7DBB", "3 50 to 149": "#0F4C86", "4 150 and more": "#E4572E"}
# (year, hub, rotor, tip) in metres: means of the new turbines on land; the last one stands at sea (Vineyard Wind)
SIZES = [("2001", 58.5, 55.2, 86.1, 92), ("2008", 78.2, 83.6, 120.1, 282), ("2016", 82.9, 108.1, 137.0, 510), ("2024", 106.0, 136.7, 174.3, 770), ("At sea, 2025", 137.5, 220.0, 247.5, 1068)]
STYLE = dict(tab_boxes=[[40 + i * 130, 674, 124, 30] for i in range(6)], tab_size=13, body=[60, 120, 1160, 510], font="Segoe UI", NAVY="#16324A", TEAL="#2F7DBB", ACCENT="#E4572E", INK="#16324A", MUTED="#3F5566", BG="#DCE8EE", CARD="#F7F9FA", EDGE="#DCE8EE",
             nav_text="#D9DEE6", nav_active_text="#FFD166", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#CBE2F2", "#2F7DBB"), heat_text="ink", donut_bottom=True, series=["#2F7DBB", "#E4572E", "#F2A541", "#16324A", "#5FA8A0", "#8E8FC4", "#8A5A83", "#3E3355"])


def turbine(d, x, base, hub, rotor, k, fill, shade, turn=0):
    """One turbine, k pixels for a metre."""
    top, r, t = base - hub * k, rotor * k / 2, max(1.1, rotor * k / 75)
    d.polygon([((x + a) * S, y * S) for a, y in ((-t * 1.15, base), (-t * .6, top), (t * .6, top), (t * 1.15, base))], fill=fill)
    d.polygon([((x + a) * S, y * S) for a, y in ((t * .25, base), (t * .1, top), (t * .6, top), (t * 1.15, base))], fill=shade)
    for i in range(3):
        a = math.radians(-90 + turn + i * 120); u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        q = [(0, -t * .45), (r * .16, -t * 1.0), (r, 0), (r * .16, t * .55), (0, t * .45)]
        d.polygon([((x + u[0] * m + v[0] * n) * S, (top + u[1] * m + v[1] * n) * S) for m, n in q], fill=fill)
    oval(d, x, top, t * 1.05, fill); oval(d, x, top, t * .45, shade)


def land(d, colour, y=652, seed=3, height=7):
    pts = [(x, y + height * math.sin(x / 190 + seed) + height * .5 * math.sin(x / 71 + 2 * seed)) for x in range(0, W + 9, 8)]
    d.polygon([(a * S, b * S) for a, b in pts + [(W, H), (0, H)]], fill=colour)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 662, *SKY[active])
    if active == "height":
        oval(d, 922, 650, 84, "#FFE3C2")
        write(d, 36, 74, "Twice as tall", font(THIN, 104), "#FFFFFF")
        land(d, LAND[active])
        for name, hub, rotor, tip, x in SIZES:
            turbine(d, x, 656, hub, rotor, 1.85, "#FFFFFF", "#D9D3E4")
            side = x + 12
            write(d, side, 590, name, font(SEMI, 17), "#3E3355")
            write(d, side, 617, f"{tip:.0f} m" if name != "At sea, 2025" else "247.5 m", font(SEMI, 25), "#3E3355")
    elif active == "where":
        oval(d, 1226, 48, 26, "#FFF6D8")
        write(d, 36, 70, "One in four", font(THIN, 66), "#FFFFFF")
        write(d, 38, 128, "stands in Texas", font(THIN, 40), "#FFFFFF")
        sx, sy = PLOT[2] / (KM[0][1] - KM[0][0]), PLOT[3] / (KM[1][1] - KM[1][0])
        for rings in json.loads(Path(__file__).with_name("us_states_albers.json").read_text(encoding="utf-8")).values():
            for r in rings:
                p = [((PLOT[0] + (a - KM[0][0]) * sx) * S, (PLOT[1] + (KM[1][1] - b) * sy) * S) for a, b in r]
                d.polygon(p, fill="#F4FAFD"); d.line(p + p[:1], fill="#BBD9EC", width=3)
        land(d, LAND[active], seed=1)
        write(d, 40, 582, "Turbines in a 30 km square", font("seguisb.ttf", 12), "#0B2C4A")
        x = 40
        for name, c in DOT.items():
            oval(d, x + 5, 606, 5.5, "#FFFFFF"); oval(d, x + 5, 606, 4.5, c); write(d, x + 15, 606, name[2:], font("segoeui.ttf", 11.5), "#0B2C4A"); x += 26 + d.textlength(name[2:], font=font("segoeui.ttf", 11.5)) / S
    elif active == "feet":
        oval(d, 200, 640, 78, "#FFC27A")
        write(d, 36, 74, "The 500 foot line", font(THIN, 84), "#FFFFFF")
        land(d, LAND[active], seed=5)
    elif active == "night":
        rnd = random.Random(4)
        for _ in range(260):
            oval(d, rnd.uniform(0, W), rnd.uniform(0, 560), rnd.choice((.5, .7, 1.0)), rnd.choice(("#7F92BE", "#B9C6E6", "#FFFFFF")))
        write(d, 36, 74, "17 gigawatts in one year", font(THIN, 78), "#FFFFFF")
        land(d, LAND[active], seed=2)
        for x, k in ((905, .55), (985, .8), (1090, 1.0), (1210, .7)):
            turbine(d, x, 658, 106, 136.7, k, "#5C6E96", "#46567C", x % 50)
            oval(d, x, 658 - 106 * k - 3, 5, "#7A2230"); oval(d, x, 658 - 106 * k - 3, 2.6, "#FF5A4E")
    else:
        write(d, 58, 62, "Every project" if active == "details" else "About the numbers", font(THIN, 60), "#16324A")
        land(d, LAND[active], seed=4)
    x, y, w, h = tabs(st, len(keys))[keys.index(active)]
    box(d, x + w / 2 - 26, y + h + 1, 52, 2.5, "#FFD166")
