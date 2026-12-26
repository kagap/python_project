"""Paintings of De Stijl: thick black lines and rectangles in red, blue, yellow and white; every page is another painting, seven small rectangles of it are the names of the pages."""
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, tabs, write

RED, BLUE, YELLOW, BLACK, WHITE, GREY = "#D7261E", "#1B4B9B", "#F7C600", "#111111", "#F7F4EA", "#D9D6CC"
F = "ariblk.ttf"
STYLE = dict(tab_boxes=[[1172, 0, 108, 92], [1172, 104, 108, 48], [1172, 250, 108, 70], [1172, 430, 108, 48], [0, 672, 120, 48], [560, 672, 130, 48], [1172, 640, 108, 80]], tab_size=11, body=[24, 108, 1112, 540], font="Arial", NAVY=BLACK, TEAL=BLUE, ACCENT=RED, INK=BLACK,
             MUTED="#3A3A3A", BG=WHITE, CARD="#FFFFFF", EDGE=WHITE, nav_text=BLACK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True, heat=("#FFFFFF", "#F9D74A", "#E2574E"), heat_text="ink", donut_bottom=True,
             series=[RED, BLUE, "#C08A00", BLACK, "#8E1B16", "#3E78CF", "#5A5A5A", "#A36F00", "#0F2F66", "#E2574E"])
# the rectangles between the names of the pages: right edge (y 164, 332, 490), bottom edge (x 132, 702)
EDGE = dict(total=(YELLOW, WHITE, WHITE, WHITE, BLUE), causes=(WHITE, RED, YELLOW, WHITE, WHITE), seasons=(WHITE, BLUE, WHITE, WHITE, YELLOW), length=(BLUE, WHITE, RED, RED, WHITE), map=(RED, WHITE, YELLOW, WHITE, BLUE), details=(WHITE, YELLOW, WHITE, WHITE, WHITE), about=(WHITE, WHITE, BLUE, WHITE, WHITE))
PAINT = dict(
    total=[(0, 0, 748, 430, RED), (0, 442, 748, 218, WHITE), (760, 0, 400, 200, BLUE), (760, 212, 400, 88, WHITE), (760, 312, 400, 348, YELLOW)],
    causes=[(0, 0, 200, 500, WHITE), (0, 512, 90, 148, YELLOW), (102, 512, 98, 148, BLUE), (212, 0, 948, 660, BLACK)],
    seasons=[(0, 0, 860, 660, WHITE), (872, 0, 288, 196, YELLOW), (872, 208, 130, 90, WHITE), (1014, 208, 146, 90, BLUE), (872, 310, 288, 350, RED)],
    length=[(0, 0, 420, 660, YELLOW), (432, 0, 728, 480, WHITE), (432, 492, 350, 168, BLUE), (794, 492, 366, 168, RED)],
    map=[(0, 0, 408, 200, WHITE), (0, 212, 408, 268, RED), (0, 492, 250, 168, YELLOW), (262, 492, 146, 78, WHITE), (262, 582, 146, 78, BLUE), (420, 0, 740, 660, BLACK)],
    details=[(0, 0, 420, 84, BLUE), (432, 0, 560, 84, WHITE), (1004, 0, 156, 84, RED), (0, 96, 1160, 564, WHITE)],
    about=[(0, 0, 250, 84, WHITE), (262, 0, 420, 84, YELLOW), (694, 0, 466, 84, RED), (0, 96, 1160, 564, WHITE)])


def turned(im, x, y, text, fnt, fill):
    """Text turned a quarter to the left round its own centre (x, y)."""
    l, t, r, b = fnt.getbbox(text)
    m = Image.new("L", (r - l + 20, b - t + 20), 0)
    ImageDraw.Draw(m).text((10 - l, 10 - t), text, font=fnt, fill=255)
    m = m.transpose(Image.ROTATE_90)
    im.paste(Image.new("RGB", m.size, fill), (round(x * S - m.width / 2), round(y * S - m.height / 2)), m)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, BLACK)
    for x, y, w, h, c in PAINT[active]:
        box(d, x, y, w, h, c)
    e = EDGE[active]
    for (x, y, w, h), c in zip(((1172, 164, 108, 74), (1172, 332, 108, 86), (1172, 490, 108, 138), (132, 672, 416, 48), (702, 672, 458, 48)), e):
        box(d, x, y, w, h, c)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        box(d, x, y, w, h, RED if keys[i] == active else WHITE)
    if active == "total":
        write(d, 34, 74, "TROUBLE ON THE LINE", fit(d, "TROUBLE ON THE LINE", F, 44, 680), WHITE)
        write(d, 146, 696, "Black columns: disruptions by year", font("arialbd.ttf", 14), BLACK)
        write(d, 784, 256, "Why?", font(F, 40), BLACK)
    elif active == "causes":
        turned(im, 78, 250, "WHY THE", font(F, 72), BLACK)
        turned(im, 152, 250, "TRAIN IS LATE", font(F, 46), RED)
        write(d, 146, 696, "The ten most common causes, 2011 to 2025", font("arialbd.ttf", 14), BLACK)
    elif active == "seasons":
        write(d, 18, 46, "WINTER BREAKS POINTS, SUMMER BREAKS SIGNALS", fit(d, "WINTER BREAKS POINTS, SUMMER BREAKS SIGNALS", F, 40, 820), BLACK)
        write(d, 20, 84, "Each month against the average month of the same cause: 200% is twice as many", font("arialbd.ttf", 14), BLACK)
        write(d, 20, 620, "Points: worst in February.  Signals: worst in June.  Power failures: worst in October.", font("arialbd.ttf", 16), BLACK)
        for i, t in enumerate(("Leaves", "on the", "rails")):
            write(d, 890, 42 + i * 54, t, font(F, 44), BLACK)
    elif active == "length":
        write(d, 24, 60, "HOW", font(F, 62), BLACK)
        write(d, 24, 132, "LONG?", font(F, 62), RED)
        write(d, 452, 30, "Median length in minutes: half last longer, half are shorter", font("arialbd.ttf", 15), BLACK)
    elif active == "map":
        write(d, 20, 58, "ROTTERDAM", fit(d, "ROTTERDAM", F, 60, 370), BLACK)
        write(d, 20, 128, "COMES FIRST", fit(d, "COMES FIRST", F, 60, 370), BLUE)
        for i, t in enumerate(("Each dot is a station.", "Its colour shows how", "many disruptions hit", "the stretch of line", "that it lies on.")):
            write(d, 16, 516 + i * 29, t, font("arialbd.ttf", 17), BLACK)
    elif active == "details":
        write(d, 22, 42, "DETAILS", font(F, 40), WHITE)
        write(d, 454, 42, "One row, one disruption or one station", font("arialbd.ttf", 18), BLACK)
    else:
        write(d, 22, 42, "ABOUT", font(F, 40), BLACK)
