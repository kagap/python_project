"""An isometric city in five flat colours: blocks, trams, gum trees and tiny walkers. The first page is a city whose towers are the data, and the day turns to night from page to page; the pages are street signs on one post."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, font, oval, write

TERRA, CREAM, GUM, NAVY, OCHRE = "#C8553D", "#F6E7C8", "#6F9A82", "#1E2F4F", "#E5A73B"
SANS, SEMI = "TCB_____.TTF,GILB____.TTF,trebucbd.ttf", "TCM_____.TTF,GIL_____.TTF,trebuc.ttf"
SKY = dict(week="#F3DDB3", morning="#F7D3B0", places="#A9C6AE", months="#D9785A", midnight="#16233F", details="#F6E7C8", about="#F6E7C8")
STYLE = dict(tab_boxes=[[1144 if i % 2 else 1158, 96 + i * 48, 108, 32] for i in range(7)], tab_size=11, body=[48, 110, 1070, 520], font="Trebuchet MS", NAVY=NAVY, TEAL=GUM, ACCENT=TERRA, INK=NAVY, MUTED="#3C4A63", BG=CREAM, CARD="#FFF9EA", EDGE="#D9C79E",
             nav_text=CREAM, nav_active_text=NAVY, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFF9EA", "#F0C98F", TERRA), heat_text="ink", donut_bottom=True, series=[NAVY, TERRA, GUM, OCHRE, "#8C6A5D", "#4F7CAC", "#B58A3C", "#7A4B6A"])
C30, S30 = math.cos(math.radians(30)), .5


def tone(c, f, to="#0C1630"):
    """f > 1 towards white, f < 1 towards the night colour."""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [255] * 3 if f > 1 else [int(to[i:i + 2], 16) for i in (1, 3, 5)]
    t = f - 1 if f > 1 else 1 - f
    return "#" + "".join(f"{round(p + (q - p) * t):02X}" for p, q in zip(a, b))


class Iso:
    """x runs up to the right, y runs down to the right, z up. u = the size of one unit in points of the page."""
    def __init__(self, d, ox, oy, u, light=1.0):
        self.d, self.ox, self.oy, self.u, self.light = d, ox, oy, u, light

    def p(self, x, y, z=0):
        return self.ox + (x + y) * C30 * self.u, self.oy + (y - x) * S30 * self.u - z * self.u

    def face(self, pts, c):
        self.d.polygon([(a * S, b * S) for a, b in (self.p(*q) for q in pts)], fill=tone(c, self.light) if self.light != 1 else c)

    def slab(self, x, y, w, k, c, z=0):
        self.face(((x, y, z), (x + w, y, z), (x + w, y + k, z), (x, y + k, z)), c)

    def block(self, x, y, w, k, h, c, z=0, top=None):
        self.face(((x, y, z), (x, y + k, z), (x, y + k, z + h), (x, y, z + h)), tone(c, .74))                       # the side in shade, left
        self.face(((x, y + k, z), (x + w, y + k, z), (x + w, y + k, z + h), (x, y + k, z + h)), c)                  # the side in light, right
        self.slab(x, y, w, k, top or tone(c, 1.32), z + h)

    def windows(self, x, y, w, k, h, c, nx, ny, nz, r=None, lit=None, z=0):
        for j in range(nz):
            a, b = z + h * (j + .3) / nz, z + h * (j + .78) / nz
            for i in range(nx):
                q = lit if r and lit and r.random() < .45 else c
                x0, x1 = x + w * (i + .25) / nx, x + w * (i + .75) / nx
                pts = ((x0, y + k, a), (x1, y + k, a), (x1, y + k, b), (x0, y + k, b))
                self.d.polygon([(e * S, f * S) for e, f in (self.p(*t) for t in pts)], fill=q)
            for i in range(ny):
                q = lit if r and lit and r.random() < .45 else tone(c, .85)
                y0, y1 = y + k * (i + .25) / ny, y + k * (i + .75) / ny
                pts = ((x, y0, a), (x, y1, a), (x, y1, b), (x, y0, b))
                self.d.polygon([(e * S, f * S) for e, f in (self.p(*t) for t in pts)], fill=q)

    def tree(self, x, y, s=1.0, c=GUM):
        a, b = self.p(x, y)
        q, u = (lambda e: tone(e, self.light) if self.light != 1 else e), 13 * s
        self.d.ellipse(((a - u * .8) * S, (b - u * .3) * S, (a + u * .8) * S, (b + u * .3) * S), fill=q(tone(SHADE, 1)))
        self.d.line((a * S, b * S, a * S, (b - u * 1.6) * S), fill=q("#8C6A5D"), width=round(2.4 * s * S))
        oval(self.d, a, b - u * 1.9, u, q(tone(c, .8)))
        oval(self.d, a + u * .22, b - u * 2.1, u * .72, q(c))

    def person(self, x, y, c, s=1.0):
        a, b = self.p(x, y)
        walker(self.d, a, b, c, s)

    def tram(self, x, y, n=2, c=GUM, glass=CREAM, along=1.0):
        for i in reversed(range(n)):
            e = x + i * 2.55 * along
            self.block(e, y, 2.4 * along, .8, .75, c, z=.12, top=CREAM)
            self.windows(e, y, 2.4 * along, .8, .75, glass, 5, 1, 1, z=.16)


SHADE = "#C9B78F"


def walker(d, a, b, c, s=1.0, skin="#E9B48C"):
    d.ellipse(((a - 4 * s) * S, (b - 1.4 * s) * S, (a + 5 * s) * S, (b + 1.6 * s) * S), fill=tone(SHADE, .82, "#6B5A3A"))
    for q in (-1.8, 1.8):
        d.line((a * S, (b - 6 * s) * S, (a + q * s) * S, b * S), fill=NAVY, width=max(1, round(1.7 * s * S)))
    d.rounded_rectangle(((a - 2.5 * s) * S, (b - 12.5 * s) * S, (a + 2.5 * s) * S, (b - 5 * s) * S), radius=2.2 * s * S, fill=c)
    oval(d, a, b - 14.6 * s, 2.3 * s, skin)


def signs(d, st, keys, active, night):
    """The post with a street sign for each page."""
    boxes = st["tab_boxes"][:len(keys)]
    post = "#8FA3B8" if night else NAVY
    d.polygon([(q * S, r * S) for q, r in ((1172, 640), (1205, 621), (1238, 640), (1205, 659))], fill=tone(SHADE, .5) if night else "#D3C197")
    box(d, 1202, 66, 6, 574, post, 2)
    oval(d, 1205, 62, 8, OCHRE)
    for (x, y, w, h), k in zip(boxes, keys):
        on, left = k == active, x < 1150
        c = OCHRE if on else (GUM if night else "#3F6B57")
        a, b = x, x + w
        tip = [(a - 12, y + h / 2), (a, y), (b, y), (b, y + h), (a, y + h)] if left else [(a, y), (b, y), (b + 12, y + h / 2), (b, y + h), (a, y + h)]
        d.polygon([((q + 2) * S, (r + 3) * S) for q, r in tip], fill="#0B1428" if night else tone(SKY.get(active, CREAM), .78))
        d.polygon([(q * S, r * S) for q, r in tip], fill=c)


def week(d, page):
    """168 towers: every hour of every day of the week, the height is the number of people an hour."""
    g, top, u = page["towers"], page["top"], 34.6
    iso = Iso(d, 58, 494, u)
    iso.block(-.55, -.55, 25.1, 8.1, .5, "#D8B98A", z=-.5, top="#FBF0D6")
    for i in range(1, 7):
        for j in range(24):
            iso.slab(j + .3, i - .02, .4, .05, "#E4D2AA")
    for j in reversed(range(24)):
        for i in range(7):
            v = g[i][j] / top * 3.5
            c = TERRA if i > 4 else NAVY if i % 2 == 0 else "#35507C"
            iso.block(j + .15, i + .15, .7, .7, max(v, .03), c)
            n = int(v / .3)
            if n > 1:
                iso.windows(j + .15, i + .15, .7, .7, v, tone(c, 1.38), 2, 2, n)
    for i, n in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
        x, y = iso.p(-.62, i + .5)
        write(d, x - 4, y + 21, n, font(SANS, 11.5), TERRA if i > 4 else NAVY, "rm")
    for j in (0, 4, 8, 12, 16, 20, 23):
        x, y = iso.p(j + .5, 7.75)
        write(d, x + 2, y + 14, f"{j}h", font(SANS, 11.5), NAVY, "mm")
    r = random.Random(4)
    for _ in range(26):
        j = r.uniform(0, 24)
        iso.person(j, 7.28, r.choice((TERRA, GUM, OCHRE, "#FFFFFF", NAVY)), .8)


def street(d, y0, light, r, walkers, night=False):
    """A road at the foot of the page, seen at the same angle, with kerbs, a tram and people."""
    q = lambda c: tone(c, light) if light != 1 else c
    d.polygon([(a * S, b * S) for a, b in ((0, y0), (W, y0), (W, H), (0, H))], fill=q("#E9D5A9"))
    d.rectangle((0, (y0 + 26) * S, W * S, (y0 + 82) * S), fill=q("#8D8F98"))
    for x in range(-10, W, 46):
        d.polygon([(a * S, b * S) for a, b in ((x, y0 + 56), (x + 24, y0 + 56), (x + 20, y0 + 59), (x - 4, y0 + 59))], fill=q(CREAM))
    for x in range(330, 460, 20):                                                 # the crossing
        d.polygon([(a * S, b * S) for a, b in ((x + 30, y0 + 28), (x + 41, y0 + 28), (x + 11, y0 + 80), (x, y0 + 80))], fill=q("#FFFFFF"))
    for x, y in walkers:
        walker(d, x, y, r.choice((TERRA, GUM, OCHRE, "#FFFFFF", "#4F7CAC")), 1.25)


def corner(iso, r, lit=None, glass="#F7E3B8"):
    """A block of the city: five houses round a courtyard of trees."""
    iso.block(-.4, -.4, 8.8, 7.8, .25, "#C9AE7C", z=-.25, top="#EBD9AE")
    for x, y, w, k, h, c, nx, ny, nz in ((5.4, .2, 2.6, 2.2, 7.4, NAVY, 5, 4, 12), (2.4, .2, 2.6, 2, 5.2, CREAM, 5, 4, 8), (0, .2, 2, 2, 3.4, TERRA, 4, 4, 5),
                                       (5.9, 2.8, 2.1, 1.9, 4.2, OCHRE, 4, 4, 6), (0, 2.8, 1.9, 1.7, 5.6, GUM, 4, 3, 9), (5.6, 5, 2.4, 1.8, 2.4, CREAM, 5, 4, 3), (2.7, 5, 2.5, 1.8, 3.2, TERRA, 5, 4, 4), (0, 5, 2.2, 1.8, 1.8, "#4F7CAC", 4, 4, 2)):
        iso.block(x, y, w, k, h, c)
        iso.windows(x, y, w, k, h, glass if c != CREAM else "#7C93B0", nx, ny, nz, r, lit)
        iso.block(x + w * .3, y + k * .3, w * .3, k * .3, .35, tone(c, .9), z=h)
    for x, y in ((3, 3.4), (4, 3.2), (5, 3.8), (3.6, 4.2)):
        iso.tree(x, y, .8)


def scene(im, d, st, keys, active, title, data):
    page = st["pages"].get(active, {})
    f, r, night = page.get("facts", {}), random.Random(7), active == "midnight"
    box(d, 0, 0, W, H, SKY.get(active, CREAM))
    if active == "week":
        oval(d, 1010, 40, 250, "#F8E8C6")
        week(d, page)
        write(d, 42, 66, "A week", font(SANS, 70), NAVY)
        write(d, 42, 128, "in Melbourne", font(SANS, 50), TERRA)
        write(d, 44, 172, "Every tower is one hour of the week. The taller", font(SEMI, 17), NAVY)
        write(d, 44, 193, "it is, the more people walk past a sensor.", font(SEMI, 17), NAVY)
    elif active == "morning":
        oval(d, 1010, 210, 150, "#FBE6C4")
        write(d, 44, 76, "8 am", font(SANS, 96), TERRA)
        write(d, 262, 58, f["line1"], font(SANS, 32), NAVY)
        write(d, 262, 94, f["line2"], font(SANS, 32), NAVY)
        street(d, 616, 1, r, [])
        iso = Iso(d, 690, 716, 30)
        iso.tram(0, 0, 0)
        for i in range(3):                                                        # a tram along the road
            x = 640 + i * 118
            box(d, x, 634, 114, 34, GUM, 5); box(d, x, 634, 114, 5, CREAM, 2)
            for j in range(6):
                box(d, x + 8 + j * 17, 643, 13, 11, "#DCEBE3", 1)
            box(d, x + 14, 667, 20, 5, NAVY, 2); box(d, x + 80, 667, 20, 5, NAVY, 2)
        for i in range(f["work"]):                                                # the people of a working day and of the weekend, in the ratio of the data
            walker(d, 44 + (i % 17) * 15 + r.uniform(-3, 3), 634 + (i // 17) * 26 + r.uniform(-3, 3), NAVY, 1.1)
        for i in range(f["rest"]):
            walker(d, 1000 + 30 + (i % 9) * 14 + r.uniform(-3, 3) - 10, 690 + (i // 9) * 18 + r.uniform(-2, 2), TERRA, 1.1)
    elif active == "places":
        iso = Iso(d, 640, 700, 34)
        d.polygon([(a * S, b * S) for a, b in ((0, 640), (560, 720), (0, 720))], fill="#8FB298")
        for x0 in (118, 560):                                                     # the legs of the billboard
            box(d, x0, 560, 12, 130, NAVY)
        d.line((124 * S, 690 * S, 566 * S, 600 * S), fill=NAVY, width=4 * S); d.line((124 * S, 600 * S, 566 * S, 690 * S), fill=NAVY, width=4 * S)
        d.polygon([(a * S, b * S) for a, b in ((36, 44), (50, 34), (672, 34), (658, 44))], fill="#3A4C6E")
        d.polygon([(a * S, b * S) for a, b in ((658, 44), (672, 34), (672, 594), (658, 604))], fill="#14213A")
        box(d, 36, 44, 622, 560, NAVY); box(d, 44, 52, 606, 544, "#FFF9EA")
        for i in range(5):
            box(d, 110 + i * 116, 26, 3, 20, NAVY); box(d, 100 + i * 116, 22, 26, 7, OCHRE, 3)
        for i in range(24):
            walker(d, 30 + r.uniform(0, 640), 700 + r.uniform(-14, 14), r.choice((TERRA, OCHRE, "#FFFFFF", NAVY)), 1.3)
        write(d, 700, 74, f["first"], fit(d, f["first"], SANS, 50, 420), NAVY)
        write(d, 702, 120, f["what"], font(SANS, 21), NAVY)
        write(d, 702, 146, f["more"], font(SEMI, 18), NAVY)
        box(d, 700, 184, 420, 440, "#BFD6C1")
        for i in range(1, 9):                                                     # a plain street grid under the map, not a real plan
            d.line((700 * S, (184 + i * 49) * S, 1120 * S, (184 + i * 49) * S), fill="#B2CCB6", width=3 * S); d.line(((700 + i * 47) * S, 184 * S, (700 + i * 47) * S, 624 * S), fill="#B2CCB6", width=3 * S)
        for x, y in ((694, 640), (1120, 640), (904, 640)):
            oval(d, x + 4, y + 6, 15, "#4F7A63"); oval(d, x + 8, y + 2, 10, GUM)
    elif active == "months":
        for i, c in enumerate(("#DE8663", "#E69B70", "#EEB283")):
            box(d, 0, 330 + i * 80, W, 420, c)
        oval(d, 945, 236, 84, "#F8D9A0")
        write(d, 44, 74, f["big"], font(SANS, 66), CREAM)
        write(d, 46, 124, f["small"], fit(d, f["small"], SANS, 27, 1050), NAVY)
        d.rectangle((0, 640 * S, W * S, H * S), fill="#7C3B33")
        for row, y in ((0, 672), (1, 700)):                                       # low houses in the evening at the foot
            for i in range(24):
                h = r.uniform(.5, 1.7) if row else r.uniform(1.2, 2.6)
                c, iso = r.choice(("#A34A3A", "#5E3A52", "#8F5A4A", "#C98A4B", "#4F6B62")), Iso(d, -30 + i * 56 + row * 28, y, 15, .86)
                iso.block(0, 0, 1.9, 1.9, h, c)
                iso.windows(0, 0, 1.9, 1.9, h, "#5A2F38", 3, 3, max(1, int(h * 1.4)), r, "#F8D9A0")
    elif active == "midnight":
        for i in range(70):
            oval(d, r.uniform(0, W), r.uniform(0, 330), r.uniform(.5, 1.3), "#9DB2D0")
        oval(d, 1010, 118, 76, "#F6E7C8"); oval(d, 985, 104, 13, "#E4D2AA"); oval(d, 1036, 140, 19, "#E4D2AA"); oval(d, 1028, 86, 8, "#E4D2AA")
        corner(Iso(d, 672, 560, 27, .62), r, "#FFD36B", "#33456B")
        iso = Iso(d, 672, 560, 27)
        write(d, 44, 74, "Midnight", font(SANS, 84), "#FFD36B")
        write(d, 46, 134, f["line"], font(SANS, 25), CREAM)
    else:
        write(d, 48, 62, "All the rows" if active == "details" else "About the count", font(SANS, 52), NAVY)
        box(d, 40, 102, 1086, 536, "#FFF9EA")
        box(d, 0, 676, W, 44, "#EBD9AE")
        for i in range(60):
            walker(d, 20 + i * 21 + r.uniform(-7, 7), 698 + r.uniform(-8, 12), r.choice((TERRA, GUM, OCHRE, "#FFFFFF", NAVY)), 1.1)
    signs(d, st, keys, active, night)
