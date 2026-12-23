"""A crowd that talks at once: speech bubbles in ten colours, and every page is one of them (languages)."""
from pbiart_scenes import H, S, W, box, fit, font, oval, poly, tabs, write

RAINBOW = ["#FF5C5C", "#FF9F1C", "#FFD93D", "#6BCB77", "#2EC4B6", "#5BA8FF", "#C38BFF"]
STYLE = dict(tabs=dict(x=22, y=64, w=160, h=38, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#2B1E4A", TEAL="#6A35C9", ACCENT="#E0365E", INK="#241A3D", MUTED="#6B6285", BG="#FFF6E6", CARD="#FFFFFF",
             EDGE="#F0DDBB", nav_text="#241A3D", nav_active_text="#FFFFFF", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#FFFDF7", "#FFD45C", "#FF8A7A"), heat_text="ink", donut_bottom=True,
             series=["#E0365E", "#F08C00", "#2F9E44", "#1C7ED6", "#7B3FE4", "#0CA5A5", "#D6A700", "#D6409F", "#8A5A2B", "#8D93A6"])


def bubble(d, x, y, w, h, fill, r=14, tail=1, edge=None):
    poly(d, ((x + w * 0.2, y + h - 3), (x + w * 0.2 + 18 * tail, y + h - 3), (x + w * 0.2 + (2 if tail > 0 else -20), y + h + 11)), fill)
    box(d, x, y, w, h, fill, r, edge, 1.5)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, 118, "#FFEBC2")
    words = [("Hello", 640, 8), ("Cześć", 724, 24), ("Olá", 806, 6), ("Γειά", 872, 24), ("Привет", 944, 6), ("Hej", 1034, 24), ("Salut", 1096, 6), ("Merhaba", 1172, 24)]
    f = font("trebucbd.ttf,arialbd.ttf", 13)
    for i, (t, x, y) in enumerate(words):
        w = d.textlength(t, font=f) / S + 22
        bubble(d, x, y, w, 24, RAINBOW[(i * 3 + 1) % 7], 10, 1 if i % 2 else -1)
        write(d, x + w / 2, y + 12, t, f, "#241A3D", "mm")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        bubble(d, x, y, w, h, "#2B1E4A" if on else RAINBOW[i], 16, 1)
        if on:
            for j in range(3):
                oval(d, x + w - 24 + j * 7, y + 8, 2, RAINBOW[(i + j) % 7])
    write(d, 24, 32, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 590), "#2B1E4A")
    box(d, 0, 118, W, H, st["BG"])
