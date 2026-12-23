"""Lottery: numbered balls of every colour roll along the top, the pages are glossy pills, one colour each."""
import random

from pbiart_scenes import S, H, W, box, fit, font, gradient, oval, tabs, write

C = ["#D81B60", "#1565C0", "#2E7D32", "#C2410C", "#6A1B9A", "#00798C", "#AD1457"]
BALLS = ["#FF3D7F", "#2196F3", "#FFC107", "#43C463", "#FF7A2F", "#9C5BFF", "#00BCD4"]
STYLE = dict(tabs=dict(x=22, y=73, w=160, h=36, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#2B1055", TEAL="#D81B60", ACCENT="#1565C0", INK="#24163F", MUTED="#6E6388", BG="#F3F0FF", CARD="#FFFFFF", EDGE="#DCD3F7",
             nav_text="#FFFFFF", nav_active_text="#2B1055", radius=16, border=1, dark=False, title_card=False, top_slicers=False, callout="TEAL", heat=("#E3F6FF", "#FFF0A3", "#FF9EBB"), heat_text="ink", donut_bottom=True,
             series=["#FF3D7F", "#2196F3", "#F5B400", "#35B457", "#FF7A2F", "#9C5BFF", "#00B3CC", "#8D7BA8"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#2B1055", "#6A2C9C")
    rnd = random.Random(12)
    for _ in range(90):                                                      # confetti
        x, y, c = rnd.uniform(0, W), rnd.uniform(2, 116), rnd.choice(BALLS)
        d.rectangle((x * S, y * S, (x + 4) * S, (y + 2.4) * S), fill=c)
    box(d, 14, 12, 690, 46, "#34145F", 12)
    f = font("arialbd.ttf", 15)
    for i, (x, y, r) in enumerate(((742, 34, 23), (791, 26, 20), (836, 40, 22), (884, 26, 21), (931, 41, 20), (977, 27, 23), (1026, 40, 21), (1073, 26, 20), (1119, 40, 22), (1167, 27, 21), (1214, 40, 21), (1257, 25, 19))):
        oval(d, x + 2, y + 3, r, "#1C0A3A")
        oval(d, x, y, r, BALLS[i % 7])
        oval(d, x - r * 0.35, y - r * 0.5, r * 0.22, "#FFFFFF")
        oval(d, x, y, r * 0.58, "#FFFFFF")
        write(d, x, y, f"{(i * 17 + 7) % 69 + 1}", f, "#24163F", "mm")
    write(d, 28, 35, title, fit(d, title, "seguisb.ttf,segoeuib.ttf,arialbd.ttf", 27, 660), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        box(d, x + 1, y + 3, w, h, "#1C0A3A", 18)
        box(d, x, y, w, h, "#FFD84D" if on else C[i % 7], 18, "#FFFFFF", 2 if on else 1.2)
        box(d, x + 16, y + 3.5, w - 32, 4, "#FFF0B0" if on else "#FFFFFF", 2) if on else None
    box(d, 0, 118, W, H, st["BG"])
