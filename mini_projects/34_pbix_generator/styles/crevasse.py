"""A glacier cut open: layered blue ice under sharp peaks, a rope team on the ridge, and the pages are blocks of ice between the crevasses (glaciers)."""
from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

DEEP = "#0B2545"
COL = ["#E5383B", "#2F6FE0", "#FF8C2B", "#8E44C9", "#35B7A6", "#D6409F", "#F7C531"]
STYLE = dict(tabs=dict(x=26, y=72, w=164, h=36, dx=176, dy=0), top=130, font="Segoe UI", NAVY=DEEP, TEAL="#2F6FE0", ACCENT="#C2255C", INK="#10294A", MUTED="#51688A", BG="#E4F1F8", CARD="#FFFFFF", EDGE="#A9CFE4", nav_text="#10294A", nav_active_text="#FFFFFF", radius=6, border=1, dark=False,
             title_card=False, top_slicers=False, callout="ACCENT", heat=("#F0525A", "#FFE08A", "#6DB7F2"), heat_text="ink", donut_bottom=True, series=["#2F6FE0", "#35B7A6", "#D6409F", "#8D6E63", "#FF8C2B", "#8E44C9", "#A1887F", "#F7C531", "#2E9E4F", "#17A8D8", "#00897B", "#E5383B"])


def climber(d, x, y, c):
    d.line(((x - 3) * S, (y + 9) * S, x * S, (y + 3) * S, (x + 3) * S, (y + 9) * S), fill=DEEP, width=2 * S)
    box(d, x - 2.5, y - 4, 5, 8, c, 1.5)
    oval(d, x, y - 7, 2.6, "#FFD9B8")
    box(d, x - 3, y - 10.5, 6, 3, c, 1.4)
    d.line(((x + 2) * S, (y - 2) * S, (x + 7) * S, (y + 8) * S), fill="#6B4A2B", width=S)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 62, "#3D7CC9", "#F7D9E3")                                         # a pink morning
    oval(d, 1178, 24, 12, "#FFF1B8")
    for x, h, w in ((560, 34, 120), (690, 46, 150), (850, 30, 110), (960, 50, 160), (1110, 38, 130), (1230, 48, 140)):          # peaks with a lit side
        poly(d, ((x - w / 2, 62), (x, 58 - h), (x + w / 2, 62)), "#6F9CCB")
        poly(d, ((x, 58 - h), (x + w / 2, 62), (x + w * 0.08, 62), (x - w * 0.05, 58 - h * 0.45)), "#F6FBFF")
    top = [(0, 58), (150, 56), (300, 61), (470, 57), (620, 63), (800, 55), (980, 62), (1130, 56), (W, 60)]
    poly(d, [*top, (W, 122), (0, 122)], "#D5EFFA")
    for k, c in enumerate(("#B5E0F3", "#8CCBEA", "#5FAEDC", "#3A8AC6")):                    # the layers of old ice
        poly(d, [*((x, y + 14 + k * 13) for x, y in top), (W, 122), (0, 122)], c)
    for i in range(8):                                                                      # crevasses
        x = 14 + i * 176
        poly(d, ((x - 6, 58), (x + 9, 58), (x + 4, 84), (x + 7, 100), (x, 122), (x - 3, 98), (x + 1, 80)), DEEP)
        poly(d, ((x + 9, 58), (x + 12, 58), (x + 7, 84), (x + 10, 100), (x, 122), (x + 7, 100), (x + 4, 84)), "#F6FBFF")
    pos = [(1015, 50), (1050, 48), (1085, 46)]
    d.line([(x * S, (y - 1) * S) for x, y in pos], fill="#FFD43B", width=round(1.4 * S))
    for (x, y), c in zip(pos, ("#E5383B", "#FF8C2B", "#8E44C9")):
        climber(d, x, y, c)
    write(d, 24, 28, title, fit(d, title, "segoeuib.ttf,trebucbd.ttf", 27, 505), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i % 7]
        p = ((x + 7, y), (x + w - 12, y - 3), (x + w - 2, y + 8), (x + w - 5, y + h - 5), (x + w - 18, y + h + 2), (x + 10, y + h), (x, y + h - 11), (x + 2, y + 9))
        poly(d, [(a + 2, b + 3) for a, b in p], "#1D5F96")
        poly(d, p, c if on else "#F6FBFF")
        poly(d, ((x + 7, y), (x + w - 12, y - 3), (x + w - 24, y + 5), (x + 16, y + 6)), "#FFFFFF" if not on else c)
        if not on:
            poly(d, ((x + 10, y + h), (x, y + h - 11), (x + 2, y + 9), (x + 9, y + h - 13)), c)
            poly(d, ((x + w - 2, y + 8), (x + w - 5, y + h - 5), (x + w - 18, y + h + 2), (x + w - 9, y + h - 10)), "#B5E0F3")
    box(d, 0, 118, W, H, st["BG"])
