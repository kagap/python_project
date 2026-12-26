"""A painted panorama map of a ski mountain that fills the page, another slope and another hour of the day on each page; charts lie in the snow fields, the pages are piste markers on a run that winds down the right side."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, gradient, oval, tabs, write

INK, BLUE, RED, GREEN, SNOW = "#12263F", "#1767C2", "#D7263D", "#1F9E57", "#F7FAFE"
MARK = [GREEN, BLUE, RED, INK, BLUE, GREEN, INK]
STYLE = dict(tab_boxes=[[1112, 176, 140, 28], [1096, 250, 140, 28], [1126, 324, 140, 28], [1092, 398, 140, 28], [1122, 472, 140, 28], [1090, 546, 140, 28], [1120, 620, 140, 28]], tab_size=11, body=[40, 200, 1000, 490], font="Trebuchet MS",
             NAVY=INK, TEAL=BLUE, ACCENT=RED, INK=INK, MUTED="#3E5570", BG=SNOW, CARD=SNOW, EDGE=SNOW, nav_text=INK, nav_active_text=RED, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F7FAFE", "#B9D8F5", "#6DAEEB"), heat_text="ink", donut_bottom=True, series=[BLUE, RED, GREEN, INK, "#F28C28", "#7A4E9E", "#0F8FA8", "#8796A8"])
# for each page: sky top, sky bottom, far range, near range, shadow of the snow, key points of the ridge
SLOPE = {
    "overview": ("#1F7FC9", "#BFE3F7", "#8FB9DC", "#5E8FC0", "#B9D2EC", [(0, 262), (90, 226), (190, 268), (330, 218), (450, 256), (560, 150), (640, 96), (700, 38), (760, 84), (820, 150), (930, 118), (1010, 170), (1120, 96), (1190, 132), (1280, 110)]),
    "world": ("#F28F79", "#FCE3C4", "#D9A5B5", "#A9789F", "#E3CFE0", [(0, 60), (70, 28), (150, 96), (270, 150), (420, 178), (600, 168), (760, 186), (900, 160), (1010, 176), (1090, 120), (1170, 62), (1230, 98), (1280, 74)]),
    "colours": ("#0E8F9B", "#CDF0E6", "#7FC4C0", "#3F98A3", "#BCDDE3", [(0, 178), (180, 188), (340, 172), (520, 186), (660, 160), (780, 150), (860, 98), (930, 50), (985, 26), (1040, 74), (1110, 112), (1200, 86), (1280, 128)]),
    "giants": ("#3B2C78", "#F19A6B", "#7E5B9C", "#5A3F86", "#CFC6E6", [(0, 150), (110, 96), (210, 40), (270, 18), (330, 62), (420, 112), (540, 98), (640, 148), (780, 128), (900, 156), (1010, 118), (1110, 140), (1200, 100), (1280, 120)]),
    "lifts": ("#2B4C7E", "#D9E4EE", "#8DA3BD", "#62799A", "#C5D3E3", [(0, 92), (60, 132), (180, 174), (380, 184), (470, 140), (540, 78), (590, 52), (650, 96), (740, 164), (900, 182), (1040, 150), (1130, 80), (1190, 50), (1280, 104)]),
    "details": ("#7EB6E0", "#E6F3FB", "#B5D2E8", "#8DB5D6", "#D5E4F2", [(0, 150), (200, 130), (420, 158), (640, 120), (900, 154), (1060, 118), (1160, 72), (1280, 116)]),
    "about": ("#F2B56B", "#FDF0D8", "#E3C2A0", "#C49C8C", "#EADDD6", [(0, 116), (160, 82), (330, 142), (620, 158), (900, 146), (1080, 120), (1180, 84), (1280, 124)]),
}


def ridge(pts, rough, rnd):
    """A jagged line through the key points (halving each piece and moving the middle)."""
    while max(b[0] - a[0] for a, b in zip(pts, pts[1:])) > 5:
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            n = b[0] - a[0]
            out += [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + rnd.uniform(-1, 1) * n * rough), b] if n > 5 else [b]
        pts = out
    return pts


def height(line, x):
    for a, b in zip(line, line[1:]):
        if a[0] <= x <= b[0]:
            return a[1] + (b[1] - a[1]) * (x - a[0]) / max(b[0] - a[0], 1e-6)
    return line[-1][1]


def land(d, line, fill):
    d.polygon([(x * S, y * S) for x, y in line] + [(W * S, H * S), (0, H * S)], fill=fill)


def curve(pts, n=24):
    """A smooth way through the points (Catmull-Rom)."""
    q, out = [pts[0]] + pts + [pts[-1]], []
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out + [pts[-1]]


def way(d, pts, fill, w):
    p = [(x * S, y * S) for x, y in pts]
    d.line(p, fill=fill, width=round(w * S), joint="curve")
    for x, y in (p[0], p[-1]):
        d.ellipse((x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2), fill=fill)


def tree(d, x, y, k, rnd):
    c = rnd.choice(("#1F5C4A", "#2B6E55", "#174A40"))
    for j, (w, h0, h1) in enumerate(((5, 0, 9), (4, 5, 14), (2.7, 10, 19))):
        d.polygon([((x - w * k) * S, (y - h0 * k) * S), ((x + w * k) * S, (y - h0 * k) * S), (x * S, (y - h1 * k) * S)], fill=c)
    d.polygon([((x - 2.6 * k) * S, (y - 10 * k) * S), (x * S, (y - 19 * k) * S), ((x - 0.4 * k) * S, (y - 11 * k) * S)], fill="#E9F2FA")


def skier(d, x, y, k=1.0):
    q = lambda *p: [((x + a * k) * S, (y + b * k) * S) for a, b in p]
    d.line(q((-13, 7), (12, 15)), fill=INK, width=round(2.2 * S))
    d.line(q((-1, 10), (5, 3), (-3, -3)), fill=INK, width=round(4 * S), joint="curve")
    d.line(q((-3, -3), (4, -12)), fill=RED, width=round(6 * S))
    d.line(q((2, -8), (10, -3), (-9, 6)), fill=INK, width=round(1.4 * S))
    oval(d, x + 6 * k, y - 17 * k, 3.6 * k, "#F2B632")


def scene(im, d, st, keys, active, title, data):
    top, low, far, near, shade, key = SLOPE[active]
    rnd = random.Random(active)
    gradient(im, 0, 0, W, 330, top, low)
    d = ImageDraw.Draw(im)
    sun = {"overview": (930, 62, 30), "world": (330, 76, 44), "giants": (70, 48, 26), "about": (1080, 48, 26)}.get(active)
    if sun:
        oval(d, *sun, "#FFF3C9")
    land(d, ridge([(x, y * 0.62 + 62 + 26 * math.sin(x / 90)) for x, y in key], 0.32, rnd), far)
    land(d, ridge([(x, y * 0.8 + 36 + 20 * math.cos(x / 70)) for x, y in key], 0.3, rnd), near)
    line = ridge(key, 0.2, rnd)
    # the snow with its blue ribs, painted on a layer of its own and cut out with the shape of the mountain
    lay = Image.new("RGB", im.size, SNOW)
    e = ImageDraw.Draw(lay)
    x = -10
    while x < W:
        y = height(line, max(x, 0))
        steep = height(line, min(x + 16, W)) - y
        n = rnd.uniform(34, 74) * (1.5 if steep > 3 else 0.8)
        w = rnd.uniform(10, 26)
        e.polygon([(v * S, u * S) for v, u in ((x, y - 6), (x + w, y - 6 + max(steep, 0)), (x + w * 1.3 + n * 0.25, y + n), (x + w * 0.7, y + n * 0.62), (x + w * 0.5 + n * 0.1, y + n * 1.05), (x + 2, y + n * 0.4))], fill=shade)
        if steep > 6 and rnd.random() < 0.7:                      # bare rock on the steep side
            e.polygon([(v * S, u * S) for v, u in ((x + 3, y + 3), (x + w * 0.7, y + 4 + steep * 0.7), (x + w * 0.8, y + 22 + steep), (x + 6, y + 15))], fill=near)
        x += rnd.uniform(9, 20)
    lay = lay.filter(ImageFilter.GaussianBlur(1.2 * S))
    mask = Image.new("L", im.size, 0)
    land(ImageDraw.Draw(mask), line, 255)
    im.paste(lay, (0, 0), mask)
    d = ImageDraw.Draw(im)
    page = st["pages"].get(active, {}) if isinstance(st.get("pages"), dict) else {}
    boxes = [f[:4] for f in page.get("free", [])] or [st["body"]]
    first = min(b[1] for b in boxes if b[1] > 150) if any(b[1] > 150 for b in boxes) else 200
    t = tabs(st, len(keys))
    marks = [(x - 4, y + h / 2) for x, y, w, h in t]
    # painted pistes and a lift from the summit down to the first snow field
    peak = min((p for p in line if p[0] < 1060), key=lambda p: p[1])
    if active not in ("details", "about"):
        for k, (dx, c) in enumerate(((-150, BLUE), (-60, RED), (70, INK), (165, GREEN))):
            end = first - 12
            if end - peak[1] > 60:
                a = [(peak[0] + dx * u + 13 * math.sin(u * 9 + k), peak[1] + 26 + (end - peak[1] - 26) * u) for u in (0, 0.25, 0.5, 0.75, 1)]
                a = [p for p in a if p[1] > height(line, min(max(p[0], 0), W)) + 6]
                if len(a) > 1:
                    way(d, curve(a), c, 3)
    # the run of the pages
    run = curve([(1176, height(line, 1176) + 12), (1130, 148)] + marks + [(1150, 740)])
    way(d, run, "#C9DCEF", 30)
    way(d, run, "#FFFFFF", 23)
    for off in (-5, 0, 5):                                        # the grooves of the piste machine
        way(d, [(x + off, y) for x, y in run], "#E3EDF7", 1)
    names = [(x - 16, y - 6, w + 26, h + 12) for x, y, w, h in t]
    free = lambda x, y: all(not (bx - 9 < x < bx + bw + 44 and by - 4 < y < by + bh + 22) for bx, by, bw, bh in boxes + names) and min(abs(x - a) + abs(y - b) for a, b in run[::3]) > 30
    for y in sorted(rnd.uniform(150, 728) for _ in range(1500)):
        x = rnd.choice((rnd.uniform(0, W), rnd.uniform(1050, W), rnd.uniform(0, 40)))
        if y > height(line, min(x, W)) + 96 and free(x, y) and not (y < first and x < 1050) and rnd.random() < 0.55:
            tree(d, x, y, rnd.uniform(0.75, 1.15), rnd)
    for i, (x, y) in enumerate(marks):                            # the piste markers
        on = keys[i] == active
        oval(d, x, y, 14 if on else 11, "#FFFFFF")
        oval(d, x, y, 12 if on else 9.5, RED if on else MARK[i])
        write(d, x, y, str(i + 1), font("trebucbd.ttf", 11), "#FFFFFF", "mm")
        if on:
            skier(d, x - 34, y - 12)
    big = "ROCKEB.TTF,ROCKB.TTF,georgiab.ttf"
    if active == "overview":
        write(d, 38, 70, "54,375 km", font(big, 84), "#FFFFFF")
        write(d, 42, 140, "of downhill pistes: once around the Earth, and a third more", font("trebucbd.ttf", 17), "#FFFFFF")
    elif active == "world":
        write(d, 440, 66, "Snow is a", font(big, 46), "#5A2348")
        write(d, 440, 118, "northern thing", font(big, 46), "#5A2348")
    elif active == "colours":
        write(d, 38, 60, "No red runs", font(big, 58), "#FFFFFF")
        write(d, 38, 122, "in the USA", font(big, 58), "#FFFFFF")
    elif active == "giants":
        write(d, 1050, 66, "Giants and molehills", font(big, 50), "#FFFFFF", "rm")
    elif active == "lifts":
        write(d, 130, 54, "Sit down", font(big, 54), "#FFFFFF")
        write(d, 700, 54, "or hold on", font(big, 54), "#FFFFFF")
        a, b = (36, 182), (584, 68)
        d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=INK, width=round(1.6 * S))
        for i in range(1, 7):                                     # the chairs of the lift
            x = a[0] + (b[0] - a[0]) * i / 7
            y = a[1] + (b[1] - a[1]) * i / 7
            d.line([(x * S, y * S), (x * S, (y + 16) * S), ((x + 9) * S, (y + 16) * S)], fill=INK, width=2 * S)
            box(d, x - 1, y + 13, 13, 4, RED, r=1)
    else:
        write(d, 38, 56, title, fit(d, title, big, 40, 980), INK)
