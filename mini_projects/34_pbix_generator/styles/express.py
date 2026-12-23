"""A platform of white tiles: the black sign with the white line, a mosaic band in the colours of the lines and a train of coloured cars that are the pages (subway)."""
from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

COL = ["#EE352E", "#FF6319", "#FCCC0A", "#00933C", "#0039A6", "#B933AD", "#4D4F53"]
STYLE = dict(tabs=dict(x=26, y=68, w=158, h=40, dx=177, dy=0), top=130, font="Arial", NAVY="#1A1A1A", TEAL="#0039A6", ACCENT="#EE352E", INK="#1A1A1A", MUTED="#63666A", BG="#EDEFF0", CARD="#FFFFFF",
             EDGE="#CDD1D4", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#1A1A1A", "#1A1A1A", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"], nav_active_text="#1A1A1A", radius=4, border=1, dark=False, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#FFF9DC", "#FCCC0A", "#FF8A4C"), heat_text="ink", donut_bottom=True, series=["#0039A6", "#EE352E", "#FCCC0A", "#00933C", "#FF6319", "#B933AD", "#6CBE45", "#996633"])


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, 122, "#F4F5F2")
    for j in range(5):                                                                        # tiles
        for i in range(-1, 34):
            box(d, i * 40 + (j % 2) * 20, 52 + j * 13, 38.5, 11.6, "#FFFFFF" if (i + j) % 5 else "#E6EAEB", 1.5)
    box(d, 0, 0, W, 52, "#1A1A1A")
    box(d, 0, 6, W, 2.2, "#FFFFFF")
    write(d, 24, 31, title, fit(d, title, "arialbd.ttf", 26, 900), "#FFFFFF")
    for i, (t, c) in enumerate(zip("1F N4A7L".replace(" ", ""), ("#EE352E", "#FF6319", "#FCCC0A", "#00933C", "#0039A6", "#B933AD", "#A7A9AC"))):      # the bullets
        x = 1010 + i * 38
        oval(d, x, 31, 14.5, c)
        write(d, x, 31, t, font("arialbd.ttf", 19), "#1A1A1A" if t == "N" else "#FFFFFF", "mm")
    ts = tabs(st, len(keys))
    box(d, 0, 112, W, 3, "#7B7F83")
    for (x, y, w, h), k, c in zip(ts, keys, COL):
        on = k == active
        if k != keys[-1]:
            box(d, x + w, y + h - 14, 20, 5, "#4D4F53")
        for q in (x + 22, x + 34, x + w - 34, x + w - 22):
            oval(d, q, y + h + 1.5, 4.5, "#33363A")
        box(d, x, y, w, h, "#FFFFFF" if on else c, 6, "#1A1A1A", 1.6)
        if on:
            box(d, x + 3, y + 3, w - 6, 5, c, 2)
            box(d, x + 3, y + h - 8, w - 6, 5, c, 2)
        for q in (x + 8, x + w - 20):
            box(d, q, y + 12, 12, 13, "#CFEAF7", 2, "#1A1A1A", 1)
    box(d, 0, 118, W, H, st["BG"])
