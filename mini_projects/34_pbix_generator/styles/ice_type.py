"""White on white: letters and floes cut from ice, with pale blue sides and shadows, and very small black penguins that stand on them; orange is only for beaks and for the one thing to look at. The pages are a queue of penguins."""
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, gradient, tabs, write

INK, DEEP, ORANGE, PALE = "#14202B", "#3F5F78", "#E8590C", "#B7D3E4"
STYLE = dict(tab_boxes=[[618 + i * 93, 693, 92, 22] for i in range(7)], tab_size=11, body=[48, 96, 1184, 530], font="Segoe UI", NAVY=INK, TEAL="#2F6F98", ACCENT=ORANGE, INK=INK, MUTED="#43586A", BG="#F3F8FB", CARD="#FFFFFF", EDGE="#FFFFFF",
             nav_text="#24465F", nav_active_text="#B63E00", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#CFE3EF", "#F0955C"), heat_text="ink", donut_bottom=True, series=[INK, ORANGE, "#2F6F98", "#7FB2D0", "#5B6B78", "#B7D3E4", "#F0955C", "#43586A"])
HEAVY, LIGHT, SEMI = "ariblk.ttf", "segoeuil.ttf,segoeui.ttf", "seguisb.ttf,segoeuib.ttf"


def mixed(a, b, t):
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return tuple(round(x + (y - x) * t) for x, y in zip(p, q))


def carve(im, shape, depth, dx=0.0, top="#FFFFFF", light="#CFE4F0", dark="#7FB0CF", shadow=0.55):
    """A block of ice: shape(draw, x, y, fill) draws the flat top; the sides go down by `depth`, a soft blue shadow lies under it."""
    m = Image.new("L", im.size, 0)
    shape(ImageDraw.Draw(m), dx * depth + 10, depth + 14, 255)
    m = m.filter(ImageFilter.GaussianBlur(11 * S)).point(lambda v: int(v * shadow))
    im.paste(Image.new("RGB", im.size, "#8FBAD6"), (0, 0), m)
    d = ImageDraw.Draw(im)
    n = max(2, round(depth * S / 2))
    for k in range(n, 0, -1):
        t = k / n
        shape(d, dx * depth * t, depth * t, mixed(light, dark, t))
    shape(d, 0, 0, top)
    return d


def floe(pts):
    return lambda d, x, y, fill: d.polygon([((a + x) * S, (b + y) * S) for a, b in pts], fill=fill)


def letters(x, y, text, size, names=HEAVY, anchor="ls", gap=0):
    f = font(names, size)

    def shape(d, ox, oy, fill):
        px = x
        for c in text:
            d.text(((px + ox) * S, (y + oy) * S), c, font=f, fill=fill, anchor=anchor, stroke_width=0 if (ox, oy) == (0, 0) else round(1.1 * S), stroke_fill=fill)
            px += d.textlength(c, font=f) / S + gap
    return shape


def rough(x0, y0, x1, y1, seed, jag=14, step=70):
    """A floe: a box with an uneven, cut edge."""
    r = random.Random(seed)
    j = lambda: r.uniform(-jag, jag)
    n, k = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step))
    pts = [(x0 + (x1 - x0) * i / n + j() * 0.6, y0 + j()) for i in range(n)] + [(x1 + j(), y0 + (y1 - y0) * i / k + j() * 0.6) for i in range(k)]
    return pts + [(x1 - (x1 - x0) * i / n + j() * 0.6, y1 + j()) for i in range(n)] + [(x0 + j(), y1 - (y1 - y0) * i / k + j() * 0.6) for i in range(k)]


BODY = [(0.04, 0.97), (0.12, 0.93), (0.15, 0.86), (0.15, 0.78), (0.175, 0.69), (0.215, 0.57), (0.235, 0.40), (0.21, 0.20), (0.13, 0.07), (0, 0.04), (-0.12, 0.06), (-0.22, 0.02), (-0.215, 0.15), (-0.235, 0.33), (-0.225, 0.5), (-0.18, 0.66), (-0.12, 0.77), (-0.095, 0.86), (-0.05, 0.94)]
BELLY = [(0.10, 0.75), (0.165, 0.60), (0.185, 0.40), (0.16, 0.20), (0.08, 0.08), (-0.02, 0.08), (-0.09, 0.20), (-0.11, 0.40), (-0.07, 0.58), (0.01, 0.71)]
BACK = [(-0.15, 0.65), (-0.25, 0.50), (-0.32, 0.31), (-0.29, 0.27), (-0.21, 0.38), (-0.14, 0.52)]
FRONT = [(0.18, 0.65), (0.27, 0.50), (0.33, 0.31), (0.30, 0.27), (0.23, 0.38), (0.17, 0.52)]


