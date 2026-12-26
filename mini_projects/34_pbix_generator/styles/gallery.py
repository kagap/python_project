"""A museum hall: a dinosaur skeleton on a plinth, a painted vase, framed pictures under small lamps; the pages are gilded picture frames on a wine-red wall (museums)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#2A9D8F", "#E76F51", "#3A86C8", "#E9B02F", "#8E5AA8", "#5C9E3A", "#D6457B"]
GOLD, DARK = "#D9A441", "#8A5A14"
STYLE = dict(tabs=dict(x=24, y=66, w=156, h=38, dx=177, dy=0), top=130, font="Georgia", NAVY="#5A1626", TEAL="#2A9D8F", ACCENT="#B3243E", INK="#33201A", MUTED="#7A6255", BG="#F8F1E4", CARD="#FFFFFF",
             EDGE="#E2CFA8", nav_text="#33201A", nav_active_text="#FFFFFF", radius=4, border=2, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFBF0", "#F7CF7B", "#E8825D"), heat_text="ink", donut_bottom=True, series=["#3A86C8", "#2A9D8F", "#E9B02F", "#E76F51", "#8E5AA8", "#D6457B", "#5C9E3A", "#7A6255"])


def line(d, pts, c, w):
    d.line([(x * S, y * S) for x, y in pts], fill=c, width=round(w * S), joint="curve")


def bones(d, x, y):
    """A long-necked dinosaur; x, y is the hip."""
    c, dark = "#FFF6DF", "#D8C49A"
    spine = [(x - 92 + i * 4, y + 14 - 16 * math.sin(min(1, i / 23) * math.pi / 2)) for i in range(24)]            # the tail
    back = [(x + i * 4, y - 2 - 5 * math.sin(i / 14 * math.pi)) for i in range(15)]
    neck = [(x + 56 + 40 * t, y - 2 - 9 * t ** 1.3) for t in (i / 10 for i in range(11))]
    for i, (a, b) in enumerate(spine + back + neck):
        oval(d, a, b, 1.2 + 1.6 * min(1, i / 20) if i < 39 else 2.4 - (i - 39) * 0.06, c)
    for i in range(1, 13):                                                                                       # the ribs
        r = 15 * math.sin(i / 13 * math.pi) + 5
        line(d, [(x + 3 + i * 4, y - 4), (x + 1 + i * 4, y + r * 0.6), (x + 4 + i * 4, y + r)], c, 1.5)
    for a, k in ((x + 2, -1), (x + 10, 1), (x + 48, -1), (x + 55, 1)):                                              # the legs
        line(d, [(a, y), (a + 4 * k, y + 15), (a + 1 * k, y + 31)], c if k > 0 else dark, 3)
        line(d, [(a + 1 * k, y + 31), (a + 1 * k + 6, y + 31)], c if k > 0 else dark, 3)
    poly(d, ((x + 92, y - 17), (x + 104, y - 16), (x + 113, y - 10), (x + 111, y - 7), (x + 94, y - 8)), c)
    oval(d, x + 99, y - 13, 1.7, "#5A1626")


def vase(d, x, y):
    """A black and orange vase; x is the middle, y the foot."""
    prof = [(8, 0), (6, -4), (13, -13), (16.5, -23), (14, -31), (6, -36), (6, -41), (10, -44)]
    poly(d, [(x - a, y + b) for a, b in prof] + [(x + a, y + b) for a, b in reversed(prof)], "#E07A3F")
    for r, b, h in ((15, -18, 3), (15.8, -28, 3)):
        box(d, x - r, y + b, 2 * r, h, "#2B1A17")
    for i in range(5):
        poly(d, ((x - 13 + i * 5.4, y - 19), (x - 10.4 + i * 5.4, y - 25), (x - 7.8 + i * 5.4, y - 19)), "#2B1A17")
    for k in (-1, 1):
        line(d, [(x + 6 * k, y - 40), (x + 18 * k, y - 38), (x + 15 * k, y - 28)], "#2B1A17", 2.4)


def frame(d, x, y, w, h):
    box(d, x - 5, y - 5, w + 10, h + 10, DARK)
    box(d, x - 4, y - 4, w + 8, h + 8, GOLD)
    box(d, x - 1, y - 1, w + 2, h + 2, DARK)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#7E2036", "#57121F")
    for q in range(0, W, 48):                                                                                     # the damask of the wall
        for r in (16, 44, 100):
            poly(d, ((q + 24, r - 7), (q + 29, r), (q + 24, r + 7), (q + 19, r)), "#8A2A41")
    frame(d, 690, 12, 66, 40)                                                                                     # a landscape
    gradient(im, 690, 12, 66, 24, "#6EC5E9", "#FFE3A3")
    oval(d, 740, 23, 5, "#FFF1B8")
    poly(d, ((690, 40), (708, 22), (722, 36), (734, 27), (756, 42), (756, 52), (690, 52)), "#3C8D5A")
    poly(d, ((690, 52), (690, 45), (724, 42), (756, 48), (756, 52)), "#F2B84B")
    frame(d, 786, 10, 36, 44)                                                                                     # an abstract picture
    box(d, 786, 10, 36, 44, "#F7F0DC")
    for a in ((786, 10, 14, 18, "#E4452F"), (804, 10, 18, 10, "#2E6FBE"), (804, 34, 18, 20, "#F4C531"), (786, 42, 14, 12, "#1E1E1E")):
        box(d, *a)
    box(d, 1152, 50, 60, 12, "#EADBC0")                                                                           # the plinths and what stands on them
    vase(d, 1182, 50)
    box(d, 868, 52, 230, 10, "#EADBC0")
    bones(d, 968, 20)
    box(d, 0, 58, W, 3, GOLD)
    box(d, 0, 61, W, 51, "#6B1A2D")
    write(d, 24, 30, title, fit(d, title, "georgiab.ttf,timesbd.ttf", 26, 640), "#FFF3D6")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x + 2, y + 3, w, h, "#3C0C17")
        box(d, x, y, w, h, DARK)
        box(d, x + 1, y + 1, w - 2, h - 2, "#F0C566" if on else GOLD)
        box(d, x + 5, y + 5, w - 10, h - 10, DARK)
        box(d, x + 6, y + 6, w - 12, h - 12, "#B3243E" if on else "#FFF8E8")
        if not on:
            box(d, x + 6, y + h - 10, w - 12, 4, c)
        for a, b in ((x + 3, y + 3), (x + w - 3, y + 3), (x + 3, y + h - 3), (x + w - 3, y + h - 3)):
            oval(d, a, b, 1.6, "#FFE9B0")
    box(d, 0, 112, W, 8, "#3C0C17")                                                                                # the skirting board
    box(d, 0, 112, W, 2, GOLD)
    box(d, 0, 120, W, H, st["BG"])
