"""A beach seen from above: found things cut out of paper lie on the sand with their shadows, the charts are on torn paper, headlines are glued from single letters, the pages are bottle caps along the right edge."""
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import FONTS, H, S, W, box, fit, font, tabs, write

INK, RED, BLUE, GREEN, YELL, PINK, TEAL, ORANGE = "#22303C", "#D8342B", "#1F5FA8", "#1E8A5A", "#F4B81C", "#E86A92", "#14919B", "#EE7623"
PAPER, WHITE = "#FFFBF1", "#FFFFFF"
CAPS = [RED, BLUE, GREEN, ORANGE, "#7A3E9D", TEAL, "#B3245E"]
SPOT = [(1214, 58), (1232, 156), (1208, 252), (1230, 350), (1206, 448), (1230, 548), (1210, 648)]
STYLE = dict(tab_boxes=[[x - 45, y - 13, 90, 26] for x, y in SPOT], tab_size=11, body=[56, 120, 1070, 560], font="Trebuchet MS", NAVY=INK, TEAL=TEAL, ACCENT=RED, INK=INK, MUTED="#55504A", BG=PAPER, CARD=PAPER, EDGE=PAPER,
             nav_text=WHITE, nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#F9D9A0", "#D8342B"), heat_text="ink", donut_bottom=True, series=[RED, BLUE, YELL, GREEN, ORANGE, TEAL, PINK, "#7A3E9D"])


def paste(im, p, cx, cy, angle=0, lift=7):
    """Lay a cut-out on the page: turned, with a soft shadow to the lower right."""
    pad = 30 * S
    q = Image.new("RGBA", (p.width + 2 * pad, p.height + 2 * pad), (0, 0, 0, 0))
    q.paste(p, (pad, pad), p)
    if angle:
        q = q.rotate(angle, Image.BICUBIC, expand=True)
    a = q.getchannel("A")
    sh = ImageChops.offset(a, round(lift * .8 * S), round(lift * S)).filter(ImageFilter.GaussianBlur(lift * .55 * S)).point(lambda v: v * .42)
    at = (round(cx * S - q.width / 2), round(cy * S - q.height / 2))
    im.paste(Image.new("RGB", q.size, "#3A2412"), at, sh)
    im.paste(q.convert("RGB"), at, a)


def cut(w, h):
    p = Image.new("RGBA", (round(w * S), round(h * S)), (0, 0, 0, 0))
    return p, ImageDraw.Draw(p)


P = lambda *q: [(x * S, y * S) for x, y in q]


def torn(im, x, y, w, h, colour=PAPER, seed=1, angle=0, rough=3.2):
    r = random.Random(seed)
    p, d = cut(w + 16, h + 16)

    def edge(off, amp):
        o, c = [], 0
        for (ax, ay), (bx, by), (nx, ny) in (((0, 0), (w, 0), (0, 1)), ((w, 0), (w, h), (-1, 0)), ((w, h), (0, h), (0, -1)), ((0, h), (0, 0), (1, 0))):
            n = max(4, int(math.hypot(bx - ax, by - ay) / 7))
            for i in range(n):
                c = c * .6 + r.uniform(-amp, amp) * .7
                t = i / n
                o.append((8 + ax + (bx - ax) * t + nx * (off + c), 8 + ay + (by - ay) * t + ny * (off + c)))
        return o
    d.polygon(P(*edge(0, rough)), fill="#FFFFFF")
    d.polygon(P(*edge(4, rough * .6)), fill=colour)
    paste(im, p, x + w / 2, y + h / 2, angle, 6)


def sand(im, base="#E6CB9C", seed=3):
    g = np.random.default_rng(seed)
    b = np.array([int(base[i:i + 2], 16) for i in (1, 3, 5)], float)
    big = np.asarray(Image.fromarray(g.integers(0, 255, (12, 20), dtype="uint8")).resize(im.size, Image.BICUBIC), float) - 127
    mid = np.asarray(Image.fromarray(g.integers(0, 255, (180, 320), dtype="uint8")).resize(im.size, Image.BICUBIC), float) - 127
    yy, xx = np.mgrid[0:im.size[1], 0:im.size[0]]
    rip = np.sin(yy / S / 13 + np.sin(xx / S / 150) * 2.2 + big / 60) * 4
    n = big * .09 + mid * .07 + rip + g.normal(0, 9, big.shape)
    im.paste(Image.fromarray(np.clip(b + n[..., None], 0, 255).astype("uint8")))
    d, r = ImageDraw.Draw(im), random.Random(seed)
    for _ in range(900):
        x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(.5, 1.7)
        d.ellipse((x * S, y * S, (x + q) * S, (y + q) * S), fill=r.choice(["#8C6B43", "#FFF6E0", "#B08B5B", "#6E5638"]))


def cap(im, x, y, r, colour, angle=0, inner=None):
    p, d = cut(2 * r + 4, 2 * r + 4)
    c = r + 2
    d.polygon(P(*[(c + (r if i % 2 else r * .93) * math.cos(i * math.pi / 26), c + (r if i % 2 else r * .93) * math.sin(i * math.pi / 26)) for i in range(52)]), fill=colour)
    d.ellipse((*P((c - r * .8, c - r * .8))[0], *P((c + r * .8, c + r * .8))[0]), fill=inner or colour, outline="#FFFFFF", width=round(1.6 * S))
    paste(im, p, x, y, angle, 5)


def bottle(im, x, y, k, angle, body="#8CCFE0", label=RED, lid=BLUE, note=False):
    p, d = cut(70 * k, 210 * k)
    q = lambda *v: P(*[(a * k, b * k) for a, b in v])
    d.polygon(q((25, 22), (45, 22), (46, 42), (62, 66), (65, 84), (65, 192), (58, 206), (12, 206), (5, 192), (5, 84), (8, 66), (24, 42)), fill=body)
    d.rectangle((*q((22, 4))[0], *q((48, 22))[0]), fill=lid)
    if note:
        d.polygon(q((22, 76), (46, 70), (52, 176), (26, 182)), fill="#FFF6DC")
        for i in range(6):
            d.line(q((28, 90 + i * 14), (46, 87 + i * 14)), fill="#9A7B52", width=round(1.6 * k * S))
    else:
        d.rectangle((*q((5, 98))[0], *q((65, 150))[0]), fill=label)
        d.polygon(q((5, 132), (65, 112), (65, 126), (5, 146)), fill="#FFFFFF")
    d.polygon(q((13, 74), (19, 66), (19, 194), (13, 190)), fill="#FFFFFFAA")
    paste(im, p, x, y, angle, 9)


def packet(im, x, y, k, angle, colour=YELL, mark=RED):
    p, d = cut(100 * k, 134 * k)
    n = 16
    top = [(4 + 92 * i / n, 8 - 5 * (i % 2)) for i in range(n + 1)]
    bot = [(4 + 92 * i / n, 126 + 5 * (i % 2)) for i in range(n, -1, -1)]
    d.polygon(P(*[(a * k, b * k) for a, b in top + [(90, 66)] + bot + [(10, 66)]]), fill=colour)
    for b in (15, 119):
        d.line(P((5 * k, b * k), (95 * k, b * k)), fill="#FFFFFF", width=round(2 * k * S))
    d.ellipse((*P((22 * k, 36 * k))[0], *P((78 * k, 92 * k))[0]), fill=mark)
    d.ellipse((*P((36 * k, 52 * k))[0], *P((64 * k, 76 * k))[0]), fill="#FFE9A8")
    d.polygon(P((10 * k, 66 * k), (4 * k, 8 * k), (16 * k, 8 * k), (18 * k, 66 * k), (16 * k, 126 * k), (4 * k, 126 * k)), fill="#FFFFFF55")
    paste(im, p, x, y, angle, 7)


def fork(im, x, y, k, angle, colour="#FFFFFF"):
    p, d = cut(40 * k, 180 * k)
    q = lambda *v: P(*[(a * k, b * k) for a, b in v])
    for i in range(4):
        d.rounded_rectangle((*q((5 + i * 8.3, 4))[0], *q((9.6 + i * 8.3, 50))[0]), radius=2 * k * S, fill=colour)
    d.polygon(q((5, 44), (34.5, 44), (33, 62), (23, 74), (24, 172), (15.5, 172), (16.5, 74), (6.5, 62)), fill=colour)
    d.line(q((20, 84), (20, 164)), fill="#D5D0C4", width=round(1.6 * k * S))
    paste(im, p, x, y, angle, 5)


def bud(im, x, y, k, angle, stick=BLUE):
    p, d = cut(150 * k, 16 * k)
    d.rectangle((*P((14 * k, 6.2 * k))[0], *P((136 * k, 9.8 * k))[0]), fill=stick)
    for a, b in ((2, 26), (124, 148)):
        d.rounded_rectangle((*P((a * k, 2.6 * k))[0], *P((b * k, 13.4 * k))[0]), radius=5.4 * k * S, fill="#FFFFFF", outline="#D9D2C2", width=round(.8 * S))
    paste(im, p, x, y, angle, 4)


def cartridge(im, x, y, k, angle, colour=RED):
    p, d = cut(36 * k, 100 * k)
    q = lambda *v: P(*[(a * k, b * k) for a, b in v])
    d.polygon(q((5, 6), (9, 3), (13, 6), (18, 3), (23, 6), (27, 3), (31, 6), (31, 74), (5, 74)), fill=colour)
    for a in (12, 18, 24):
        d.line(q((a, 10), (a, 70)), fill="#00000033", width=round(1.4 * k * S))
    d.rectangle((*q((4, 72))[0], *q((32, 92))[0]), fill="#D9A441")
    d.rectangle((*q((2, 91))[0], *q((34, 97))[0]), fill="#A8772A")
    paste(im, p, x, y, angle, 6)


def flipflop(im, x, y, k, angle, sole=TEAL, strap=YELL):
    p, d = cut(90 * k, 210 * k)
    o = []
    for i in range(80):
        t = i / 80 * 2 * math.pi
        yy = 105 - 98 * math.cos(t)
        f = yy / 210
        o.append(((45 + (39 - 11 * math.exp(-((f - .62) / .16) ** 2)) * math.sin(t) * (1 if f < .6 else .9)) * k, yy * k))
    d.polygon(P(*o), fill=sole)
    for i in range(7):
        d.line(P((22 * k, (120 + i * 11) * k), (68 * k, (120 + i * 11) * k)), fill="#FFFFFF44", width=round(2 * k * S))
    d.line(P((12 * k, 112 * k), (24 * k, 72 * k), (45 * k, 46 * k), (66 * k, 72 * k), (78 * k, 112 * k)), fill=strap, width=round(10 * k * S), joint="curve")
    d.ellipse((*P((37 * k, 38 * k))[0], *P((53 * k, 54 * k))[0]), fill=strap)
    paste(im, p, x, y, angle, 9)


def bucket(im, x, y, k, angle, colour=ORANGE):
    p, d = cut(120 * k, 130 * k)
    q = lambda *v: P(*[(a * k, b * k) for a, b in v])
    d.arc((*q((14, 2))[0], *q((106, 84))[0]), 180, 360, fill="#FFFFFF", width=round(6 * k * S))
    d.polygon(q((8, 42), (112, 42), (96, 124), (24, 124)), fill=colour)
    d.rectangle((*q((4, 36))[0], *q((116, 52))[0]), fill="#FFD25E")
    s = [((60 + (24 if i % 2 == 0 else 10) * math.sin(i * math.pi / 5)) * k, (86 - (24 if i % 2 == 0 else 10) * math.cos(i * math.pi / 5)) * k) for i in range(10)]
    d.polygon(P(*s), fill="#FFFFFF")
    paste(im, p, x, y, angle, 8)


def balloon(im, x, y, k, angle, colour=PINK):
    p, d = cut(110 * k, 210 * k)
    q = lambda *v: P(*[(a * k, b * k) for a, b in v])
    d.line(q(*[(55 + 14 * math.sin(i / 3), 116 + i * 4.4) for i in range(21)]), fill="#FFFFFF", width=round(2.6 * k * S), joint="curve")
    d.polygon(q((55, 104), (64, 122), (46, 122)), fill=colour)
    d.ellipse((*q((14, 4))[0], *q((96, 112))[0]), fill=colour)
    d.ellipse((*q((28, 18))[0], *q((46, 46))[0]), fill="#FFFFFF77")
    paste(im, p, x, y, angle, 7)


def rope(im, pts, width, colour, twist="#FFFFFF"):
    """A rope along a smooth line; pts on the page grid."""
    o = []
    q = [pts[0], *pts, pts[-1]]
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
        for i in range(24):
            t = i / 24
            o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in (0, 1)))
    p = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.line(P(*o), fill=colour, width=round(width * S), joint="curve")
    if width > 4:
        run = 0
        for (ax, ay), (bx, by) in zip(o, o[1:]):
            run += math.hypot(bx - ax, by - ay)
            if run > width * .95:
                run, g = 0, math.atan2(by - ay, bx - ax) + 1
                u, v = math.cos(g) * width * .5, math.sin(g) * width * .5
                d.line(P((bx - u, by - v), (bx + u, by + v)), fill=twist, width=round(width * .2 * S))
    a = p.getchannel("A")
    sh = ImageChops.offset(a, 3 * S, 4 * S).filter(ImageFilter.GaussianBlur(2 * S)).point(lambda v: v * .4)
    im.paste(Image.new("RGB", im.size, "#2A1B0E"), (0, 0), sh)
    im.paste(p.convert("RGB"), (0, 0), a)


