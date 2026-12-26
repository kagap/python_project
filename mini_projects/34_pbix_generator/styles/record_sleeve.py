"""Jazz record sleeves around 1960: two-colour blocks, big cropped instruments, lower-case type set tight and off-centre, a vinyl disc; the pages are the tracks in the grooves along the foot and a stylus stands on the open one."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, oval, write

BLACK, CREAM, ORANGE, NAVY, MUSTARD, RED, GREEN, MINT = "#14120F", "#F4EBD8", "#EE5A24", "#0F2F57", "#EDB51F", "#C3281D", "#0E6A58", "#BFD8CF"
HEAVY, DEMI = "FRAHV.TTF", "FRADM.TTF"
STYLE = dict(tab_boxes=[[50 + i * 171, 685, 156, 26] for i in range(7)], tab_size=12, body=[330, 40, 910, 590], font="Arial", NAVY=BLACK, TEAL=GREEN, ACCENT=ORANGE, INK=BLACK, MUTED="#4A443B", BG=CREAM, CARD=CREAM, EDGE=CREAM,
             nav_text="#D9D0BD", nav_active_text=MUSTARD, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FBF6EA", "#F6C25B", "#F0733A"), heat_text="ink", donut_bottom=True, series=[ORANGE, NAVY, MUSTARD, GREEN, RED, BLACK, "#6FA8B8", "#9A8C74"])


def tight(d, x, y, text, size, fill, face=HEAVY, track=0.045):
    """Lower-case type set tight; x = left, y = base line. Returns the right end."""
    f = font(face, size)
    for a, b in zip(text, text[1:] + " "):
        d.text((x * S, y * S), a, font=f, fill=fill, anchor="ls")
        x += (f.getlength(a + b) - f.getlength(b)) / S - size * track
    return x


def smooth(pts, n=40):
    """A soft line through the points (Catmull-Rom); points may carry a radius as third value."""
    p = [np.array(q, float) for q in [pts[0], *pts, pts[-1]]]
    out = []
    for a, b, c, e in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n):
            t = i / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return out + [p[-1]]


class Cut:
    """A silhouette on its own sheet (units of 1 pixel of the page at scale 1), pasted in one flat colour; what is drawn with 0 shows the ground."""

    def __init__(self, w, h, k):
        self.k = k * S
        self.m = Image.new("L", (round(w * self.k), round(h * self.k)))
        self.d = ImageDraw.Draw(self.m)

    def dot(self, x, y, r, v=255):
        k = self.k
        self.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=v)

    def tube(self, pts, v=255, n=60):
        for x, y, r in smooth(pts, n):
            self.dot(x, y, r, v)

    def poly(self, pts, v=255):
        self.d.polygon([(q[0] * self.k, q[1] * self.k) for q in pts], fill=v)

    def bar(self, x0, y0, x1, y1, v=255, r=0):
        k = self.k
        self.d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), radius=r * k, fill=v)

    def line(self, pts, w, v=0):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=v, width=max(1, round(w * self.k)), joint="curve")

    def put(self, im, cx, cy, fill, tilt=0):
        m = self.m.rotate(tilt, Image.BICUBIC, expand=True)
        im.paste(fill, (round(cx * S - m.width / 2), round(cy * S - m.height / 2)), m)


def trumpet(k):
    c = Cut(1060, 380, k)
    c.tube([(70, 150, 9), (300, 150, 10), (640, 150, 11)])                                   # lead pipe and bell pipe
    c.tube([(24, 150, 17), (40, 150, 13), (72, 150, 9)])
    top = smooth([(560, 139), (740, 136), (860, 122), (940, 88), (985, 30)])
    c.poly([tuple(q) for q in top] + [(997, 30), (997, 270)] + [(x, 300 - y) for x, y in reversed([tuple(q) for q in top])])
    c.bar(985, 24, 1001, 276, r=8)
    c.tube([(330, 150, 10), (262, 158, 10), (232, 205, 10), (262, 252, 10), (330, 260, 10), (700, 260, 10), (780, 250, 10), (812, 205, 10), (780, 160, 10), (700, 150, 10)])
    c.tube([(640, 170, 8), (668, 205, 8), (640, 240, 8)])
    for i in range(3):
        x = 440 + i * 62
        c.bar(x, 92, x + 48, 312, r=8)
        c.bar(x + 18, 40, x + 30, 96)
        c.bar(x + 5, 30, x + 43, 44, r=6)
        c.bar(x, 112, x + 48, 116, 0)
        c.bar(x, 284, x + 48, 288, 0)
        c.bar(x + 12, 312, x + 36, 324, r=4)
    c.line([(620, 134), (700, 132), (840, 119)], 3)
    c.line([(290, 262), (430, 262)], 3)
    return c


def sax(k):
    c = Cut(760, 1060, k)
    c.tube([(40, 196, 9), (92, 168, 17), (130, 142, 12)])                                    # mouthpiece, neck
    c.tube([(120, 148, 11), (190, 92, 14), (262, 78, 17), (312, 124, 20), (322, 190, 22)])
    c.bar(294, 186, 352, 206, r=5)
    c.tube([(323, 200, 24), (332, 400, 36), (342, 620, 50), (354, 800, 62), (410, 925, 70), (505, 940, 76), (578, 850, 84), (604, 700, 92), (620, 560, 104), (640, 470, 122)])
    bell = [(505, 452), (520, 418), (650, 392), (780, 372), (775, 400), (757, 470), (640, 520)]
    c.poly(bell)
    c.line([(512, 446), (640, 424), (766, 402)], 5)
    for i, y in enumerate((262, 318, 374, 458, 520, 582, 660, 730)):                         # keys
        r = 17 + i * 2.6
        x = 326 + (y - 200) * 0.045
        c.dot(x, y, r + 4, 0)
        c.dot(x, y, r)
        c.dot(x, y, r * 0.55, 0)
        c.dot(x, y, r * 0.42)
    c.line([(392, 262), (424, 760)], 5)
    for x, y, r in ((590, 800, 40), (612, 660, 40), (440, 935, 34)):
        c.dot(x, y, r + 4, 0)
        c.dot(x, y, r)
        c.line([(x - r * 0.6, y), (x + r * 0.6, y)], 4)
    for x0, y0, x1, y1 in ((262, 300, 300, 340), (268, 430, 300, 480)):
        c.tube([(x0, y0, 7), ((x0 + x1) / 2 - 8, (y0 + y1) / 2, 8), (x1, y1, 7)])
    return c


def bass(k):
    c = Cut(700, 1500, k)
    half = smooth([(28, 470), (58, 540), (150, 612), (214, 700), (206, 800), (160, 862), (150, 930), (186, 1000), (256, 1080), (292, 1200), (272, 1320), (200, 1410), (100, 1448), (0, 1454)])
    c.poly([(350 + x, y) for x, y in half] + [(350 - x, y) for x, y in reversed([tuple(q) for q in half])])
    c.bar(328, 130, 372, 560)
    c.tube([(350, 140, 24), (350, 80, 30), (368, 44, 24), (350, 30, 16)])
    for y in (66, 108):
        c.bar(276, y, 424, y + 12, r=6)
        c.dot(276, y + 6, 14)
        c.dot(424, y + 6, 14)
    for s in (-1, 1):
        c.tube([(350 + s * 84, 868, 11), (350 + s * 70, 890, 6), (350 + s * 88, 960, 9), (350 + s * 112, 1040, 6), (350 + s * 98, 1064, 11)], 0)
        c.line([(350 + s * 72, 970), (350 + s * 106, 958)], 3)
    c.poly([(290, 1010), (298, 984), (402, 984), (410, 1010), (390, 1004), (310, 1004)], 0)
    c.poly([(322, 1130), (378, 1130), (366, 1370), (334, 1370)], 0)
    c.poly([(327, 1135), (373, 1135), (362, 1365), (338, 1365)])
    for i in range(4):
        c.line([(337 + i * 8.6, 140), (326 + i * 16, 990), (333 + i * 11.3, 1140)], 2.6)
    return c


def disc(im, cx, cy, R, label, left=None, shadow=True):
    """A vinyl record with grooves and a shine; left = the edge of the sleeve that covers what lies to the left of it."""
    n = round(R * S)
    y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(float)
    r = np.hypot(x, y) / S
    a = np.arctan2(y, x)
    g = 20 + 3.5 * np.sin(r * 2 * math.pi / 1.9) + 22 * np.clip(np.cos(2 * (a - 0.72)), 0, 1) ** 26 + 7 * np.clip(np.cos(2 * (a + 0.6)), 0, 1) ** 12
    g = np.where((r > R - 5) | (r < R * 0.27), 17, g)
    pic = Image.fromarray(np.stack([g, g * 0.95, g * 0.9], 2).clip(0, 255).astype("uint8"))
    m = Image.fromarray(((r <= R) * 255).astype("uint8"))
    at = (round(cx * S) - n, round(cy * S) - n)
    keep = im.copy() if left is not None else None
    if shadow:
        sh = Image.new("L", (W, H))
        ImageDraw.Draw(sh).ellipse((cx - R + 5, cy - R + 8, cx + R + 7, cy + R + 10), fill=120)
        im.paste("#000000", (0, 0), sh.filter(ImageFilter.GaussianBlur(7)).resize(im.size))
    im.paste(pic, at, m)
    d = ImageDraw.Draw(im)
    oval(d, cx, cy, R * 0.225, label)
    oval(d, cx, cy, R * 0.02, CREAM)
    if left is not None:
        im.paste(keep.crop((0, 0, round(left * S), H * S)), (0, 0))


def tracks(im, d, st, keys, active):
    """The foot: the edge of a huge record; every page is a band of grooves, the stylus stands on the open one."""
    R, top = 14000, 664
    d.ellipse(((W / 2 - R) * S, top * S, (W / 2 + R) * S, (top + 2 * R) * S), fill="#171411")
    for i in range(1, 13):
        y = top + 2 + i * 4.4
        d.ellipse(((W / 2 - R) * S, y * S, (W / 2 + R) * S, (y + 2 * R) * S), outline="#2B2722" if i % 3 else "#36312A", width=2)
    for i, (x, y, w, h) in enumerate(st["tab_boxes"][:len(keys)]):
        box(d, x - 10, y - 5, 5, 36, "#0B0908")
        box(d, x, y, w, h, "#171411")
        if keys[i] == active:
            box(d, x, y, w, h, "#2A231B")
            c = x + w / 2
            d.polygon([(q * S, z * S) for q, z in ((c - 16, 644), (c + 16, 644), (c + 11, 672), (c - 11, 672))], fill=BLACK)
            d.polygon([(q * S, z * S) for q, z in ((c - 13, 647), (c + 13, 647), (c + 9, 670), (c - 9, 670))], fill="#A9B0B5")
            d.polygon([(q * S, z * S) for q, z in ((c - 4, 670), (c + 4, 670), (c, 684))], fill=MUSTARD)
    x, y, w, h = st["tab_boxes"][len(keys) - 1]
    box(d, x + w + 5, y - 5, 5, 36, "#0B0908")


def wear(im):
    """Printed board: a little grain."""
    n = np.random.default_rng(60).normal(0, 3.2, (H, W))
    n = np.asarray(Image.fromarray((n * 8 + 128).clip(0, 255).astype("uint8")).resize(im.size, Image.BICUBIC), float) / 8 - 16
    im.paste(Image.fromarray((np.asarray(im, float) + n[..., None]).clip(0, 255).astype("uint8")))


def scene(im, d, st, keys, active, title, data):
    if active == "record":
        box(d, 0, 0, W, H, MINT)
        box(d, 0, 0, 930, H, CREAM)
        box(d, 0, 0, 930, 262, ORANGE)
        trumpet(0.86).put(im, 330, 196, "#C23F12", 9)
        box(d, 0, 262, 930, H, CREAM)
        tight(d, 34, 86, "75 years", 84, CREAM)
        tight(d, 98, 156, "in the grooves", 58, BLACK)
        disc(im, 930, 330, 324, ORANGE)
        write(d, 930, 304, "edge", font(DEMI, 11), BLACK, "mm")
        write(d, 930, 317, "2020 to 2024", font(DEMI, 11), BLACK, "mm")
        write(d, 930, 347, "centre", font(DEMI, 11), BLACK, "mm")
        write(d, 930, 360, "1950 to 1954", font(DEMI, 11), BLACK, "mm")
    elif active == "years":
        box(d, 0, 0, W, H, NAVY)
        box(d, 900, 0, 380, H, ORANGE)
        trumpet(0.74).put(im, 990, 282, BLACK, 45)
        box(d, 0, 0, 900, H, NAVY)
        box(d, 900, 396, 380, H, ORANGE)
        x = tight(d, 40, 92, "jazz sinks,", 88, MUSTARD)
        tight(d, 128, 160, "the machines take over", 58, CREAM)
    elif active == "styles":
        box(d, 0, 0, W, H, MUSTARD)
        box(d, 0, 0, 236, H, RED)
        bass(0.98).put(im, 110, 260, BLACK, 5)
        tight(d, 392, 74, "swing out,", 74, BLACK)
        tight(d, 726, 118, "vaporwave in", 74, RED)
        for it in st["pages"][active]["free"][:1]:
            x, y, w, h = it[:4]
            box(d, x - 10, y - 6, w + 20, h + 12, CREAM)
        x, y, w, h = st["pages"][active]["free"][1][:4]
        box(d, x - 10, y - 6, W - x + 10, h + 12, BLACK)
    elif active == "mozart":
        box(d, 0, 0, W, H, RED)
        box(d, 0, 0, 96, H, CREAM)                                                           # a keyboard seen from above
        for i in range(12):
            y = i * 58 - 20
            box(d, 0, y, 96, 1.6, BLACK)
            if i % 7 not in (2, 6):
                box(d, 0, y + 41, 60, 34, BLACK, 2)
        box(d, 792, 0, W, H, "#A51D14")
        disc(im, 1010, 190, 250, MUSTARD, left=1010)
        d.pieslice((954 * S, 134 * S, 1066 * S, 246 * S), 90, 270, fill="#A51D14")
        tight(d, 128, 92, "mozart 3,", 92, CREAM)
        tight(d, 330, 160, "elvis 1", 76, BLACK)
    elif active == "love":
        box(d, 0, 0, W, H, GREEN)
        box(d, 948, 0, 332, H, MUSTARD)
        sax(0.62).put(im, 1050, 348, BLACK, 0)
        tight(d, 22, 176, "love", 232, CREAM, track=0.06)
        tight(d, 520, 72, "80 of 1,000", 52, MUSTARD)
        x, y, w, h = st["pages"][active]["free"][1][:4]
        box(d, x - 10, y - 6, w + 20, h + 12, CREAM)
    else:
        box(d, 0, 0, W, H, CREAM)
        box(d, 0, 0, 290, H, ORANGE if active == "details" else NAVY)
        if active == "details":
            bass(0.7).put(im, 92, 360, BLACK, 4)
            tight(d, 176, 60, "all the", 34, CREAM)
            tight(d, 176, 92, "rows", 44, CREAM)
        else:
            trumpet(0.86).put(im, 150, 590, MUSTARD, 80)
            tight(d, 26, 60, "liner", 58, CREAM)
            tight(d, 60, 106, "notes", 58, CREAM)
    wear(im)
    tracks(im, d, st, keys, active)
