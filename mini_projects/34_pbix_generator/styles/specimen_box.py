"""A museum drawer of butterflies: cream cork behind glass, a wooden frame, copperplate labels; big pairs of wings carry the charts; the pages are label cards on pins along the lower edge."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font, tabs, write

INK, CORK, PAPER, WOOD = "#2A1D12", "#EADFC4", "#FBF6E8", "#6B3F1F"
ORANGE, BLUE, RED = "#E8791E", "#2D6FB7", "#A3281C"
HAND, HEAD, TEXT = "LHANDW.TTF", "BOD_BI.TTF,georgiaz.ttf", "palai.ttf"
STYLE = dict(tab_boxes=[[70 + i * 164, 650 + (6 if i % 2 else 0), 140, 28] for i in range(7)], tab_size=11, body=[70, 118, 1140, 500], font="Georgia", NAVY=INK, TEAL=BLUE, ACCENT=RED, INK=INK, MUTED="#3A2A1B", BG=CORK, CARD=PAPER, EDGE="#CDBB94",
             nav_text=INK, nav_active_text=RED, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F6EFDD", "#F3B45C", "#C2410C"), heat_text="ink", donut_bottom=True, series=[ORANGE, BLUE, "#D9A900", "#5E7F35", "#8A5A9E", RED])

FORE = [(.03, -.10), (.22, -.42), (.55, -.74), (.90, -.88), (1.0, -.80), (.95, -.55), (.86, -.28), (.80, -.02), (.55, .06), (.25, .07), (.03, .05)]
HIND = [(.03, .02), (.25, .04), (.55, .05), (.76, .14), (.82, .34), (.74, .58), (.55, .74), (.34, .76), (.17, .60), (.06, .30)]
TAILED = [(.03, .02), (.25, .04), (.55, .05), (.74, .16), (.76, .36), (.64, .54), (.62, .70), (.68, .92), (.60, .95), (.50, .72), (.34, .66), (.17, .52), (.06, .30)]
KIND = {                              # fore, hind, border, spots, name of the pattern
    "orange": ("#E8791E", "#EE9A35", "#2A1710", "#FFF3D6", "spots"), "blue": ("#4C8FDB", "#6BA8E8", "#24303F", "#F3F7FB", "rim"), "white": ("#FFFDF4", "#FBF6DC", "#4A4640", "#3B3630", "tip"), "yellow": ("#F4D43A", "#F2C200", "#8B6F12", "#D9702A", "dot"),
    "brown": ("#7A4B27", "#8E5A30", "#3A2312", "#E9A14A", "eye"), "tail": ("#F3DC83", "#F1D774", "#1F1A16", "#2D6FB7", "bars"), "skip": ("#C9822F", "#B8742A", "#5B3414", "#F0C478", "rim"), "tip": ("#FFFDF4", "#FBF6DC", "#4A4640", "#F0861D", "orangetip"),
    "peacock": ("#B23A22", "#A63A24", "#3B2620", "#5C86C4", "eyes"), "pearl": ("#E9A04C", "#EDB260", "#4A2A14", "#4A2A14", "rows"), "marble": ("#F8F5EA", "#F2EEDF", "#221E1B", "#221E1B", "check"),
}
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(rgb(a), rgb(b)))


def smooth(p, n=14):
    out, m = [], len(p)
    for i in range(m):
        a, b, c, e = p[i - 1], p[i], p[(i + 1) % m], p[(i + 2) % m]
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out


def wing(im, pts, root, colour, rim, spot, pattern, edge=14, field=None, veins=9, seed=1):
    """One wing as a closed curve in page units: a shadow on the cork, a wash that is darker at the root, veins, a rim with spots. field = colour of a calm inside for a chart."""
    pts = smooth(pts)
    x0, y0, x1, y1 = (int(max(0, min(p[0] for p in pts) - 12) * S), int(max(0, min(p[1] for p in pts) - 12) * S), int(min(W, max(p[0] for p in pts) + 16) * S), int(min(H, max(p[1] for p in pts) + 20) * S))
    w, h = x1 - x0, y1 - y0
    go = lambda q: [(a * S - x0, b * S - y0) for a, b in q]
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(go(pts), fill=255)
    e = max(1, edge * S)
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).polygon([(a + 5 * S * min(1, edge / 8), b + 8 * S * min(1, edge / 8)) for a, b in go(pts)], fill=120)
    im.paste(Image.new("RGB", (w, h), "#3A2A18"), (x0, y0), sh.filter(ImageFilter.GaussianBlur(max(2, e * .35))))
    half = 4                                       # distance to the edge, from a small copy
    sm = m.resize((max(1, w // half), max(1, h // half)))
    soft = np.asarray(sm.filter(ImageFilter.GaussianBlur(e / half * .8)).resize((w, h)), dtype=np.float32) / 255
    inside = np.clip((soft - .5) * 2, 0, 1)            # 0 at the edge, 1 deep inside
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rx, ry = root[0] * S - x0, root[1] * S - y0
    far = np.hypot(xx - rx, yy - ry)
    far /= far.max() or 1
    grain = np.random.default_rng(seed).normal(0, 5, (h // 3 + 1, w // 3 + 1, 1)).repeat(3, 0).repeat(3, 1)[:h, :w]
    base = np.array(mix(colour, rim, .45), np.float32) + (np.array(rgb(colour), np.float32) - np.array(mix(colour, rim, .45), np.float32)) * np.clip(far * 3.2, 0, 1)[..., None]
    k = np.clip((inside - .42) * 9, 0, 1)[..., None]
    a = np.array(rgb(rim), np.float32) * (1 - k) + base * k + grain
    pic = Image.fromarray(a.clip(0, 255).astype("uint8"))
    q = ImageDraw.Draw(pic)
    lw = max(1, round(edge * S * .09))
    n = len(pts)
    cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    for i in range(1, veins):
        t = pts[int(n * (.16 + .62 * i / veins))]
        mid = ((root[0] + t[0]) / 2 + (t[1] - root[1]) * .06, (root[1] + t[1]) / 2 - (t[0] - root[0]) * .06)
        q.line(go([((1 - u) ** 2 * root[0] + 2 * u * (1 - u) * mid[0] + u * u * t[0], (1 - u) ** 2 * root[1] + 2 * u * (1 - u) * mid[1] + u * u * t[1]) for u in (j / 16 for j in range(17))]), fill=mix(colour, rim, .6), width=lw)
    if field:                                      # calm inside
        f = np.clip((inside - .80) * 7, 0, 1)
        pic.paste(Image.new("RGB", (w, h), field), (0, 0), Image.fromarray((f * 244).astype("uint8")))
    q = ImageDraw.Draw(pic)

    def dot(u, v, r, c):
        q.ellipse(((u - r) * S - x0, (v - r) * S - y0, (u + r) * S - x0, (v + r) * S - y0), fill=c)
    outer = [pts[int(n * (.27 + .55 * i / 11))] for i in range(12)]
    pull = lambda p, t: (p[0] + (cx - p[0]) * t, p[1] + (cy - p[1]) * t)
    span = max(p[0] for p in pts) - min(p[0] for p in pts)
    if pattern == "spots":
        for i, p in enumerate(outer):
            g = math.hypot(cx - p[0], cy - p[1]) or 1
            dot(*pull(p, edge * .62 / g), edge * (.24 if i % 2 else .17), spot)
    elif pattern in ("eye", "eyes") and not field:
        p = pull(pts[int(n * .34)], .42)
        dot(*p, span * .13, spot); dot(*p, span * .075, rim); dot(p[0] - span * .02, p[1] - span * .02, span * .025, "#FFFFFF")
    elif pattern == "tip" and not field:
        p = pts[int(n * .32)]
        dot(*pull(p, .08), span * .17, spot); dot(cx, cy, span * .05, spot)
    elif pattern == "orangetip" and not field:
        dot(*pull(pts[int(n * .30)], .16), span * .33, spot); dot(*pull(pts[int(n * .30)], .0), span * .13, rim)
    elif pattern == "dot" and not field:
        dot(cx, cy, span * .05, spot)
    elif pattern == "rows" and not field:
        for t in (.2, .42, .64):
            for p in outer[::1 if t < .4 else 2]:
                dot(*pull(p, t), span * .028, spot)
    elif pattern == "bars" and not field:
        for t in (.25, .5, .72):
            p = (root[0] + (pts[int(n * .34)][0] - root[0]) * t, root[1] + (pts[int(n * .34)][1] - root[1]) * t)
            dot(p[0], p[1], span * .055, rim)
        dot(*pull(pts[int(n * .6)], .3), span * .06, spot)
    elif pattern == "check" and not field:
        for i, t in enumerate((.25, .5, .75)):
            for p in outer[i % 2::2]:
                dot(*pull(p, t), span * .06, spot)
    im.paste(pic, (x0, y0), m.filter(ImageFilter.GaussianBlur(1.2)))


def body(im, x, y, h, colour="#2B1A10", pin=True):
    """The body with feelers and a steel pin; h = length."""
    d = ImageDraw.Draw(im)
    w = h * .075
    for s in (-1, 1):
        p = [(x + s * (w * .3 + h * .30 * (t ** 1.2)), y - h * .42 - h * .34 * t) for t in (i / 20 for i in range(21))]
        d.line([(a * S, b * S) for a, b in p], fill=colour, width=max(1, round(h * .010 * S)), joint="curve")
        r = h * .018
        d.ellipse(((p[-1][0] - r) * S, (p[-1][1] - r) * S, (p[-1][0] + r) * S, (p[-1][1] + r) * S), fill=colour)
    for cy, a, b in ((y - h * .42, .75, .055), (y - h * .22, 1.25, .17), (y + h * .20, .85, .32)):
        d.ellipse(((x - w * a) * S, (cy - h * b) * S, (x + w * a) * S, (cy + h * b) * S), fill=colour)
    for i in range(6):
        v = y + h * (.02 + i * .075)
        d.line(((x - w * .6) * S, v * S, (x + w * .6) * S, v * S), fill="#8A6A48", width=max(1, round(h * .006 * S)))
    if pin:
        r = max(1.6, h * .024)
        d.ellipse(((x - r) * S, (y - h * .24 - r) * S, (x + r) * S, (y - h * .24 + r) * S), fill="#D9DCE0", outline="#5B5F66", width=S // 2)


def butterfly(im, x, y, r, kind, sides=(-1, 1), rim=None, tilt=0):
    f, hnd, e, sp, pat = KIND[kind]
    edge = rim or max(1.2, r * .075)
    for s in sides:
        go = lambda p: [(x + s * a * r, y + b * r) for a, b in p]
        wing(im, go(TAILED if kind == "tail" else HIND), (x, y), hnd, e, sp, "eye" if pat == "eyes" else "rim" if pat in ("tip", "orangetip") else pat, edge, seed=3, veins=7 if r > 60 else 4)
        wing(im, go(FORE), (x, y), f, e, sp, pat, edge, seed=4, veins=9 if r > 60 else 5)
    body(im, x, y + r * .06, r * .72, e if e != "#4A4640" else "#2B1A10")


def pin(d, x, y, c="#C9452F"):
    d.line((x * S, y * S, (x + 3) * S, (y + 9) * S), fill="#7D7468", width=S)
    d.ellipse(((x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S), fill=c)
    d.ellipse(((x - 2) * S, (y - 2.5) * S, (x) * S, (y - .5) * S), fill="#FFFFFF")


def card(im, x, y, w, h, fill=PAPER, rim=True, pins=((.5, 0),), shade=90):
    m = Image.new("L", (round((w + 40) * S), round((h + 40) * S)), 0)
    ImageDraw.Draw(m).rectangle((22 * S, 24 * S, (w + 23) * S, (h + 26) * S), fill=shade)
    im.paste(Image.new("RGB", m.size, "#3A2A18"), (round((x - 20) * S), round((y - 20) * S)), m.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    d.rectangle((x * S, y * S, (x + w) * S, (y + h) * S), fill=fill)
    if rim:
        d.rectangle(((x + 4) * S, (y + 4) * S, (x + w - 4) * S, (y + h - 4) * S), outline="#8C7450", width=2)
    for a, b in pins:
        pin(d, x + w * a, y + 7 + h * b)


def drawer(im):
    rnd = np.random.default_rng(7)
    a = np.array(rgb(CORK), np.float32) + rnd.normal(0, 4, (H * S // 3, W * S // 3, 1)).repeat(3, 0).repeat(3, 1)
    im.paste(Image.fromarray(a.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1)), (0, 0))
    d, r = ImageDraw.Draw(im), random.Random(5)
    for _ in range(1500):
        x, y, q, w = r.random() * W, r.random() * H, r.uniform(.5, 2.2), r.uniform(.8, 2.2)
        d.ellipse(((x - q * w) * S, (y - q) * S, (x + q * w) * S, (y + q) * S), fill=r.choice(["#DDCDA8", "#E2D4B3", "#D5C399", "#F2E9D3"]))


def frame(im):
    """The wooden frame with its shadow on the cork and a faint shine of the glass."""
    t, big = 24, (W * S, H * S)
    m = Image.new("L", big, 0)
    q = ImageDraw.Draw(m)
    q.rectangle((0, 0, *big), fill=150)
    q.rectangle(((t + 6) * S, (t + 10) * S, (W - t) * S, (H - t) * S), fill=0)
    im.paste(Image.new("RGB", big, "#3A2512"), (0, 0), m.resize((W, H)).filter(ImageFilter.GaussianBlur(7)).resize(big))
    r = np.random.default_rng(3)
    v = np.cumsum(r.normal(0, 1, (H * S // 2, 1)), 0)
    v = (v - np.convolve(v[:, 0], np.ones(90) / 90, "same")[:, None]) * 3.2 + r.normal(0, 3, (H * S // 2, W * S // 60)).repeat(60, 1)[:, :W * S]
    wood = Image.fromarray((np.array(rgb(WOOD), np.float32) + v[..., None] * np.array([1, .8, .6])).clip(0, 255).astype("uint8")).resize(big)
    turned = wood.resize((H * S, W * S)).rotate(90, expand=True)
    k = t * S
    top, side = Image.new("L", big, 0), Image.new("L", big, 0)
    a, b = ImageDraw.Draw(top), ImageDraw.Draw(side)
    X, Y = big
    a.polygon([(0, 0), (X, 0), (X - k, k), (k, k)], fill=255); a.polygon([(0, Y), (X, Y), (X - k, Y - k), (k, Y - k)], fill=255)
    b.polygon([(0, 0), (k, k), (k, Y - k), (0, Y)], fill=255); b.polygon([(X, 0), (X - k, k), (X - k, Y - k), (X, Y)], fill=255)
    im.paste(wood, (0, 0), top); im.paste(turned, (0, 0), side)
    d = ImageDraw.Draw(im)
    d.rectangle((k, k, X - k, Y - k), outline="#C79A5E", width=5)
    d.rectangle((k - 9, k - 9, X - k + 9, Y - k + 9), outline="#3B200D", width=5)
    d.rectangle((2, 2, X - 3, Y - 3), outline="#3B200D", width=5)
    for p in ((0, 0, k, k), (X, 0, X - k, k), (0, Y, k, Y - k), (X, Y, X - k, Y - k)):
        d.line(p, fill="#3B200D", width=4)


L1 = [(628, 290), (560, 176), (420, 92), (230, 50), (80, 44), (46, 74), (60, 170), (84, 280), (120, 372), (330, 404), (540, 392), (628, 340)]
L2 = [(628, 350), (540, 396), (400, 406), (322, 436), (306, 510), (340, 588), (430, 630), (520, 606), (590, 520), (630, 420)]
T1 = [(630, 190), (560, 128), (380, 96), (180, 92), (66, 118), (52, 176), (78, 260), (96, 350), (330, 372), (560, 350), (630, 300)]
T2 = [(630, 270), (480, 300), (250, 310), (108, 330), (92, 420), (110, 540), (190, 622), (330, 632), (470, 628), (570, 560), (628, 400)]
flip = lambda p: [(W - a, b) for a, b in p]


def scene(im, d, st, keys, active, title, data):
    drawer(im)
    d = ImageDraw.Draw(im)
    f = st["pages"].get(active, {}).get("facts", {})
    if active == "overview":
        for g in (lambda p: p, flip):
            wing(im, g(L2), (640, 340), "#EE9A35", "#24130C", "#FFF3D6", "spots", 26, "#FFE9BE", seed=2)
            wing(im, g(L1), (640, 300), "#E8791E", "#24130C", "#FFF3D6", "spots", 30, "#FFF1D3", 11, seed=1)
        body(im, 640, 350, 400, "#24130C")
        card(im, 44, 452, 236, 166)
        d = ImageDraw.Draw(im)
        write(d, 62, 494, "Butterflies", fit(d, "Butterflies", HEAD, 42, 206), RED)
        write(d, 62, 534, "of Europe", fit(d, "of Europe", HEAD, 42, 200), INK)
        write(d, 62, 572, "Records from 1990 to 2026,", fit(d, "Records from 1990 to 2026,", TEXT, 16, 200), INK)
        write(d, 62, 593, "sorted by month and land", font(TEXT, 16), INK)
        card(im, 1000, 452, 236, 166)
        d = ImageDraw.Draw(im)
        write(d, 1018, 494, "One in three", fit(d, "One in three", HEAD, 34, 204), RED)
        for i, t in enumerate(("of all records is British.", "The numbers follow the", "people who count, not", "the butterflies.")):
            write(d, 1018, 528 + i * 21, t, font(TEXT, 16), INK)
    elif active == "calendar":
        write(d, 52, 72, "Everyone has a month", font(HEAD, 48), INK)
        y0, rh = f["row0"], f["row"]
        for i, k in enumerate(f["kinds"]):
            butterfly(im, 82, y0 + rh * i, 19, k)
        butterfly(im, 1046, 178, 158, "tip")
        card(im, 868, 312, 356, 92, pins=((.03, 0), (.97, 0)))
        d = ImageDraw.Draw(im)
        write(d, 1046, 340, "The Orange-tip is a spring animal:", font(TEXT, 17), INK, "mm")
        write(d, 1046, 371, f["tip"], fit(d, f["tip"], HAND, 17, 330), RED, "mm")
    elif active == "years":
        go = lambda p: [(-60 + a * 560, 330 + b * 330) for a, b in p]
        wing(im, [(-60 + a * 520, 330 + b * 380) for a, b in HIND], (-60, 330), "#EDA765", "#2B1710", "#FFF3D6", "spots", 24, seed=2)
        wing(im, [(-60, 260), (60, 120), (250, 44), (430, 36), (500, 70), (486, 180), (446, 300), (400, 396), (200, 410), (-60, 390)], (-60, 320), "#E8843A", "#2B1710", "#FFFFFF", "spots", 32, "#FFF1DC", 11, seed=1)
        q = ImageDraw.Draw(im)
        for x, y, r in ((120, 520, 17), (180, 545, 14), (236, 540, 17), (286, 512, 13)):
            q.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill="#2B1710"); q.ellipse(((x - r * .5) * S, (y - r * .5) * S, (x + r * .5) * S, (y + r * .5) * S), fill="#5C86C4")
        write(q, 536, 84, "The Painted Lady", font(HEAD, 54), INK)
        write(q, 538, 128, "comes in waves from Africa", font(HAND, 21), RED)
        card(im, 1000, 52, 224, 96)
        q = ImageDraw.Draw(im)
        for i, t in enumerate(f["note"]):
            write(q, 1112, 86 + i * 32, t, fit(q, t, HAND if i else HEAD, 28 if i == 0 else 15, 200), INK if i else RED, "mm")
    elif active == "countries":
        wing(im, T2, (640, 330), "#4C8FDB", "#142A4A", "#EAF3FC", "spots", 24, "#E6F0FA", seed=2)
        wing(im, T1, (640, 250), "#3D7FD0", "#142A4A", "#EAF3FC", "spots", 24, "#E6F0FA", seed=1)
        wing(im, flip(T2), (640, 330), "#8E5A30", "#331C0E", "#F0B45E", "spots", 24, "#FBEBD2", seed=2)
        wing(im, flip(T1), (640, 250), "#7A4B27", "#331C0E", "#F0B45E", "spots", 24, "#FBEBD2", seed=1)
        # the two wings of a side become one calm field
        for x, c in ((98, "#E6F0FA"), (668, "#FBEBD2")):
            m = Image.new("L", (514 * S, 460 * S), 0)
            ImageDraw.Draw(m).rounded_rectangle((26 * S, 26 * S, 488 * S, 434 * S), radius=60 * S, fill=255)
            im.paste(Image.new("RGB", m.size, c), (x * S, 136 * S), m.resize((514, 460)).filter(ImageFilter.GaussianBlur(9)).resize(m.size))
        body(im, 640, 350, 440, "#24130C")
        d = ImageDraw.Draw(im)
        write(d, 52, 56, "Where people count", fit(d, "Where people count", HEAD, 40, 500), "#1D4F8F")
        write(d, 1228, 56, "Where they live", fit(d, "Where they live", HEAD, 40, 500), "#7A4319", "rm")
    elif active == "families":
        write(d, 52, 70, "403 kinds, six families", font(HEAD, 46), INK)
        write(d, 590, 76, "one butterfly on a pin = ten species", font(HAND, 16), RED)
        for i, (name, n, k) in enumerate(f["rows"]):
            y = 134 + i * 53
            write(d, 52, y - 1, name, fit(d, name, TEXT, 18, 150), INK)
            write(d, 238, y - 1, str(n), font("palab.ttf", 18), RED, "rm")
            m = max(1, round(n / 10))
            for j in range(m):
                butterfly(im, 272 + j * 33.5, y, 16.5 if n >= 10 else 10, k)
            d.line((52 * S, (y + 26) * S, 900 * S, (y + 26) * S), fill="#CBB88F", width=2)
    else:
        b = STYLE["body"]
        card(im, b[0] - 18, b[1] - 16, b[2] + 36, b[3] + 28, pins=((.012, 0), (.988, 0)))
        d = ImageDraw.Draw(im)
        t = {"details": "The catalogue of the drawer", "about": "How the drawer was filled"}[active]
        write(d, 56, 66, t, font(HEAD, 40), INK)
        for i, k in enumerate(("peacock", "blue", "yellow")):
            butterfly(im, 1040 + i * 72, 64, 32, k)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on = keys[i] == active
        card(im, x, y - (4 if on else 0), w, h + (4 if on else 0), "#FFFFFF" if on else "#F1E6CB", rim=False, pins=((.06, 0),))
        if on:
            q = ImageDraw.Draw(im)
            q.rectangle((x * S, (y + h - 3) * S, (x + w) * S, (y + h) * S), fill=RED)
    frame(im)
