"""A chat on a phone: a row of drawn faces, hearts and stars on a yellow sky; the pages are speech bubbles, each with its own small face (emoji)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

INK = "#3A2A12"
BUB = ["#FFB800", "#1E88E5", "#8E44AD", "#3DA35D", "#EC4899", "#14A3A8", "#F26B21"]
STYLE = dict(tabs=dict(x=24, y=70, w=162, h=32, dx=177, dy=0), top=130, font="Segoe UI", NAVY=INK, TEAL="#1E88E5", ACCENT="#D9480F", INK="#33260F", MUTED="#7A6745", BG="#FFF9E3", CARD="#FFFFFF",
             EDGE="#F2DFA6", nav_text="#FFFFFF", nav_texts=["#33260F", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"], nav_active_text="#33260F", radius=16, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFE27A", "#FF9F6B"), heat_text="ink", donut_bottom=True, series=["#FFB800", "#1E88E5", "#EC4899", "#3DA35D", "#8E44AD", "#F26B21", "#14A3A8", "#E63946", "#8D6E63"])


def arc(d, x, y, r, a, b, c, w):
    d.arc(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), a, b, fill=c, width=max(1, round(w * S)))


def heart(d, x, y, r, c):
    oval(d, x - r * 0.5, y - r * 0.3, r * 0.56, c)
    oval(d, x + r * 0.5, y - r * 0.3, r * 0.56, c)
    poly(d, ((x - r * 1.02, y - r * 0.08), (x + r * 1.02, y - r * 0.08), (x, y + r)), c)


def face(d, x, y, r, mood):
    oval(d, x, y, r, "#E59A00")
    oval(d, x, y, r * 0.94, "#FFD93B")
    e, h = r * 0.36, y - r * 0.2
    if mood == "love":
        for s in (-1, 1):
            heart(d, x + s * e, h, r * 0.27, "#E63946")
    elif mood == "cool":
        box(d, x - r * 0.75, h - r * 0.2, r * 0.66, r * 0.42, INK, r * 0.14)
        box(d, x + r * 0.09, h - r * 0.2, r * 0.66, r * 0.42, INK, r * 0.14)
        box(d, x - r * 0.75, h - r * 0.2, r * 1.5, r * 0.12, INK)
    elif mood == "joy":
        for s in (-1, 1):
            arc(d, x + s * e, h + r * 0.08, r * 0.2, 180, 360, INK, r * 0.1)
            oval(d, x + s * r * 0.8, y + r * 0.12, r * 0.2, "#4FC3F7")
    elif mood == "wink":
        oval(d, x - e, h, r * 0.13, INK)
        box(d, x + e - r * 0.2, h - r * 0.04, r * 0.4, r * 0.1, INK)
    else:
        for s in (-1, 1):
            oval(d, x + s * e, h, r * 0.13, INK)
    if mood == "wow":
        oval(d, x, y + r * 0.42, r * 0.22, INK)
    elif mood == "sad":
        arc(d, x, y + r * 0.75, r * 0.4, 200, 340, INK, r * 0.11)
    elif mood in ("joy", "love"):
        d.chord(((x - r * 0.52) * S, (y - r * 0.4) * S, (x + r * 0.52) * S, (y + r * 0.66) * S), 5, 175, fill=INK)
    else:
        arc(d, x, y + r * 0.02, r * 0.56, 20, 160, INK, r * 0.12)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#FFD84D", "#FFF1B0")
    for i in range(9):                                                            # soft dots behind
        oval(d, 30 + i * 158, 8 + (i * 37) % 50, 26 + (i * 13) % 18, "#FFE27A")
    moods = ("smile", "joy", "love", "wink", "cool", "wow", "sad")
    for i, m in enumerate(moods):
        face(d, 760 + i * 70, 33 + 5 * math.sin(i * 1.7), 24, m)
        if i < 6:
            q, y = 795 + i * 70, 12 if i % 2 else 55
            if i % 3 == 0:
                heart(d, q, y, 7, "#E63946")
            else:
                c = ("#EC4899", "#1E88E5")[i % 3 - 1]
                poly(d, [(q + (8 if k % 2 == 0 else 3.4) * math.sin(k * math.pi / 5), y - (8 if k % 2 == 0 else 3.4) * math.cos(k * math.pi / 5)) for k in range(10)], c)
    write(d, 24, 32, title, fit(d, title, "segoeuib.ttf,arialbd.ttf", 29, 690), INK)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, BUB[i]
        side = 1 if i % 2 else -1
        tx = x + (w - 34 if side > 0 else 20)
        if on:
            poly(d, ((tx - 3, y + h - 2), (tx + 17, y + h - 2), (tx + (18 if side > 0 else -4), y + h + 13)), c)
            box(d, x - 3, y - 3, w + 6, h + 6, c, 18)
        fill = "#FFFFFF" if on else c
        poly(d, ((tx, y + h - 4), (tx + 14, y + h - 4), (tx + (15 if side > 0 else -1), y + h + 9)), fill)
        box(d, x, y, w, h, fill, 15)
        face(d, x + 18, y + h / 2, 10.5, moods[i])
    box(d, 0, 120, W, H, st["BG"])
