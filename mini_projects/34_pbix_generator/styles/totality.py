"""An Art Deco theatre programme for a solar eclipse: midnight, gold and ivory, one black sun with stepped golden rays in another place on every page. The pages are the phases of the eclipse on an arc."""
import math

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

NIGHT, DEEP, FOLD, GOLD, PALE, IVORY, COPPER, BLUE, JADE = "#0C1230", "#070A1C", "#141D47", "#D9A441", "#F3D58F", "#F6EDD8", "#D9623B", "#7FA8E0", "#6FC0A0"
TALL, FLAT, WORDS = "NIAGSOL.TTF,ONYX.TTF,impact.ttf", "TCCEB.TTF,bahnschrift.ttf", "Candarab.ttf,segoeuib.ttf"
NAV = [(130 + i * 170, 646 + 14 * ((i - 3) / 3) ** 2) for i in range(7)]                          # the seven phases on a shallow arc
STYLE = dict(tab_boxes=[[x - 60, y + 27, 120, 24] for x, y in NAV], tab_size=11, body=[140, 118, 1000, 484], font="Candara", NAVY=DEEP, TEAL=GOLD, ACCENT=GOLD, INK=IVORY, MUTED="#CFC5AE", BG=NIGHT, CARD=DEEP, EDGE="#2B3566",
             nav_text=IVORY, nav_active_text=PALE, radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#141D47", "#5E4A2C", "#A87B2C"), heat_text="ink", donut_bottom=True, series=[IVORY, GOLD, COPPER, BLUE, JADE, PALE, "#A88BD0", "#B9B29F"])
CORONA = (820, 318, 138, 16)                                                                       # page 1: middle, edge of the Sun, page units for a minute


def at(cx, cy, r, a):
    """A point at the angle `a` (degrees, clockwise from the top)."""
    return cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a))


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def line(d, pts, fill=GOLD, w=1.0):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=max(1, round(w * S)))


def ring(d, cx, cy, r, fill=GOLD, w=1.0, a=0, b=360):
    d.arc(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), a, b, fill=fill, width=max(1, round(w * S)))


def fan(d, cx, cy, n, r0, lengths, fills, turn=0.0, edge=None, gap=0.0):
    """Wedges all the way round; lengths and fills repeat, so that the rays climb in steps."""
    step = 360 / n
    for i in range(n):
        r, a, b = lengths[i % len(lengths)], turn + i * step + gap, turn + (i + 1) * step - gap
        m = (a + b) / 2
        pts = [at(cx, cy, r0, a), at(cx, cy, r, a), at(cx, cy, r * 1.0, m), at(cx, cy, r, b), at(cx, cy, r0, b)]
        if fills[i % len(fills)]:
            poly(d, pts, fills[i % len(fills)])
        if edge:
            line(d, pts + pts[:1], edge, 0.8)


def sun(d, cx, cy, r):
    """The covered Sun: the black Moon in stepped rings of gold and ivory."""
    for k, c in ((20, GOLD), (17, DEEP), (14, GOLD), (8, IVORY), (5, GOLD), (0, "#04050E")):
        oval(d, cx, cy, r + k, c)


def frame(d, x, y, w, h, fill=None, step=12):
    """A double thin line with stepped corners."""
    def pts(x, y, w, h, q):
        return [(x + q, y), (x + w - q, y), (x + w - q, y + q), (x + w, y + q), (x + w, y + h - q), (x + w - q, y + h - q), (x + w - q, y + h), (x + q, y + h), (x + q, y + h - q), (x, y + h - q), (x, y + q), (x + q, y + q), (x + q, y)]
    if fill:
        poly(d, pts(x, y, w, h, step), fill)
    line(d, pts(x, y, w, h, step), GOLD, 1.4)
    line(d, pts(x + 5, y + 5, w - 10, h - 10, step), GOLD, 0.7)


def chevrons(d, x, y, n, w=22, h=12, colours=(GOLD, IVORY)):
    for i in range(n):
        yy = y + i * h
        poly(d, [(x, yy), (x + w / 2, yy + h * .55), (x + w, yy), (x + w, yy + h * .45), (x + w / 2, yy + h), (x, yy + h * .45)], colours[i % len(colours)])