def bits(im, n, area, seed, big=15, keep=()):
    r = random.Random(seed)
    x0, y0, w, h = area
    for _ in range(n):
        x, y, q = r.uniform(x0, x0 + w), r.uniform(y0, y0 + h), r.uniform(4, big)
        if any(a - q < x < a + c + q and b - q < y < b + e + q for a, b, c, e in keep):
            continue
        p, d = cut(2 * q, 2 * q)
        m = r.choice([3, 4, 4, 5])
        d.polygon(P(*[(q + q * r.uniform(.55, 1) * math.cos(2 * math.pi * (i + r.uniform(-.2, .2)) / m), q + q * r.uniform(.55, 1) * math.sin(2 * math.pi * (i + r.uniform(-.2, .2)) / m)) for i in range(m)]), fill=r.choice(CAPS + [YELL, WHITE, WHITE, PINK, "#8CCFE0"]))
        paste(im, p, x, y, r.uniform(0, 360), 3)


PAIR = [(RED, WHITE), (INK, YELL), (WHITE, INK), (YELL, INK), (BLUE, WHITE), (PAPER, RED), (GREEN, WHITE), (PINK, INK), (WHITE, BLUE), (ORANGE, INK), (TEAL, WHITE)]
FACE = ["impact.ttf", "ROCKEB.TTF", "COOPBL.TTF", "georgiab.ttf", "ARLRDBD.TTF", "GILSANUB.TTF", "BOD_BLAR.TTF"]


