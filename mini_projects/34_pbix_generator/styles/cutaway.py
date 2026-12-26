"""A technical cutaway poster of a container ship: line art on dark sea green with orange. Each page is another drawing of the set (side, bow, propeller, deck plan); the pages are containers stacked on the deck."""
import math

from pbiart_scenes import H, S, W, box, fit, font, gradient, oval, tabs, write

SEA, DEEP, LINE, PALE, ORANGE = "#0C3F3D", "#072B2B", "#8FC9B8", "#E6F4EC", "#FF7A1A"
BOXES = ["#FF7A1A", "#F2C14E", "#7FD1B9", "#E8604C", "#A9D6E5", "#F7E3B0"]
STYLE = dict(tab_boxes=[[868 + (i % 3) * 124, 122 + (i // 3) * 36, 120, 34] for i in range(6)], tab_size=11, body=[40, 214, 1200, 490], font="Bahnschrift", NAVY=DEEP, TEAL="#7FD1B9", ACCENT=ORANGE, INK=PALE, MUTED="#B5D9CC", BG=SEA, CARD="#0A3534", EDGE="#2F6B66",
             nav_text="#072B2B", nav_active_text="#B63E00", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#0C3F3D", "#8A6A2A", "#FF7A1A"), heat_text="ink", donut_bottom=True, series=["#FF7A1A", "#FF9A4D", "#7FD1B9", "#F2C14E", "#A9D6E5", "#F7E3B0", "#F0907A", "#B7DDA0", "#D9C2F0", "#8FC9E8", "#FFD0A8", "#CFE8DF"])
COND = "bahnschrift.ttf"


def poly(d, pts, fill=None, line=LINE, w=2, close=True):
    q = [(x * S, y * S) for x, y in pts]
    if fill:
        d.polygon(q, fill=fill)
    if line:
        d.line(q + q[:1] if close else q, fill=line, width=round(w * S), joint="curve")


def seg(d, x1, y1, x2, y2, col=LINE, w=1.0):
    d.line((x1 * S, y1 * S, x2 * S, y2 * S), fill=col, width=round(w * S))


def crate(d, x, y, w, h, fill, step=7):
    box(d, x, y, w, h, fill)
    box(d, x, y, w, h, None, outline="#072B2B", line=1.4)
    for i in range(1, int(w // step)):
        seg(d, x + i * step, y + 2, x + i * step, y + 4.5, "#072B2B", 0.8)
        seg(d, x + i * step, y + h - 5, x + i * step, y + h - 2.5, "#072B2B", 0.8)


def stack(d, st, keys, active):
    """The six containers of the menu; the open page is the white one on the hook of the crane."""
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on, y = keys[i] == active, y - 4                                  # the words sit a little high in their boxes
        crate(d, x, y, w, h, "#FFFFFF" if on else BOXES[i % 6])
        if on:
            box(d, x, y, w, h, None, outline=ORANGE, line=3)


def waves(d, y, x1=0, x2=W, col="#2F6B66", step=46):
    x = x1
    while x < x2:
        d.arc((x * S, (y - 6) * S, (x + step) * S, (y + 8) * S), 20, 160, fill=col, width=round(1.6 * S))
        x += step


def grid(d):
    for x in range(0, W, 40):
        seg(d, x, 0, x, H, "#10494680"[:7], 0.6)
    for y in range(0, H, 40):
        seg(d, 0, y, W, y, "#104946", 0.6)


def side(d):
    box(d, 0, 470, W, H - 470, DEEP)
    for y in (490, 530, 580):
        waves(d, y, 0, W, "#1B5552")
    hull = [(44, 190), (1262, 190), (1236, 300), (1204, 470), (1200, 540), (1236, 566), (1240, 594), (1214, 618), (1150, 628), (190, 628), (150, 600), (120, 540), (60, 470), (44, 300)]
    poly(d, hull, "#0F4B48", PALE, 3)
    poly(d, [(60, 470), (1204, 470)], None, ORANGE, 2.5, False)
    for x in range(236, 1130, 111):                                     # frames of the holds, seen between the plates
        seg(d, x, 200, x, 616, LINE, 1)
    box(d, 226, 222, 904, 346, "#0A3534", outline=PALE, line=2)
    for x in range(236, 1130, 24):                                      # the double bottom
        seg(d, x, 584, x + 12, 612, "#4E948A", 1)
    seg(d, 170, 580, 1190, 580, LINE, 1.2)
    box(d, 66, 214, 146, 150, None, outline=LINE, line=1.2)             # decks of the stern
    for y in (252, 290, 328):
        seg(d, 66, y, 212, y, LINE, 1)
    box(d, 112, 400, 100, 120, "#0A3534", outline=ORANGE, line=2)       # the engine
    for i in range(4):
        box(d, 120 + i * 22, 384, 16, 60, None, outline=ORANGE, line=1.6)
        oval(d, 128 + i * 22, 480, 9, ORANGE)
        oval(d, 128 + i * 22, 480, 5, "#0A3534")
    seg(d, 112, 545, 212, 545, ORANGE, 2)
    seg(d, 70, 560, 212, 560, ORANGE, 3)                                # shaft and propeller
    for a in (0, 90, 180, 270):
        x, y = 62 + 5 * math.cos(math.radians(a)), 560 + 24 * math.sin(math.radians(a))
        d.ellipse(((x - 7) * S, (y - 20) * S, (x + 7) * S, (y + 20) * S), fill=ORANGE)
    poly(d, [(16, 500), (42, 500), (46, 612), (16, 612)], "#0F4B48", PALE, 2)
    box(d, 690, 40, 96, 150, "#0F4B48", outline=PALE, line=2)           # the bridge
    box(d, 672, 26, 132, 22, "#0A3534", outline=PALE, line=2)
    for r in range(4):
        for c in range(5):
            box(d, 700 + c * 16, 60 + r * 30, 10, 12, "#F2C14E" if (r * 5 + c) % 4 else "#0A3534")
    seg(d, 738, 26, 738, 4, PALE, 2)
    for i in range(3):
        crate(d, 1246 - 372 - 60 + 0, 154 - i * 36, 48, 34, BOXES[(i * 2 + 1) % 6])


def bow(d):
    box(d, 0, 640, 830, 80, DEEP)
    poly(d, [(14, 536), (816, 536), (770, 640), (560, 760), (270, 760), (60, 640)], "#0F4B48", PALE, 3)
    poly(d, [(415, 536), (415, 720)], None, PALE, 2, False)
    for k in (0.25, 0.5, 0.75):
        poly(d, [(14 + 401 * k, 536), (60 + 355 * k, 640), (270 + 145 * k, 760)], None, "#4E948A", 1, False)
        poly(d, [(816 - 401 * k, 536), (770 - 355 * k, 640), (560 - 145 * k, 760)], None, "#4E948A", 1, False)
    for x in (230, 600):
        oval(d, x, 590, 15, DEEP)
        seg(d, x, 590, x, 640, ORANGE, 3)
        poly(d, [(x - 16, 628), (x, 646), (x + 16, 628)], None, ORANGE, 3, False)
    waves(d, 690, 0, 830, "#4E948A")
    box(d, 850, 190, 430, 530, ORANGE)                                  # the side of the next ship, close
    for y in (330, 560):
        seg(d, 850, y, 1280, y, "#D9610C", 1.5)
    for x in range(868, 1280, 14):
        oval(d, x, 200, 1.6, "#B84F07")
    seg(d, 850, 190, 1280, 190, PALE, 3)


def screw(d):
    cx, cy, r = 206, 470, 176
    for q in (196, 214):
        d.ellipse(((cx - q) * S, (cy - q) * S, (cx + q) * S, (cy + q) * S), outline="#2F6B66", width=round(1.5 * S))
    for b in range(5):
        a0 = b * 72 - 90
        pts = []
        for t in range(0, 21):
            u = t / 20
            a = math.radians(a0 + 6 + 40 * math.sin(math.pi * u) * (0.35 + 0.65 * u))
            pts.append((cx + (28 + (r - 28) * u) * math.cos(a), cy + (28 + (r - 28) * u) * math.sin(a)))
        for t in range(20, -1, -1):
            u = t / 20
            a = math.radians(a0 - 12 - 14 * math.sin(math.pi * u))
            pts.append((cx + (28 + (r - 28) * u) * math.cos(a), cy + (28 + (r - 28) * u) * math.sin(a)))
        poly(d, pts, "#D9610C" if b % 2 else ORANGE, "#FFD0A8", 2)
    oval(d, cx, cy, 34, PALE)
    oval(d, cx, cy, 26, SEA)
    oval(d, cx, cy, 8, ORANGE)
    seg(d, 0, 190, W, 190, PALE, 3)
    seg(d, 0, 198, W, 198, LINE, 1)


def plan(d):
    hull = [(20, 236), (980, 226), (1100, 262), (1200, 360), (1262, 462), (1200, 564), (1100, 662), (980, 700), (20, 690)]
    poly(d, hull, "#0F4B48", PALE, 3)
    poly(d, [(36, 250), (975, 240), (1090, 276), (1184, 368), (1238, 462), (1184, 556), (1090, 648), (975, 686), (36, 676)], None, "#4E948A", 1.2)
    seg(d, 1050, 462, 1262, 462, "#4E948A", 1)
    for y in (400, 524):
        oval(d, 1120, y, 12, ORANGE)
        oval(d, 1120, y, 6, "#0F4B48")
    seg(d, 840, 190, W, 190, PALE, 3)
    seg(d, 840, 198, W, 198, LINE, 1)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, SEA)
    grid(d)
    if active == "hold":
        side(d)
        write(d, 226, 676, "11% of the ships make half of it.", font(COND, 38), "#F2C14E")
    elif active == "detour":
        bow(d)
        write(d, 868, 62, "The year of the detour", fit(d, "The year of the detour", COND, 40, 372), PALE)
    elif active == "mile":
        screw(d)
    elif active == "plan":
        plan(d)
        write(d, 40, 62, "Same tonne, same mile,", font(COND, 50), PALE)
        write(d, 40, 118, "ten times the CO2", font(COND, 50), ORANGE)
    else:
        seg(d, 0, 190, W, 190, PALE, 3)
        seg(d, 0, 198, W, 198, LINE, 1)
        write(d, 40, 100, "Cargo list" if active == "details" else "Ship's papers", font(COND, 60), PALE)
        write(d, 40, 154, title, font(COND, 18), "#F2C14E")
    stack(d, st, keys, active)
