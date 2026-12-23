"""A charging park in neon colours: the pages are batteries on one cable and small cars stand behind the title (electric cars)."""
from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NEON = ["#2BE4A7", "#33C9FF", "#FFE14D", "#FF9A4D", "#FF7AA8", "#C99BFF", "#B8F04A"]
STYLE = dict(tabs=dict(x=22, y=68, w=154, h=36, dx=177, dy=0), top=130, font="Bahnschrift", NAVY="#1D1147", TEAL="#0B7A75", ACCENT="#E6007E", INK="#1B1538", MUTED="#5F5A7D", BG="#ECF3FF", CARD="#FFFFFF",
             EDGE="#C9D6F5", nav_text="#1B1538", nav_active_text="#FFFFFF", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#7FE7DC", "#B49BFF"), heat_text="ink", donut_bottom=True,
             series=["#E6007E", "#00A676", "#2979FF", "#FF7A00", "#8E44EC", "#00A8C6", "#D9A400", "#E53935", "#6DA32F", "#8E93A8"])


def car(d, x, y, c):
    box(d, x, y + 9, 52, 13, c, 6)
    poly(d, ((x + 10, y + 11), (x + 18, y), (x + 35, y), (x + 44, y + 11)), c)
    poly(d, ((x + 15, y + 9), (x + 20, y + 3), (x + 26, y + 3), (x + 26, y + 9)), "#EAF6FF")
    poly(d, ((x + 28, y + 9), (x + 28, y + 3), (x + 34, y + 3), (x + 39, y + 9)), "#EAF6FF")
    for a in (12, 40):
        oval(d, x + a, y + 22, 5, "#120A30")
        oval(d, x + a, y + 22, 2, "#D8DDF0")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#3A1C8C", "#7B2FBE")
    box(d, 700, 51, 580, 3, "#FFFFFF")
    for i in range(7):
        x = 712 + i * 80
        box(d, x + 60, 24, 10, 28, "#F4F0FF", 2)
        box(d, x + 62, 27, 6, 6, NEON[(i + 3) % 7])
        car(d, x, 24, NEON[i])
    ts = tabs(st, len(keys))
    box(d, 0, 84, W, 4, "#120A30")
    for i, ((x, y, w, h), k) in enumerate(zip(ts, keys)):
        on = k == active
        box(d, x + w - 2, y + 11, 9, h - 22, "#120A30" if on else NEON[i], 2)
        box(d, x, y, w, h, "#120A30" if on else NEON[i], 7, NEON[i] if on else "#120A30", 2.4)
        if on:
            poly(d, ((x + 17, y + 7), (x + 9, y + 20), (x + 15, y + 20), (x + 12, y + 29), (x + 22, y + 16), (x + 16, y + 16)), NEON[i])
    write(d, 24, 34, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 28, 650), "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])
