"""A long red suspension bridge in the morning fog: the pages are boards that hang on its cables (bridges of the USA)."""
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, tabs, write

RED, DARK, INK = "#D2452D", "#8F2818", "#2B2A3D"
COL = ["#1C7C8C", "#7A4FA3", "#D98A00", "#2E8B57", "#C2417C", "#3566B0", "#5F6B7A"]
STYLE = dict(tabs=dict(x=24, y=70, w=158, h=32, dx=177, dy=0), top=130, font="Segoe UI", NAVY=INK, TEAL="#1C7C8C", ACCENT="#C63C25", INK=INK, MUTED="#66657C", BG="#ECEAF1", CARD="#FFFFFF", EDGE="#D3CFDF", nav_text="#FFFFFF", nav_active_text="#A02E1B",
             radius=10, border=1, dark=False, title_card=False, top_slicers=False, callout="ACCENT", heat=("#FFFFFF", "#FFD9A0", "#EE8A6A"), heat_text="ink", donut_bottom=True,
             series=["#1C7C8C", "#E2A21B", "#C63C25", "#7A4FA3", "#2E9B62", "#3566B0", "#E07BA8", "#8A6B4F", "#5F6B7A", "#9CBF3B"])
A, B = 545, 1259                                                                              # the towers


def cable(x):
    if x <= A:
        return 60 - 54 * (x / A) ** 5
    t = (x - (A + B) / 2) / ((B - A) / 2)
    return 58 - 52 * t * t if x <= B else 6 + (x - B) * 0.6


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#A9B7DA", "#FCDCC4")
    oval(d, 905, 30, 19, "#FFF4DC")
    for x, w, h, c in ((600, 420, 34, "#B9A9CB"), (860, 460, 44, "#A897BF"), (-120, 380, 24, "#C3B3D0")):          # far hills
        d.pieslice((x * S, (112 - h) * S, (x + w) * S, (112 + h) * S), 180, 360, fill=c)
    fog = Image.new("L", im.size, 0)
    f = ImageDraw.Draw(fog)
    for x, y, w, h, a in ((520, 34, 300, 12, 170), (780, 48, 420, 14, 190), (1050, 24, 260, 10, 150), (0, 84, 620, 20, 200), (560, 86, 760, 24, 215)):
        f.ellipse((x * S, y * S, (x + w) * S, (y + h) * S), fill=a)
    im.paste(Image.new("RGB", im.size, "#FFF9F2"), (0, 0), fog.filter(ImageFilter.GaussianBlur(9 * S)))
    for x in (A, B):                                                                          # towers with three cross beams
        for q in (-8, 4):
            box(d, x + q, 2, 4.5, 116, RED)
            box(d, x + q + 3.3, 2, 1.2, 116, DARK)
        for y in (4, 26, 50, 90):
            box(d, x - 8, y, 16.5, 5, RED)
            box(d, x - 8, y + 4, 16.5, 1, DARK)
        box(d, x - 10, 0.5, 20.5, 3, DARK)
    for x in range(8, W, 14):                                                                 # hangers
        if abs(x - A) > 9 and abs(x - B) > 9:
            d.line((x * S, cable(x) * S, x * S, 108 * S), fill="#DB7E6B", width=S)
    d.line([(x * S, cable(x) * S) for x in range(0, W + 1, 3)], fill=RED, width=round(3.2 * S), joint="curve")
    box(d, 0, 107, W, 9, RED)                                                                 # the deck
    box(d, 0, 115, W, 2.5, DARK)
    for x in range(0, W, 18):
        d.line((x * S, 115 * S, (x + 9) * S, 108.5 * S, (x + 18) * S, 115 * S), fill="#F4B4A5", width=S)
    for x, c in ((197, "#3566B0"), (374, "#FFC83D"), (728, "#2E9B62"), (905, "#7A4FA3"), (1082, "#FFFFFF")):         # cars in the gaps
        box(d, x - 7, 102.5, 14, 4, c, 1.5)
        box(d, x - 4, 99.5, 8, 4, c, 1.5)
        for q in (-4, 4):
            oval(d, x + q, 106.5, 1.6, INK)
    write(d, 24, 27, title, fit(d, title, "segoeuib.ttf,tahomabd.ttf", 27, 415), INK)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        for q in (x + 20, x + w - 20):                                                        # clamps on the cable
            d.line((q * S, cable(q) * S, q * S, (y + 2) * S), fill=INK, width=round(1.8 * S))
            oval(d, q, cable(q), 3, INK)
        box(d, x + 1.5, y + 2.5, w, h, "#9A8FA8", 7)
        box(d, x, y, w, h, "#FFFFFF" if on else COL[i], 7, RED if on else "#FFFFFF", 2.4 if on else 1.4)
    box(d, 0, 118, W, H, st["BG"])
