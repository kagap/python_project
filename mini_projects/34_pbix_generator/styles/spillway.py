"""A concrete dam between green mountains, white water rushing down its spillways, and the pages are steel sluice gates that lift (dams)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#1769AA", "#D9480F", "#2B8A3E", "#C2255C", "#7048A8", "#0B7285", "#8A5A00"]
STYLE = dict(tabs=dict(x=30, y=72, w=150, h=34, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#16324F", TEAL="#1769AA", ACCENT="#D9480F", INK="#1B2B3A", MUTED="#586B7C", BG="#E4EBEF", CARD="#FFFFFF",
             EDGE="#BCCAD3", nav_text="#FFFFFF", nav_active_text="#16324F", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#FFFFFF", "#8CD3EE", "#FFB45C"), heat_text="ink", donut_bottom=True,
             series=["#1C7ED6", "#E8590C", "#2F9E44", "#D6336C", "#7950F2", "#F2B705", "#12A5B8", "#A0622D", "#8796A5", "#94C11F"])


def scene(im, d, st, keys, active, title, data):
    rnd = random.Random(22)
    gradient(im, 0, 0, W, 72, "#7CC4EE", "#E8F6FC")
    for c, base, amp, f in (("#A9C7D6", 40, 15, 0.011), ("#5FA37A", 58, 11, 0.017)):                    # mountains
        poly(d, [(0, 76)] + [(x, base + amp * math.sin(x * f) + 5 * math.sin(x * f * 2.7 + 1)) for x in range(0, W + 9, 8)] + [(W, 76)], c)
    x0, x1 = 640, W - 96
    poly(d, [(x0 - 90, 76), (x0 - 34, 10), (x0 + 14, 6), (x0 + 34, 76)], "#3C7A55")                       # the banks of the gorge
    poly(d, [(x1 - 34, 76), (x1 - 8, 6), (x1 + 46, 12), (x1 + 110, 76)], "#3C7A55")
    poly(d, [(x0, 12), (x1, 12), (x1 - 26, 74), (x0 + 26, 74)], "#B9C1C6")                               # the wall
    for j in range(5):
        d.line([((x0 + 4 + j * 5) * S, (22 + j * 11) * S), ((x1 - 4 - j * 5) * S, (22 + j * 11) * S)], fill="#A3ADB3", width=S)
    for i in range(6):                                                                                    # six spillways with water
        a = x0 + 48 + i * (x1 - x0 - 96) / 6
        w = (x1 - x0 - 96) / 6 - 16
        poly(d, [(a, 15), (a + w, 15), (a + w + 4, 74), (a - 4, 74)], "#39A9DB")
        for _ in range(26):
            q, y = a + rnd.uniform(1, w - 1), rnd.uniform(16, 50)
            d.line([(q * S, y * S), ((q + rnd.uniform(-1, 1)) * S, (y + rnd.uniform(9, 24)) * S)], fill=rnd.choice(["#FFFFFF", "#CDEFFC", "#8AD4F2"]), width=round(1.3 * S))
        box(d, a - 7, 4, 6, 20, "#8D989F")
        box(d, a + w + 1, 4, 6, 20, "#8D989F")
        box(d, a - 1, 9, w + 2, 6, COL[i])                                                                # the gate above the water
    box(d, x0 - 4, 5, x1 - x0 + 8, 4, "#7B878F")                                                          # the road on the crest
    for i, c in enumerate(("#E03131", "#F2B705", "#FFFFFF")):
        box(d, x0 + 90 + i * 150, 1.5, 11, 4, c, 1)
    for x in range(8, W, 26):                                                                             # firs on both sides
        if x < x0 - 60 or x > x1 + 40:
            h = rnd.uniform(13, 22)
            for k in range(3):
                poly(d, [(x - 7 + k * 1.6, 76 - k * h / 4), (x + 7 - k * 1.6, 76 - k * h / 4), (x, 76 - h / 2.2 - k * h / 4)], "#2C6A49")
    box(d, 0, 68, W, 50, "#2D9CCB")
    for _ in range(330):                                                                                  # foam at the foot of the wall
        oval(d, rnd.uniform(x0 + 24, x1 - 24), rnd.gauss(70, 2.6), rnd.uniform(1, 3.4), rnd.choice(["#FFFFFF", "#D9F3FD"]))
    t = fit(d, title, "seguibl.ttf,arialbd.ttf", 26, 520)
    write(d, 25.2, 27.2, title, t, "#FFFFFF")
    write(d, 24, 26, title, t, "#16324F")
    g = tabs(st, len(keys))
    box(d, 0, 106, W, 12, "#8FA0AB")
    for (x, y, w, h), k, c in zip(g, keys, COL):
        on = k == active
        for p in (x - 11, x + w + 2):                                                                     # pillars of concrete
            box(d, p, 66, 9, 52, "#C9D0D4")
            box(d, p + 6, 66, 3, 52, "#A9B3B9")
        if on:                                                                                            # the open gate: water runs under it
            box(d, x - 2, y + h - 2, w + 4, 14, "#EAF8FE")
            for _ in range(34):
                q = x + rnd.uniform(0, w)
                d.line([(q * S, (y + h) * S), (q * S, (y + h + 11) * S)], fill="#7FCFF0", width=S)
        box(d, x - 2, y, w + 4, h, "#FFFFFF" if on else c, 2, c, 2.4 if on else 1)
        for q in (y + 4.5, y + h - 6):
            box(d, x + 4, q, w - 8, 1.4, c if on else "#FFFFFF")
        for q in (x + 6, x + w - 8):
            oval(d, q, y + h / 2, 1.8, c if on else "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])
