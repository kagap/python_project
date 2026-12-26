"""One candy track runs through all pages of the report: where it leaves a page, it comes in on the next one. The charts live under its hills, in its drop and inside its loops, and the pages are the cars of the train.
Flat pop colours, big slanted letters that jump."""
import math

from PIL import Image, ImageDraw

from pbiart_scenes import FONTS, H, S, W, box, font, oval, write

PINK, HOT, LEMON, SKY, WHITE, PLUM = "#FF2E88", "#DD1468", "#FFE93B", "#7AD3F8", "#FFFFFF", "#43104A"
CARS = [(300 + i * 113.4, 656 + 20 * (1 - ((i - 3) / 3) ** 2)) for i in range(7)]       # the middle of each car on the track, in the valley that all pages share
STYLE = dict(tab_boxes=[[x - 51, y - 45, 102, 24] for x, y in CARS], tab_size=11, body=[46, 112, 1140, 488], font="Trebuchet MS", NAVY=PLUM, TEAL=HOT, ACCENT=HOT, INK=PLUM, MUTED="#6A3A70", BG=WHITE, CARD=WHITE, EDGE="#F3D3E2",
             nav_text=PLUM, nav_active_text=WHITE, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#FFE93B", "#FF8FBF"), heat_text="ink", donut_bottom=True, series=[PINK, "#1C9BD6", "#F2C500", PLUM, "#8FD9F7", "#FF9DC6", "#6CC04A", "#B9B4C9"])
FIELD = dict(drop=(LEMON, "#FFD400"), map=(SKY, "#4DBBEA"), tall=(WHITE, SKY), years=(HOT, "#B80C54"), makers=(SKY, "#4DBBEA"), details=(WHITE, LEMON), about=(WHITE, SKY))

VALLEY = [(300, 656), (413, 667), (527, 674), (640, 676), (753, 674), (867, 667), (980, 656)]
BACK = VALLEY[::-1]


def loop(cx, cy, r, squash=1.0):
    """A loop taken from left to right: in at the bottom, up on the right, over the top, down on the left, out at the bottom."""
    return [(cx + r * squash * math.sin(math.radians(a)) + q, cy + r * math.cos(math.radians(a))) for a, q in ((0, -.30 * r), (45, -.05 * r), (90, 0), (135, 0), (180, 0), (225, 0), (270, 0), (315, .05 * r), (360, .30 * r))]


PATH = dict(
    drop=[(-60, 230), (40, 150), (120, 98), (190, 116), (240, 196), (276, 320), (328, 392), (396, 346), (470, 262), (587, 196), (721, 156), (855, 134), (980, 116), (1110, 134), (1210, 240), (1230, 400), (1190, 560), (1090, 632)] + BACK + [(180, 640), (60, 632), (-60, 640)],
    map=[(1340, 640), (1200, 632), (1090, 640)] + BACK + [(180, 636), (80, 570), (44, 430), (48, 250), (120, 110), (270, 54), (450, 52), (620, 76), (760, 150), (860, 270)] + loop(1056, 186, 142) + [(1210, 366), (1340, 420)],
    tall=[(-60, 420), (30, 330), (66, 160), (150, 64), (249, 114), (338, 160), (427, 184), (515, 204), (604, 224), (693, 258), (781, 300), (900, 350), (1080, 396), (1200, 450), (1238, 550), (1160, 630), (1080, 650)] + BACK + [(180, 640), (60, 620), (-60, 610)],
    years=[(1340, 610), (1200, 632), (1090, 646)] + BACK + [(180, 628), (70, 560), (40, 460), (110, 400), (200, 404)] + loop(330, 238, 164) + [(560, 382), (690, 300), (800, 160), (900, 78), (1010, 62), (1110, 130), (1190, 280), (1250, 390), (1340, 430)],
    makers=[(-60, 430), (30, 500), (90, 590), (190, 640)] + VALLEY + [(1110, 624), (1210, 540), (1244, 380), (1220, 190), (1110, 70), (900, 40), (660, 46), (480, 100), (404, 230), (404, 400), (470, 530), (620, 584), (820, 580), (1010, 560), (1180, 580), (1340, 620)],
    details=[(-60, 620), (80, 636), (190, 646)] + VALLEY + [(1100, 642), (1205, 570), (1236, 420), (1234, 230), (1244, 100), (1340, 40)],
    about=[(-60, 40), (120, 34), (400, 40), (800, 34), (1080, 40), (1204, 90), (1236, 230), (1236, 420), (1205, 570), (1100, 642)] + BACK + [(190, 650), (110, 650)])


def curve(pts, step=3.0):
    """A smooth line through all points (centripetal Catmull-Rom), cut into pieces of the same length."""
    raw = []
    p = [pts[0]] + list(pts) + [pts[-1]]
    p[0] = (2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1])
    p[-1] = (2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1])
    for a, b, c, e in zip(p, p[1:], p[2:], p[3:]):
        t0 = 0
        t1 = t0 + math.dist(a, b) ** .5
        t2 = t1 + math.dist(b, c) ** .5
        t3 = t2 + math.dist(c, e) ** .5
        n = max(4, int(math.dist(b, c) / 2))
        for i in range(n):
            t = t1 + (t2 - t1) * i / n
            mix = lambda q, r, u, v: tuple((v - t) / (v - u) * m + (t - u) / (v - u) * k for m, k in zip(q, r))
            a1, a2, a3 = mix(a, b, t0, t1), mix(b, c, t1, t2), mix(c, e, t2, t3)
            raw.append(mix(mix(a1, a2, t0, t2), mix(a2, a3, t1, t3), t1, t2))
    raw.append(pts[-1])
    out, need = [raw[0]], step
    for a, b in zip(raw, raw[1:]):
        n = math.dist(a, b)
        while n >= need and n > 0:
            a = (a[0] + (b[0] - a[0]) * need / n, a[1] + (b[1] - a[1]) * need / n)
            out.append(a)
            n, need = math.dist(a, b), step
        need -= n
    return out