def letters(im, text, x, y, size, seed=1):
    """A headline glued from letters that were cut out of magazines; (x, y) is the upper left corner."""
    r, last = random.Random(seed), None
    for ch in text:
        if ch == " ":
            x += size * .42
            continue
        f = font(r.choice(FACE), size * .86)
        l, t, q, b = f.getbbox(ch)
        w, h = (q - l) / S + size * .3, size * r.uniform(1.12, 1.26)
        pair = r.choice([v for v in PAIR if v is not last])
        last = pair
        p, d = cut(w, h)
        j = lambda: r.uniform(0, size * .07)
        d.polygon(P((j(), j()), (w - j(), j()), (w - j(), h - j()), (j(), h - j())), fill=pair[0])
        d.text(((w * S - (q - l)) / 2 - l, (h * S - (b - t)) / 2 - t), ch, font=f, fill=pair[1])
        paste(im, p, x + w / 2, y + size * .6 + r.uniform(-2, 2), r.uniform(-6, 6), 3)
        x += w + size * .03
    return x


def say(d, x, y, lines, size=15, fill=INK, face="segoeprb.ttf", step=1.5):
    for i, t in enumerate(lines):
        write(d, x, y + i * size * step, t, font(face, size), fill)


STRIPS = [(56, 330, "bottle caps and lids"), (34, 560, "crisp and sweet packets"), (318, 628, "drink bottles"), (560, 628, "cutlery, trays, straws"), (806, 628, "shotgun cartridges"), (978, 456, "cotton bud sticks"), (978, 262, "toys, party poppers"), (742, 118, "plastic shoes")]


