"""A pink and burgundy grand hotel, drawn around the middle line of the page: the facade, a round window, a painting in the lobby, a lift shaft; the pages are keys on hooks, three at each side."""
import math

from pbiart_scenes import H, S, W, box, fit, font, gradient, oval, tabs, write

WINE, ROSE, PINK, PALE, CREAM, GOLD, MINT, PLUM = "#6B1631", "#C2476B", "#F2A9BA", "#FBD9DF", "#FFF5E9", "#C8963E", "#3E7F73", "#3F0E20"
STYLE = dict(tab_boxes=[[14, 196 + i * 150, 104, 34] for i in range(3)] + [[1162, 196 + i * 150, 104, 34] for i in range(3)], tab_size=12, body=[150, 128, 980, 540], font="Georgia", NAVY=WINE, TEAL=MINT, ACCENT=ROSE, INK=PLUM, MUTED="#6B3A4A", BG=PALE, CARD=CREAM, EDGE=CREAM,
             nav_text=CREAM, nav_active_text=PLUM, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(CREAM, PINK, WINE), heat_text="ink", donut_bottom=True, series=["#E58FA6", "#7DB8AA", GOLD, ROSE, WINE, "#8E6C8A", "#5C8FA3", "#B5653A"])
CAP, TXT = "TCCEB.TTF,TCCB____.TTF,georgiab.ttf", "TCCB____.TTF,georgiab.ttf"
P = lambda *q: [(x * S, y * S) for x, y in q]


def both(f):
    """The same thing at the left and, mirrored, at the right."""
    f(lambda x, w=0: x)
    f(lambda x, w=0: W - x - w)


def mid(d, y, text, size, col, width=900, names=CAP):
    write(d, W / 2, y, text, fit(d, text, names, size, width), col, "mm")


def star(d, cx, cy, r, col):
    d.polygon(P(*[(cx + (r if i % 2 == 0 else r * .42) * math.sin(i * math.pi / 5), cy - (r if i % 2 == 0 else r * .42) * math.cos(i * math.pi / 5)) for i in range(10)]), fill=col)


def awning(d, x, y, w, h, n):
    q = w / n
    for i in range(n):
        c = WINE if i % 2 == 0 else CREAM
        box(d, x + i * q, y, q + .4, h, c)
        d.pieslice(((x + i * q) * S, (y + h - q / 2) * S, (x + (i + 1) * q) * S, (y + h + q / 2) * S), 0, 180, fill=c)
    box(d, x - 4, y - 5, w + 8, 6, GOLD)


def window(d, x, y, w, h, lit=False):
    box(d, x - 5, y - 5, w + 10, h + 9, CREAM)
    d.pieslice(((x - 5) * S, (y - w / 2 - 5) * S, (x + w + 5) * S, (y + w / 2 + 5) * S), 180, 360, fill=CREAM)
    c = "#FFE3A3" if lit else "#8A3550"
    d.pieslice((x * S, (y - w / 2) * S, (x + w) * S, (y + w / 2) * S), 180, 360, fill=c)
    box(d, x, y, w, h, c)
    box(d, x + w / 2 - 1.5, y - w / 2, 3, h + w / 2, CREAM)
    box(d, x, y + h * .42, w, 3, CREAM)
    box(d, x - 9, y + h + 4, w + 18, 6, WINE)


def keys_(d, st, keys, active):
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on, c = keys[i] == active, x + w / 2
        box(d, x - 4, y - 78, w + 8, 126, WINE, 10); box(d, x, y - 74, w, 118, "#571027", 8, GOLD, 1.5)
        oval(d, c, y - 60, 5, GOLD)                                                       # the hook, the ring, the key, the tag
        d.ellipse(((c - 11) * S, (y - 58) * S, (c + 11) * S, (y - 36) * S), outline=GOLD, width=round(3 * S))
        box(d, c - 2.5, y - 37, 5, 26, GOLD); box(d, c + 2, y - 21, 8, 4, GOLD); box(d, c + 2, y - 14, 6, 4, GOLD)
        box(d, x + 5, y - 6, w - 10, h + 10, "#F3C766" if on else ROSE, 9, CREAM if on else None, 2)


def facade(im, d):
    gradient(im, 0, 0, W, H, "#F9C9B6", "#FDEBDD")
    both(lambda m: d.polygon(P((m(-60), 520), (m(110), 150), (m(200), 300), (m(290), 90), (m(420), 520)), fill="#E9A9A8"))
    both(lambda m: d.polygon(P((m(290), 90), (m(262), 160), (m(284), 150), (m(296), 172), (m(316), 152), (m(322), 163)), fill=CREAM))
    box(d, 0, 690, W, 30, "#D98B98")
    box(d, 134, 214, 1012, 480, PINK)                                                      # the wings, the roofs
    d.polygon(P((122, 214), (166, 138), (1114, 138), (1158, 214)), fill=WINE)
    for y in (158, 176, 194):
        box(d, 160, y, 960, 1.5, "#8A2A48")
    box(d, 318, 124, 644, 570, "#F8C3CD"); d.polygon(P((306, 126), (352, 66), (928, 66), (974, 126)), fill=PLUM)
    box(d, 306, 122, 668, 8, GOLD); box(d, 122, 210, 184, 8, GOLD); box(d, 974, 210, 184, 8, GOLD)
    both(lambda m: (box(d, m(330, 3), 12, 3, 60, GOLD), d.polygon(P((m(333), 14), (m(372), 24), (m(333), 36)), fill=ROSE)))
    for i in (0, 1, 2, 3, 4):
        star(d, 640 + (i - 2) * 34, 20 + abs(i - 2) * 5, 13, GOLD)
    mid(d, 50, "HOTELS OF FRANCE", 27, WINE, 540); box(d, 420, 66, 440, 3, GOLD)
    mid(d, 97, "A hotel world in perfect balance", 37, CREAM, 560)
    for y in (270, 600):
        both(lambda m: [window(d, m(154 + j * 58, 36), y, 36, 52, j == 1) for j in range(3)])
    both(lambda m: box(d, m(134, 184), 366, 184, 6, CREAM))


