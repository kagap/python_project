"""Signal flags of the sea: every page is one huge flat flag (P, K, T, L, D, J, H) cropped by the edge of the page, the charts sit in its fields; the names of the pages are the same flags, small, hoisted on a mast at the left, and a tiny ferry sails over the pages."""
from pbiart_scenes import H, S, W, box, fit, font, tabs, write

BLUE, YELLOW, RED, WHITE, BLACK, NAVY = "#0A3FA8", "#FFCB05", "#DC1F2E", "#FFFFFF", "#0B0B0F", "#071A3D"
F, FM = "FRAHV.TTF", "framd.ttf"
X0 = 132
STYLE = dict(tab_boxes=[[18, 22 + i * 99, 100, 62] for i in range(7)], tab_size=11, body=[160, 116, 984, 488], font="Franklin Gothic Medium", NAVY=NAVY, TEAL=BLUE, ACCENT=RED, INK=BLACK, MUTED="#2B2F3A", BG=WHITE, CARD=WHITE, EDGE=WHITE,
             nav_text=NAVY, nav_active_text=WHITE, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True, heat=("#FFFFFF", "#FFE27A", "#F2A900"), heat_text="ink", donut_bottom=True,
             series=[BLUE, RED, "#E0A800", "#0E8A4F", "#F26B1D", "#5B2C9E", "#00A0B0", BLACK])


def flag(d, k, x, y, w, h):
    """One signal flag in the box; the big ones of the pages have their crosses and stripes moved to make room."""
    b = lambda fx, fy, fw, fh, c: box(d, x + w * fx, y + h * fy, w * fw, h * fh, c)
    if k == "harbour":
        b(0, 0, 1, 1, BLUE); b(.26, .14, .48, .72, WHITE)
    elif k == "summer":
        b(0, 0, .5, 1, YELLOW); b(.5, 0, .5, 1, BLUE)
    elif k == "routes":
        b(0, 0, .34, 1, RED); b(.33, 0, .34, 1, WHITE); b(.67, 0, .33, 1, BLUE)
    elif k == "landings":
        b(0, 0, 1, 1, BLACK); b(0, 0, .5, .5, YELLOW); b(.5, .5, .5, .5, YELLOW)
    elif k == "clock":
        b(0, 0, 1, 1, YELLOW); b(0, .25, 1, .5, BLUE)
    elif k == "details":
        b(0, 0, 1, 1, BLUE); b(0, .3, 1, .4, WHITE)
    else:
        b(0, 0, .5, 1, WHITE); b(.5, 0, .5, 1, RED)


def ferry(d, x, y, hull, cabin, glass):
    """A small two-deck ferry, bow to the right, 112 wide; y = the water line."""
    p = lambda q, c: d.polygon([((x + a) * S, (y + b) * S) for a, b in q], fill=c)
    p([(0, -14), (112, -14), (96, 0), (8, 0)], hull)
    box(d, x + 8, y - 28, 78, 13, cabin); box(d, x + 20, y - 40, 50, 11, cabin); box(d, x + 56, y - 50, 14, 10, cabin)
    for i in range(7):
        box(d, x + 13 + i * 10, y - 25, 6, 6, glass)
    for i in range(4):
        box(d, x + 25 + i * 10, y - 37, 6, 5, glass)
    d.line(((x + 28) * S, (y - 40) * S, (x + 28) * S, (y - 58) * S), fill=cabin, width=2 * S)
    p([(28, -58), (42, -54), (28, -50)], RED if hull != RED else YELLOW)


def big(d, x, y, lines, size, step, fill, w=2000):
    for i, t in enumerate(lines):
        write(d, x, y + i * step, t, fit(d, t, F, size, w), fill, "ls")


def scene(im, d, st, keys, active, title, data):
    n = FM
    if active == "harbour":                                         # P, the Blue Peter
        box(d, 0, 0, W, H, BLUE); box(d, 474, 44, 762, 604, WHITE)
        big(d, 160, 150, ["ALL"], 128, 0, YELLOW); big(d, 160, 232, ["ABOARD"], 74, 0, WHITE, 296)
        write(d, 1236, 684, "Flag P, the Blue Peter: everybody on board, the ship is about to sail", font(n, 16), WHITE, "rm")
        ferry(d, 170, 690, WHITE, YELLOW, BLUE)
    elif active == "summer":                                        # K
        box(d, 0, 0, 636, H, YELLOW); box(d, 636, 0, W, H, BLUE)
        big(d, 160, 128, ["SUMMER"], 104, 0, BLACK, 452)
        big(d, 160, 434, ["WINTER"], 62, 0, BLUE, 452)
        ferry(d, 330, 692, RED, WHITE, BLACK)
    elif active == "routes":                                        # T
        box(d, 0, 0, 440, H, RED); box(d, 440, 0, 450, H, WHITE); box(d, 890, 0, W, H, BLUE)
        big(d, 160, 108, ["ONE", "LINE"], 100, 92, WHITE)
        big(d, 160, 268, ["CARRIES"], 62, 0, YELLOW, 256)
        big(d, 462, 62, ["ten routes"], 44, 0, RED)
        big(d, 912, 62, ["at weekends"], 40, 0, YELLOW, 340)
        ferry(d, 500, 692, BLUE, YELLOW, WHITE)
    elif active == "landings":                                      # L
        box(d, 0, 0, W, H, BLACK); box(d, 0, 0, 474, 560, YELLOW); box(d, 474, 560, W, H, YELLOW)
        big(d, 160, 104, ["WHO"], 92, 0, BLACK); big(d, 160, 178, ["LIVES HERE?"], 60, 0, BLACK, 290)
        ferry(d, 300, 680, YELLOW, WHITE, BLACK)
    elif active == "clock":                                         # D
        box(d, 0, 0, W, H, YELLOW); box(d, 0, 118, W, 390, BLUE)
        big(d, 160, 88, ["HOME AT FIVE, FUN AT FOUR"], 74, 0, BLACK, 1090)
        ferry(d, 900, 692, BLUE, WHITE, BLACK)
    elif active == "details":                                       # J
        box(d, 0, 0, W, H, BLUE); box(d, 0, 100, W, 520, WHITE)
        big(d, 160, 74, ["DETAILS"], 60, 0, WHITE); write(d, 1248, 56, "one row: a day, an hour or a landing", font(n, 18), YELLOW, "rm")
        ferry(d, 1020, 692, YELLOW, WHITE, BLUE)
    else:                                                           # H
        box(d, 0, 0, W, H, WHITE); box(d, 1160, 0, W, H, RED)
        big(d, 160, 84, ["ABOUT THE FERRY"], 60, 0, BLACK)
        ferry(d, 1164, 692, BLUE, WHITE, RED)
    # the mast with the small flags
    box(d, 0, 0, X0, H, NAVY); box(d, 7, 0, 7, H, "#C9A56B"); box(d, 7, 0, 2, H, "#E6CC98")
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on = keys[i] == active
        d.line((14 * S, (y - 12) * S, 18 * S, y * S), fill="#E6CC98", width=2 * S)
        flag(d, keys[i], x, y, w + (26 if on else 0), h)
        box(d, x, y + h / 2 - 11, w + (26 if on else 0), 22, RED if on else WHITE)
