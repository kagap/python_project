"""A warm Pacific at sunset: a sail boat and a palm island between a red and a blue sea, and the pages are flags that wave on their poles (El Nino and La Nina)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#12355B"
COL = ["#D7263D", "#1B98E0", "#F46036", "#0B7A75", "#F9A620", "#6A4C93", "#247BA0"]
STYLE = dict(tabs=dict(x=30, y=68, w=156, h=36, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=NAVY, TEAL="#0B7A75", ACCENT="#D7263D", INK="#173049", MUTED="#5B6F82", BG="#FFF4E3", CARD="#FFFFFF",
             EDGE="#F0D3A6", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#173049", "#FFFFFF", "#FFFFFF"], nav_active_text="#173049", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD27A", "#EE5A4F"), heat_text="ink", donut_bottom=True, series=["#D7263D", "#1B98E0", "#F9A620", "#0B7A75", "#F46036", "#6A4C93", "#8DB600", "#E0569B", "#247BA0", "#8D99AE"])


def mix(a, b, t):
    p, q = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#%02X%02X%02X" % tuple(round(u + (v - u) * t) for u, v in zip(p, q))


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 60, "#FFB45C", "#FFE9BF")
    for r, c in ((31, "#FFD58A"), (25, "#FFC24D"), (19, "#FF8C42")):                                 # the sun behind the sea
        oval(d, 905, 47, r, c)
    for x, y, w in ((700, 15, 70), (738, 21, 46), (1010, 12, 60), (1040, 18, 74)):                    # thin clouds
        box(d, x, y, w, 3.4, "#FFF6E2", 1.7)
    for x, y in ((800, 18), (822, 26), (842, 15)):                                                    # gulls
        for s in (0, 8):
            d.arc([(x + s) * S, y * S, (x + s + 8) * S, (y + 7) * S], 190, 350, fill=NAVY, width=round(1.3 * S))
    rows = ((47, 2.0, 0.055, 0.0, "#58B7E8", "#FF9770"), (62, 2.6, 0.046, 1.6, "#2C9BDB", "#F56A4D"), (80, 3.0, 0.040, 3.1, "#1976B9", "#DD3F41"), (99, 3.0, 0.036, 0.7, "#125A92", "#B92A3D"))
    for n, (base, amp, k, ph, cold, warm) in enumerate(rows):                                        # blue water in the west, red in the east
        for x in range(0, W, 5):
            t = min(1, max(0, (x / W - 0.30) / 0.40))
            y0, y1 = (base + amp * math.sin(q * k + ph) for q in (x, x + 5))
            poly(d, [(x, y0), (x + 5.4, y1), (x + 5.4, 122), (x, 122)], mix(cold, warm, t))
        if n == 0:
            boat(d, 768, 47)
            island(d, 1150, 50)
    write(d, 24, 28, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 640), NAVY)
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        up = lambda q: 2.6 * math.sin((q - x) / w * math.pi * 2)
        xs = [x + w * i / 40 for i in range(41)]
        cloth = [(q, y + up(q)) for q in xs] + [(q, y + h + up(q)) for q in reversed(xs)]
        poly(d, [(a + 2, b + 3) for a, b in cloth], "#0C3A60" if x < 500 else "#7E1B2C")
        poly(d, cloth, "#FFFFFF" if on else c)
        stripe = [(q, y + h - 6 + up(q)) for q in xs] + [(q, y + h - 2.5 + up(q)) for q in reversed(xs)]
        poly(d, stripe, c if on else mix(c, "#FFFFFF", 0.45))
        box(d, x - 5, y - 7, 4, h + 17, "#FFF6E2", 2)                                                 # the pole with its knob
        oval(d, x - 3, y - 8, 3.8, "#F9A620")
    box(d, 0, 119, W, H, st["BG"])


def boat(d, x, y):
    poly(d, [(x - 30, y - 3), (x + 34, y - 3), (x + 24, y + 9), (x - 20, y + 9)], "#8A4B2A")
    box(d, x - 29, y - 4, 62, 2.6, "#FFF6E2")
    box(d, x, y - 41, 2, 38, "#5B3119")
    poly(d, [(x - 2, y - 38), (x - 2, y - 7), (x - 27, y - 7)], "#FFFFFF")
    poly(d, [(x + 4, y - 40), (x + 4, y - 7), (x + 33, y - 7)], "#D7263D")
    poly(d, [(x + 4, y - 24), (x + 4, y - 16), (x + 25.5, y - 16), (x + 18.4, y - 24)], "#FFFFFF")
    poly(d, [(x + 1, y - 45), (x + 1, y - 41), (x - 9, y - 43)], "#1B98E0")


def island(d, x, y):
    d.pieslice([(x - 78) * S, (y - 13) * S, (x + 88) * S, (y + 25) * S], 180, 360, fill="#F3D08B")
    for bx, by, lean, k in ((x - 18, y - 10, -13, 1.0), (x + 22, y - 9, 15, 0.8)):
        pts = [(bx + lean * (t / 10) ** 1.7, by - 30 * k * t / 10) for t in range(11)]                 # a bent trunk
        for (a, b), (e, f) in zip(pts, pts[1:]):
            d.line([a * S, b * S, e * S, f * S], fill="#8A5A34", width=round(4 * k * S))
        tx, ty = pts[-1]
        for a, col in ((200, "#0B7A75"), (165, "#17936A"), (235, "#17936A"), (-20, "#0B7A75"), (15, "#17936A"), (-55, "#17936A")):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
            ex, ey = tx + u * 25 * k, ty + v * 9 * k + 6 * k
            mx, my = tx + u * 13 * k, ty + v * 9 * k - 4 * k
            poly(d, [(tx, ty - 1.6), (mx, my - 1.5), (ex, ey), (mx, my + 3.4 * k), (tx, ty + 1.6)], col)
        oval(d, tx - 2, ty + 3, 2.1, "#5B3119")
        oval(d, tx + 2.4, ty + 3.2, 2.1, "#5B3119")
    poly(d, [(x + 48, y - 8), (x + 72, y - 8), (x + 72, y + 1), (x + 48, y + 1)], "#C98B4A")            # a hut
    poly(d, [(x + 43, y - 7), (x + 60, y - 19), (x + 77, y - 7)], "#8A5A34")
    box(d, x + 57, y - 5, 6, 6, "#5B3119")
