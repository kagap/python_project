"""An old broadsheet newspaper: newsprint, black ink and one red, a masthead on the first page only, headlines in different sizes and places, engraved silhouettes, the pages in the index box "Inside this issue" at the foot of the left column."""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, write

INK, RED, PAPER, GREY, LIGHT = "#1A1815", "#B3261E", "#EFE9DB", "#6E675C", "#B9B09D"
ROW = [(38, 484 + i * 28) for i in range(7)]
STYLE = dict(tab_boxes=[[x + 26, y, 146, 26] for x, y in ROW], tab_size=14, body=[252, 122, 990, 566], font="Georgia", NAVY=INK, TEAL=INK, ACCENT=RED, INK=INK, MUTED="#3B3731", BG=PAPER, CARD="#F6F1E6", EDGE=PAPER,
             nav_text=INK, nav_active_text=RED, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F6F1E6", "#DDD4C1", "#B9B09D"), heat_text="ink", donut_bottom=True, series=[INK, RED, GREY, LIGHT, "#46413A", "#8C8474", "#D2CAB8", "#5A5449"])
BLACKLETTER, DIDOT, POSTER, SLAB, TEXT, ITALIC, NARROW = "OLDENGL.TTF", "BOD_B.TTF", "BOD_PSTC.TTF", "ROCKEB.TTF", "CENSCBK.TTF", "BOD_BI.TTF", "BOD_CB.TTF"


def rule(d, x, y, w, t=1.0, fill=INK):
    box(d, x, y, w, t, fill)


def double(d, x, y, w):
    rule(d, x, y, w, 3)
    rule(d, x, y + 5, w, 1)


def paper(im, seed):
    """Newsprint: soft spots, fibres and a shade towards the edges."""
    rnd = random.Random(seed)
    im.paste(PAPER, (0, 0, W * S, H * S))
    spots = Image.effect_noise((W // 8, H // 8), 60).resize(im.size, Image.BICUBIC)
    fine = Image.effect_noise((W, H), 26).resize(im.size, Image.BILINEAR)
    dark = Image.new("RGB", im.size, "#D9CFB9")
    im.paste(dark, (0, 0), Image.blend(spots, fine, .5).point(lambda v: max(0, min(110, int((v - 118) * 1.2)))))
    d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, a, n = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0, 6.3), rnd.uniform(2, 7)
        d.line((x * S, y * S, (x + n * math.cos(a)) * S, (y + n * math.sin(a)) * S), fill=rnd.choice(("#DDD3BE", "#E4DBC8", "#D3C8B1")), width=2)


def engrave(im, x, y, w, h, draw, col=INK, step=3.2, tilt=.18):
    """A woodcut: `draw(d, k)` paints a grey picture on a w x h plate (black = dark, white = paper) at k pixels a unit; it is printed as lines that swell where it is dark, with a firm outline."""
    k = S
    g = Image.new("L", (round(w * k), round(h * k)), 255)
    draw(ImageDraw.Draw(g), k)
    soft = g.filter(ImageFilter.GaussianBlur(1.5 * k))
    px, ink = soft.load(), Image.new("L", g.size, 0)
    d = ImageDraw.Draw(ink)
    n = step * k
    for i in range(int(-w * tilt / step) - 1, int(h / step) + 1):
        for a in range(0, g.width, 4):
            yy = i * n + a * tilt + 1.6 * k * math.sin(a / (17 * k))
            if 0 <= yy < g.height:
                t = (255 - px[a, int(yy)]) / 255 * n * 1.02
                if t > n * .1:
                    d.rectangle((a, yy - t / 2, a + 4, yy + t / 2), fill=255)
    edge = ImageChops.difference(g.filter(ImageFilter.MaxFilter(7)), g.filter(ImageFilter.MinFilter(3))).point(lambda v: 255 if v > 50 else 0)
    im.paste(Image.new("RGB", g.size, col), (round(x * S), round(y * S)), ImageChops.lighter(ink, edge))


def smooth(pts, n=8):
    out, m = [], len(pts)
    for i in range(m):
        a, b, c, e = (pts[(i + q) % m] for q in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - e[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + e[q]) * t ** 3) for q in (0, 1)))
    return out