def nav(d, st, keys, active):
    box(d, 0, 612, W, 108, DEEP)
    line(d, [(0, 612), (W, 612)], GOLD, 1.6)
    line(d, [(0, 616), (W, 616)], GOLD, 0.7)
    line(d, [(x, 646 + 14 * ((x - 640) / 510) ** 2) for x in range(130, 1151, 10)], GOLD, 0.8)
    for i, k in enumerate(keys):
        x, y = NAV[i]
        if k == active:
            fan(d, x, y, 24, 14, [25, 21], [GOLD], gap=2.5)
        oval(d, x, y, 17, DEEP)
        oval(d, x, y, 13, PALE if k == active else GOLD)
        off = (i - 3) * 6.2
        if i == 3:
            oval(d, x, y, 10.5, DEEP)
        else:
            for yy in range(-13 * S, 13 * S + 1):                                                   # the Moon, only where it covers the disc
                half = math.sqrt((13 * S) ** 2 - yy * yy)
                a, b = max(-half, off * S - half), min(half, off * S + half)
                if a < b:
                    d.line((x * S + a, y * S + yy, x * S + b, y * S + yy), fill=DEEP)
            ring(d, x, y, 13, GOLD, 0.8)


def spaced(d, x, y, text, size, fill, gap=3.0, anchor="l", names=WORDS):
    """Small capitals set wide."""
    f = font(names, size)
    w = sum(d.textlength(c, font=f) / S + gap for c in text) - gap
    x -= w / 2 if anchor == "m" else w if anchor == "r" else 0
    for c in text:
        write(d, x, y, c, f, fill)
        x += d.textlength(c, font=f) / S + gap


def gem(d, x, y, c, r=6):
    poly(d, [(x, y - r), (x + r, y), (x, y + r), (x - r, y)], c)


def corona(d):
    cx, cy, r, k = CORONA
    fan(d, cx, cy, 50, 0, [1500], [NIGHT, "#0F1638"])
    fan(d, cx, cy, 50, r, [r + 8 * k, r + 7.4 * k], ["#1A2554", "#131B42"], edge="#33407A")         # one ray for each century
    for m in (2, 4, 6):
        ring(d, cx, cy, r + m * k, "#5B6090", 0.8)
    for a, t in ((0, "2000 BCE"), (72, "1000 BCE"), (144, "YEAR 1"), (216, "1000"), (288, "2000")):
        x, y = at(cx, cy, r + 9.0 * k, a)
        line(d, [at(cx, cy, r + 6, a), at(cx, cy, r + 8.3 * k, a)], GOLD, 1.2)
        spaced(d, x + (26 if a == 72 else 18 if a == 144 else -10 if a == 216 else -12 if a == 288 else 0), y, t, 12, PALE, 1.2, "m")
    sun(d, cx, cy, r - 24)
    write(d, cx, cy - 14, "3,173", font(TALL, 104), IVORY, "mm")
    spaced(d, cx, cy + 46, "TOTAL ECLIPSES", 11.5, PALE, 1.6, "m")
    write(d, 50, 104, "THE SUN", font(TALL, 128), PALE)
    write(d, 50, 214, "GOES OUT", font(TALL, 128), IVORY)
    chevrons(d, 52, 292, 3, 26, 11)
    line(d, [(90, 306), (430, 306)], GOLD, 1.4)
    line(d, [(90, 311), (430, 311)], GOLD, 0.7)
    x, y = at(cx, cy, r + k * 7.4867, (2186 + 2000) / 5000 * 360)
    ring(d, x, y, 9, IVORY, 1.6)
    line(d, [(x - 9, y), (486, y), (486, 508), (330, 508)], IVORY, 1)
    write(d, 50, 500, "7 MIN 29 S", font(TALL, 74), PALE)


def world(d, st):
    cx, cy, r = 160, 470, 84
    fan(d, cx, cy, 48, 0, [1500], [NIGHT, "#18224F"])
    fan(d, cx, cy, 48, r, [r + 74, r + 46, r + 60, r + 46], [GOLD, "#8E6A2A", PALE, "#8E6A2A"], gap=.5)
    sun(d, cx, cy, r)
    write(d, cx, cy - 12, "1,918", font(TALL, 70), IVORY, "mm")
    spaced(d, cx, cy + 32, "SINCE THE YEAR 1", 9.5, PALE, .8, "m")
    for i, (t, c) in enumerate((("THE", IVORY), ("SHADOW", IVORY), ("FOLLOWS", IVORY), ("SUMMER", GOLD))):
        write(d, 46, 62 + i * 72, t, font(TALL, 84), c)
    x, y, w, h = st["pages"]["world"]["free"][0][:4]
    frame(d, x - 14, 74, 1250 - x + 14, 524, DEEP)
    for i, (t, c) in enumerate((("JUNE TO AUGUST", GOLD), ("MARCH TO MAY", JADE), ("SEPTEMBER TO NOVEMBER", COPPER), ("DECEMBER TO FEBRUARY", BLUE))):
        xx = x + (20, 190, 345, 585)[i]
        gem(d, xx, 46, c, 7)
        spaced(d, xx + 14, 46, t, 11.5, IVORY, 1)