def smooth(p, n=8):
    """A closed soft line through the points."""
    out = []
    for i in range(len(p)):
        a, b, c, e = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in (0, 1)))
    return out


def penguin(d, x, y, h, look=1, black=INK, beak=ORANGE, white="#FFFFFF", wave=0.0, shade=True):
    """A penguin that stands at (x, y), h high; look = 1 right, -1 left; wave = 1 lifts the flippers."""
    p = lambda pts, fill: d.polygon([((x + a * h * look) * S, (y - b * h) * S) for a, b in pts], fill=fill)
    e = lambda cx, cy, rx, ry, fill: d.ellipse(((x + (cx * look - rx) * h) * S, (y - (cy + ry) * h) * S, (x + (cx * look + rx) * h) * S, (y - (cy - ry) * h) * S), fill=fill)
    lift = lambda pts: [(a + (0.13 if a > 0 else -0.13) * wave * (0.65 - b) / 0.38, b + wave * (0.65 - b) * 0.8) for a, b in pts]
    if shade:
        e(0.2 * look, 0.0, 0.36, 0.045, "#BCD6E6")
    e(-0.07, 0.03, 0.09, 0.03, beak)
    e(0.12, 0.03, 0.09, 0.03, beak)
    p(smooth(lift(BACK)), black)
    p(smooth(BODY), black)
    p(smooth(BELLY), white)
    p(smooth(lift(FRONT)), black)
    p([(0.12, 0.905), (0.30, 0.845), (0.13, 0.80)], beak)
    e(0.07, 0.875, 0.021, 0.021, white)
    if h > 200:
        e(0.076, 0.875, 0.011, 0.011, black)


def lines(d, x, y, text, size, fill=DEEP, names="segoeui.ttf", step=1.32):
    for i, t in enumerate(text.split("\n")):
        write(d, x, y + i * size * step, t, font(names, size), fill)


