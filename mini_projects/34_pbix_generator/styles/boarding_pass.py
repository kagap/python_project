"""Boarding passes and luggage labels: every page is one huge ticket, a torn-off stub at the right edge holds the page names, the numbers are printed where the seat and the gate would be."""
import random

from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

NAVY, RED, CREAM, GREEN = "#14213D", "#D9402B", "#FBF4E2", "#12806A"
OCR, MONO = "OCRAEXT.TTF,consolab.ttf", "consolab.ttf,courbd.ttf"
CUT = 1116                                # the perforation
STYLE = dict(tab_boxes=[[1132, 118 + i * 48, 122, 36] for i in range(7)], tab_size=11, body=[56, 118, 1036, 552], font="Consolas", NAVY=NAVY, TEAL=GREEN, ACCENT=RED, INK=NAVY, MUTED="#4F5870", BG=CREAM, CARD="#FFFFFF", EDGE=CREAM,
             nav_text=NAVY, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFF3F7", "#FF9CC0", "#E0246E"), heat_text="ink", donut_bottom=True, series=[GREEN, RED, "#5B6785", "#F2A900", "#2F6FB5", "#8A4F9E", "#C2577A", "#3E8E9E"])
DESK = dict(ist="#D9402B", map="#14213D", krk="#14213D", reu="#3B0A26", nil="#FFC845", details="#2F6FB5", about="#12806A")
PAPER = dict(ist=CREAM, map="#A9D6EF", krk="#FFD04A", reu="#FFF3F7", nil="#14213D", details=CREAM, about=CREAM)


def bars(d, x, y, w, h, ink, seed, upright=True):
    """A barcode; upright = the bars stand, otherwise they lie."""
    r, p = random.Random(seed), 0
    end = w if upright else h
    while p < end:
        t = r.choice((1.5, 1.5, 3, 4.5))
        if p + t <= end:
            box(d, *((x + p, y, t, h) if upright else (x, y + p, w, t)), ink)
        p += t + r.choice((1.5, 3, 3, 4.5))


def dashes(d, x0, x1, y, ink):
    for x in range(int(x0), int(x1), 9):
        box(d, x, y, 5, 1.6, ink)


def turned(im, x, y, text, fnt, fill, angle):
    """Text turned round its own centre (x, y)."""
    l, t, r, b = fnt.getbbox(text)
    m = Image.new("L", (r - l + 40, b - t + 40), 0)
    ImageDraw.Draw(m).text((20 - l, 20 - t), text, font=fnt, fill=255)
    m = m.rotate(angle, expand=True, resample=Image.BICUBIC)
    im.paste(Image.new("RGB", m.size, fill), (round(x * S - m.width / 2), round(y * S - m.height / 2)), m)


def plane(d, x, y, k, ink):
    """A small plane that flies to the right."""
    for pts in ([(-20, -3), (14, -3), (22, 0), (14, 3), (-20, 3)], [(-4, -2), (6, -2), (-8, -20), (-13, -20)], [(-4, 2), (6, 2), (-8, 20), (-13, 20)], [(-20, -2), (-14, -2), (-20, -10), (-24, -10)], [(-20, 2), (-14, 2), (-20, 10), (-24, 10)]):
        d.polygon([((x + a * k) * S, (y + b * k) * S) for a, b in pts], fill=ink)


def label(d, x, y, text, ink, size=10):
    write(d, x, y, text, font(OCR, size), ink)


def scene(im, d, st, keys, active, title, data):
    desk, paper = DESK.get(active, NAVY), PAPER.get(active, CREAM)
    box(d, 0, 0, W, H, desk)
    # the ticket and its stub: the stub is always cream, so that the names of the pages stay readable
    if active in ("map", "reu"):          # a luggage label: cut corners, a hole and a string
        d.polygon([(a * S, b * S) for a, b in ((92, 16), (CUT, 16), (CUT, 704), (92, 704), (16, 628), (16, 92))], fill=paper)
    else:
        box(d, 16, 16, CUT - 16, 688, paper, 20)
        box(d, CUT - 30, 16, 30, 688, paper)
    box(d, CUT, 16, 148, 688, CREAM, 20)
    box(d, CUT, 16, 30, 688, CREAM)
    for y in range(34, 700, 13):
        oval(d, CUT, y, 2.6, desk)
    for y in (16, 704):
        oval(d, CUT, y, 15, desk)
    # the stub
    label(d, 1134, 54, "FLIGHT", NAVY, 10)
    write(d, 1134, 78, "EU 2025", font(OCR, 17), NAVY)
    dashes(d, 1134, 1250, 100, NAVY)
    boxes = tabs(st, len(keys))
    x, y, w, h = boxes[keys.index(active)]
    box(d, x, y, w, h, NAVY)
    for i, (x, y, w, h) in enumerate(boxes):
        if keys[i] != active:
            box(d, x, y + h + 4, w, 1, "#C9BFA6")
    bars(d, 1136, 478, 114, 170, NAVY, 7, upright=False)
    label(d, 1136, 672, f"0{keys.index(active) + 1} / 0{len(keys)}  PAGE", NAVY, 9)

    if active == "ist":
        box(d, 16, 36, 52, 648, RED)
        turned(im, 42, 360, "BOARDING PASS", font(OCR, 30), CREAM, 90)
        write(d, 88, 218, "IST", font("consolab.ttf", 350), NAVY)
        label(d, 98, 54, "FROM / TO:  ISTANBUL", NAVY, 13)
        plane(d, 690, 60, 1.3, RED)
        dashes(d, 96, 740, 366, NAVY)
        label(d, 98, 388, "SEAT: PASSENGERS IN 2025", NAVY, 11)
        label(d, 640, 388, "GATE", NAVY, 11)
        write(d, 640, 436, "1", font(OCR, 66), RED)
        dashes(d, 96, 740, 508, NAVY)
        bars(d, 98, 622, 640, 52, NAVY, 3)
        box(d, 748, 40, 1.5, 640, "#C9BFA6")
        label(d, 772, 60, "PASSENGER LIST (MILLIONS, 2025)", NAVY, 11)
    elif active == "map":
        oval(d, 78, 100, 26, CREAM)
        oval(d, 78, 100, 13, desk)
        d.line([(78 * S, 100 * S), (40 * S, 40 * S), (0, 22 * S)], fill=CREAM, width=5 * S)
        write(d, 116, 100, "EUR", font("consolab.ttf", 112), NAVY)
        label(d, 54, 196, "PASSENGERS AGAINST 2019", NAVY, 12)
        dashes(d, 52, 310, 214, NAVY)
        label(d, 54, 246, "GATE UP: AIRPORTS ABOVE", GREEN, 12)
        dashes(d, 52, 310, 366, NAVY)
        label(d, 54, 398, "GATE DOWN: AIRPORTS BELOW", "#B02A18", 12)
        dashes(d, 52, 310, 516, NAVY)
        oval(d, 62, 544, 6, "#5B6785")
        label(d, 76, 544, "NO FIGURE FOR 2019", NAVY, 11)
        bars(d, 96, 584, 200, 84, NAVY, 11)
    elif active == "krk":
        write(d, 40, 122, "KRK", font("consolab.ttf", 190), NAVY)
        label(d, 384, 62, "KRAKOW GAINED THE MOST", NAVY, 17)
        label(d, 384, 88, "AMONG AIRPORTS WITH 8 MILLION", NAVY, 11)
        label(d, 384, 106, "PASSENGERS OR MORE IN 2019", NAVY, 11)
        label(d, 1090 - 118, 66, "2019 TO 2025", NAVY, 11)
        plane(d, 880, 66, 1.5, GREEN)
        dashes(d, 40, 1096, 214, NAVY)
        dashes(d, 40, 1096, 530, NAVY)
        write(d, 1092, 616, "BER", font("consolab.ttf", 190), NAVY, "rm")
        label(d, 40, 556, "BERLIN LOST THE MOST", NAVY, 17)
        label(d, 40, 584, "ITS TWO OLD AIRPORTS", NAVY, 11)
        label(d, 40, 602, "TOGETHER AGAINST THE", NAVY, 11)
        label(d, 40, 620, "NEW ONE", NAVY, 11)
        bars(d, 40, 644, 560, 36, NAVY, 5)
    elif active == "reu":
        d.polygon([(a * S, b * S) for a, b in ((92, 16), (372, 16), (372, 704), (92, 704), (16, 628), (16, 92))], fill="#C2185B")
        oval(d, 78, 100, 26, "#FFF3F7")
        oval(d, 78, 100, 13, desk)
        d.line([(78 * S, 100 * S), (40 * S, 40 * S), (0, 22 * S)], fill="#FFF3F7", width=5 * S)
        write(d, 116, 108, "REU", font("consolab.ttf", 142), "#FFFFFF")
        label(d, 62, 208, "REUS, NEAR BARCELONA", "#FFFFFF", 14)
        dashes(d, 60, 350, 236, "#FFFFFF")
        label(d, 62, 312, "SEAT: PASSENGERS, FEB 2025", "#FFFFFF", 12)
        label(d, 62, 502, "SEAT: PASSENGERS, AUG 2025", "#FFFFFF", 12)
        dashes(d, 60, 350, 470, "#FFFFFF")
        bars(d, 96, 626, 250, 54, "#FFFFFF", 13)
        label(d, 398, 42, "WHEN PEOPLE FLY: SHARE OF THE YEAR'S PASSENGERS BY MONTH, 2025", "#3B0A26", 13)
        label(d, 398, 654, "TOP: SNOW AIRPORTS.  MIDDLE: ALL YEAR.  BOTTOM: BEACH AIRPORTS.", "#3B0A26", 12)
        label(d, 398, 676, "17 EXAMPLES. EACH ROW ADDS UP TO 100%.", "#3B0A26", 11)
    elif active == "nil":
        label(d, 62, 54, "DATE", "#B9C3DA", 11)
        write(d, 60, 92, "APRIL 2020", font(OCR, 44), CREAM)
        label(d, 62, 140, "PASSENGERS AGAINST APRIL 2019", "#B9C3DA", 12)
        turned(im, 800, 170, "CANCELLED", font("impact.ttf", 118), "#FF5A45", 9)
        m = Image.new("L", im.size, 0)          # the frame of the rubber stamp
        k = ImageDraw.Draw(m)
        k.rounded_rectangle((525 * S, 88 * S, 1075 * S, 252 * S), radius=14 * S, outline=255, width=8 * S)
        m = m.rotate(9, center=(800 * S, 170 * S), resample=Image.BICUBIC)
        im.paste(Image.new("RGB", im.size, "#FF5A45"), (0, 0), m)
        dashes(d, 60, 1096, 318, CREAM)
        label(d, 62, 338, "MILLION PASSENGERS A MONTH, AIRPORTS OF 30 COUNTRIES, 2010 TO 2025", CREAM, 12)
    else:
        write(d, 56, 72, "DETAILS" if active == "details" else "ABOUT", font(OCR, 46), NAVY)
        bars(d, 760, 44, 330, 50, NAVY, 21)
        dashes(d, 56, 1092, 108, NAVY)
