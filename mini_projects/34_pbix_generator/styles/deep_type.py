"""Big type posters about sharks: two flat colours a page, condensed words that fill the page, cut by a fin or bitten out by a jaw; the pages are seven fins along the left edge."""
import math

from PIL import Image, ImageChops, ImageDraw

from pbiart_scenes import H, S, W, box, font, write

RED, BONE, TURQ, INK, SAND = "#CB1B1E", "#F7EEDF", "#2CC7BA", "#0F1B2D", "#F1D7A3"
FIN_H = 102
STYLE = dict(tab_boxes=[[4, 3 + i * FIN_H + 52, 92, 26] for i in range(7)], tab_size=11, body=[196, 168, 1050, 526], font="Arial", NAVY=INK, TEAL=RED, ACCENT=RED, INK=INK, MUTED="#3C4656", BG=BONE, CARD=BONE, EDGE=BONE,
             nav_text=INK, nav_active_text=BONE, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(BONE, "#F6C3B8", "#EA7468"), heat_text="ink", donut_bottom=True, series=[RED, INK, TURQ, "#8A1012", "#0E7D77", "#D9A441", "#5B6678", "#EF9C8F"])
FACE = "impact.ttf"
# ground, colour of the type, colour of the resting fins
LOOK = dict(shark=(RED, BONE, BONE), spots=(TURQ, INK, "#A9EDE6"), risk=(SAND, RED, "#FBF1DA"), deep=(BONE, RED, "#F3B5AA"), half=(TURQ, INK, "#A9EDE6"), details=(SAND, RED, "#FBF1DA"), about=(BONE, RED, "#F3B5AA"))


def quad(a, b, c, n=30):
    return [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r for p, q, r in zip(a, b, c)) for t in (i / n for i in range(n + 1))]


def fin(w, h):
    """A dorsal fin that stands on y = h; its tip is at the top, swept to the right."""
    return quad((0, h), (0.52 * w, 0.42 * h), (0.93 * w, 0)) + quad((0.93 * w, 0), (0.66 * w, 0.5 * h), (w, h))[1:]


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def bite(cx, cy, r, n=17, deep=0.13):
    """The edge that a jaw leaves: arcs that meet in points."""
    return [(cx + math.cos(a) * q, cy + math.sin(a) * q) for a in (i * math.tau / 720 for i in range(720)) for q in [r * (1 - deep * (1 - abs(math.sin(n * a / 2))) ** 1.6)]]


def mask(text, x, y, w, h, face=FACE):
    """The word pressed into the box exactly, as a mask of the whole page."""
    f = font(face, 260)
    a, b, c, e = f.getbbox(text)
    t = Image.new("L", (c - a, e - b), 0)
    ImageDraw.Draw(t).text((-a, -b), text, font=f, fill=255)
    m = Image.new("L", (W * S, H * S), 0)
    m.paste(t.resize((round(w * S), round(h * S)), Image.LANCZOS), (round(x * S), round(y * S)))
    return m


def big(im, text, x, y, w, h, fill, cuts=()):
    m = mask(text, x, y, w, h)
    k = ImageDraw.Draw(m)
    for c in cuts:
        poly(k, c, 0)
    im.paste(Image.new("RGB", im.size, fill), (0, 0), m)


def at(pts, x, y):
    return [(x + a, y + b) for a, b in pts]


def nav(d, keys, active, rest):
    for i, k in enumerate(keys):
        y, on = 3 + i * FIN_H, k == active
        ln = 172 if on else 122
        poly(d, [(ln * (1 - b / 100) - 1, y + a) for a, b in fin(FIN_H, 100)], INK if on else rest)


def scene(im, d, st, keys, active, title, data):
    ground, ink, rest = LOOK[active]
    box(d, 0, 0, W, H, ground)
    if active == "shark":                                           # SH, a fin for the A, RK
        big(im, "SH", 190, 34, 410, 370, ink)
        poly(d, at(fin(222, 370), 600, 34), ink)
        big(im, "RK", 836, 34, 414, 370, ink, [bite(1258, 92, 92, 13)])
        big(im, "525 KINDS", 806, 452, 444, 104, ink)
    elif active == "spots":
        big(im, "96", 190, 26, 250, 222, ink, [at(fin(140, 132), 262, 122)])
        big(im, "KINDS IN", 466, 26, 300, 66, ink)
        big(im, "ONE SQUARE", 466, 104, 396, 66, ink)
        for x, c, t in ((196, "#C9F5F0", "1 to 19 kinds"), (320, "#0B6F6C", "20 to 39"), (418, INK, "40 and more")):
            d.ellipse((x * S, 694 * S, (x + 13) * S, 707 * S), fill=c)
            write(d, x + 20, 700.5, t, font("arialbd.ttf", 14), INK)
    elif active == "risk":                                          # an open jaw: ten teeth above are the ten hammerheads
        box(d, 0, 0, W, 62, ink)
        n, x0, w = 10, 180, 107
        for i in range(n):
            t = [(x0 + i * w + 3, 61), (x0 + (i + 1) * w - 3, 61), (x0 + (i + 0.5) * w, 182)]
            if i < 8:
                poly(d, t, ink)
            else:
                d.line([(a * S, b * S) for a, b in (t[0], t[2], t[1])], fill=ink, width=4 * S, joint="curve")
        box(d, 0, 676, W, 44, ink)
        for i in range(15):
            poly(d, [(x0 + i * 72, 677), (x0 + i * 72 + 72, 677), (x0 + i * 72 + 36, 628)], ink)
        big(im, "8 IN 10", 196, 212, 480, 214, ink)
    elif active == "deep":
        big(im, "DEEP", 190, 28, 410, 664, ink, [bite(640, 372, 118, 15), at(fin(150, 170), 226, 524)])
    elif active == "half":                                          # the word is cut in two and the halves slide apart
        m = mask("HALF", 196, 40, 560, 290)
        for up, dx, dy in ((True, 14, -10), (False, -6, 12)):
            k = Image.new("L", im.size, 0)
            poly(ImageDraw.Draw(k), [(0, 0), (W, 0), (W, 60), (0, 330)] if up else [(0, 330), (W, 60), (W, H), (0, H)], 255)
            part = ImageChops.offset(ImageChops.multiply(m, k), dx * S, dy * S)
            im.paste(Image.new("RGB", im.size, ink), (0, 0), part)
    else:
        word = "EVERY COUNT" if active == "details" else "READ THIS FIRST"
        big(im, word, 196, 30, 700, 112, ink, [at(fin(128, 84), 560, 60)])
    nav(d, keys, active, rest)