def skyline(d, st):
    cx, cy = 640, 560
    fan(d, cx, cy, 40, 0, [1500], [NIGHT, "#152052"], 4.5)
    fan(d, cx, cy, 40, 200, [420, 330, 375, 330], ["#6E5427", "#30305A", "#4B4243", "#30305A"], 4.5, gap=.35)
    sun(d, cx, cy, 190)
    box(d, 0, 560, W, 160, DEEP)
    line(d, [(0, 560), (W, 560)], GOLD, 2.4)
    line(d, [(0, 565), (W, 565)], GOLD, .8)
    write(d, 640, 74, "HYBRIDS COME IN WAVES", font(TALL, 104), IVORY, "mm")
    x, y, w, h = st["pages"]["skyline"]["free"][0][:4]
    step = (w - 26) / 50
    for i, t in ((0, "2000 BCE"), (10, "1000 BCE"), (20, "YEAR 1"), (30, "1001"), (40, "2001")):
        xx = x + 13 + (i + .5) * step
        line(d, [(xx, 565), (xx, 575)], GOLD, 1.2)
        spaced(d, xx, 588, t, 11, PALE, 1, "m")


def family(d, st):
    cx, cy, r = 24, 330, 160
    fan(d, cx, cy, 72, 0, [1500], [NIGHT, "#101842"])
    fan(d, cx, cy, 72, r, [r + 62, r + 36], [GOLD, COPPER], gap=.6)
    sun(d, cx, cy, r)
    write(d, 92, 312, "40", font(TALL, 150), IVORY, "mm")
    spaced(d, 92, 386, "ALIVE IN 2026", 10.5, PALE, .8, "m")
    x, y, w, h = st["pages"]["family"]["free"][0][:4]
    write(d, x + 6, 58, "A FAMILY LIVES 1,200 YEARS OR MORE", font(TALL, 74), IVORY)
    line(d, [(x + 6, 98), (1240, 98)], GOLD, 1.6)
    line(d, [(x + 6, 103), (1240, 103)], GOLD, .7)
    box(d, x - 4, y, w + 8, h, DEEP)
    for i, (t, c) in enumerate((("TOTAL", GOLD), ("RING", IVORY), ("HYBRID", COPPER), ("PARTIAL", "#6D7FC0"))):
        gem(d, 860 + i * 100, 122, c, 6)
        spaced(d, 872 + i * 100, 122, t, 11, IVORY, .8)


def coming(d, st):
    cx, cy, r = 990, 296, 128
    fan(d, cx, cy, 36, 0, [1500], [NIGHT, "#121A45"], 5)
    fan(d, cx, cy, 36, r, [306, 226, 266, 226], [GOLD, "#8E6A2A", PALE, "#8E6A2A"], 5, gap=.35)
    fan(d, cx, cy, 36, r, [196, 172, 184, 172], ["#8E6A2A", GOLD, IVORY, GOLD], 5, gap=.35)
    sun(d, cx, cy, r)
    write(d, cx, cy - 40, "2 AUGUST", font(TALL, 66), PALE, "mm")
    write(d, cx, cy + 26, "2027", font(TALL, 104), IVORY, "mm")
    frame(d, 770, 556, 440, 48, DEEP, 7)
    box(d, 0, 0, 676, 612, NIGHT)
    write(d, 46, 74, "THE NEXT FOURTEEN", font(TALL, 104), IVORY)
    line(d, [(46, 130), (640, 130)], GOLD, 1.6)
    line(d, [(46, 135), (640, 135)], GOLD, .7)
    chevrons(d, 650, 148, 38, 24, 12, (GOLD, FOLD, IVORY, FOLD))


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, NIGHT)
    if active == "corona":
        corona(d)
    elif active == "world":
        world(d, st)
    elif active == "skyline":
        skyline(d, st)
    elif active == "family":
        family(d, st)
    elif active == "next":
        coming(d, st)
    else:
        fan(d, 640, 0, 60, 0, [1500], [NIGHT, "#0F1638"])
        fan(d, 640, 0, 60, 40, [104, 78, 90, 78], [GOLD, "#8E6A2A", PALE, "#8E6A2A"], gap=.5)
        sun(d, 640, 0, 40)
        t = title.upper()
        write(d, 142, 66, t.split(":")[0], font(TALL, 72), IVORY)
        x, y, w, h = st["body"]
        frame(d, x - 14, y - 8, w + 28, h + 8, DEEP)
    nav(d, st, keys, active)