def poly(d, k, pts, v, curve=True):
    d.polygon([(x * k, y * k) for x, y in (smooth(pts) if curve else pts)], fill=v)


def ring(d, k, cx, cy, r, v, ry=None):
    d.ellipse(((cx - r) * k, (cy - (ry or r)) * k, (cx + r) * k, (cy + (ry or r)) * k), fill=v)


def poet(d, k):
    """A head in profile with a laurel wreath, nobody in particular (190 x 220)."""
    poly(d, k, [(26, 218), (34, 184), (62, 166), (74, 146), (64, 126), (48, 96), (48, 56), (72, 24), (110, 14), (144, 28), (156, 54), (156, 72), (172, 98), (166, 106), (158, 108), (162, 120), (156, 126), (158, 138), (148, 150), (128, 152), (122, 166), (150, 184), (176, 200), (184, 218), (105, 224)], 95)
    poly(d, k, [(60, 122), (48, 96), (48, 56), (72, 24), (110, 14), (142, 28), (140, 48), (120, 50), (112, 70), (100, 78), (98, 100), (84, 118)], 20)
    poly(d, k, [(30, 218), (38, 188), (64, 170), (90, 192), (130, 182), (176, 202), (184, 218), (105, 224)], 45)
    for i in range(9):
        w = math.radians(200 + i * 17)
        x, y = 100 + 54 * math.cos(w), 62 + 46 * math.sin(w)
        for s in (-1, 1):
            a = w + math.pi / 2 + s * .55
            poly(d, k, [(x, y), (x + 9 * math.cos(a - .5), y + 9 * math.sin(a - .5)), (x + 20 * math.cos(a), y + 20 * math.sin(a)), (x + 9 * math.cos(a + .5), y + 9 * math.sin(a + .5))], 170 if s < 0 else 215)
    ring(d, k, 138, 78, 4, 0, 3)


def throne(d, k):
    """A crown on a football (200 x 250)."""
    ring(d, k, 100, 168, 74, 70)
    ring(d, k, 88, 154, 58, 150)
    ring(d, k, 80, 144, 40, 215)
    five = lambda cx, cy, r, t: [(cx + r * math.cos(t + i * 2 * math.pi / 5), cy + r * math.sin(t + i * 2 * math.pi / 5)) for i in range(5)]
    poly(d, k, five(100, 168, 24, -math.pi / 2), 0, False)
    for i in range(5):
        w = -math.pi / 2 + i * 2 * math.pi / 5
        d.line(((100 + 24 * math.cos(w)) * k, (168 + 24 * math.sin(w)) * k, (100 + 52 * math.cos(w)) * k, (168 + 52 * math.sin(w)) * k), fill=0, width=3 * k)
        poly(d, k, [(100 + r * math.cos(w + a), 168 + r * math.sin(w + a)) for r, a in ((50, 0), (62, .3), (73, .24), (73, -.24), (62, -.3))], 0, False)
    poly(d, k, [(44, 104), (30, 30), (66, 66), (100, 10), (134, 66), (170, 30), (156, 104), (100, 114)], 120, False)
    poly(d, k, [(46, 104), (43, 88), (100, 97), (157, 88), (154, 104), (100, 114)], 20, False)
    for x, y in ((30, 28), (100, 12), (170, 28)):
        ring(d, k, x, y, 8, 40)


def tomb(d, k):
    """A headstone under a palm (250 x 230)."""
    poly(d, k, [(150, 226), (156, 150), (152, 80), (162, 80), (168, 150), (170, 226)], 60)
    for i in range(9):
        w = math.radians(150 + i * 30)
        x, y = 157 + 68 * math.cos(w), 72 + 44 * math.sin(w) + 14
        poly(d, k, [(157, 76), (157 + 36 * math.cos(w), 62 + 34 * math.sin(w)), (x, y), (157 + 38 * math.cos(w), 78 + 36 * math.sin(w))], 30 if i % 2 else 80)
    poly(d, k, [(22, 218), (22, 110), (32, 84), (62, 68), (92, 84), (102, 110), (102, 218)], 170, False)
    poly(d, k, [(92, 84), (102, 110), (102, 218), (114, 212), (114, 104), (104, 80)], 40, False)
    for y, a in ((112, 26), (124, 20), (136, 26)):
        d.rectangle(((62 - a) * k, y * k, (62 + a) * k, (y + 3) * k), fill=20)
    poly(d, k, [(0, 228), (10, 214), (120, 208), (248, 218), (250, 230)], 90, False)


