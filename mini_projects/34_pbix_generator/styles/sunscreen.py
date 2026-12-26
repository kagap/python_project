"""The Earth seen from below with a coloured hole over the south pole, a hot sun, old spray cans, and every page is a tube of sun cream (ozone hole)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#1B1B4B"
COL = ["#F2661F", "#1FA2C9", "#C2185B", "#2FAE74", "#5B1FA6", "#EFA900", "#1E5AA8"]
STYLE = dict(tabs=dict(x=20, y=80, w=164, h=36, dx=177, dy=0), top=130, font="Segoe UI", NAVY=NAVY, TEAL="#1FA2C9", ACCENT="#C2185B", INK="#1B1B4B", MUTED="#625F7D", BG="#FFF6E3", CARD="#FFFFFF",
             EDGE="#F1D9A6", nav_text="#FFFFFF", nav_texts=["#1B1B4B", "#1B1B4B", "#FFFFFF", "#1B1B4B", "#FFFFFF", "#1B1B4B", "#FFFFFF"], nav_active_text="#1B1B4B", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#B7A6EC", "#FFF0BC", "#F9A98C"), heat_text="ink", donut_bottom=True, series=["#1FA2C9", "#C2185B", "#EFA900", "#2FAE74", "#5B1FA6", "#F2661F", "#1E5AA8", "#8BC34A", "#7C8CA3", "#00897B"])


def can(d, x, y, c, c2, k=1.0):
    """A spray can; (x, y) is the middle of its bottom."""
    box(d, x - 9 * k, y - 34 * k, 18 * k, 34 * k, c, 2)
    box(d, x - 9 * k, y - 24 * k, 18 * k, 11 * k, c2)
    oval(d, x, y - 18.5 * k, 3.4 * k, "#FFFFFF")
    poly(d, ((x - 9 * k, y - 34 * k), (x - 4 * k, y - 41 * k), (x + 4 * k, y - 41 * k), (x + 9 * k, y - 34 * k)), "#C9CED8")
    box(d, x - 3 * k, y - 47 * k, 6 * k, 6 * k, "#FFFFFF")
    box(d, x - 9 * k, y - 2.5 * k, 18 * k, 2.5 * k, "#9AA3B2")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 124, "#FFD34D", "#FF9A3C")
    sx, sy = 610, 30                                                                          # the sun and its rays
    for i in range(16):
        a = i * math.pi / 8
        poly(d, [(sx + math.cos(a - 0.09) * 30, sy + math.sin(a - 0.09) * 30), (sx + math.cos(a) * (58 if i % 2 else 46), sy + math.sin(a) * (58 if i % 2 else 46)), (sx + math.cos(a + 0.09) * 30, sy + math.sin(a + 0.09) * 30)], "#FFF3B8")
    oval(d, sx, sy, 25, "#FFFBE0")
    oval(d, sx, sy, 20, "#FF7A2F")
    ex, ey, r = 850, 62, 96                                                                   # the Earth from below
    oval(d, ex, ey, r + 9, "#FFE9B0")
    oval(d, ex, ey, r + 4, "#BFEAF5")
    oval(d, ex, ey, r, "#1E6FB8")
    blob = lambda q, c: poly(d, [(ex + math.cos(math.radians(a)) * r * s, ey + math.sin(math.radians(a)) * r * s) for a, s in q], c)
    blob(((198, 0.99), (212, 0.99), (222, 0.98), (218, 0.72), (209, 0.58), (203, 0.7)), "#4CAF6D")
    blob(((322, 0.98), (340, 0.99), (346, 0.8), (334, 0.7)), "#4CAF6D")
    blob(((20, 0.98), (52, 0.98), (47, 0.76), (28, 0.72)), "#D9A441")
    ring = lambda k, c, w=0.0: poly(d, [(ex + math.cos(t / 30 * math.pi) * r * k * (1 + w * math.sin(t / 10 * math.pi + 1)), ey + math.sin(t / 30 * math.pi) * r * k * 0.86 * (1 + w * math.cos(t / 15 * math.pi))) for t in range(60)], c)
    for k, c in ((0.62, "#2FAE74"), (0.54, "#F7C325"), (0.46, "#F58220"), (0.37, "#E0306A"), (0.27, "#8E24AA"), (0.16, "#4A148C")):
        ring(k, c, 0.05)
    for i, (x, c, c2) in enumerate(((1040, "#C2185B", "#7B0F3A"), (1072, "#1FA2C9", "#0D5C75"), (1104, "#2FAE74", "#17613F"), (1136, "#5B1FA6", "#2F0F5C"))):
        can(d, x, 68, c, c2, 1.0)
    for i in range(9):                                                                        # the gas leaves the last can
        oval(d, 1150 + i * 13, 24 - 5 * math.sin(i * 0.9) - i * 0.6, 3 + i * 0.95, "#FFF0CF")
    write(d, 22, 27, title, fit(d, title, "verdanab.ttf,trebucbd.ttf", 24, 520), NAVY)
    box(d, 0, 74, W, 50, "#F7DFA5")                                                           # the beach
    for i in range(150):
        box(d, (i * 97) % W, 76 + (i * 31) % 46, 1.6, 1.6, "#E3B95F" if i % 2 else "#FFF6DC")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i]
        poly(d, ((x + 2, y + 3), (x + w - 14, y + 5), (x + w - 14, y + h + 1), (x + 2, y + h + 3)), "#D9B667")          # shadow on the sand
        poly(d, ((x, y - 1), (x + 9, y - 1), (x + 26, y + 1), (x + w - 24, y + 2), (x + w - 16, y + 8), (x + w - 16, y + h - 8), (x + w - 24, y + h - 2), (x + 26, y + h - 1), (x + 9, y + h + 1), (x, y + h + 1)), "#FFFFFF" if on else c)
        for q in range(3):                                                                    # the folded end
            box(d, x + 2 + q * 3, y, 1.2, h, c if on else "#FFFFFF")
        box(d, x + w - 16, y + 7, 14, h - 14, NAVY if on else "#FFFFFF", 2)
        for q in range(3):
            box(d, x + w - 13 + q * 4, y + 9, 1.2, h - 18, "#FFFFFF" if on else "#C9CED8")
        if on:
            box(d, x + 24, y + h - 6, w - 50, 3, c)
    box(d, 0, 122, W, H, st["BG"])
