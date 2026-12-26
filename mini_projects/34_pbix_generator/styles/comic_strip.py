"""A page of a comic book: black-edged panels of unequal size with slanted gutters, halftone dots, bursts, speech bubbles and captions; the pages are small numbered panels in the top right corner."""
import math
import random

from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

INK, RED, YEL, CYAN, PAPER = "#111111", "#E3242B", "#FFD60A", "#3DB7E4", "#FFFDF4"
STYLE = dict(tab_boxes=[[958 + (i % 4) * 78, 14 + (i // 4) * 32, 72, 26] for i in range(7)], tab_size=10, body=[44, 120, 1192, 566], font="Comic Sans MS", NAVY=INK, TEAL="#0B72B9", ACCENT=RED, INK=INK, MUTED="#333333", BG=PAPER, CARD="#FFFFFF", EDGE=INK,
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#FFD60A", "#E3242B"), heat_text="ink", donut_bottom=True, series=["#E3242B", "#0B72B9", "#FFD60A", "#111111", "#2FA84F", "#F47B20", "#8E44AD", "#3DB7E4"])


def p3(pts):
    return [(x * S, y * S) for x, y in pts]


def dots(im, mask, colour, step, r0, r1, vertical=True):
    """Halftone: rows of dots, turned by 45 degrees, that grow from r0 at the top (or the left) to r1."""
    lay = Image.new("L", im.size, 0)
    q = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = mask.getbbox()
    st = step * S
    for j, y in enumerate(range(y0, y1 + st, st // 2)):
        for x in range(x0 + (j % 2) * st // 2, x1 + st, st):
            t = (y - y0) / (y1 - y0) if vertical else (x - x0) / (x1 - x0)
            r = (r0 + (r1 - r0) * min(1, max(0, t))) * S
            if r > 0.4 * S:
                q.ellipse((x - r, y - r, x + r, y + r), fill=255)
    im.paste(Image.new("RGB", im.size, colour), (0, 0), Image.composite(lay, Image.new("L", im.size, 0), mask))


def panel(im, d, pts, fill, dot=None, step=12, r=(0, 4), vertical=True, line=5):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon(p3(pts), fill=255)
    im.paste(Image.new("RGB", im.size, fill), (0, 0), mask)
    if dot:
        dots(im, mask, dot, step, *r, vertical)
    d.line(p3(pts + pts[:2]), fill=INK, width=line * S, joint="curve")
    return mask


def burst(d, cx, cy, rx, ry, n, fill, seed=1, inner=0.72, line=4):
    rnd = random.Random(seed)
    pts = []
    for i in range(n * 2):
        k = (inner if i % 2 else 1) * rnd.uniform(0.9, 1.08)
        a = math.pi * i / n
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    d.polygon(p3(pts), fill=fill)
    d.line(p3(pts + pts[:2]), fill=INK, width=line * S, joint="curve")


def bubble(d, x, y, w, h, tail, fill="#FFFFFF"):
    """A speech bubble in the box x, y, w, h with its tail to the point `tail`."""
    cx, cy = x + w / 2, y + h / 2
    a = math.atan2((tail[1] - cy) / h, (tail[0] - cx) / w)
    q = [(cx + math.cos(a + k) * w * 0.47, cy + math.sin(a + k) * h * 0.47) for k in (-0.22, 0.22)]
    d.ellipse(((x) * S, y * S, (x + w) * S, (y + h) * S), fill=fill, outline=INK, width=4 * S)
    d.polygon(p3([q[0], tail, q[1]]), fill=fill)
    d.line(p3([q[0], tail, q[1]]), fill=INK, width=4 * S, joint="curve")


def caption(d, x, y, lines, size=17, fill=YEL, names="comicbd.ttf", pad=10):
    f = font(names, size)
    w = max(d.textlength(t, font=f) for t in lines) / S + 2 * pad
    h = len(lines) * size * 1.36 + pad * 1.4
    box(d, x + 4, y + 4, w, h, INK)
    box(d, x, y, w, h, fill, 0, INK, 3)
    for i, t in enumerate(lines):
        write(d, x + pad, y + pad * 0.7 + size * 1.36 * (i + 0.5), t, f, INK)
    return w, h


def shout(im, x, y, text, size, fill, width, angle=0, slant=0.18, depth=6, names="impact.ttf"):
    """Big slanted lettering with a black edge and a black shadow; x, y = the left middle."""
    probe = ImageDraw.Draw(im)
    f = fit(probe, text, names, size, width)
    w, h = round(probe.textlength(text, font=f)) + 60 * S, round(f.size * 1.5)
    lay = Image.new("RGBA", (w + h, h), (0, 0, 0, 0))
    q = ImageDraw.Draw(lay)
    e = max(2, round(f.size / 16))
    for k in range(depth * S, 0, -2):
        q.text((30 * S + k, h / 2 + k), text, font=f, fill=INK, anchor="lm", stroke_width=e, stroke_fill=INK)
    q.text((30 * S, h / 2), text, font=f, fill=fill, anchor="lm", stroke_width=e, stroke_fill=INK)
    lay = lay.transform(lay.size, Image.AFFINE, (1, slant, -slant * h / 2, 0, 1, 0), Image.BICUBIC).rotate(angle, Image.BICUBIC, expand=True)
    im.paste(lay, (round(x * S - 30 * S), round(y * S - lay.height / 2)), lay)


def stone(d, cx, cy, r, seed=3):
    """A hailstone: a knobbly ball of ice with rings."""
    rnd = random.Random(seed)
    pts = [(cx + math.cos(a / 24 * math.tau) * r * rnd.uniform(0.93, 1.06), cy + math.sin(a / 24 * math.tau) * r * rnd.uniform(0.93, 1.06)) for a in range(24)]
    d.polygon(p3(pts), fill="#EAF7FD")
    for k, c in ((0.78, "#CDEBF8"), (0.55, "#FFFFFF"), (0.3, "#BFE3F4")):
        oval(d, cx - r * 0.08, cy - r * 0.08, r * k, c)
    d.line(p3(pts + pts[:2]), fill=INK, width=round(max(1.5, min(4, r / 10)) * S), joint="curve")


def streaks(d, seed, x0, y0, x1, y1, n, r=(5, 14)):
    rnd = random.Random(seed)
    for i in range(n):
        x, y, q = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(*r)
        for k in (-0.5, 0.1, 0.7):
            d.line(p3([(x + q * k + 10, y - q * 1.2), (x + q * k + 10 + q * 1.6, y - q * 4.4)]), fill=INK, width=round(1.6 * S))
        stone(d, x, y, q, seed + i)


# ---- the things a stone is compared with, all drawn to the same scale
def thing(d, i, cx, base, scale):
    size = [0.75, 0.88, 1, 1.25, 1.5, 1.75, 2, 2.5, 2.75, 3, 4, 4.5][i]
    r = size * scale / 2
    cy = base - r
    line = round(2.2 * S)
    b = ((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S)
    col = ["#C77B45", "#C9CED3", "#C9CED3", "#DDE1E4", "#FFFFFF", "#FFFFFF", "#F3D9B8", "#D7F03C", "#FFFFFF", "#E3242B", "#FFF27A", "#F9A03F"][i]
    if i == 6:                                      # an egg
        d.ellipse(((cx - r * 0.8) * S, (cy - r) * S, (cx + r * 0.8) * S, (cy + r) * S), fill=col, outline=INK, width=line)
        return
    d.ellipse(b, fill=col, outline=INK, width=line)
    if i < 4:                                       # coins
        k = r * 0.74
        d.ellipse(((cx - k) * S, (cy - k) * S, (cx + k) * S, (cy + k) * S), outline=INK, width=S)
        write(d, cx, cy, ["1", "5", "25", "50"][i], font("ariblk.ttf", r * 0.78), INK, "mm")
    elif i == 5:                                    # dimples of a golf ball
        for a in range(-2, 3):
            for c in range(-2, 3):
                x, y = a * r * 0.34 + (c % 2) * r * 0.17, c * r * 0.32
                if x * x + y * y < (r * 0.78) ** 2:
                    oval(d, cx + x, cy + y, r * 0.08, "#9AA3AA")
    elif i in (7, 8, 10):                           # seams
        c, wd = ("#FFFFFF", 3) if i == 7 else (RED, 2)
        for sx in (-1, 1):
            q = ((cx + sx * r * 1.25 - r) * S, (cy - r) * S, (cx + sx * r * 1.25 + r) * S, (cy + r) * S)
            d.arc(q, *((-52, 52) if sx < 0 else (128, 232)), fill=c, width=wd * S)
    elif i == 9:                                    # an apple
        d.line(p3([(cx, cy - r + 4), (cx + 4, cy - r - 8)]), fill=INK, width=3 * S)
        d.ellipse(((cx + 4) * S, (cy - r - 11) * S, (cx + 20) * S, (cy - r - 3) * S), fill="#2FA84F", outline=INK, width=S)
        d.arc(((cx - r * 0.7) * S, (cy - r * 0.7) * S, (cx + r * 0.7) * S, (cy + r * 0.7) * S), 190, 250, fill="#FFFFFF", width=3 * S)
    elif i == 11:                                   # a grapefruit
        for a in range(0, 360, 45):
            oval(d, cx + math.cos(math.radians(a)) * r * 0.55, cy + math.sin(math.radians(a)) * r * 0.55, 1.4, "#C96F15")


def cloud(d, x, y, k, fill):
    b = [(0, 0, 40), (46, -20, 48), (100, -10, 52), (150, 6, 38), (30, 18, 34), (90, 22, 40), (130, 24, 32)]
    for grow, c in ((4, INK), (0, fill)):
        for u, v, r in b:
            oval(d, x + u * k, y + v * k, r * k + grow, c)


def car(d, x, y, k, fill):
    """A parked car with a broken window."""
    body = [(0, 40), (6, 24), (44, 20), (66, 0), (128, 0), (152, 21), (188, 26), (194, 44), (190, 56), (4, 56)]
    pts = [(x + a * k, y + b * k) for a, b in body]
    d.polygon(p3(pts), fill=fill)
    d.line(p3(pts + pts[:2]), fill=INK, width=4 * S, joint="curve")
    for w in ([(54, 21), (71, 6), (94, 6), (94, 21)], [(100, 21), (100, 6), (125, 6), (141, 21)]):
        q = [(x + a * k, y + b * k) for a, b in w]
        d.polygon(p3(q), fill="#D9F2FC")
        d.line(p3(q + q[:2]), fill=INK, width=2 * S, joint="curve")
    c = (x + 76 * k, y + 13 * k)
    for a in range(0, 360, 40):
        d.line(p3([c, (c[0] + math.cos(math.radians(a)) * 9 * k, c[1] + math.sin(math.radians(a)) * 7 * k)]), fill=INK, width=S)
    for a in (44, 150):
        oval(d, x + a * k, y + 56 * k, 15 * k, INK)
        oval(d, x + a * k, y + 56 * k, 6 * k, "#FFFFFF")


def nav(im, d, st, keys, active):
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on = keys[i] == active
        box(d, x + 3, y + 3, w, h, INK)
        box(d, x, y, w, h, RED if on else "#FFFFFF", 0, INK, 2.4)


def scene(im, d, st, keys, active, title, data):
    if active == "overview":
        panel(im, d, [(14, 14), (936, 14), (878, 706), (14, 706)], "#BFE8F7", "#8FD3EE", 13, (5, 0.5))
        streaks(d, 5, 640, 66, 880, 100, 5, (6, 12))
        shout(im, 40, 84, "HAIL!", 112, YEL, 420, 4, depth=9)
        caption(d, 372, 46, ["Where the big stones fall:", "2 inches wide or more"], 16)
        box(d, 34, 576, 236, 116, INK)
        box(d, 30, 572, 236, 116, "#FFFFFF", 0, INK, 3)
        write(d, 42, 588, "Big stones in one square", font("comicbd.ttf", 14.5), INK)
        for i, (c, t) in enumerate((("#FFFFFF", "none, only smaller hail"), (YEL, "1 to 9 reports"), ("#F47B20", "10 to 29 reports"), (RED, "30 reports or more"))):
            oval(d, 50, 610 + i * 20, 6.5, INK)
            oval(d, 50, 610 + i * 20, 5.2, c)
            write(d, 64, 610 + i * 20, t, font("comic.ttf", 14), INK)
        panel(im, d, [(950, 86), (1266, 86), (1266, 398), (924, 398)], YEL, "#FFB703", 14, (0.5, 5))
        burst(d, 1096, 226, 162, 128, 15, "#FFFFFF", 4)
        stone(d, 1206, 344, 40, 8)
        write(d, 1096, 196, "8 inches", font("impact.ttf", 54), RED, "mm")
        for i, t in enumerate(("wide: South Dakota,", "23 July 2010")):
            write(d, 1096, 246 + i * 22, t, font("comicbd.ttf", 16), INK, "mm")
        panel(im, d, [(922, 412), (1266, 412), (1266, 706), (893, 706)], RED, "#B5121B", 13, (4.5, 0.5))
        bubble(d, 930, 428, 320, 170, (1010, 652))
        car(d, 1010, 622, 1.1, "#3DB7E4")
        streaks(d, 21, 1090, 612, 1240, 618, 0)
    elif active == "sizes":
        panel(im, d, [(14, 14), (936, 14), (900, 196), (14, 232)], RED, "#B5121B", 13, (4.5, 0.5))
        shout(im, 40, 84, "COINS, EGGS,", 78, "#FFFFFF", 520, 2, depth=7)
        shout(im, 60, 164, "BASEBALLS!", 78, YEL, 520, 2, depth=7)
        panel(im, d, [(950, 86), (1266, 86), (1266, 182), (931, 195)], "#FFFFFF")
        burst(d, 722, 104, 176, 82, 16, "#FFFFFF", 9, 0.78)
        panel(im, d, [(14, 248), (1266, 198), (1266, 706), (14, 706)], YEL, "#FFC400", 14, (0.4, 4.6))
        box(d, 18, 612, 1244, 90, "#FFFFFF")
        d.line(p3([(14, 612), (1266, 612)]), fill=INK, width=4 * S)
        for i in range(12):
            cx = 66 + 101.6 * i
            thing(d, i, cx, 610, 19)
            write(d, cx, 634, ["Penny", "Nickel", "Quarter", "Half dollar", "Ping pong", "Golf ball", "Hen egg", "Tennis ball", "Baseball", "Large apple", "Softball", "Grapefruit"][i], font("comicbd.ttf", 14.5), INK, "mm")
            write(d, cx, 656, ["0.75 in", "0.88 in", "1 in", "1.25 in", "1.5 in", "1.75 in", "2 in", "2.5 in", "2.75 in", "3 in", "4 in", "4.5 in or more"][i], font("comic.ttf", 13), INK, "mm")
        write(d, 640, 684, "Drawn to one scale. A stone between two sizes counts as the smaller one.", font("comici.ttf", 13), "#333333", "mm")
    elif active == "hours":
        panel(im, d, [(14, 14), (936, 14), (936, 64), (1266, 86), (1266, 494), (14, 540)], "#FFE98A", "#F9B233", 15, (6, 0.4))
        cloud(d, 60, 74, 1.0, "#5B6770")
        cloud(d, 200, 60, 0.8, "#7C8A94")
        shout(im, 330, 92, "5 PM. TAKE COVER!", 84, RED, 580, 2, depth=8)
        streaks(d, 11, 70, 186, 270, 250, 7, (7, 13))
        panel(im, d, [(14, 556), (560, 536), (536, 706), (14, 706)], CYAN, "#1C94C4", 13, (0.5, 5))
        bubble(d, 40, 560, 470, 132, (300, 520))
        panel(im, d, [(576, 535), (1266, 510), (1266, 706), (552, 706)], "#FFFFFF")
    elif active == "states":
        panel(im, d, [(14, 14), (936, 14), (872, 706), (14, 706)], "#FFFFFF", "#E3F4FB", 13, (4.5, 1))
        shout(im, 34, 62, "THE HAIL MARCHES NORTH", 60, YEL, 720, 1, depth=6)
        panel(im, d, [(950, 86), (1266, 86), (1266, 460), (915, 440)], CYAN, "#1C94C4", 13, (0.5, 5))
        bubble(d, 936, 104, 318, 196, (1010, 372))
        for i, (x, y, r) in enumerate(((1000, 402, 22), (1064, 386, 26), (1140, 366, 32), (1218, 338, 40))):
            stone(d, x, y, r, 30 + i)
        panel(im, d, [(914, 456), (1266, 476), (1266, 706), (890, 706)], YEL, "#FFC400", 14, (0.4, 4))
    elif active == "years":
        panel(im, d, [(14, 14), (936, 14), (912, 150), (14, 190)], CYAN, "#1C94C4", 13, (0.5, 5))
        shout(im, 40, 84, "MORE HAIL? OR MORE EYES?", 78, "#FFFFFF", 820, 2, depth=7)
        panel(im, d, [(14, 206), (878, 168), (838, 706), (14, 706)], PAPER, "#F4E7BE", 14, (0.6, 4))
        panel(im, d, [(950, 86), (1266, 86), (1266, 390), (898, 390)], YEL, "#FFB703", 14, (0.5, 5))
        burst(d, 1086, 236, 166, 134, 15, "#FFFFFF", 12)
        panel(im, d, [(897, 406), (1266, 406), (1266, 706), (859, 706)], RED, "#B5121B", 13, (4.5, 0.5))
        for i, cx in enumerate((950, 1032, 1130, 1212)):          # two pairs of eyes that look up
            d.ellipse(((cx - 38) * S, 630 * S, (cx + 38) * S, 698 * S), fill="#FFFFFF", outline=INK, width=4 * S)
            oval(d, cx + 6, 650, 15, INK)
            oval(d, cx + 11, 645, 4.5, "#FFFFFF")
    else:
        panel(im, d, [(14, 14), (936, 14), (930, 88), (14, 94)], RED if active == "details" else CYAN, "#B5121B" if active == "details" else "#1C94C4", 13, (4.5, 0.5))
        shout(im, 40, 52, "EVERY NUMBER" if active == "details" else "THE SMALL PRINT", 46, "#FFFFFF", 600, 0, depth=5)
        panel(im, d, [(14, 110), (1266, 104), (1266, 706), (14, 706)], "#FFFFFF")
    nav(im, d, st, keys, active)
