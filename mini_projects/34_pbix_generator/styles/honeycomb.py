"""Honeycomb: every page is a comb of cells of very different sizes in black, honey and white with one coral cell; the big cells hold the charts, the small ones are the pattern, the pages are a flower of seven cells in the corner."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, tabs, write

INK, HONEY, AMBER, PALE, CREAM, CORAL, WHITE = "#17120B", "#F9B700", "#DE8A00", "#FFE08A", "#FFF7DF", "#F0452F", "#FFFFFF"
Q3 = math.sqrt(3)
NX, NY, NR = 1158, 597, 42                                    # the flower of the pages: middle cell and radius
NAV = [(NX, NY)] + [(NX + dx * 1.5 * NR * 1.05, NY + dy * Q3 * NR * 1.05) for dx, dy in ((0, -1), (1, -.5), (1, .5), (0, 1), (-1, .5), (-1, -.5))]
STYLE = dict(tab_boxes=[[x - 40, y - 13, 80, 26] for x, y in NAV], tab_size=11, body=[70, 130, 960, 530], font="Bahnschrift", NAVY=INK, TEAL=AMBER, ACCENT=CORAL, INK=INK, MUTED="#5C5140", BG=WHITE, CARD=WHITE, EDGE=WHITE,
             nav_text=INK, nav_active_text=WHITE, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFF7DF", "#F9B700", "#17120B"), heat_text="auto", donut_bottom=True, series=[CORAL, AMBER, INK, HONEY, "#7A6A4F", "#B9A67F"])
GROUND = dict(overview=INK, trip=CREAM, mites=HONEY, honey=INK, states=CREAM, details=CREAM, about=HONEY)
BIG = "ROCKEB.TTF"


def pts(cx, cy, r):
    return [((cx + r * math.cos(i * math.pi / 3)) * S, (cy + r * math.sin(i * math.pi / 3)) * S) for i in range(6)]


def cell(im, cx, cy, r, fill, rim=None, shadow=True):
    if shadow and r > 30:
        m = round(18 * S)
        k = round((r + 24) * S)
        a = Image.new("L", (2 * k, 2 * k), 0)
        ImageDraw.Draw(a).polygon([(x - cx * S + k, y - cy * S + k + 5 * S) for x, y in pts(cx, cy, r)], fill=90)
        a = a.filter(ImageFilter.GaussianBlur(7 * S))
        im.paste(Image.new("RGB", a.size, "#000000"), (round(cx * S - k), round(cy * S - k)), a)
    d = ImageDraw.Draw(im)
    d.polygon(pts(cx, cy, r), fill=fill)
    if rim:
        d.line(pts(cx, cy, r - 7) + pts(cx, cy, r - 7)[:2], fill=rim, width=round(1.6 * S), joint="curve")


def comb(im, r, tones, seed, keep=.8, away=()):
    """The pattern: a field of small cells; `away` = big cells (x, y, radius) near which nothing is drawn."""
    d, g = ImageDraw.Draw(im), random.Random(seed)
    for i in range(int(W / (1.5 * r)) + 2):
        for j in range(int(H / (Q3 * r)) + 2):
            x, y = i * 1.5 * r, (j + .5 * (i % 2)) * Q3 * r
            if g.random() < keep and all(math.hypot(x - a, y - b) > c + r * .9 for a, b, c in away):
                t = g.choice(tones)
                if t == "ring":
                    d.line(pts(x, y, r * .82) + pts(x, y, r * .82)[:2], fill=tones[0], width=round(1.5 * S), joint="curve")
                else:
                    d.polygon(pts(x, y, r * .92), fill=t)


def bee(im, x, y, k, angle):
    n = round(120 * k * S)
    p = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    e = lambda cx, cy, a, b, f: d.ellipse(((cx - a) * k * S, (cy - b) * k * S, (cx + a) * k * S, (cy + b) * k * S), fill=f)
    e(60, 74, 17, 30, INK)
    for yy in (62, 76, 90):
        half = 17 * math.sqrt(max(0, 1 - ((yy - 74) / 30) ** 2)) - 1
        d.rectangle(((60 - half) * k * S, (yy - 4) * k * S, (60 + half) * k * S, (yy + 3) * k * S), fill=HONEY)
    e(60, 42, 14, 13, "#5A4320")
    e(60, 26, 10, 9, INK)
    for sx in (-1, 1):
        d.line(((60 + sx * 4) * k * S, 19 * k * S, (60 + sx * 12) * k * S, 8 * k * S), fill=INK, width=round(2 * k * S))
        w = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ImageDraw.Draw(w).ellipse((62 * k * S, 34 * k * S, 114 * k * S, 56 * k * S), fill="#FFFFFFD8", outline="#8A7A5C", width=round(1.2 * k * S))
        w = w.rotate(18, Image.BICUBIC, center=(62 * k * S, 45 * k * S))
        p.alpha_composite(w if sx > 0 else w.transpose(Image.FLIP_LEFT_RIGHT))
    p = p.rotate(angle, Image.BICUBIC, expand=True)
    im.paste(p.convert("RGB"), (round(x * S - p.width / 2), round(y * S - p.height / 2)), p.getchannel("A"))


def lines(d, x, y, text, size, fill, step=1.3, face="bahnschrift.ttf", anchor="lm"):
    for i, t in enumerate(text):
        write(d, x, y + i * size * step, t, font(face, size), fill, anchor)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, GROUND.get(active, CREAM))
    nav = (NX, NY, 118)
    if active == "overview":
        big, two, three = (372, 360, 408), (930, 226, 250), (790, 590, 122)
        comb(im, 26, ["#3A2C12", "#2A2010", "#4A3813", "ring", HONEY], 4, .85, [big, two, three, nav])
        cell(im, *big, HONEY, "#FFD75E")
        lines(d, 372, 110, ["Each year about", "half of the hives", "are lost."], 48, INK, 1.12, BIG, "mm")
        lines(d, 372, 468, ["hives lost in 2025. That is 49 for each 100", "hives that stood there on 1 January.", "Beekeepers split the living hives in two,", "so a year later there were 6% more."], 19, INK, 1.32, anchor="mm")
        bee(im, 372, 634, .9, 24)
        cell(im, *two, WHITE, PALE)
        cell(im, *three, CORAL, "#FF8A78")
        lines(d, 790, 622, ["new hives", "made in 2025"], 17, WHITE, 1.3, anchor="mm")
        cell(im, 640, 676, 40, PALE)
        cell(im, 690, 34, 52, AMBER)
        cell(im, 1196, 60, 60, HONEY)
        bee(im, 1196, 60, .72, -40)
    elif active == "trip":
        big, a, b = (560, 360, 412), (122, 130, 126), (122, 590, 126)
        comb(im, 40, ["#F4E3B0", "#FBEBC0", "ring", "#F9D97A"], 8, .62, [big, a, b, nav, (1105, 170, 160)])
        cell(im, *big, INK, "#5A4520")
        lines(d, 560, 82, ["Bees that commute"], 37, HONEY, 1.1, BIG, "mm")
        cell(im, *a, HONEY, "#FFD75E")
        lines(d, 122, 158, ["in California", "each January"], 16, INK, 1.3, anchor="mm")
        cell(im, *b, CORAL, "#FF8A78")
        lines(d, 122, 618, ["in North Dakota", "each July"], 16, WHITE, 1.3, anchor="mm")
        cell(im, 1105, 170, 160, WHITE, PALE)
        lines(d, 1105, 96, ["Trucks bring the hives", "to California before the", "almond trees flower.", "In summer the hives", "stand on the northern", "plains and make honey."], 17, INK, 1.42, anchor="mm")
        for x, y, t in ((985, 420, -70), (1050, 372, -50), (944, 508, -100)):
            bee(im, x, y, .62, t)
    elif active == "mites":
        big, a, b = (706, 352, 412), (166, 190, 178), (190, 566, 146)
        comb(im, 20, ["#FFC933", "#EFA900", "ring", "#FFD75E", AMBER], 6, .9, [big, a, b, nav])
        cell(im, *big, WHITE, PALE)
        lines(d, 706, 56, ["The mite lets go"], 42, INK, 1.1, BIG, "mm")
        cell(im, *a, INK, "#5A4520")
        lines(d, 166, 236, ["of the hives had varroa", "mites in spring 2026"], 17, WHITE, 1.32, anchor="mm")
        cell(im, *b, CORAL, "#FF8A78")
        lines(d, 190, 604, ["had them in", "spring 2018"], 17, WHITE, 1.3, anchor="mm")
        cell(im, 1206, 60, 74, INK)
        bee(im, 60, 420, .7, 140)
    elif active == "honey":
        big, a, b = (420, 150, 660), (1100, 200, 142), (905, 598, 112)
        comb(im, 30, ["#3A2C12", "#2A2010", "ring", "#4A3813"], 11, .85, [(a[0], a[1], a[2]), b, nav])
        cell(im, *big, HONEY, "#FFD75E")
        lines(d, 60, 62, ["Half the honey", "of 1993"], 54, INK, 1.08, BIG)
        cell(im, *a, WHITE, PALE)
        lines(d, 1100, 232, ["a pound in 2025,", "up from $0.54", "in 1993"], 17, INK, 1.3, anchor="mm")
        cell(im, *b, CORAL, "#FF8A78")
        lines(d, 905, 628, ["pounds a hive,", "80 in 1993"], 16, WHITE, 1.3, anchor="mm")
        cell(im, 968, 440, 46, PALE)
        bee(im, 968, 440, .6, 50)
    elif active == "states":
        cells = st["pages"][active]["cells"]
        comb(im, 24, ["#F6E6B4", "#FBEFCB", "ring"], 3, .5, [(x, y, r + 6) for _, x, y, r, _ in cells] + [nav, (300, 60, 260), (1092, 224, 176)])
        cell(im, 1092, 224, 176, WHITE, PALE)
        lines(d, 44, 60, ["One state, a quarter of the honey"], 38, INK, 1.1, BIG)
        lines(d, 46, 98, ["A cell for each state, its area = honey made in 2025, million pounds"], 16, "#5C5140")
        for n, x, y, r, v in cells:
            c = CORAL if n == "North Dakota" else INK if r > 70 else HONEY if r > 40 else AMBER
            ink = INK if c in (HONEY, AMBER) else WHITE
            cell(im, x, y, r, c, {INK: "#5A4520", HONEY: "#FFD75E"}.get(c) if r > 40 else None)
            if n == "North Dakota":
                lines(d, x, y + 48, ["North Dakota", "of all the honey"], 16, WHITE, 1.3, anchor="mm")
                continue
            w = n.split(" ") if len(n) > 8 and " " in n else [n]
            f = fit(d, max(w, key=len), "bahnschrift.ttf", 17, 1.55 * r)
            for i, t in enumerate(w + [f"{v:.1f}"]):
                write(d, x, y + (i - len(w) / 2) * f.size / S * 1.12, t, f, ink, "mm")
    else:
        comb(im, 34, ["#F6E6B4", "#FBEFCB", "ring", HONEY] if active == "details" else ["#FFC933", "#EFA900", "ring", INK], 5, .8, [nav])
        x, y, w, h = st["body"]
        k = 38
        d.polygon([(a * S, b * S) for a, b in ((x - 26 + k, y - 18), (x + w + 26 - k, y - 18), (x + w + 26, y + h / 2), (x + w + 26 - k, y + h + 18), (x - 26 + k, y + h + 18), (x - 26, y + h / 2))], fill=WHITE)
        box(d, x - 6, y - 18, w + 12, h + 36, WHITE)
        cell(im, 120, 60, 92, AMBER)
        bee(im, 120, 56, .8, -30)
        t = "All rows" if active == "details" else "How to read it"
        box(d, 214, 22, 60 + d.textlength(t, font=font(BIG, 44)) / S, 76, WHITE)
        write(d, 240, 60, t, font(BIG, 44), INK)
    lit = keys.index(active)
    for i in range(len(keys)):
        cell(im, *NAV[i], NR, CORAL if i == lit else HONEY if GROUND.get(active) in (INK, CREAM) else WHITE, None, False)
    d.line(pts(*NAV[lit], NR - 4) + pts(*NAV[lit], NR - 4)[:2], fill=WHITE, width=round(1.6 * S), joint="curve")