def scene(im, d, st, keys, active, title, data):
    if active == "overview":
        facade(im, d)
        box(d, 342, 160, 596, 474, WINE); box(d, 348, 166, 584, 462, CREAM)
        awning(d, 334, 142, 612, 24, 17)
        both(lambda m: box(d, m(146, 162), 386, 162, 134, CREAM)); both(lambda m: box(d, m(150, 154), 390, 154, 126, WINE))
        box(d, 580, 640, 120, 54, WINE); box(d, 586, 646, 52, 48, "#FFE3A3"); box(d, 642, 646, 52, 48, "#FFE3A3")
        for i in range(3):
            box(d, 560 - i * 14, 694 + i * 8, 160 + i * 28, 9, CREAM if i % 2 == 0 else "#F1D5C6")
    elif active == "beds":
        box(d, 0, 0, W, H, PINK)
        for i in range(-2, 34):                                                             # wallpaper of diamonds
            for j in range(20):
                x, y = 640 + (i - 16) * 40 + (20 if j % 2 else 0), j * 38
                d.polygon(P((x, y - 13), (x + 9, y), (x, y + 13), (x - 9, y)), fill="#F5B8C6")
        box(d, 0, 640, W, 80, WINE); box(d, 0, 634, W, 6, GOLD)
        for r, c in ((312, WINE), (300, GOLD), (294, CREAM)):
            oval(d, 640, 368, r, c)
        for k in range(12):
            oval(d, 640 + 306 * math.sin(k * math.pi / 6), 368 - 306 * math.cos(k * math.pi / 6), 5, CREAM)
        for y, row in ((568, (("Campsite", MINT), ("Hotel", WINE), ("Holiday apartments", GOLD))), (594, (("Holiday village", ROSE), ("Leisure park", "#8E6C8A"), ("Hostel", "#E58FA6")))):          # the legend, centred
            f = font("georgia.ttf", 13); w = [d.textlength(n, font=f) / S + 18 for n, _ in row]; x = 640 - (sum(w) + 40) / 2
            for (n, c), q in zip(row, w):
                oval(d, x + 5, y, 5, c); write(d, x + 15, y, n, f, PLUM); x += q + 20
        box(d, 290, 14, 700, 62, WINE); box(d, 294, 18, 692, 54, WINE, 0, GOLD, 1.5)
        mid(d, 45, "More than half the room is at campsites", 38, CREAM, 660)
        both(lambda m: box(d, m(132, 190), 210, 190, 236, WINE)); both(lambda m: box(d, m(137, 180), 215, 180, 226, CREAM, 0, GOLD, 1.5))
    elif active == "map":
        box(d, 0, 0, W, H, WINE)
        for i in range(33):
            box(d, 640 - 10 + (i - 16) * 40, 0, 20, H, "#741B38")
        box(d, 0, 650, W, 70, PLUM); box(d, 0, 644, W, 6, GOLD)
        both(lambda m: d.polygon(P((m(130), 0), (m(330), 0), (m(236), 250), (m(200), 420), (m(130), 430)), fill=ROSE))
        both(lambda m: [d.polygon(P((m(130 + k * 50), 0), (m(150 + k * 50), 0), (m(150 + k * 22), 430 - k * 60), (m(140 + k * 22), 430 - k * 60)), fill="#A93358") for k in range(4)])
        box(d, 334, 62, 612, 572, GOLD); box(d, 342, 70, 596, 556, "#8F6420"); box(d, 350, 78, 580, 540, GOLD); box(d, 356, 84, 568, 528, CREAM)
        box(d, 400, 10, 480, 44, PLUM, 0, GOLD, 1.5); mid(d, 32, "Tents in the country, keys in the city", 27, CREAM, 450)
        both(lambda m: box(d, m(134, 190), 452, 190, 176, GOLD)); both(lambda m: box(d, m(138, 182), 456, 182, 168, CREAM))
    elif active == "mirror":
        box(d, 0, 0, W, H, PALE)
        both(lambda m: box(d, m(132, 508), 0, 508, H, "#FCE6E6"))
        for i in range(14):
            box(d, 132, 118 + i * 42.5, 1016, 1.5, "#F2BFC8")
        box(d, 132, 0, 1016, 92, WINE); box(d, 132, 90, 1016, 5, GOLD)
        mid(d, 32, "Hotels to the left, campsites to the right", 36, CREAM, 940)
        d.polygon(P((610, 62), (630, 52), (630, 72)), fill=GOLD); d.polygon(P((670, 62), (650, 52), (650, 72)), fill=GOLD)
        write(d, 596, 63, "guests in hotels", font(TXT, 20), PINK, "rm"); write(d, 684, 63, "guests in campsites", font(TXT, 20), "#9ED3C6", "lm")
    else:
        box(d, 0, 0, W, H, PALE)
        for i in range(33):
            box(d, 640 - 10 + (i - 16) * 40, 0, 20, H, "#FAD0D8")
        box(d, 134, 20, 1012, 680, WINE); box(d, 140, 26, 1000, 668, CREAM, 0, GOLD, 2)
        mid(d, 74, "The guest book" if active == "details" else "At the reception", 44, WINE, 700)
        both(lambda m: box(d, m(180, 220), 74, 220, 2, GOLD))
        for i in range(5):
            star(d, 640 + (i - 2) * 24, 108, 7, GOLD)
    keys_(d, st, keys, active)
