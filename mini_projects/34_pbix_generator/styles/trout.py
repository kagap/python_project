"""Dawn on a lake: spotted trout jump, an angler waits in a boat, and the pages are fishing floats on the water (fish stocking)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#D6336C", "#E8590C", "#2B8A3E", "#1971C2", "#7048A8", "#0B7285", "#9C5700"]
STYLE = dict(tabs=dict(x=22, y=78, w=156, h=30, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#123C4A", TEAL="#0B7285", ACCENT="#E8590C", INK="#17323C", MUTED="#5C7078", BG="#FFF3E2", CARD="#FFFFFF",
             EDGE="#F0D3AE", nav_text="#FFFFFF", nav_active_text="#17323C", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD27A", "#4CC3C7"), heat_text="ink", donut_bottom=True,
             series=["#E8590C", "#A0622D", "#1C7ED6", "#8796A5", "#2F9E44", "#D6336C", "#7950F2", "#12A5B8", "#F2B705", "#94C11F"])


def trout(d, cx, cy, r, turn, back, side):
    """A trout, r = half of its length, turn = the angle of the jump in degrees."""
    a = math.radians(turn)
    q = lambda p, s: (cx + (p * math.cos(a) - s * math.sin(a)) * r, cy + (p * math.sin(a) + s * math.cos(a)) * r)
    bend = lambda p: 0.16 * p * p
    half = lambda i: 0.25 * math.sin(math.pi * (i / 20) ** 0.75) + 0.035
    xs = [1 - i * 0.09 for i in range(21)]
    poly(d, [q(-0.74, bend(0.74) - 0.05), q(-1.12, bend(1.1) - 0.27), q(-1.0, bend(1)), q(-1.12, bend(1.1) + 0.27), q(-0.74, bend(0.74) + 0.06)], back)
    poly(d, [q(0.18, -0.2), q(0.0, -0.45), q(-0.24, -0.38), q(-0.2, -0.18)], back)
    poly(d, [q(-0.05, 0.18), q(-0.22, 0.42), q(-0.3, 0.2)], side)
    poly(d, [q(0.42, 0.14), q(0.2, 0.4), q(0.22, 0.16)], side)
    poly(d, [q(x, bend(x) - half(i)) for i, x in enumerate(xs)] + [q(x, bend(x) + half(i)) for i, x in reversed(list(enumerate(xs)))], back)
    poly(d, [q(x, bend(x) + 0.03) for x in xs[1:19]] + [q(x, bend(x) + half(i) * 0.96) for i, x in reversed(list(enumerate(xs[1:19], 1)))], side)
    for i in range(11):
        p = 0.52 - i * 0.115
        oval(d, *q(p, bend(p) - 0.1 + 0.055 * (i % 3)), max(0.8, 0.034 * r), "#D6336C" if i % 3 == 1 else "#123C4A")
    oval(d, *q(0.8, bend(0.8) - 0.05), max(1.3, 0.06 * r), "#FFFFFF")
    oval(d, *q(0.81, bend(0.8) - 0.05), max(0.8, 0.034 * r), "#123C4A")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 58, "#FF9E6D", "#FFE9B8")
    oval(d, 1010, 50, 27, "#FFF6D6")
    poly(d, [(0, 60)] + [(x, 44 + 7 * math.sin(x * 0.013) + 4 * math.sin(x * 0.037)) for x in range(0, W + 9, 8)] + [(W, 60)], "#C77B7D")
    for i, x in enumerate(range(4, W + 10, 15)):                                                          # the dark forest on the far shore
        h = 11 + (i * 7) % 9
        poly(d, [(x - 6, 60), (x + 6, 60), (x, 60 - h)], "#2F5D5B")
    box(d, 0, 57, W, 61, "#1B8A9A")
    poly(d, [(975, 58), (1045, 58), (1085, 118), (935, 118)], "#5DB9B5")                                  # the light of the sun on the water
    for j in range(6):
        for x in range(-20 + (j % 2) * 24, W, 48):
            d.arc(((x) * S, (62 + j * 9) * S, (x + 30) * S, (68 + j * 9) * S), 190, 350, fill="#7FD0CD" if j % 2 else "#12707F", width=round(1.3 * S))
    for x, y, r, a, b, s in ((640, 33, 40, -38, "#6B7F2A", "#FFD27A"), (752, 27, 33, 8, "#A0522D", "#FFC59A"), (858, 37, 36, 40, "#3E7C8C", "#F9B4C6")):          # three jumps
        f = 60
        for k in range(-3, 4):
            oval(d, x + (-34 if a < 0 else 26 if a > 20 else 0) + k * 6, f - 5 * abs(math.cos(k)), 1.9, "#FFFFFF")
        d.arc(((x - 46) * S, 56 * S, (x + 40) * S, 66 * S), 0, 360, fill="#D7F3F0", width=round(1.3 * S))
        trout(d, x, y, r, a, b, s)
    bx = 1130                                                                                             # the angler and the boat
    poly(d, [(bx - 48, 53), (bx + 62, 53), (bx + 44, 70), (bx - 34, 70)], "#C92A2A")
    box(d, bx - 46, 53, 106, 3, "#FFE9B8")
    poly(d, [(bx + 2, 54), (bx + 5, 31), (bx + 19, 31), (bx + 23, 54)], "#1971C2")
    oval(d, bx + 11, 24, 6.5, "#F1C27D")
    poly(d, [(bx - 1, 21), (bx + 23, 21), (bx + 17, 12), (bx + 5, 12)], "#2B8A3E")
    d.line([((bx + 8) * S, 36 * S), ((bx - 12) * S, 40 * S)], fill="#1971C2", width=5 * S)
    rod = [(bx - 8 - i * 4.6, 41 - 34 * math.sin(i / 20 * 1.45)) for i in range(21)]
    d.line([(x * S, y * S) for x, y in rod], fill="#5C3A1E", width=round(1.8 * S))
    d.line([(rod[-1][0] * S, rod[-1][1] * S), ((rod[-1][0] - 10) * S, 61 * S)], fill="#FFFFFF", width=S)
    oval(d, rod[-1][0] - 10, 61, 3.6, "#E03131")
    t = fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 540)
    write(d, 25.2, 27.2, title, t, "#FFE9B8")
    write(d, 24, 26, title, t, "#123C4A")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on, m = k == active, y + h / 2
        d.ellipse(((x - 8) * S, (y + h - 9) * S, (x + w + 9) * S, (y + h + 6) * S), outline="#9ADEDA", width=round(1.4 * S))
        box(d, x + w - 4, m - 1.6, 17, 3.2, "#F2B705", 1)                                                  # the antenna
        box(d, x - 6, m - 3, 8, 6, "#5C3A1E", 2)
        box(d, x, y, w, h, "#FFFFFF" if on else c, h / 2, c, 2.6 if on else 1)
        box(d, x + 13, y + 1, 5, h - 2, c if on else "#FFFFFF")                                            # rings of paint
        box(d, x + w - 18, y + 1, 5, h - 2, c if on else "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])
