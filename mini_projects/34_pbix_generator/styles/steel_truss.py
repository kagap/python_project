"""A constructor set: perforated enamel strips, brass screws and nuts. A green pylon at the left holds the pages (screw heads); from it a truss bridge starts that gets more bays from page to page and carries the charts."""
import math

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

RED, GREEN, BRASS, CREAM, NAVY, INK, SKY = "#CC2A1D", "#1B6B42", "#DDA63A", "#FFF6DF", "#1A2E55", "#1C2529", "#CBE3DF"
CARDB = "#F2D9A0"
F, FB = "GILSANUB.TTF,ariblk.ttf", "trebucbd.ttf"
X0 = 116
FIELD = dict(age=SKY, map=CARDB, parts=RED, traffic="#F7C9B6", giants=NAVY, details="#EFE8D4", about="#EFE8D4")
STYLE = dict(tab_boxes=[[12, 47 + i * 98, 92, 28] for i in range(7)], tab_size=11, body=[142, 104, 1112, 486], font="Trebuchet MS", NAVY=NAVY, TEAL=GREEN, ACCENT=RED, INK=INK, MUTED="#3C484D", BG=CREAM, CARD=CREAM, EDGE=CREAM,
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True, heat=("#FFFFFF", "#F6D88C", "#DDA63A"), heat_text="ink", donut_bottom=True,
             series=[RED, GREEN, BRASS, NAVY, "#2F7FB5", "#8A5A2B", "#7C8A90", "#E77A2E"])


def shade(c, k):
    """Lighter (k > 0) or darker (k < 0)."""
    q = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(round(v + ((255 - v) * k if k > 0 else v * k)) for v in q)


def strip(d, x1, y1, x2, y2, w, c, hole, pitch=None):
    """One perforated strip with round ends from centre to centre; the holes show what is behind (hole)."""
    n = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / n, (y2 - y1) / n
    r = w / 2

    def bar(dx, dy, q, col):
        px, py = -uy * q, ux * q
        d.polygon([((x1 + px + dx) * S, (y1 + py + dy) * S), ((x2 + px + dx) * S, (y2 + py + dy) * S), ((x2 - px + dx) * S, (y2 - py + dy) * S), ((x1 - px + dx) * S, (y1 - py + dy) * S)], fill=col)
        oval(d, x1 + dx, y1 + dy, q, col); oval(d, x2 + dx, y2 + dy, q, col)
    bar(0, 0, r, shade(c, -.35)); bar(-.4, -.6, r - 1, shade(c, .3)); bar(.2, .3, r - 1.6, c)
    k = max(1, round(n / (pitch or w * 1.05)))
    for i in range(k + 1):
        x, y = x1 + ux * n * i / k, y1 + uy * n * i / k
        oval(d, x, y, w * .22, shade(c, -.5)); oval(d, x + w * .03, y + w * .045, w * .17, hole)


def nut(d, x, y, r, c=BRASS, turn=0.0):
    p = lambda q, dx=0, dy=0: [((x + dx + q * math.cos(turn + math.pi / 3 * i)) * S, (y + dy + q * math.sin(turn + math.pi / 3 * i)) * S) for i in range(6)]
    d.polygon(p(r), fill=shade(c, -.45)); d.polygon(p(r * .92, -.3, -.6), fill=shade(c, .35)); d.polygon(p(r * .86), fill=c)