def lady(d, k):
    """A woman in a wide hat, in profile, nobody in particular (240 x 260)."""
    poly(d, k, [(20, 258), (30, 214), (70, 190), (98, 178), (96, 150), (82, 130), (80, 96), (130, 80), (160, 92), (162, 108), (174, 128), (166, 134), (168, 144), (162, 150), (162, 162), (150, 170), (132, 170), (132, 184), (170, 198), (204, 224), (214, 258)], 150)
    poly(d, k, [(94, 158), (76, 140), (72, 108), (92, 84), (132, 88), (126, 116), (112, 128), (110, 150)], 15)
    poly(d, k, [(20, 258), (30, 216), (72, 192), (100, 208), (136, 196), (172, 200), (206, 226), (214, 258)], 40)
    poly(d, k, [(14, 96), (60, 76), (74, 34), (120, 18), (164, 36), (174, 68), (232, 78), (222, 94), (150, 98), (80, 104)], 25)
    poly(d, k, [(72, 74), (74, 58), (122, 66), (170, 54), (173, 68), (122, 82)], 190)
    poly(d, k, [(72, 60), (40, 40), (28, 6), (62, 14), (92, 44)], 90)
    ring(d, k, 146, 114, 4, 0, 3)


def lines(d, x, y, w, rows, seed):
    """Grey lines of small print that nobody has to read."""
    rnd = random.Random(seed)
    for i in range(rows):
        n = w if (i + 1) % 6 else w * rnd.uniform(.3, .8)
        a = x + (8 if i % 6 == 0 else 0)
        while a < x + n - 3:
            q = min(rnd.uniform(5, 22), x + n - a)
            box(d, a, y + i * 6.4, q, 2.2, "#C4BBA8")
            a += q + 3


def index(d, keys, active):
    x, y = 32, 446
    box(d, x, y, 186, 246, "#F6F1E6", outline=INK, line=2)
    box(d, x, y, 186, 30, INK)
    write(d, x + 93, y + 15, "Inside this issue", font(ITALIC, 18), PAPER, "mm")
    for i, ((a, b), k) in enumerate(zip(ROW, keys)):
        if i:
            rule(d, x + 8, b - 1, 170, .7, GREY)
        on = k == active
        if on:
            box(d, x + 3, b, 26, 25, RED)
        write(d, x + 16, b + 13, str(i + 1), font(DIDOT, 16), PAPER if on else INK, "mm")


def running(d, n, left):
    """The thin line at the head of an inner page."""
    write(d, 32, 20, f"{n}", font(DIDOT, 17), INK)
    write(d, 640, 20, left, font(TEXT, 12), INK, "mm")
    write(d, 1248, 20, "The Long Memory", font(BLACKLETTER, 17), INK, "rm")
    rule(d, 32, 32, 1216, 1)


def head(d, x, y, w, rows):
    """Lines of a headline, each as wide as the column: (text, font, largest size, colour); gives back the y under it."""
    for text, f, size, col, *gap in rows:
        y += gap[0] if gap else 0
        ft = fit(d, text, f, size, w)
        b = d.textbbox((0, 0), text, font=ft, anchor="ls")
        y += -b[1] / S
        write(d, x, y, text, ft, col, "ls")
        y += max(12, b[3] / S * .75 + 4)
    return y


