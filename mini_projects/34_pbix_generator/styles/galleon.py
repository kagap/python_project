"""An old sea chart at dusk: a galleon under full sail, a compass rose and rolling waves; the pages are pennants flying from one rope (shipwrecks)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#D6453D", "#12908E", "#E3A008", "#2F62B5", "#7C4DB8", "#5C9E3A", "#E8703A"]
STYLE = dict(tabs=dict(x=20, y=72, w=160, h=34, dx=177, dy=0), top=130, font="Georgia", NAVY="#1E2F4F", TEAL="#12908E", ACCENT="#B5372F", INK="#2B2A33", MUTED="#6F6452", BG="#F3E8CF", CARD="#FFFBF0",
             EDGE="#DCC79B", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#2B2A33", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#2B2A33"], nav_active_text="#2B2A33", radius=5, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFBF0", "#F2C35B", "#E2725B"), heat_text="ink", donut_bottom=True, series=["#12908E", "#D6453D", "#E3A008", "#2F62B5", "#7C4DB8", "#5C9E3A", "#E8703A", "#D0528F"])


def sail(d, x, y, w, h, c, stripe=None):
    """A square sail with wind in it: straight at the yard, a belly to the right and at the foot."""
    n = 14
    top = [(x - w / 2 + w * i / n, y) for i in range(n + 1)]
    right = [(x + w / 2 + 0.16 * w * math.sin(math.pi * i / n), y + h * i / n) for i in range(n + 1)]
    foot = [(x + w / 2 - w * i / n, y + h - 0.14 * h * math.sin(math.pi * i / n)) for i in range(n + 1)]
    left = [(x - w / 2 + 0.16 * w * math.sin(math.pi * i / n), y + h - h * i / n) for i in range(n + 1)]
    poly(d, top + right + foot + left, c)
    if stripe:
        box(d, x - 0.07 * w + 0.1 * w, y + 0.1 * h, 0.14 * w, 0.72 * h, stripe)
        box(d, x - 0.26 * w + 0.12 * w, y + 0.36 * h, 0.52 * w, 0.16 * h, stripe)
    box(d, x - w / 2 - 2, y - 1.4, w + 4, 2.4, "#5A3518")


def galleon(d, x, y, k):
    p = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    line = lambda a, b, c="#4A2C14", w=1.0: d.line([(p(a)[0][0] * S, p(a)[0][1] * S), (p(b)[0][0] * S, p(b)[0][1] * S)], fill=c, width=max(1, round(w * S)))
    for a, b in (((-34, 0), (-34, -52)), ((0, 0), (0, -64)), ((32, 0), (32, -54))):                 # masts
        line(a, b, w=2)
    line((50, -6), (78, -24), w=2)                                                                      # bowsprit
    for a, b in (((32, -54), (76, -23)), ((0, -64), (32, -20)), ((-34, -52), (0, -20)), ((-34, -52), (-60, -14))):
        line(a, b, "#8A6B45", 0.7)
    for mx, tops in ((-34, ((-49, 24, 14), (-33, 30, 17))), (0, ((-61, 26, 16), (-43, 36, 24))), (32, ((-51, 24, 15), (-34, 32, 19)))):
        for i, (ty, w, h) in enumerate(tops):
            sail(d, x + mx * k, y + ty * k, w * k, h * k, "#FFF6DF" if i else "#FBE7BC", "#D6453D" if mx == 0 and i else None)
    poly(d, p((34, -34), (74, -23), (44, -13)), "#FBE7BC")                                             # jib
    for mx, my, c in ((-34, -52, "#E3A008"), (0, -64, "#D6453D"), (32, -54, "#12908E")):               # pennants
        poly(d, p((mx, my - 5), (mx + 17, my - 2.5), (mx, my)), c)
    poly(d, p((-62, -20), (-40, -18), (-38, -9), (30, -8), (36, -13), (56, -11), (48, 6), (38, 14), (-46, 14), (-56, 2)), "#7A4520")
    poly(d, p((-62, -20), (-40, -18), (-39, -13), (-60, -15)), "#E3A008")
    poly(d, p((-58, -4), (52, -3), (50, 0), (-57, -1)), "#E3A008")
    for i in range(9):
        box(d, x + (-44 + i * 10) * k, y + 3 * k, 4 * k, 4 * k, "#2B1A10")
    for i in range(3):
        box(d, x + (-56 + i * 6) * k, y - 11 * k, 3.4 * k, 4 * k, "#FFE58A")


def rose(d, x, y, r):
    oval(d, x, y, r + 3, "#FBE7BC")
    oval(d, x, y, r + 1, "#1E2F4F")
    oval(d, x, y, r - 1, "#FFFBF0")
    for i in range(8):
        a, q = math.pi / 4 * i - math.pi / 2, (r - 2) if i % 2 == 0 else r * 0.55
        for s, c in ((1, "#D6453D" if i % 2 == 0 else "#E3A008"), (-1, "#1E2F4F" if i % 2 == 0 else "#12908E")):
            poly(d, [(x, y), (x + math.cos(a) * q, y + math.sin(a) * q), (x + math.cos(a + s * math.pi / 8) * r * 0.26, y + math.sin(a + s * math.pi / 8) * r * 0.26)], c)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 64, "#34507F", "#F6A55C")
    oval(d, 930, 58, 27, "#FFE9A8")
    rnd = random.Random(4)
    for x0, y0, n in ((640, 17, 5), (1130, 14, 5), (1010, 27, 4)):                                       # clouds
        for i in range(n):
            oval(d, x0 + i * 13, y0 + rnd.uniform(-2, 2), 6 + 3 * math.sin(math.pi * (i + 0.5) / n), "#F9C9A0")
    for x, y in ((735, 40), (752, 33), (1068, 42), (1085, 47)):                                        # gulls
        for f in (-1, 1):
            d.line([(x * S, y * S), ((x + f * 4) * S, (y - 3) * S), ((x + f * 8) * S, (y - 1) * S)], fill="#1E2F4F", width=round(1.3 * S))
    for k, (y0, c, amp, per, ph) in enumerate(((55, "#2F7FA6", 2.5, 58, 0), (62, "#1F6A93", 3, 72, 2), (70, "#17557D", 3, 64, 4))):
        if k == 1:
            galleon(d, 822, 52, 0.72)
        poly(d, [(0, 124)] + [(x, y0 + amp * math.sin(x / per * 2 * math.pi + ph)) for x in range(0, W + 8, 8)] + [(W, 124)], c)
    for i in range(46):
        x, y = rnd.uniform(0, W), rnd.uniform(66, 114)
        d.arc((x * S, y * S, (x + 16) * S, (y + 5) * S), 180, 360, fill="#5FA9C6", width=S)
    rose(d, 1226, 31, 23)
    write(d, 24, 28, title, fit(d, title, "georgiab.ttf,timesbd.ttf", 27, 660), "#FFFBF0")
    d.line([(q * S, (68 + 2.5 * math.sin((q % 177) / 177 * math.pi)) * S) for q in range(0, W + 1, 4)], fill="#E9D3A0", width=2 * S)          # the rope
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        tail = [(x, y), (x + w, y + 2), (x + w - 12, y + h / 2), (x + w, y + h - 2), (x, y + h)]
        poly(d, [(a + 2, b + 3) for a, b in tail], "#0F3A58")
        poly(d, tail, "#FFFBF0" if on else c)
        poly(d, [(x, y), (x + 9, y), (x + 9, y + h), (x, y + h)], c if on else "#FFFBF0")
        oval(d, x + 4.5, y + 5, 1.8, "#5A3518")
        oval(d, x + 4.5, y + h - 5, 1.8, "#5A3518")
    box(d, 0, 118, W, H, st["BG"])
    for i in range(math.ceil(W / 40)):                                                                      # the scale bar at the edge of a chart
        box(d, i * 40, 118, 40, 4, "#1E2F4F" if i % 2 else "#FFFBF0")
