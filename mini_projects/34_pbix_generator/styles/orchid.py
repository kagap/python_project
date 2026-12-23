"""A meadow in May: bee orchids and pink spikes in the grass; the pages are long leaves, each with a small orchid flower at its stem (orchids)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#B5179E", "#7B2CBF", "#E8710A", "#D6336C", "#0E9594", "#4361EE", "#2B8A3E"]
STYLE = dict(tabs=dict(x=22, y=74, w=170, h=36, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#3C1053", TEAL="#7B2CBF", ACCENT="#D6336C", INK="#2E1A3D", MUTED="#6E5A7E", BG="#F7F0FA", CARD="#FFFFFF",
             EDGE="#DDC9E8", nav_text="#FFFFFF", nav_active_text="#3C1053", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#F7B7DA", "#C264D8"), heat_text="ink", donut_bottom=True,
             series=["#E8710A", "#1EA7C5", "#D62839", "#2A9D6F", "#4361EE", "#B5179E", "#7B2CBF", "#9A8FA6", "#F0569B", "#8DB600", "#F2B705"])


def petal(d, x, y, a, n, w, c):
    """One petal from (x, y) in the direction a, n long and w wide."""
    ca, sa = math.cos(a), math.sin(a)
    one = [(i / 12, math.sin(math.pi * (i / 12) ** 0.8) * w / 2) for i in range(13)]
    poly(d, [(x + ca * p * n - sa * q, y + sa * p * n + ca * q) for p, q in one] + [(x + ca * p * n + sa * q, y + sa * p * n - ca * q) for p, q in reversed(one)], c)


def bee(d, x, y, r, c, lip="#5A2A0C", mark="#FFC93C"):
    """A bee orchid flower: three wide petals, two small ones and a lip like a bee."""
    for a in (-math.pi / 2, math.pi * 0.92, math.pi * 0.08):
        petal(d, x, y, a, r * 1.25, r * 0.85, c)
    for a in (-2.5, -0.64):
        petal(d, x, y, a, r * 0.75, r * 0.3, "#9BC53D")
    oval(d, x, y + r * 0.5, r * 0.56, lip)
    oval(d, x - r * 0.42, y + r * 0.3, r * 0.22, lip)
    oval(d, x + r * 0.42, y + r * 0.3, r * 0.22, lip)
    oval(d, x, y + r * 0.42, r * 0.3, mark)
    oval(d, x, y + r * 0.38, r * 0.17, "#A6501B")
    oval(d, x, y + r * 0.98, r * 0.11, mark)
    oval(d, x, y - r * 0.12, r * 0.17, "#E8F28A")


def spike(d, x, y, h, c, c2):
    """A dense spike of small flowers on a stem."""
    d.line([(x * S, y * S), (x * S, (y - h) * S)], fill="#3F8F3A", width=round(1.8 * S))
    n = int(h / 4.2)
    for i in range(n):
        t = i / n
        for j in (-1, 0, 1):
            oval(d, x + j * 4.4 * (1 - 0.65 * t), y - h * 0.42 - t * h * 0.6 + abs(j) * 1.4, 2.7 * (1 - 0.5 * t), c if (i + j) % 2 else c2)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 66, "#CDE7FF", "#FFE3F1")
    oval(d, 748, 20, 10, "#FFD75E")
    for y, a, c, f in ((52, 7, "#CFE8B5", 0.008), (59, 5, "#A5D38A", 0.013), (66, 4, "#6FB55A", 0.021)):
        poly(d, [(0, 124)] + [(x, y - a * math.sin(x * f + y)) for x in range(0, W + 8, 8)] + [(W, 124)], c)
    rnd = random.Random(8)
    for _ in range(420):                                                                         # grass
        x, h = rnd.uniform(0, W), rnd.uniform(5, 13)
        d.line([(x * S, 72 * S), ((x + rnd.uniform(-3, 3)) * S, (72 - h) * S)], fill=rnd.choice(["#4E9A3E", "#7CC25F", "#3A7F38", "#9BD27A"]), width=round(1.1 * S))
    for x, h, c, c2 in ((716, 42, "#B5179E", "#E26BD0"), (800, 50, "#7B2CBF", "#B07CE8"), (884, 40, "#F0569B", "#FFA9CC"), (1000, 52, "#D6336C", "#FF8FB3"), (1090, 42, "#F2B705", "#FFE27A"), (1180, 50, "#B5179E", "#F08BE0"), (1262, 40, "#5B6EE1", "#A9B4FF")):
        spike(d, x, 72, h, c, c2)
    for x, y, r, c in ((760, 47, 10, "#FF9CCB"), (843, 34, 14, "#FF7EB8"), (944, 30, 16, "#F9A8E0"), (1046, 36, 14, "#FF9CCB"), (1136, 30, 16, "#E88BE6"), (1222, 36, 13, "#FF7EB8")):
        d.line([(x * S, y * S), ((x + 2) * S, 74 * S)], fill="#3F8F3A", width=round(2.2 * S))
        petal(d, x + 1.5, 70, -2.3, 20, 6, "#4E9A3E")
        petal(d, x + 1.5, 70, -0.8, 20, 6, "#5FAE4C")
        bee(d, x, y, r, c)
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 660), "#3C1053")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        leaf = lambda g: [(x + g + (w - 2 * g) * i / 40, y + h / 2 - (h / 2 - g) * math.sin(math.pi * i / 40) ** 0.42) for i in range(41)] + [(x + g + (w - 2 * g) * i / 40, y + h / 2 + (h / 2 - g) * math.sin(math.pi * i / 40) ** 0.42) for i in range(40, -1, -1)]
        poly(d, [(a + 1.5, b + 2.5) for a, b in leaf(0)], "#3A7F38")
        poly(d, leaf(0), c)
        if on:
            poly(d, leaf(2.4), "#FFFFFF")
        fx, fy = x + 19, y + h / 2 - 1
        bee(d, fx, fy, 9, "#FF9CCB" if c not in ("#D6336C", "#B5179E") or on else "#FFE3F1")
    box(d, 0, 118, W, H, st["BG"])
