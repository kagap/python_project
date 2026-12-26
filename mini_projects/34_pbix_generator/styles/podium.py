"""Prize giving on a bright day: three winners on the podium, a torch, confetti; every page is a medal ribbon with its medal (French sports)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#1B2559"
COL = ["#E63946", "#1D6FD8", "#12A37B", "#F28C1E", "#7B45C9", "#0FA3B8", "#D6457F"]
STYLE = dict(tabs=dict(x=40, y=72, w=142, h=32, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=NAVY, TEAL="#1D6FD8", ACCENT="#E63946", INK="#1B2559", MUTED="#626B93", BG="#FFF7E6", CARD="#FFFFFF",
             EDGE="#F0D9A8", nav_text="#FFFFFF", nav_active_text="#1B2559", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD76A", "#F2705F"), heat_text="ink", donut_bottom=True, series=["#1D6FD8", "#E63946", "#F5B81F", "#12A37B", "#7B45C9", "#F28C1E", "#0FA3B8", "#D6457F", "#8DB92E", "#8A6B4F"])


def winner(d, x, y, shirt, skin, hair, up):
    """A person from the front, y = the ground, with one or two arms up."""
    box(d, x - 4.5, y - 12, 3.8, 12, NAVY)
    box(d, x + 0.7, y - 12, 3.8, 12, NAVY)
    box(d, x - 6, y - 25, 12, 15, shirt, 3)
    for f in (-1, 1):
        a = (x + f * 13, y - 36) if up == 2 or f == up else (x + f * 10, y - 13)
        d.line([((x + f * 5) * S, (y - 23) * S), (a[0] * S, a[1] * S)], fill=skin, width=round(3 * S))
    oval(d, x, y - 31, 5, skin)
    d.pieslice([(x - 5.4) * S, (y - 36.6) * S, (x + 5.4) * S, (y - 25.6) * S], 180, 360, fill=hair)
    d.line([((x - 3) * S, (y - 25) * S), (x * S, (y - 17) * S), ((x + 3) * S, (y - 25) * S)], fill="#FFFFFF", width=S)
    oval(d, x, y - 16, 2.4, "#FFC93C")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#7CCBFF", "#FFE9B8")
    for i in range(18):                                                                            # rays behind the podium
        a, b = math.pi + i * math.pi / 18, math.pi + (i + 0.5) * math.pi / 18
        poly(d, [(985, 74), (985 + 420 * math.cos(a), 74 + 420 * math.sin(a)), (985 + 420 * math.cos(b), 74 + 420 * math.sin(b))], "#A9DDFB")
    rnd = random.Random(7)
    for _ in range(110):                                                                           # confetti
        x, y = rnd.uniform(640, W), rnd.uniform(0, 62)
        poly(d, [(x, y), (x + 4, y + 1.5), (x + 3, y + 4), (x - 1, y + 2.5)], rnd.choice(COL + ["#FFC93C", "#FFFFFF"]))
    for x, top, w, c, n in ((890, 48, 62, "#C9D3E6", "2"), (952, 40, 66, "#FFC93C", "1"), (1018, 53, 62, "#E0955A", "3")):
        box(d, x, top, w, 80, c)
        box(d, x, top, w, 4, "#FFFFFF")
        write(d, x + w / 2, top + 14, n, fit(d, n, "ariblk.ttf,arialbd.ttf", 15, 40), NAVY, "mm")
    winner(d, 921, 48, "#1D6FD8", "#C98B62", "#3A2415", -1)
    winner(d, 985, 40, "#E63946", "#F3C6A2", "#7A3E14", 2)
    winner(d, 1049, 53, "#12A37B", "#8A5636", "#1A1008", 1)
    poly(d, [(1172, 26), (1200, 26), (1190, 40), (1182, 40)], "#8A94B8")                              # the torch
    poly(d, [(1182, 40), (1190, 40), (1188, 72), (1184, 72)], "#626B93")
    poly(d, [(1174, 26), (1170, 12), (1178, 15), (1183, 0), (1190, 10), (1198, 6), (1202, 18), (1198, 26)], "#F2705F")
    poly(d, [(1179, 26), (1178, 17), (1185, 9), (1190, 16), (1194, 15), (1194, 26)], "#FFC93C")
    for x, f in ((800, 1), (1120, -1)):                                                            # two laurel branches
        for i in range(7):
            q, r = x + f * 14 * math.cos(i * 0.36 + 1.2), 60 - i * 7
            for g in (-1, 1):
                poly(d, [(q, r), (q + g * 9, r - 7), (q + g * 11, r - 2), (q + g * 5, r + 1)], "#2FA84F")
    write(d, 24, 32, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 640), NAVY)
    box(d, 0, 86, W, 4, "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):                                 # ribbons with a medal at the left end
        on = k == active
        poly(d, [(x, y), (x + w, y), (x + w - 9, y + h / 2), (x + w, y + h), (x, y + h)], "#FFFFFF" if on else c)
        for e in (y + 3, y + h - 6):
            poly(d, [(x, e), (x + w - 3, e), (x + w - 4, e + 3), (x, e + 3)], c if on else "#FFFFFF")
        oval(d, x - 4, y + h / 2, 17, NAVY if on else "#B97F10")
        oval(d, x - 4, y + h / 2, 15.4, "#FFC93C")
        oval(d, x - 4, y + h / 2, 11.5, "#FFE08A")
        star = [(x - 4 + (8 if i % 2 == 0 else 3.4) * math.sin(i * math.pi / 5), y + h / 2 - (8 if i % 2 == 0 else 3.4) * math.cos(i * math.pi / 5)) for i in range(10)]
        poly(d, star, c)
    box(d, 0, 118, W, H, st["BG"])
