"""Bauhaus coffee: circles, half circles and diagonal bars in espresso, cream, red and blue; cups seen from above, the area of the coffee is the number; the pages are a vertical stack of circles."""
import math

from pbiart_scenes import H, S, W, box, fit, font, oval, write

INK, CREAM, RED, BLUE, TAN, PAPER = "#2B1710", "#F3E6CF", "#D4351C", "#1F4E9C", "#B9854F", "#FBF4E6"
STYLE = dict(tab_boxes=[[12, 17 + i * 100, 88, 88] for i in range(7)], tab_size=10, body=[150, 130, 1090, 560], font="Century Gothic", NAVY=INK, TEAL=BLUE, ACCENT=RED, INK=INK, MUTED="#5A4336", BG=CREAM, CARD=PAPER, EDGE=CREAM,
             nav_text=CREAM, nav_texts=[CREAM, INK, "#FFFFFF", INK, "#FFFFFF", CREAM, INK], nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FBF4E6", "#E0B98A", "#8A4B22"), heat_text="ink", donut_bottom=True, series=[INK, RED, BLUE, TAN, "#7A3E1D", "#E9A23B", "#6E8FC4", "#8C7B6B"])
STACK = [INK, TAN, BLUE, TAN, BLUE, INK, TAN]
BB, CG = "BAUHS93.TTF,GOTHICB.TTF", "GOTHICB.TTF"


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def half(d, cx, cy, r, a, fill):
    """Half of a circle; a = the angle at which it starts (0 = lower half, 90 = left, 180 = upper, 270 = right)."""
    d.pieslice(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), a, a + 180, fill=fill)


def ring(d, cx, cy, r, line, fill):
    d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), outline=fill, width=round(line * S))


def bar(d, x0, y0, x1, y1, w, fill):
    a = math.atan2(y1 - y0, x1 - x0)
    p, q = math.sin(a) * w / 2, math.cos(a) * w / 2
    poly(d, [(x0 + p, y0 - q), (x1 + p, y1 - q), (x1 - p, y1 + q), (x0 - p, y0 + q)], fill)


def cup(d, cx, cy, r, share, saucer="#FFFFFF", handle=INK, rim="#E7D5B8"):
    """A cup from above; the coffee covers `share` of its surface."""
    bar(d, cx + r * 0.6, cy + r * 0.6, cx + r * 1.12, cy + r * 1.12, r * 0.26, handle)
    oval(d, cx, cy, r * 1.08, handle)
    oval(d, cx, cy, r, saucer)
    q = r * 0.94 * math.sqrt(share)
    oval(d, cx, cy, q, "#4A2616")
    if q > 14:
        oval(d, cx, cy, q * 0.88, "#6B3A1E")


