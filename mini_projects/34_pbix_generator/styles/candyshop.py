"""A sweet shop: a striped awning, gumballs, and every page is a sweet in its wrapper (sweets)."""
import random

from pbiart_scenes import H, S, W, box, fit, oval, poly, tabs, write

CANDY = ["#FF8FB8", "#FFC94D", "#7EDBC0", "#8CC8FF", "#C9A7FF", "#FFA573", "#B9E36B"]
STYLE = dict(tabs=dict(x=36, y=70, w=138, h=36, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#5A1238", TEAL="#C2185B", ACCENT="#1D7FD1", INK="#3A1027", MUTED="#7A5568", BG="#FFF0F6", CARD="#FFFFFF",
             EDGE="#F7C6DA", nav_text="#3A1027", nav_active_text="#FFFFFF", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#FFFFFF", "#FFE08A", "#FF9CC2"), heat_text="ink", donut_bottom=True,
             series=["#E0244E", "#EDB200", "#1D7FD1", "#F57C1F", "#8B46D6", "#12A594", "#D6409F", "#6BA32D", "#8A5A3C", "#A08C97"])


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, 118, "#FFD9E8")
    for i in range(33):                                                            # the awning
        c = "#FF5C93" if i % 2 else "#FFFFFF"
        box(d, i * 40, 0, 40, 6, c)
        d.pieslice((i * 40 * S, -4 * S, (i + 1) * 40 * S, 16 * S), 0, 180, fill=c)
    rnd = random.Random(3)
    for i in range(24):                                                            # gumballs
        x, y = 800 + i * 20, 30 + rnd.random() * 24
        oval(d, x, y, 8.5, CANDY[(i * 3) % 7])
        oval(d, x - 3, y - 3, 2.2, "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        c = "#5A1238" if on else CANDY[i]
        for a, s in ((x + 6, -1), (x + w - 6, 1)):                                 # the twisted ends of the wrapper
            poly(d, ((a, y + h / 2), (a + s * 20, y + 3), (a + s * 15, y + h / 2), (a + s * 20, y + h - 3)), CANDY[i] if on else c)
        box(d, x, y, w, h, c, 17, "#FFFFFF", 2)
    write(d, 24, 42, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 760), "#5A1238")
    box(d, 0, 118, W, H, st["BG"])