def ribbon(d, pts, width, fill):
    for a, b in zip(pts, pts[1:]):
        for t in (0, .5):
            oval(d, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, width / 2, fill)


def candy(d, line, a, b, edge):
    """The track from piece a to piece b: an edge, a pink body and white slanted stripes."""
    ribbon(d, line[max(0, a):b], 38, edge)
    a2, b2 = max(0, a - 4), min(len(line) - 1, b + 4)
    ribbon(d, line[a2:b2], 28, PINK)
    for i in range(a2 - a2 % 14, b2, 14):
        if i - 4 < a2 or i + 5 >= b2:
            continue
        (x1, y1), (x2, y2) = line[i - 2], line[i + 2]
        n = math.dist((x1, y1), (x2, y2)) or 1
        ux, uy = (x2 - x1) / n, (y2 - y1) / n
        x, y = line[i]
        q = [(x + ux * s + -uy * v, y + uy * s + ux * v) for s, v in ((-10, -13.9), (0, -13.9), (10, 13.9), (0, 13.9))]
        d.polygon([(px * S, py * S) for px, py in q], fill=WHITE)


def crossings(line):
    out = []
    for i in range(0, len(line), 3):
        for j in range(i + 40, len(line), 3):
            if abs(line[i][0] - line[j][0]) + abs(line[i][1] - line[j][1]) < 7 and not any(abs(j - k) < 30 for k in out):
                out.append(j)
    return out


def jump(im, text, x, y, size, fill, edge=None, turn=0, hop=.07, slant=.24, names="BRLNSDB.TTF,seguibli.ttf"):
    """Slanted letters that jump up and down along a tilted line; x, y = the left end of the base line."""
    f = font(names, size)
    a = math.radians(turn)
    px, py = x * S, y * S
    stroke = round(size * .075 * S) if edge else 0
    ready = []
    for i, c in enumerate(text):
        w = f.getlength(c)
        if c != " ":
            m = round(size * S * .5)
            t = Image.new("RGBA", (round(w) + 2 * m, round(size * S * 1.5) + m), (0, 0, 0, 0))
            base = round(size * S * 1.15)
            k = size * S * hop * (1 if i % 2 else -1)
            ready.append((t.size, (m, base), c, (px + math.sin(a) * k, py + math.cos(a) * k), turn + (3 if i % 2 else -3) * (hop > 0)))
        px += (w * .98) * math.cos(a)
        py -= (w * .98) * math.sin(a)
    for layer in (0, 1) if edge else (1,):
        for size_, (bx, by), c, (qx, qy), rot in ready:
            t = Image.new("RGBA", size_, (0, 0, 0, 0))
            ImageDraw.Draw(t).text((bx, by), c, font=f, fill=edge if layer == 0 else fill, anchor="ls", stroke_width=stroke if layer == 0 else 0, stroke_fill=edge)
            t = t.transform(t.size, Image.AFFINE, (1, slant, -slant * by, 0, 1, 0), Image.BICUBIC)
            t = t.rotate(rot, center=(bx, by), resample=Image.BICUBIC)
            im.paste(t, (round(qx - bx), round(qy - by)), t)


