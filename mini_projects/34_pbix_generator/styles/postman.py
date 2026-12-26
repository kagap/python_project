"""A sunny street: a letter carrier drops the letters, a dog barks behind the picket fence, and the pages are letterboxes with a flag (dog bites)."""
from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#1B2F5B"
COL = ["#D7263D", "#1F6FB5", "#E8890C", "#2E8B57", "#7B4BA8", "#0E8F9C", "#C2477F"]
STYLE = dict(tabs=dict(x=24, y=72, w=158, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=NAVY, TEAL="#1F6FB5", ACCENT="#D7263D", INK="#22304A", MUTED="#5E6B80", BG="#F3F8E9", CARD="#FFFFFF",
             EDGE="#C9DBB0", nav_text="#FFFFFF", nav_active_text="#22304A", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD98A", "#F28A7A"), heat_text="ink", donut_bottom=True, series=["#5BB0E0", "#3FA66B", "#F2B51D", "#EF7D22", "#D7263D", "#7B4BA8", "#0E8F9C", "#C2477F", "#8A6B4F", "#6B7C93"])


def line(d, pts, c, w):
    d.line([(x * S, y * S) for x, y in pts], fill=c, width=round(w * S), joint="curve")


def house(d, x, w, wall, roof):
    box(d, x, 24, w, 34, wall)
    poly(d, [(x - 5, 25), (x + w / 2, 5), (x + w + 5, 25)], roof)
    for q in (x + 7, x + w - 18):
        box(d, q, 31, 11, 11, "#FFF6D6", 0, "#FFFFFF", 1.4)
    box(d, x + w / 2 - 5, 38, 10, 20, roof, 2)
    oval(d, x + w / 2 + 3, 49, 0.9, "#FFE08A")


def envelope(d, x, y, k, c):
    box(d, x, y, 15 * k, 10 * k, "#FFFFFF", 0, "#8895AA", 0.8)
    line(d, [(x, y), (x + 7.5 * k, y + 6 * k), (x + 15 * k, y)], "#8895AA", 0.9)
    box(d, x + 11 * k, y + 1.4 * k, 2.6 * k, 2.6 * k, c)


def dog(d, x, y):
    """A brown dog that barks to the left, y = the ground."""
    c, e = "#9A5B2C", "#6E3D1A"
    line(d, [(x + 40, y - 21), (x + 49, y - 30), (x + 50, y - 36)], c, 4)
    poly(d, [(x + 10, y - 25), (x + 40, y - 24), (x + 43, y - 12), (x + 14, y - 10)], c)
    for q in (14, 20, 35, 40):
        line(d, [(x + q, y - 14), (x + q - 1, y)], c if q in (14, 40) else e, 4)
    oval(d, x + 11, y - 31, 9, c)
    poly(d, [(x + 6, y - 38), (x - 9, y - 38), (x - 9, y - 33), (x + 4, y - 30)], c)          # upper jaw
    poly(d, [(x + 5, y - 29), (x - 6, y - 25), (x - 5, y - 22), (x + 8, y - 23)], c)          # lower jaw
    poly(d, [(x + 4, y - 31), (x - 4, y - 32), (x - 3, y - 27), (x + 5, y - 28)], "#E85A6B")
    for q in (-8, -4, 0):
        poly(d, [(x + q, y - 33), (x + q + 2.6, y - 32.6), (x + q + 1.2, y - 29.6)], "#FFFFFF")
    oval(d, x - 9, y - 37, 2, "#22304A")
    oval(d, x + 7, y - 35, 1.5, "#22304A")
    poly(d, [(x + 12, y - 39), (x + 21, y - 36), (x + 20, y - 25), (x + 14, y - 28)], e)
    line(d, [(x + 12, y - 22), (x + 20, y - 25)], "#D7263D", 3)


def carrier(d, x, y):
    """The letter carrier, who walks to the left and looks back, y = the ground."""
    blue, skin = "#2C62A8", "#E9B48C"
    line(d, [(x + 2, y - 20), (x - 7, y - 2)], NAVY, 5)
    line(d, [(x + 5, y - 20), (x + 14, y - 5)], NAVY, 5)
    line(d, [(x - 7, y - 1), (x - 13, y - 1)], "#22304A", 3.5)
    line(d, [(x + 14, y - 4), (x + 17, y - 9)], "#22304A", 3.5)
    box(d, x - 5, y - 39, 15, 21, blue, 4)
    line(d, [(x - 3, y - 35), (x - 13, y - 29), (x - 20, y - 35)], blue, 4)
    oval(d, x - 21, y - 36, 2.2, skin)
    envelope(d, x - 36, y - 42, 0.95, "#D7263D")
    line(d, [(x - 4, y - 38), (x + 12, y - 22)], "#6E3D1A", 2)
    box(d, x + 5, y - 26, 17, 13, "#B5763A", 3, "#6E3D1A", 1)
    envelope(d, x + 9, y - 32, 0.7, "#2E8B57")
    oval(d, x + 3, y - 45, 6.4, skin)
    oval(d, x + 5.5, y - 45.5, 0.9, "#22304A")
    d.pieslice([(x - 4) * S, (y - 55) * S, (x + 10) * S, (y - 41) * S], 180, 360, fill=blue)
    line(d, [(x + 3, y - 48), (x + 14, y - 47)], NAVY, 2)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 60, "#8CCBF0", "#EAF7FF")
    oval(d, 1246, 16, 10, "#FFD23F")
    for x, y in ((590, 13), (1130, 12)):
        for a, b, r in ((0, 0, 6), (9, -3, 8), (19, 0, 6)):
            oval(d, x + a, y + b, r, "#FFFFFF")
    for x, w, a, b in ((632, 62, "#F0A48C", "#B8433A"), (712, 54, "#F7D98B", "#C77A1B"), (1156, 56, "#A9D3C4", "#2E7D66"), (1222, 50, "#C9B6E4", "#6B479C")):
        house(d, x, w, a, b)
    box(d, 0, 55, W, 5, "#7CBF5A")
    box(d, 0, 59, W, 60, "#A6D77F")
    write(d, 24, 29, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 560), NAVY)
    dog(d, 1004, 55)
    for x in range(972, 1140, 11):                                                             # the fence before the dog
        poly(d, [(x, 63), (x, 41), (x + 3.5, 36), (x + 7, 41), (x + 7, 63)], "#FFFFFF")
    for y in (44, 55):
        box(d, 968, y, 176, 3, "#E3E8EE")
    for a, b, c, e in ((-16, 20, -25, 15), (-17, 26, -28, 26), (-16, 32, -25, 36)):   # the bark
        line(d, [(1004 + a, b), (1004 + c, e)], "#D7263D", 2)
    carrier(d, 858, 61)
    for x, y, k, c in ((900, 12, 0.9, "#1F6FB5"), (926, 28, 0.8, "#E8890C"), (786, 14, 0.8, "#7B4BA8")):
        envelope(d, x, y, k, c)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i]
        box(d, x + w / 2 - 5, y + h - 2, 10, 14, "#8A6B4F")                                    # the post
        box(d, x, y, w, h, "#FFFFFF" if on else c, 0)
        d.pieslice([x * S, (y - 11) * S, (x + w) * S, (y + 13) * S], 180, 360, fill="#FFFFFF" if on else c)
        if on:
            line(d, [(x, y + 1), (x, y + h), (x + w, y + h), (x + w, y + 1)], c, 2.6)
            d.arc([x * S, (y - 11) * S, (x + w) * S, (y + 13) * S], 180, 360, fill=c, width=round(2.6 * S))
        fx = x + w - 9
        if on:                                                                                 # the flag is up: there is mail
            box(d, fx, y - 16, 3, 24, "#D7263D")
            box(d, fx - 12, y - 16, 13, 8, "#D7263D")
        else:
            box(d, fx - 14, y + 5, 16, 3, "#FFFFFF")
            box(d, fx - 14, y + 5, 7, 8, "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])
