"""A wedding: confetti, a tall cake with the couple, a car that pulls tin cans; the pages are slices of cake with running icing (marriages in Europe)."""
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

INK = "#4A2140"
COL = ["#E0457B", "#F39C3D", "#2FA39A", "#5B7FDB", "#9B59C4", "#E5B800", "#5FA845"]
STYLE = dict(tabs=dict(x=22, y=76, w=160, h=36, dx=177, dy=0), top=130, font="Segoe UI", NAVY=INK, TEAL="#2FA39A", ACCENT="#D62F6B", INK=INK, MUTED="#836478", BG="#FFF5F7", CARD="#FFFFFF",
             EDGE="#F4D3DE", nav_text=INK, nav_active_text="#FFFFFF", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD9A0", "#F48FB1"), heat_text="ink", donut_bottom=True, series=["#5B7FDB", "#2FA39A", "#E5B800", "#F0793A", "#D62F6B", "#9B59C4", "#5FA845", "#8C6A5B", "#3BA7D9", "#B0708F"])


def tier(d, x, y, w, h, c):
    box(d, x, y, w, h, "#FFFDF9", 3, "#F0C9D5", 1)
    box(d, x, y + h - 6, w, 5, c, 2)
    for q in range(int(w // 11)):
        oval(d, x + 7 + q * 11, y + 3, 4.4, "#FFE3EC")


def heart(d, x, y, r, c):
    oval(d, x - r * 0.5, y, r * 0.6, c)
    oval(d, x + r * 0.5, y, r * 0.6, c)
    poly(d, ((x - r * 1.03, y + r * 0.25), (x + r * 1.03, y + r * 0.25), (x, y + r * 1.35)), c)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 130, "#FFD9E4", "#FFF5F7")
    rnd = random.Random(8)
    for _ in range(170):                                                                       # confetti
        x, y, c = rnd.uniform(0, W), rnd.uniform(0, 66), rnd.choice(COL)
        if 18 < x < 585 and 12 < y < 44:
            continue
        if rnd.random() < 0.5:
            oval(d, x, y, rnd.uniform(1.4, 2.6), c)
        else:
            poly(d, ((x, y), (x + 5, y + 2), (x + 4, y + 5), (x - 1, y + 3)), c)
    box(d, 640, 62, 430, 2.5, "#C9A3B4", 1)                                                    # the road
    x, y = 860, 34                                                                             # the car with its cans
    box(d, x, y, 118, 20, "#3BB3C3", 9)
    poly(d, ((x + 26, y + 2), (x + 40, y - 17), (x + 82, y - 17), (x + 98, y + 2)), "#3BB3C3")
    poly(d, ((x + 33, y + 1), (x + 43, y - 13), (x + 59, y - 13), (x + 59, y + 1)), "#EAFBFF")
    poly(d, ((x + 63, y + 1), (x + 63, y - 13), (x + 79, y - 13), (x + 90, y + 1)), "#EAFBFF")
    for q in (x + 27, x + 93):
        oval(d, q, y + 19, 10, "#3A2A35")
        oval(d, q, y + 19, 4.5, "#FFFFFF")
    box(d, x + 113, y + 5, 6, 6, "#FFD93D", 2)
    heart(d, x + 60, y + 6, 6, "#FFFFFF")
    for i, q in enumerate((x - 26, x - 52, x - 80, x - 110)):
        d.line(((x + 2) * S, (y + 14) * S, (q + 6) * S, (y + 21) * S), fill="#8A6A7A", width=S)
        box(d, q, y + 15, 13, 12, COL[i + 1], 2)
        box(d, q, y + 15, 13, 2.5, "#F7F2F4", 1)
        box(d, q, y + 24.5, 13, 2.5, "#F7F2F4", 1)
    m = 1165                                                                                   # the cake
    box(d, m - 78, 66, 156, 4, "#C9A24B", 2)
    tier(d, m - 64, 50, 128, 16, "#E0457B")
    tier(d, m - 44, 36, 88, 15, "#F39C3D")
    tier(d, m - 24, 23, 48, 14, "#2FA39A")
    box(d, m - 9, 13, 6, 10, "#2B2B3A", 2)
    oval(d, m - 6, 11.5, 2.8, "#F2C9A1")
    poly(d, ((m + 5, 13), (m + 13, 23), (m - 1, 23)), "#FFFFFF")
    oval(d, m + 5, 11.5, 2.8, "#F2C9A1")
    for q, r in ((m - 95, 30), (m + 96, 24), (m + 84, 48)):
        heart(d, q, r, 7, "#E0457B")
    write(d, 24, 28, title, fit(d, title, "segoeuib.ttf,arialbd.ttf", 27, 560), INK)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i % 7]
        box(d, x - 5, y + h - 1, w + 10, 5, "#C9A24B", 2)                                      # the plate
        box(d, x, y, w, h, c if on else "#FFFDF9", 6, c, 1.5)
        icing = "#FFFFFF" if on else c                                                          # the icing runs down at both ends, never over the name
        box(d, x, y - 4, w, 8, icing, 4)
        for q, n in ((4, 17), (13, 11), (w - 20, 9), (w - 11, 18)):
            box(d, x + q, y - 2, 7, n, icing, 3.5)
        oval(d, x + w / 2, y - 7, 4.5, "#D62F3F")                                              # a cherry
        d.arc(((x + w / 2) * S, (y - 16) * S, (x + w / 2 + 9) * S, (y - 4) * S), 180, 270, fill="#4C8B3F", width=S)
    box(d, 0, 122, W, H, st["BG"])
