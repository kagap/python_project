"""A railway poster of the 1930s: flat red, blue and cream, one huge shape a page that runs off the edge (tunnel, clock, sun, escalator, train), capitals in Gill Sans; the pages are stops on one red line down the right side.
The real sign of the Underground is a trade mark, so no ring with a bar across it is drawn anywhere."""
import math

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

RED, BLUE, CREAM, INK, GOLD, SKY = "#D62B1F", "#17357E", "#F4EAD2", "#14203F", "#F0B323", "#9CC4DE"
GILL, HEAVY = "GILB____.TTF,trebucbd.ttf", "GILSANUB.TTF,GILB____.TTF"
STYLE = dict(tab_boxes=[[1140, 44 + i * 58, 132, 28] for i in range(7)], tab_size=11, body=[40, 150, 1040, 530], font="Trebuchet MS", NAVY=BLUE, TEAL=BLUE, ACCENT=RED, INK=INK, MUTED="#46506B", BG=CREAM, CARD="#FBF5E6", EDGE=CREAM,
             nav_text=INK, nav_active_text=RED, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FBF5E6", "#F0B323", "#D62B1F"), heat_text="ink", donut_bottom=True, series=[BLUE, GOLD, RED, "#2E8B57", "#7A4E9E", "#0F8FA8", "#B5651D", "#6B7280"])


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def front(d, cx, cy, k):
    """The round nose of a deep-level train."""
    oval(d, cx, cy, 150 * k, RED)
    d.chord([(cx - 150 * k) * S, (cy - 150 * k) * S, (cx + 150 * k) * S, (cy + 150 * k) * S], 38, 142, fill=INK)
    for x, w in ((-104, 62), (-32, 64), (42, 62)):
        box(d, cx + x * k, cy - 66 * k, w * k, 78 * k, SKY, r=10 * k)
        poly(d, [(cx + (x + 10) * k, cy + 8 * k), (cx + (x + 34) * k, cy - 62 * k), (cx + (x + 48) * k, cy - 62 * k), (cx + (x + 24) * k, cy + 8 * k)], "#D3E6F0")
    box(d, cx - 46 * k, cy - 112 * k, 92 * k, 28 * k, CREAM, r=4 * k)
    for x in (-84, 84):
        oval(d, cx + x * k, cy + 52 * k, 19 * k, CREAM)
        oval(d, cx + x * k, cy + 52 * k, 12 * k, GOLD)


def side(d, x, y, n):
    """Carriages from the side, running off the left edge."""
    for i in range(n):
        a = x + i * 300
        box(d, a, y, 292, 92, RED, r=12)
        box(d, a, y + 60, 292, 32, BLUE, r=6)
        for j in range(3):
            box(d, a + 20 + j * 92, y + 16, 44, 34, CREAM, r=5)
        for j in range(2):
            box(d, a + 72 + j * 92, y + 12, 32, 74, "#B32117", r=3)
            box(d, a + 77 + j * 92, y + 18, 22, 30, CREAM, r=3)
        for q in (46, 84, 208, 246):
            oval(d, a + q, y + 97, 11, INK)
        box(d, a + 290, y + 40, 12, 30, INK)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, CREAM)
    if active == "overview":
        for r, c in ((330, BLUE), (286, CREAM), (262, GOLD), (232, INK)):
            oval(d, 120, 480, r, c)
        front(d, 120, 480, 1.36)
        write(d, 36, 84, "1.59 BILLION", font(HEAVY, 100), RED)
        write(d, 486, 172, "RIDES ON THE UNDERGROUND IN 2025", fit(d, "RIDES ON THE UNDERGROUND IN 2025", GILL, 34, 600), BLUE)
    elif active == "clock":
        box(d, 0, 0, 1106, H, BLUE)
        cx, cy, r = 812, 96, 262
        oval(d, cx, cy, r, CREAM)
        for i in range(60):
            a = math.radians(i * 6)
            q = r - (44 if i % 5 == 0 else 24)
            d.line([((cx + (r - 14) * math.sin(a)) * S, (cy - (r - 14) * math.cos(a)) * S), ((cx + q * math.sin(a)) * S, (cy - q * math.cos(a)) * S)], fill=INK, width=(9 if i % 5 == 0 else 3) * S)
        for deg, ln, w, c in ((165, 140, 17, INK), (180, 205, 11, RED)):
            a = math.radians(deg)
            u, v = math.sin(a), -math.cos(a)
            poly(d, [(cx - 30 * u - w * v, cy - 30 * v + w * u), (cx + ln * u - w * v / 3, cy + ln * v + w * u / 3), (cx + ln * u + w * v / 3, cy + ln * v - w * u / 3), (cx - 30 * u + w * v, cy - 30 * v - w * u)], c)
        oval(d, cx, cy, 16, RED)
        write(d, 40, 74, "HALF PAST", font(HEAVY, 70), CREAM)
        write(d, 40, 152, "FIVE", font(HEAVY, 88), GOLD)
    elif active == "homes":
        oval(d, 1010, 720, 400, "#F3D68E")
        box(d, 1106, 0, 174, H, CREAM)
        write(d, 1080, 548, "SLEEP HERE,", font(HEAVY, 42), BLUE, "rm")
        write(d, 1080, 602, "WORK THERE", font(HEAVY, 42), RED, "rm")
    elif active == "stations":
        box(d, 0, 0, 1106, H, RED)
        poly(d, [(0, 560), (0, 720), (470, 720)], BLUE)
        poly(d, [(0, 470), (0, 560), (470, 720), (560, 720), (560, 716)], INK)
        for i in range(13):                                   # the steps of the escalator
            a = 8 + i * 42
            y = 476 + (a + 20) * 0.44
            box(d, a, y, 43, 7, CREAM)
            box(d, a + 37, y, 6, 24, GOLD)
        write(d, 40, 62, "A DAY HERE,", font(HEAVY, 46), CREAM)
        write(d, 40, 254, "A YEAR THERE", font(HEAVY, 46), GOLD)
    elif active == "squeeze":
        box(d, 0, 0, 1106, 122, GOLD)
        write(d, 40, 62, "635 PEOPLE PER TRAIN", fit(d, "635 PEOPLE PER TRAIN", HEAVY, 64, 1030), INK)
        box(d, 0, 700, W, 20, INK)
        side(d, -120, 592, 4)
    else:
        box(d, 0, 0, 1106, 122, BLUE)
        box(d, 1106, 0, 174, H, CREAM)
        write(d, 40, 62, title.upper(), fit(d, title.upper(), HEAVY, 40, 1030), CREAM)
        oval(d, 1280, 730, 170, GOLD if active == "details" else BLUE)
        box(d, 0, 700, W, 20, RED)
    # the line of the pages: down the right side, then away to the right
    d.line([(1122 * S, 0), (1122 * S, 466 * S)], fill=RED, width=10 * S)
    d.arc([1117 * S, 414 * S, 1217 * S, 514 * S], 90, 180, fill=RED, width=10 * S)
    box(d, 1166, 504, 114, 10, RED)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        c = y + h / 2
        if keys[i] == active:
            oval(d, 1122, c, 14, INK)
            oval(d, 1122, c, 9, CREAM)
        else:
            box(d, 1122, c - 5, 18, 10, RED)