def scene(im, d, st, keys, active, title, data):
    n = keys.index(active) + 1
    paper(im, n)
    index(d, keys, active)
    if active != "front":
        running(d, n, dict(fields="TRADES AND PROFESSIONS", towns="BIRTHS AND DEATHS", world="FOREIGN NEWS", women="THE MISSING HALF", details="THE FULL REGISTER", about="FROM THE EDITORS").get(active, ""))
    if active == "front":
        write(d, 640, 66, "The Long Memory", font(BLACKLETTER, 92), INK, "mm")
        for x, a, b in ((32, "ONLY THE DEAD", "56,208 lives in one paper"), (1088, "LATE EDITION", "Births from 4000 BC")):
            box(d, x, 34, 160, 56, None, outline=INK, line=1)
            write(d, x + 80, 52, a, fit(d, a, DIDOT, 17, 146), INK, "mm")
            write(d, x + 80, 73, b, fit(d, b, TEXT, 13, 148), INK, "mm")
        double(d, 32, 118, 1216)
        write(d, 32, 135, "No. 1", font(TEXT, 12), INK)
        write(d, 640, 135, "THURSDAY, 24 DECEMBER 2026", font(TEXT, 12), INK, "mm")
        write(d, 1248, 135, "Price: a famous life", font(TEXT, 12), INK, "rm")
        rule(d, 32, 146, 1216)
        head(d, 246, 164, 540, [("Two of three", POSTER, 80, INK), ("famous dead were born", DIDOT, 52, INK), ("since 1800", POSTER, 86, RED)])
        rule(d, 232, 156, 1, 1)
        box(d, 232, 156, 1, 536, GREY)
        box(d, 958, 156, 1, 536, GREY)
        engrave(im, 32, 158, 186, 216, poet)
        lines(d, 34, 386, 182, 8, 3)
        double(d, 972, 160, 276)
        write(d, 1110, 184, "Read in the most languages", fit(d, "Read in the most languages", ITALIC, 25, 270), INK, "mm")
        rule(d, 972, 202, 276)
    elif active == "fields":
        head(d, 246, 52, 996, [("From throne to stadium", "BOD_BLAR.TTF", 92, INK)])
        engrave(im, 28, 48, 194, 244, throne)
        rule(d, 246, 146, 1002, 1)
        box(d, 232, 44, 1, 648, GREY)
        rule(d, 32, 300, 186, 1)
    elif active == "towns":
        y = head(d, 32, 52, 420, [("Los Angeles:", DIDOT, 66, INK), ("193 cradles,", DIDOT, 72, INK), ("1,077", "BOD_BLAR.TTF", 170, RED, 14), ("deathbeds", DIDOT, 84, RED)])
        engrave(im, 240, 454, 216, 200, lambda q, k: tomb(q, k * .87), step=3)
        box(d, 470, 44, 1, 648, GREY)
    elif active == "world":
        write(d, 640, 62, "Europe keeps the books", fit(d, "Europe keeps the books", ITALIC, 62, 760), INK, "mm")
        rule(d, 32, 94, 1216, 3)
        x0 = 250
        write(d, x0, 666, "Famous dead born in one square:", font(TEXT, 14), INK)
        for i, (t, c) in enumerate((("1 to 4", LIGHT), ("5 to 24", "#857C6C"), ("25 to 199", INK), ("200 or more", RED))):
            oval(d, 494 + i * 112, 666, 5.5, c)
            write(d, 505 + i * 112, 666, t, font(TEXT, 14), INK)
    elif active == "women":
        head(d, 246, 50, 420, [("Fewer than one", DIDOT, 60, INK), ("in five a woman", DIDOT, 74, INK)])
        engrave(im, 24, 44, 200, 234, lambda q, k: lady(q, k * .86))
        box(d, 232, 44, 1, 648, GREY)
        box(d, 680, 44, 1, 648, GREY)
        rule(d, 246, 480, 420, 1)
        lines(d, 34, 292, 182, 22, 5)
    else:
        write(d, 252, 74, "The full register" if active == "details" else "How this paper was made", font(DIDOT, 48), INK)
        double(d, 252, 108, 996)
        engrave(im, 32, 48, 186, 216, poet)
        lines(d, 34, 280, 182, 24, n)