def cloud(d, x, y, k, fill):
    for dx, dy, r in ((0, 0, 26), (32, -16, 34), (72, -4, 28), (100, 6, 18)):
        oval(d, x + dx * k, y + dy * k, r * k, fill)
    box(d, x - 26 * k, y + 2 * k, 144 * k, 24 * k, fill, 12 * k)


def person(d, x, y, shirt, arms):
    if arms:
        for s in (-1, 1):
            d.line(((x + s * 6) * S, (y + 8) * S, (x + s * 13) * S, (y - 15) * S), fill="#F6C79B", width=4 * S)
    oval(d, x, y + 14, 10, shirt)
    oval(d, x, y, 8, "#F6C79B")
    d.pieslice(((x - 8.6) * S, (y - 9) * S, (x + 8.6) * S, (y + 7) * S), 180, 360, fill=PLUM)
    if arms:
        oval(d, x, y + 3.6, 2.4, PLUM)


def train(d, keys, active):
    for (x1, y1), (x2, y2) in zip(CARS, CARS[1:]):
        d.line((x1 * S, (y1 - 26) * S, x2 * S, (y2 - 26) * S), fill=PLUM, width=5 * S)
    for i, k in enumerate(keys):
        x, y = CARS[i]
        on = k == active
        for j, s in ((0, -24), (1, 22)):
            person(d, x + s, y - 58 - (3 if on else 0), (LEMON, SKY, WHITE)[(i + j) % 3] if FIELD[active][0] != (LEMON, SKY, WHITE)[(i + j) % 3] else HOT, on)
        box(d, x - 53, y - 50, 106, 34, PLUM, 13)
        box(d, x - 50, y - 47, 100, 28, HOT if on else WHITE, 11)
        for s in (-32, 32):
            oval(d, x + s, y - 15, 6.5, PLUM)
            oval(d, x + s, y - 15, 2.6, WHITE)


def scene(im, d, st, keys, active, title, data):
    field, ground = FIELD[active]
    box(d, 0, 0, W, H, field)
    line = curve(PATH[active])
    if active == "drop":
        oval(d, 640, 1130, 640, ground)
        cloud(d, 1010, 36, .7, WHITE)
        cloud(d, 330, 60, .55, WHITE)
    elif active == "map":
        for x, y, k in ((770, 46, .7), (560, 150, .5)):
            cloud(d, x, y, k, "#A6E3FB")
        oval(d, 640, 1390, 830, ground)
        oval(d, 1056, 186, 142, LEMON)
    elif active == "tall":
        oval(d, 640, 1390, 850, ground)
        oval(d, 1010, 170, 190, LEMON)
    elif active == "years":
        oval(d, 640, 1390, 830, ground)
        oval(d, 330, 238, 164, WHITE)
    elif active == "makers":
        oval(d, 640, 1390, 830, ground)
        q = [(x, y) for x, y in line if x > 395]
        i = next(n for n, (x, y) in enumerate(line) if x > 1080 and y < 640)
        d.polygon([(x * S, y * S) for x, y in line[i:-60]], fill=LEMON)
    else:
        oval(d, 640, 1390, 800, ground)
    edge = PLUM if field == WHITE else WHITE
    n = len(line)
    candy(d, line, 0, n, edge)
    for j in crossings(line):
        candy(d, line, max(4, j - 34), min(n - 5, j + 34), edge)
    if active == "drop":
        jump(im, "178 million", 372, 118, 84, HOT, WHITE, 5)
        jump(im, "gone in one drop", 366, 166, 34, PLUM, None, 5, .05)
    elif active == "map":
        jump(im, "46%", 956, 208, 92, HOT, WHITE, 6)
        jump(im, "Coaster country", 116, 176, 46, PLUM, None, 3, .05)
    elif active == "tall":
        jump(im, "163 m", 838, 186, 118, HOT, PLUM, 7)
        jump(im, "a drop from here", 330, 70, 40, PLUM, None, -4, .05)
    elif active == "years":
        jump(im, "Busy years", 520, 128, 60, LEMON, PLUM, 6)
    elif active == "makers":
        jump(im, "Who", 40, 130, 100, HOT, WHITE, 8)
        jump(im, "builds", 60, 218, 84, HOT, WHITE, 5)
        jump(im, "them?", 120, 304, 84, HOT, WHITE, 8)
    elif active == "details":
        jump(im, "Every ride and every park", 46, 84, 56, HOT, None, 0, .05)
    else:
        jump(im, "End of the ride", 46, 104, 38, HOT, None, 0, .05)
        box(d, 92, 626, 16, 48, PLUM, 4)
    train(d, keys, active)
