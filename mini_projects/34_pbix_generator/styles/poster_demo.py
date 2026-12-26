"""An art poster: one coloured field for each page, a giant word, no header, no tiles, no cards; the pages are a column of small words at the right edge."""
from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

INK = "#14213D"
FIELD = dict(overview="#F6C445", recycling="#F2EFE6", details="#F2EFE6", about="#F2EFE6")
STYLE = dict(tab_boxes=[[1150, 40 + i * 30, 112, 26] for i in range(4)], tab_size=11, body=[40, 130, 1080, 560], font="Bahnschrift", NAVY=INK, TEAL="#1F7A8C", ACCENT="#E4572E", INK=INK, MUTED="#4F5870", BG="#F2EFE6", CARD="#FFFFFF", EDGE="#F2EFE6",
             nav_text=INK, nav_active_text="#E4572E", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#FFE1A0", "#E4572E"), heat_text="ink", donut_bottom=True, series=["#E4572E", "#1F7A8C", "#F6C445", "#14213D", "#7FB069", "#B56576", "#6D597A", "#355070"])


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, FIELD.get(active, "#F2EFE6"))
    if active == "overview":
        oval(d, 250, 420, 330, "#E4572E")
        write(d, 40, 60, title, fit(d, title, "bahnschrift.ttf", 40, 1000), INK)
    elif active == "recycling":
        box(d, 0, 0, 380, H, "#1F7A8C")
        write(d, 40, 66, "Who", font("bahnschrift.ttf", 60), "#FFFFFF")
        write(d, 40, 126, "learned?", font("bahnschrift.ttf", 60), "#F6C445")
    else:
        write(d, 40, 66, title, fit(d, title, "bahnschrift.ttf", 40, 1000), INK)
    x, y, w, h = tabs(st, len(keys))[keys.index(active)]
    oval(d, x - 6, y + h / 2 + 1, 5, "#E4572E")