def screw(d, x, y, r, c=BRASS, turn=.6):
    oval(d, x, y, r, shade(c, -.5)); oval(d, x - r * .04, y - r * .07, r * .92, shade(c, .4)); oval(d, x, y, r * .84, c)
    a, b = math.cos(turn) * r * .72, math.sin(turn) * r * .72
    d.line(((x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S), fill=shade(c, -.6), width=round(max(1, r * .28) * S))


def shadow(im, parts, blur=5, dx=5, dy=8, k=.33):
    """Soft shadow of the shapes that parts(draw) paints."""
    m = Image.new("L", im.size, 0); q = ImageDraw.Draw(m); parts(q)
    m = m.filter(ImageFilter.GaussianBlur(blur * S)).point(lambda v: round(v * k))
    im.paste(Image.new("RGB", im.size, "#101418"), (dx * S, dy * S), m)


def ghost(q, x1, y1, x2, y2, w):
    q.line((x1 * S, y1 * S, x2 * S, y2 * S), fill=255, width=round(w * S)); [q.ellipse(((x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S), fill=255) for x, y in ((x1, y1), (x2, y2))]


def truss(im, d, x0, x1, top, h, bays, w, hole, chord=RED, web=GREEN, middle=None):
    """A Warren truss with verticals; `middle` draws something (cars) between the web and the chords."""
    g = (x1 - x0) / bays; bot = top + h; L = []
    for i in range(bays):
        a = x0 + i * g
        L += [(a, bot, a + g / 2, top, web), (a + g / 2, top, a + g, bot, web)]
    ch = [(x0, top, x1, top, chord), (x0, bot, x1, bot, chord)]
    shadow(im, lambda q: [ghost(q, *s[:4], w) for s in L + ch])
    for s in L:
        strip(d, *s[:4], w * .84, s[4], hole)
    if middle:
        middle()
    for s in ch:
        strip(d, *s[:4], w, s[4], hole)
    for i in range(bays + 1):
        nut(d, x0 + i * g, bot, w * .42, turn=i * .5); screw(d, x0 + i * g, bot, w * .23, turn=i)
        if i < bays:
            nut(d, x0 + (i + .5) * g, top, w * .42, turn=i * .7); screw(d, x0 + (i + .5) * g, top, w * .23, turn=i * 1.3)


def plate(im, d, x, y, w, h, c, hole, rim=20, pitch=20, r=8):
    """An enamel plate with holes all round its edge."""
    shadow(im, lambda q: q.rounded_rectangle((x * S, y * S, (x + w) * S, (y + h) * S), r * S, fill=255))
    box(d, x, y, w, h, shade(c, -.35), r); box(d, x, y, w - 1.4, h - 1.8, shade(c, .3), r); box(d, x + 1.4, y + 1.6, w - 3, h - 3.6, c, r - 1)
    nx, ny = round((w - rim) / pitch), round((h - rim) / pitch)
    for i in range(nx + 1):
        for j in range(ny + 1):
            if i in (0, nx) or j in (0, ny):
                a, b = x + rim / 2 + (w - rim) * i / nx, y + rim / 2 + (h - rim) * j / ny
                oval(d, a, b, 4.3, shade(c, -.5)); oval(d, a + .5, b + .8, 3.4, hole)
    for a in (x + rim / 2, x + w - rim / 2):
        for b in (y + rim / 2, y + h - rim / 2):
            screw(d, a, b, 8.5, turn=a + b)


def lid(d, x, y, text, size, width, fill, edge, deep=5):
    """Box-lid lettering with a solid drop edge. y = base line."""
    f = fit(d, text, F, size, width)
    for i in range(deep * S, 0, -1):
        d.text((x * S + i, y * S + i), text, font=f, fill=edge, anchor="ls")
    d.text((x * S, y * S), text, font=f, fill=fill, anchor="ls")


def road(im, d, y, h):
    """The enamel road plate on the deck; the labels of the columns are read on it."""
    box(d, X0 + 2, y, 1150, h, shade(CREAM, -.45), 3); box(d, X0 + 2, y, 1149, h - 2, CREAM, 3)


def car(d, x, y, c, k=1.0):
    """A tin car, 44 wide; y = the road."""
    b = lambda a, e, w, h, col, r=0: box(d, x + a * k, y - e * k, w * k, h * k, col, r * k)
    b(8, 27, 25, 14, shade(c, -.15), 6); b(12, 24, 8, 8, "#EAF4F6", 2); b(22, 24, 8, 8, "#EAF4F6", 2); b(0, 17, 44, 12, c, 4)
    for a in (10, 34):
        oval(d, x + a * k, y - 5 * k, 5.4 * k, INK); oval(d, x + a * k, y - 5 * k, 2.2 * k, BRASS)


def pylon(im, d, st, keys, active, hole):
    shadow(im, lambda q: q.rectangle((0, 0, 104 * S, H * S), fill=255), dx=4, dy=0)
    n = 7
    for i in range(n + 1):
        y = 12 + i * 98 - 49
        strip(d, 14, y, 102, y + 98, 15, shade(GREEN, .12), hole); strip(d, 102, y, 14, y + 98, 15, shade(GREEN, .12), hole)
    for x in (12, 104):
        strip(d, x, -20, x, H + 20, 20, GREEN, hole)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        cx, cy, on = x + w / 2, y + h / 2, keys[i] == active
        if on:
            nut(d, cx, cy, 54, BRASS, .52)
        c, r = (RED, 43) if on else (BRASS, 41)
        oval(d, cx + 2, cy + 3, r, shade(GREEN, -.6)); oval(d, cx, cy, r, shade(c, -.45)); oval(d, cx - 1, cy - 2, r - 2, shade(c, .45)); oval(d, cx, cy, r - 4, shade(c, .12) if not on else c)
        for s in (-1, 1):                                           # the slot, open in the middle for the word
            box(d, cx - 4, cy + s * 27 - 8, 8, 16, shade(c, -.55), 2)


def scene(im, d, st, keys, active, title, data):
    bg = FIELD[active]; box(d, 0, 0, W, H, bg)
    if active == "age":
        lid(d, 140, 84, "HALF OF THE BRIDGES", 62, 800, RED, INK)
        lid(d, 140, 150, "ARE FROM BEFORE 1980", 62, 800, GREEN, INK)
        plate(im, d, 978, 18, 286, 148, BRASS, bg)
        truss(im, d, X0 + 6, 1262, 606, 90, 4, 28, bg)
        road(im, d, 565, 27)
    elif active == "map":
        plate(im, d, 130, 14, 826, 488, NAVY, bg)
        lid(d, 140, 562, "LOOSE IN IOWA,", 46, 560, RED, INK, 4)
        lid(d, 140, 614, "TIGHT IN NEVADA", 46, 560, GREEN, INK, 4)
        truss(im, d, X0 + 6, 950, 642, 54, 7, 18, bg)
    elif active == "parts":
        lid(d, 140, 82, "THE TRUSS IS THE WEAK PART", 60, 1110, CREAM, "#5E0E08")
        for x, y, w, h in ((130, 108, 630, 420), (772, 108, 494, 420), (130, 540, 410, 168), (552, 540, 714, 168)):
            box(d, x - 3, y - 3, w + 6, h + 6, shade(RED, -.45), 8); box(d, x, y, w, h, "#D9C79E", 6); box(d, x + 3, y + 5, w - 3, h - 5, CREAM, 6)
        truss(im, d, 580, 1238, 572, 100, 9, 19, CREAM)
    elif active == "traffic":
        lid(d, 520, 72, "QUIET ROADS,", 58, 730, GREEN, INK)
        lid(d, 520, 134, "TIRED BRIDGES", 58, 730, RED, INK)
        for a, b in ((190, 610), (780, 1210)):
            for x in (a, b):
                strip(d, x, 415, x, 470, 14, GREEN, bg)

        def cars():
            cols, m = [NAVY, BRASS, CREAM, "#2F7FB5", RED], 0
            step = (1262 - 140) / 6
            for i, n in enumerate((1, 1, 2, 3, 4, 5)):
                k = .85 if n < 5 else .8
                for j in range(n):
                    car(d, 140 + step * (i + (j + .5) / n) - 22 * k, 431, cols[m % 5], k); m += 1
        truss(im, d, X0 + 6, 1262, 389, 50, 12, 16, bg, middle=cars)
        road(im, d, 357, 24)
        plate(im, d, 130, 462, 560, 248, CREAM, bg); plate(im, d, 716, 462, 546, 248, CREAM, bg)
    elif active == "giants":
        # a hanging bridge of strips: two towers, a chain, hangers, a long truss
        y0, t1, t2, tp = 226, 560, 1060, 34
        sag = lambda x: tp + 14 + (y0 - tp - 44) * (((x - (t1 + t2) / 2) / ((t2 - t1) / 2)) ** 2 * -1 + 1)
        side = lambda x, t, e: tp + 14 + (y0 - tp - 20) * abs((x - t) / (e - t)) ** .8
        pts = [(x, sag(x)) for x in range(t1, t2 + 1, 50)]
        L = [(e, side(e, t1, 440)) for e in (440, 480, 520, 560)]; R = [(e, side(e, t2, 1262)) for e in range(1060, 1263, 50)]
        for q in (L, pts, R):
            for x, y in q[1:-1]:
                d.line((x * S, y * S, x * S, y0 * S), fill=shade(NAVY, .55), width=round(2.2 * S))
        for q in (L, pts, R):
            for (a, b), (c, e) in zip(q, q[1:]):
                strip(d, a, b, c, e, 11, BRASS, bg)
        for t in (t1, t2):
            for s in (-13, 13):
                strip(d, t + s, tp, t + s, y0 + 48, 16, GREEN, bg)
            for y in (tp + 6, tp + 70, tp + 134):
                strip(d, t - 13, y, t + 13, y, 14, GREEN, bg)
        truss(im, d, X0 + 6, 1262, y0, 30, 28, 12, bg)
    else:
        for x in range(120, W, 20):
            box(d, x, 0, .5, H, "#DCE3DA")
        for y in range(0, H, 20):
            box(d, 116, y, W, .5, "#DCE3DA")
        box(d, 130, 92, 1134, 508, "#FFFDF6", 4, "#C9BE9F", 1)
        lid(d, 140, 72, "PARTS LIST" if active == "details" else "READ BEFORE BUILDING", 46, 900, RED if active == "details" else GREEN, INK, 4)
        truss(im, d, X0 + 6, 1262, 632, 48, 16 if active == "details" else 20, 15, bg)
    pylon(im, d, st, keys, active, bg)
