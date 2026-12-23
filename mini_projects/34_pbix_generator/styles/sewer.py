"""New York at night: brick houses with lit windows, a full moon, a rat that drags a slice of pizza; the pages are neon street plates with a manhole cover (rats)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FFD23F", "#FF4F8B", "#4CC9F0", "#7AE582", "#FF8A3D", "#B388FF", "#38D9A9"]
STYLE = dict(tabs=dict(x=20, y=77, w=162, h=33, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#0F0B26", TEAL="#38D9A9", ACCENT="#FF4F8B", INK="#F7F3FF", MUTED="#B9B0DC", BG="#1A1438", CARD="#271F4F",
             EDGE="#4A3F86", nav_text="#160F33", nav_active_text="#FFFFFF", radius=12, border=1, dark=True, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#271F4F", "#7A3FA8", "#F0457F"), heat_text="ink", donut_bottom=True, series=["#FF8A3D", "#4CC9F0", "#FFD23F", "#B388FF", "#7AE582", "#FF4F8B", "#38D9A9", "#9FB4FF"])


def rat(d, x, y, k, c="#A79BC9", dark="#7C6FA6"):
    """A friendly rat that walks to the right, x, y = the ground under its middle."""
    p = lambda a, b: ((x + a * k) * S, (y + b * k) * S)
    d.line([p(-20 - 26 * t / 20, -9 - 9 * math.sin(t / 20 * 5)) for t in range(21)], fill="#F5A3B7", width=round(2.6 * k * S))      # tail
    d.ellipse(p(-25, -24) + p(12, 0), fill=c)
    poly(d, [(x + a * k, y + b * k) for a, b in ((2, -23), (18, -22), (33, -9), (30, -5), (10, -1))], c)
    oval(d, x + 14 * k, y - 14 * k, 8.4 * k, c)
    oval(d, x + 8 * k, y - 24 * k, 6 * k, dark)
    oval(d, x + 8 * k, y - 24 * k, 3.7 * k, "#F5A3B7")
    oval(d, x + 20 * k, y - 15.5 * k, 2.2 * k, "#160F33")
    oval(d, x + 20.7 * k, y - 16.2 * k, 0.8 * k, "#FFFFFF")
    oval(d, x + 32.5 * k, y - 8 * k, 2.3 * k, "#FF7FA5")
    for q in (-15, -6, 6):
        d.ellipse(p(q, -3) + p(q + 9, 2), fill="#F5A3B7")
    for q in (-2, 1.5):
        d.line([p(29, -8), p(38, -8 + q * 2.4)], fill="#E9E2FF", width=round(0.7 * S))


def pizza(d, x, y, k):
    q = lambda *pts: [(x + a * k, y + b * k) for a, b in pts]
    poly(d, q((0, -4), (56, -24), (60, 3)), "#FFC94D")
    for a, b, h in ((22, -5, 6), (36, -3, 9), (48, -1, 7)):                                             # melting cheese
        d.rounded_rectangle([(x + a * k) * S, (y + (b - 3) * k) * S, (x + (a + 5) * k) * S, (y + (b + h) * k) * S], radius=2.4 * k * S, fill="#FFC94D")
    d.line([((x + 57 * k) * S, (y - 24 * k) * S), ((x + 61 * k) * S, (y + 3 * k) * S)], fill="#C9793A", width=round(7 * k * S))
    for a, b, r in ((21, -7, 4), (37, -12, 4.6), (45, -4, 4), (49, -17, 3.4)):
        oval(d, x + a * k, y + b * k, r * k, "#E8413C")
        oval(d, x + (a - 1) * k, y + (b - 1) * k, 0.4 * r * k, "#FF7A66")


def cover(d, x, y, r, a, b):
    oval(d, x, y, r, a)
    oval(d, x, y, r - 1.6, b)
    for i in range(8):
        t = math.pi / 4 * i
        oval(d, x + math.cos(t) * r * 0.58, y + math.sin(t) * r * 0.58, r * 0.13, a)
    oval(d, x, y, r * 0.22, a)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 70, "#2A1B6B", "#7B3FA0")
    rnd = random.Random(11)
    for _ in range(60):
        oval(d, rnd.uniform(0, W), rnd.uniform(2, 40), rnd.uniform(0.5, 1.1), rnd.choice(["#FFFFFF", "#FFD23F", "#9FE8FF"]))
    oval(d, 700, 24, 15, "#FFF1B8")
    for a, b, r in ((695, 20, 3), (706, 28, 2.4), (703, 17, 1.6)):
        oval(d, a, b, r, "#F2DB8C")
    x, i = 740, 0
    while x < W:                                                                                          # brick houses with water tanks
        w, h = 44 + (i * 17) % 30, 24 + (i * 23) % 27
        c = ("#B5476B", "#3F6FB5", "#C9693C", "#5B4BB0", "#2F8F8A")[i % 5]
        box(d, x, 70 - h, w, h, c)
        box(d, x - 1, 70 - h - 2, w + 2, 3, "#160F33")
        if i % 3 == 1:
            box(d, x + 12, 70 - h - 14, 13, 9, "#8A5A3C")
            poly(d, [(x + 10, 70 - h - 14), (x + 18.5, 70 - h - 20), (x + 27, 70 - h - 14)], "#5E3A26")
            box(d, x + 13, 70 - h - 5, 2, 4, "#160F33")
            box(d, x + 22, 70 - h - 5, 2, 4, "#160F33")
        for wy in range(int(70 - h + 5), 62, 10):
            for wx in range(int(x + 5), int(x + w - 7), 10):
                box(d, wx, wy, 5, 6, rnd.choice(["#FFD23F", "#FFE99A", "#3A2A5E", "#FFD23F", "#7FE7F5"]))
        x, i = x + w + 3, i + 1
    box(d, 0, 66, W, 54, "#3B3560")                                                                       # the street
    box(d, 0, 66, W, 4, "#8D86B5")
    for x in range(10, W, 60):
        box(d, x, 113, 30, 2.4, "#FFD23F")
    pizza(d, 944, 66, 0.82)
    rat(d, 918, 68, 1.05)
    rat(d, 1130, 68, 0.72, "#F0B36B", "#C98842")
    rat(d, 1194, 68, 0.6, "#8FC7D8", "#5E9FB3")
    write(d, 24, 32, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 650), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x + 1, y + 3, w, h, "#120C2C", 16)
        box(d, x, y, w, h, "#160F33" if on else c, 16, c, 2.6 if on else 1)
        cover(d, x + 16.5, y + h / 2, 11, c if on else "#160F33", "#160F33" if on else c)
    box(d, 0, 119, W, H, st["BG"])