def scene(im, d, st, keys, active, title, data):
    if active == "cup":
        box(d, 0, 0, W, H, CREAM)
        half(d, 1290, 720, 330, 180, BLUE)
        bar(d, 640, 760, 1330, 70, 74, RED)
        oval(d, 455, 372, 318, "#FFFFFF")
        bar(d, 640, 560, 742, 662, 60, INK)
        oval(d, 455, 372, 148, "#E7D5B8")
        oval(d, 455, 372, 140, "#4A2616")
        oval(d, 455, 372, 124, "#6B3A1E")
        for x, y, n, c in ((665, 256, "brazil", RED), (556, 608, "all others", "#8C7B5E"), (224, 492, "vietnam", "#B87514"), (212, 278, "colombia", BLUE), (284, 188, "indonesia", "#2E8B6F"), (352, 140, "ethiopia", "#7A3E1D"), (420, 124, "uganda", "#4F70B0")):
            write(d, x, y, n, font(CG, 14), c, "mm")
        oval(d, 1196, 78, 40, INK)
        write(d, 800, 96, "3 in 10", fit(d, "3 in 10", BB, 100, 330), RED)
        write(d, 804, 172, "beans are brazilian", fit(d, "beans are brazilian", CG, 34, 420), INK)
    elif active == "growers":
        box(d, 0, 0, W, H, INK)
        half(d, 1280, 230, 230, 90, RED)
        box(d, 114, 176, 806, 544, CREAM)
        half(d, 1100, 720, 180, 180, BLUE)
        write(d, 140, 62, "vietnam: from a dot", font(BB, 58), CREAM)
        write(d, 140, 126, "to one bean in six", font(BB, 58), "#E9A23B")
        oval(d, 1100, 330, 128, CREAM)                       # the two crops as areas: radius 118 = 2,015,289 t, 5.3 = 4,100 t
        oval(d, 1100, 330, 118, "#6B3A1E")
        write(d, 1100, 318, "2,015,000 t", font(CG, 27), "#FFFFFF", "mm")
        write(d, 1100, 350, "in 2024", font(CG, 18), "#FFFFFF", "mm")
        oval(d, 962, 500, 5.3, CREAM)
        write(d, 978, 500, "4,100 t in 1961", font(CG, 18), CREAM)
    elif active == "sellers":
        box(d, 0, 0, W, H, RED)
        poly(d, [(112, 0), (900, 0), (690, 720), (112, 720)], CREAM)
        oval(d, 1150, 110, 230, INK)
        half(d, 1150, 110, 150, 135, TAN)
        write(d, 140, 56, "switzerland grows none", fit(d, "switzerland grows none", BB, 52, 660), INK)
        write(d, 140, 108, "and outsells colombia", fit(d, "and outsells colombia", BB, 52, 660), RED)
    elif active == "price":
        box(d, 0, 0, W, H, BLUE)
        oval(d, 1110, 150, 250, RED)
        half(d, 1110, 150, 250, 45, INK)
        box(d, 114, 290, 1166, 430, CREAM)
        bar(d, 300, -40, 80, 250, 34, "#E9A23B")
        write(d, 330, 74, "one kilo of", font(BB, 60), CREAM)
        write(d, 330, 138, "green beans", font(BB, 60), CREAM)
        write(d, 1112, 118, "$4.31", font(BB, 88), "#FFFFFF", "mm")
        write(d, 1112, 186, "in 2024", font(CG, 24), "#FFFFFF", "mm")
    elif active == "drinkers":
        box(d, 0, 0, W, H, TAN)
        box(d, 112, 0, 1168, 300, CREAM)
        half(d, 1280, 720, 250, 180, RED)
        write(d, 140, 50, "sweden drinks deepest", font(BB, 50), INK)
        for i, (n, kg) in enumerate(CUPS):
            x = 206 + i * 186
            cup(d, x, 172, 62, kg / CUPS[0][1], saucer="#FFFFFF", handle=[INK, BLUE, RED][i % 3])
            write(d, x, 268, f"{n} {kg:.1f} kg", font(CG, 15), INK, "mm")
        poly(d, [(112, 300), (1280, 300), (1280, 306), (112, 306)], INK)
    else:
        box(d, 0, 0, W, H, CREAM)
        half(d, 1220, 0, 120, 0, RED if active == "details" else BLUE)
        bar(d, 1010, -20, 900, 130, 26, INK)
        write(d, 150, 66, "every number" if active == "details" else "what is in the cup", font(BB, 54), INK)
    box(d, 0, 0, 112, H, "#E7D5B8" if active in ("cup", "price", "details", "about", "drinkers", "sellers") else "#4A2A1C")
    for i, k in enumerate(keys):
        x, y, w, h = st["tab_boxes"][i]
        cx, cy = x + w / 2, y + h / 2
        if k == active:
            oval(d, cx, cy, 50, INK if active not in ("growers",) else CREAM)
            oval(d, cx, cy, 45, RED)
        else:
            oval(d, cx, cy, 44, STACK[i])


CUPS = [("sweden", 11.4), ("germany", 6.3), ("usa", 4.7), ("japan", 3.9), ("poland", 2.2), ("china", 0.2)]          # kg a person and year, mean of 2022 to 2024; checked against the clean table