def queue(im, st, keys, active):
    """The ledge at the foot of the page and the queue on it; the penguin of the open page steps out."""
    d = carve(im, floe([(-20, 671), (90, 667), (300, 672), (560, 666), (800, 671), (1040, 667), (W + 20, 670), (W + 20, 690), (-20, 690)]), 60, light="#E3F0F7", dark="#B9D7E8", shadow=0.3)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on = keys[i] == active
        if on:
            box(d, x + 3, y + 21, w - 6, 3, ORANGE)
        penguin(d, x + w / 2, 685 if on else 683, 52 if on else 34, -1, wave=1 if on else 0, beak=ORANGE if on else "#5B6B78")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, H, "#DCEAF3", "#EDF5F9")
    r = random.Random(4)
    if active == "ice":
        d = carve(im, floe(rough(610, 34, 1246, 612, 8, 16, 90)), 26)
        d = carve(im, letters(34, 262, "716", 262, gap=-6), 34, 0.25)
        for x, y, h, k in ((92, 72, 40, 1), (131, 72, 34, 1), (172, 72, 38, -1), (300, 72, 36, -1), (452, 72, 44, 1), (500, 72, 34, -1), (232, 262, 0, 1)):
            if h:
                penguin(d, x, y, h, k)
        lines(d, 44, 330, "breeding places of penguins in all,\nsouth of 60 degrees south", 21, INK, LIGHT)
        lines(d, 640, 66, "Where they breed", 26, INK, SEMI)
        lines(d, 640, 96, "They need the sea: the South Pole is in the empty middle.", 13)
        d.ellipse((641 * S, 584 * S, 651 * S, 594 * S), fill=INK)
        write(d, 658, 589, "one species", font("segoeui.ttf", 13), DEEP)
        d.ellipse((751 * S, 584 * S, 761 * S, 594 * S), fill=ORANGE)
        write(d, 768, 589, "two species or more", font("segoeui.ttf", 13), DEEP)
    elif active == "split":
        d = carve(im, floe([(-20, 150), (60, 142), (190, 150), (296, 143), (318, 170), (290, 214), (120, 220), (-20, 213)]), 24)
        d = carve(im, floe([(398, 146), (560, 139), (760, 147), (980, 140), (1160, 146), (W + 20, 141), (W + 20, 214), (900, 219), (640, 212), (410, 218), (384, 186)]), 24)
        for i in range(10):
            penguin(d, 26 + i * 28, 196 - 14 * (i % 2), 38, -1, black="#9DBFD4", beak="#C9DDE9", shade=False)
        for i in range(27):
            penguin(d, 424 + i * 31, 196 - 14 * (i % 2), 38, 1, **({} if i < 20 else dict(black="#9DBFD4", beak="#C9DDE9", shade=False)))
        d = carve(im, letters(22, 100, "10 of 10 fell", 44), 8, 0.2, dark="#5E97BB")
        d = carve(im, letters(396, 104, "20 of 27 grew", 72, gap=-1), 11, 0.2, dark="#5E97BB")
        lines(d, 1010, 62, "Adélie colonies watched for\n15 years or more: one penguin\nfor each, black if it grew by\nmore than 10%.", 14)
        for i, (c, t) in enumerate(((INK, "more than\ndoubled"), ("#5B6B78", "grew by\n10 to 100%"), ("#D5DEE4", "changed\nunder 10%"), ("#F5B48B", "fell by\n10 to 50%"), (ORANGE, "lost more\nthan half"))):
            box(d, 1166, 292 + i * 56, 14, 14, c)
            lines(d, 1188, 299 + i * 56, t, 13)
        lines(d, 24, 126, "near the Antarctic Peninsula", 14)
        lines(d, 404, 128, "in the Ross Sea", 14)
    elif active == "swap":
        d = carve(im, floe(rough(330, 26, 1248, 440, 21, 14, 90)), 26)
        d = carve(im, letters(26, 104, "New", 78), 14, 0.25, dark="#5E97BB")
        d = carve(im, letters(26, 184, "neigh-", 66), 14, 0.25, dark="#5E97BB")
        d = carve(im, letters(26, 256, "bours", 66), 14, 0.25, dark="#5E97BB")
        lines(d, 32, 312, "At Biscoe Point the Adélies had\n2,754 nests in 1984 and the\ngentoos none. In 2012 it was\n522 against 3,197.", 17, INK, "segoeui.ttf")
        for x, year, a, g in ((44, "1984", 28, 0), (326, "2012", 5, 32)):          # one penguin = 100 nests
            write(d, x, 486, year, font(SEMI, 20), INK)
            for i in range(a + g):
                penguin(d, x + 10 + (i % 13) * 20, 536 + (i // 13) * 42, 32, 1, beak=ORANGE if i >= a else "#5B6B78", shade=False)
        lines(d, 104, 487, "Adélies only", 13)
        lines(d, 386, 487, "5 Adélies, 32 gentoos (orange beak)", 13)
        lines(d, 44, 646, "One penguin = 100 nests", 13)
    elif active == "crowd":
        d = carve(im, letters(30, 128, "504,332", 118, gap=-2), 20, 0.25, dark="#5E97BB")
        lines(d, 668, 52, "nests at Cape Adare in 2018, the largest colony\nin the data. One small penguin = 10,000 nests.", 19, INK, LIGHT)
        d = carve(im, floe([(-20, 214), (160, 176), (420, 190), (700, 170), (900, 184), (1120, 168), (W + 20, 180), (W + 20, 262), (-20, 268)]), 18)
        for i in range(50):
            penguin(d, 34 + (i % 25) * 50 + (i // 25) * 24 + r.uniform(-7, 7), 220 + (i // 25) * 34 + r.uniform(-4, 4), 42, r.choice((-1, 1)))
    elif active == "count":
        penguin(d, 1072, 632, 560, -1)
        d = carve(im, letters(30, 104, "Count me", 84, gap=-1), 15, 0.25, dark="#5E97BB")
        lines(d, 38, 146, "Seven in ten of all 4,768 counts were made on the ground.", 20, INK, LIGHT)
    else:
        d = carve(im, letters(44, 78, "About" if active == "about" else "Details", 56), 11, 0.25, dark="#5E97BB")
    queue(im, st, keys, active)