def scene(im, d, st, keys, active, title, data):
    if active == "edsvik":
        sand(im, "#4E5A5C", 9)
        r = random.Random(12)
        for i in range(30):
            a, b = r.uniform(-40, 1130), r.uniform(-30, 750)
            pts = [(a, b)]
            for _ in range(7):
                a, b = min(1150, max(-30, a + r.uniform(-300, 300))), min(750, max(-30, b + r.uniform(-230, 230)))
                pts.append((a, b))
            rope(im, pts, r.choice([2, 2.5, 3, 3.5, 8]), r.choice([ORANGE, "#2F8FD0", "#3FB37F", YELL, "#E9E2D0", RED, "#7FD0C8"]), "#FFFFFF")
        torn(im, 40, 40, 760, 262, PAPER, 21)
        torn(im, 330, 336, 810, 354, PAPER, 22)
        torn(im, 40, 380, 262, 236, YELL, 23)
        say(d, 70, 78, ["Edsvik, a beach in western Sweden, 19 April 2022"], 17)
        say(d, 70, 268, ["pieces of litter on 100 metres. Most of it is string."], 17)
        say(d, 62, 416, ["The big counts are", "estimates. Notes from", "2016 to 2020 say that", "narrow strips were", "counted and then", "multiplied."], 14.5)
    elif active == "beaches":
        sand(im, "#E6CB9C", 5)
        d.polygon(P((0, 0), (760, 0), *[(720 - 210 * (i / 40) + 26 * math.sin(i / 3.1), 720 * i / 40) for i in range(41)], (0, 720)), fill="#FFFFFF")
        d.polygon(P((0, 0), (736, 0), *[(696 - 210 * (i / 40) + 26 * math.sin(i / 3.1), 720 * i / 40) for i in range(41)], (0, 720)), fill="#5CB9C4")
        d.polygon(P((0, 0), (640, 0), *[(600 - 230 * (i / 40) + 30 * math.sin(i / 3.1 + .6), 720 * i / 40) for i in range(41)], (0, 720)), fill="#2F95A8")
        torn(im, 36, 26, 590, 668, "#EAF5F4", 31)
        letters(im, "WHERE IT", 690, 34, 50, 4)
        letters(im, "WASHES UP", 690, 104, 50, 15)
        torn(im, 690, 196, 440, 390, PAPER, 32)
        bottle(im, 910, 645, .86, 82, "#A9DDB5", lid="#A8772A", note=True)
        cap(im, 1100, 640, 20, RED)
        bits(im, 26, (690, 600, 450, 100), 7, 9, [(810, 610, 200, 70), (1070, 610, 60, 60)])
    elif active == "bans":
        sand(im, "#E6CB9C", 6)
        for i in range(9):                                     # a beach towel
            d.polygon(P((-30 + i * 98, 250), (68 + i * 98, 250 - 8), (76 + i * 98, 760), (-22 + i * 98, 760)), fill=[TEAL, "#F6F1E2"][i % 2])
        letters(im, "FEWER", 40, 30, 74, 9)
        letters(im, "STICKS", 40, 128, 74, 24)
        torn(im, 40, 272, 790, 426, PAPER, 41)
        torn(im, 470, 40, 360, 186, YELL, 42)
        r = random.Random(5)
        for i in range(15):
            bud(im, r.uniform(880, 1110), 250 + i * 14 + r.uniform(-8, 8), r.uniform(.75, 1.05), r.uniform(-75, 75), r.choice([BLUE, PINK, WHITE, GREEN, BLUE]))
        balloon(im, 1090, 120, .95, -16, RED)
        balloon(im, 940, 130, .8, 14, BLUE)
        fork(im, 875, 180, .8, 12)
        torn(im, 860, 480, 280, 206, PAPER, 43)
        say(d, 880, 512, ["The EU banned plastic", "cotton buds, cutlery and", "balloon sticks from the", "shops in July 2021. The", "data cannot prove that", "the ban did it."], 14.5)
        say(d, 494, 200, ["cotton bud sticks, 2018 to 2023"], 14.5)
    elif active == "kinds":
        sand(im, "#E9D2A8", 7)
        letters(im, "IT IS BITS", letters(im, "MOSTLY", 40, 26, 58, 31) + 26, 26, 58, 12)
        bits(im, 300, (0, 0, 1160, 720), 3, 14, [(28, 112, 800, 600), (30, 14, 760, 100), (850, 130, 300, 235), (850, 520, 300, 170)])
        torn(im, 40, 122, 776, 576, PAPER, 51)
        torn(im, 862, 142, 276, 212, PAPER, 52)
        rope(im, [(850, 420), (930, 380), (1010, 440), (1090, 400), (1150, 450), (1080, 480), (1000, 450), (900, 490)], 13, ORANGE)
        torn(im, 862, 532, 276, 150, YELL, 53)
        say(d, 884, 322, ["of the pieces are plastic"], 15)
        say(d, 884, 566, ["Edsvik in Sweden is left", "out here. That one beach", "holds a third of all pieces", "counted since 2018."], 14)
    elif active in ("details", "about"):
        sand(im, "#E6CB9C", 8)
        x, y, w, h = st["body"]
        torn(im, x - 20, y - 14, w + 36, h + 30, PAPER, 61)
        letters(im, "EVERY SURVEY" if active == "details" else "MESSAGE IN A BOTTLE", 44, 22, 52, 17 if active == "details" else 30)
        if active == "about":
            bottle(im, 1010, 56, .75, 78, "#A9DDB5", lid="#A8772A", note=True)
        else:
            packet(im, 760, 58, .62, 74)
            cap(im, 880, 60, 24, BLUE)
            fork(im, 1010, 60, .72, 80)
    else:
        sand(im)
        rope(im, [(-20, 200), (120, 170), (300, 230), (330, 330), (290, 470), (340, 560), (520, 590), (740, 570), (860, 520), (870, 400), (850, 270), (930, 200), (1160, 210), (1300, 150)], 12, "#2F7FC1")
        bits(im, 70, (0, 0, 1160, 720), 14, 8, [(x - 6, y - 6, 170, 78) for x, y, _ in STRIPS] + [(20, 10, 660, 170), (330, 190, 530, 350)])
        letters(im, "WHAT THE SEA", 34, 22, 56, 2)
        letters(im, "LEFT BEHIND", 34, 98, 56, 41)
        torn(im, 352, 214, 474, 308, PAPER, 11)
        for i, (x, y, q, c) in enumerate(((92, 250, 40, RED), (182, 236, 30, GREEN), (222, 290, 24, YELL))):
            cap(im, x, y, q, c, i * 20)
        packet(im, 112, 470, 1.2, 12)
        packet(im, 236, 478, .85, -24, TEAL, YELL)
        bottle(im, 330, 566, .86, 68)
        fork(im, 570, 566, .95, 80)
        fork(im, 700, 580, .8, 108, "#BFE3EA")
        cartridge(im, 846, 566, 1.05, 28)
        cartridge(im, 934, 576, .95, -48, BLUE)
        for i, (x, y, a, c) in enumerate(((1040, 408, 24, BLUE), (1010, 424, -32, PINK), (1090, 420, 70, WHITE))):
            bud(im, x, y - 6, 1.1, a, c)
        bucket(im, 1062, 184, 1.12, -12)
        flipflop(im, 900, 74, 1.0, 70)
        for i, (x, y, q) in enumerate(STRIPS):
            torn(im, x, y, 158, 66, [PAPER, YELL, PAPER, "#CFE9EC", PAPER, YELL, "#CFE9EC", PAPER][i], 70 + i, 0, 2)
            write(d, x + 12, y + 51, q, fit(d, q, "segoeprb.ttf", 11.5, 138), INK)
        say(d, 380, 246, ["On a typical 100 metres of beach people find"], 15)
        say(d, 380, 456, ["pieces of litter. The EU threshold is 20.", "Labels: how often each thing turned up."], 15)
    for i, k in enumerate(keys):
        x, y = SPOT[i]
        if k == active:
            cap(im, x, y, 48, YELL, 0, "#FFE58A")
        else:
            cap(im, x, y, 43, CAPS[i % 7], i * 13)
