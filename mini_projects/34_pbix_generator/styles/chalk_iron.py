"""A raw gym: black rubber and concrete, chalk dust and handprints, plates in competition colours; one loaded barbell crosses every page and bends more each time; the pages are plates that stand in a rack at the bottom edge."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, font, tabs, write

RED, BLUE, YELLOW, GREEN = "#CE1F2B", "#1D56B5", "#F0B414", "#1C8A48"
CHALK, RUBBER, CONCRETE, IRON, STEEL = "#F3F0E8", "#17181A", "#B7B3A9", "#2B2D31", "#8E939B"
HEAVY = "HATTEN.TTF"
RACK = [RED, BLUE, YELLOW, GREEN, RED, "#555A62", "#555A62"]
NX = [250 + i * 130 for i in range(7)]
STYLE = dict(tab_boxes=[[x - 48, 681, 96, 26] for x in NX], tab_size=11, body=[172, 128, 936, 506], font="Segoe UI", NAVY="#0E0F11", TEAL=BLUE, ACCENT=RED, INK=CHALK, MUTED="#D2CFC7", BG=RUBBER, CARD="#1E2023", EDGE="#3A3D42",
             nav_texts=["#FFFFFF", "#FFFFFF", "#15161A", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF"], nav_text="#FFFFFF", nav_active_text="#15161A", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#1E2023", "#5C2126", "#A81E28"), heat_text="ink", donut_bottom=True, series=[RED, YELLOW, BLUE, GREEN, CHALK, STEEL, "#F08A7E", "#8FB4EE"])

flatbar = lambda y0, sag, p=2: lambda x: y0 + sag * abs((x - 640) / 640) ** p
# page: floor, the line of the bar, and the plates as (x, half height, half width, colour)
pair = lambda *q: [(x, *r) for x0, *r in q for x in (x0, W - x0)]
PAGE = dict(
    starts=(RUBBER, flatbar(238, 20), pair((150, 165, 13, RED), (120, 165, 13, BLUE), (91, 128, 10, YELLOW))),
    women=(CONCRETE, flatbar(584, 44), pair((168, 52, 8, GREEN), (148, 52, 8, YELLOW), (128, 52, 8, BLUE), (108, 52, 8, RED))),
    lifts=(RUBBER, flatbar(346, 72), pair((146, 86, 11, RED), (120, 86, 11, BLUE), (94, 86, 11, YELLOW), (68, 86, 11, GREEN))),
    raw=(CONCRETE, lambda x: 122 + 190 * (max(0, x) / W) ** 3, [(1096, 158, 15, RED), (1131, 158, 15, RED), (1166, 158, 15, BLUE), (1199, 130, 12, YELLOW), (1227, 102, 10, GREEN)]),
    strongest=(RUBBER, flatbar(46, 330), pair((176, 116, 14, RED), (142, 116, 14, RED), (108, 116, 14, BLUE), (74, 116, 14, BLUE), (40, 116, 14, YELLOW))),
    details=(RUBBER, flatbar(26, 460, 8), pair((98, 76, 12, RED), (71, 76, 12, BLUE), (44, 76, 12, YELLOW), (17, 76, 12, GREEN))),
    about=(RUBBER, flatbar(26, 620, 8), pair((98, 76, 12, RED), (71, 76, 12, RED), (44, 76, 12, BLUE), (17, 76, 12, BLUE))))

rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
tone = lambda c, k: tuple(int(min(255, v * k)) for v in rgb(c))


def noise(gen, a, b, w, h):
    return np.asarray(Image.fromarray((gen.random((max(2, a), max(2, b))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255


def ground(im, colour, seed):
    gen, rnd = np.random.default_rng(seed), random.Random(seed)
    w, h = W * S, H * S
    if colour == RUBBER:
        px = rgb(colour) + ((noise(gen, H, W, w, h) - .5) * 9 + (noise(gen, 6, 9, w, h) - .5) * 8)[..., None]
        im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")))
        d = ImageDraw.Draw(im)
        for _ in range(2600):                                             # the flecks of gym rubber
            x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(1, 3.4)
            d.ellipse((x - r, y - r * .7, x + r, y + r * .7), fill=rnd.choice(["#2A2C30", "#2F3237", "#26313F", "#36383C"]))
        for x in (426, 853):                                              # the seams of the mats
            d.line((x * S, 0, x * S, h), fill="#0D0E0F", width=4)
    else:
        px = rgb(colour) + ((noise(gen, H // 2, W // 2, w, h) - .5) * 14 + (noise(gen, 5, 8, w, h) - .5) * 26 + (noise(gen, 24, 40, w, h) - .5) * 12)[..., None]
        im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")))
        d = ImageDraw.Draw(im, "RGBA")
        for _ in range(240):
            x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(1.5, 6)
            d.ellipse((x - r, y - r * .8, x + r, y + r * .8), fill=(70, 66, 60, 70))
        for x, y in ((20, 20), (1260, 20), (20, 640), (1260, 640)):          # the holes of the formwork
            d.ellipse(((x - 7) * S, (y - 7) * S, (x + 7) * S, (y + 7) * S), fill=(60, 57, 52, 190))


def dust(im, x, y, r, strength=90, seed=1):
    """A cloud of chalk."""
    gen = np.random.default_rng(seed)
    n = round(2 * r * S); yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    a = np.clip(1 - np.hypot(xx, yy), 0, 1) ** 1.4 * (noise(gen, 8, 8, n, n) * .7 + noise(gen, 40, 40, n, n) * .5) * strength
    a += (gen.random((n, n)) > .996) * np.clip(1 - np.hypot(xx, yy), 0, 1) * 150
    im.paste(Image.new("RGB", (n, n), CHALK), (round((x - r) * S), round((y - r) * S)), Image.fromarray(np.clip(a, 0, 255).astype("uint8")))


def rub(im, mask, box, colour, seed, solid=.8):
    """Put a mask on the page as chalk: broken by the grain of the floor."""
    gen = np.random.default_rng(seed); w, h = mask.size
    g = noise(gen, h // 3, w // 3, w, h) * .6 + noise(gen, h // 30, w // 12, w, h) * .4
    a = np.asarray(mask, float) * np.clip((g - (.5 - solid * .42)) * 7, .1, 1)
    halo = np.asarray(mask.filter(ImageFilter.GaussianBlur(14)), float) * .16
    im.paste(Image.new("RGB", (w, h), colour), box, Image.fromarray(np.clip(np.maximum(a, halo), 0, 255).astype("uint8")))


def chalk(im, x, y, text, size, colour=CHALK, anchor="lm", width=None, solid=.8):
    f = font(HEAVY, size); probe = ImageDraw.Draw(im)
    while width and probe.textlength(text, font=f) > width * S:
        size -= 1; f = font(HEAVY, size)
    b = probe.textbbox((x * S, y * S), text, font=f, anchor=anchor); p = 40
    m = Image.new("L", (int(b[2] - b[0]) + 2 * p, int(b[3] - b[1]) + 2 * p))
    ImageDraw.Draw(m).text((x * S - b[0] + p, y * S - b[1] + p), text, font=f, fill=255, anchor=anchor)
    rub(im, m, (int(b[0]) - p, int(b[1]) - p), colour, len(text) * 7 + round(x), solid)


def hand(im, x, y, size, deg, seed, left=False):
    n = 420; m = Image.new("L", (n, n)); d = ImageDraw.Draw(m)
    d.ellipse((130, 215, 290, 385), fill=255); d.ellipse((140, 190, 285, 290), fill=255)
    for a, b, w in (((158, 225), (128, 95), 36), ((196, 210), (184, 55), 38), ((234, 210), (240, 62), 38), ((268, 230), (296, 112), 32), ((150, 320), (70, 232), 40)):
        for lo, hi in ((0, .36), (.42, .68), (.74, 1)):                      # the joints leave gaps
            p, q = [tuple(a[k] + (b[k] - a[k]) * t for k in (0, 1)) for t in (lo, hi)]
            d.line((*p, *q), fill=235, width=w)
            for o in (p, q):
                d.ellipse((o[0] - w / 2, o[1] - w / 2, o[0] + w / 2, o[1] + w / 2), fill=235)
    d.line((165, 300, 250, 245), fill=60, width=6); d.line((160, 330, 262, 290), fill=60, width=6)
    if left:
        m = m.transpose(Image.FLIP_LEFT_RIGHT)
    m = m.rotate(deg, Image.BICUBIC, expand=True).resize((round(size * S), round(size * S)), Image.LANCZOS)
    rub(im, m, (round((x - size / 2) * S), round((y - size / 2) * S)), CHALK, seed, .52)


def disc(im, cx, cy, r, colour, hub=.44, text=None, dark=True):
    """A plate from the front."""
    n = round(2 * r * S) + 60; yy, xx = np.mgrid[0:n, 0:n]; q = (xx - n / 2) / (r * S), (yy - n / 2) / (r * S)
    rad = np.hypot(*q); light = 1 - .16 * (q[0] + q[1]) / 1.4                # light from the upper left
    k = np.select([rad > .965, rad > .90, rad > .875, rad > .80, rad > .785, rad > hub + .09, rad > hub + .07], [.62, 1.06, .55, .98, .7, .9, .6], .4)
    px = rgb(colour) * (k * light)[..., None]
    steel = (rad < hub + .05) & (rad >= hub)
    px = np.where(steel[..., None], rgb("#A9AEB6") * (light * 1.0)[..., None], px)
    px = np.where((rad < hub)[..., None], rgb("#17181B") * (light)[..., None], px)
    sh = Image.new("L", (n, n)); ImageDraw.Draw(sh).ellipse((40, 44, n - 20, n - 14), fill=170)
    at = (round(cx * S - n / 2), round(cy * S - n / 2))
    im.paste(Image.new("RGB", (n, n), "#000000"), at, sh.filter(ImageFilter.GaussianBlur(12)))
    m = Image.new("L", (n, n)); ImageDraw.Draw(m).ellipse((30, 30, n - 30, n - 30), fill=255)
    im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")), at, m)
    if text:
        chalk(im, cx, cy + r * (hub + .09 + .785) / 2, text, r * .27, CHALK if colour != YELLOW else "#17181B", "mm", solid=1)


def barbell(im, line, plates):
    d = ImageDraw.Draw(im, "RGBA")
    pts = [(x, line(x)) for x in range(-20, W + 21, 4)]
    inner = min((abs(p[0] - 640) for p in plates), default=600) - 34
    one = len({p[0] > 640 for p in plates}) == 1
    sleeve = lambda x: (x - 640 if one else abs(x - 640)) > inner
    d.line([(x * S, (y + 9) * S) for x, y in pts], fill=(0, 0, 0, 90), width=10 * S)
    for w, off, c in ((11, 0, "#4C5057"), (8, -.8, "#A5AAB2"), (3, -2.2, "#E9ECEF")):
        d.line([(x * S, (y + off) * S) for x, y in pts], fill=c, width=round(w * S), joint="curve")
    for x in range(200, 1080, 4):                                          # the knurling, with smooth gaps
        if not (400 < x < 440 or 840 < x < 880) and not sleeve(x):
            y = line(x); d.line(((x - 2) * S, (y - 4) * S, (x + 2) * S, (y + 4) * S), fill=(40, 42, 46, 110), width=2)
    for side in ((True,) if one else (False, True)):
        run = [(x, y) for x, y in pts if sleeve(x) and (x > 640) == side]
        for w, off, c in ((21, 0, "#3E4248"), (17, -1, "#9BA0A8"), (5, -5, "#E4E7EA")):
            d.line([(x * S, (y + off) * S) for x, y in run], fill=c, width=w * S, joint="curve")
    def slab(x, hh, hw, colour):
        y, g = line(x), math.atan((line(x + 3) - line(x - 3)) / 6)
        c, s = math.cos(g), math.sin(g)
        T = lambda a, b: ((x + a * c - b * s) * S, (y + a * s + b * c) * S)
        shape = lambda w, h, r: [T(sx * (w - r) + r * math.cos(t), sy * (h - r) + r * math.sin(t)) for sx, sy, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in [(q + i / 4) * math.pi / 2 for i in range(5)]]
        d.polygon([(a + 10, b + 14) for a, b in shape(hw, hh, 4)], fill=(0, 0, 0, 90))
        d.polygon(shape(hw, hh, 4), fill=tone(colour, .55))
        for i in range(40):                                               # round: light in the upper third
            t0, t1 = -1 + i / 20, -1 + (i + 1.2) / 20
            k = .62 + .5 * math.exp(-((t0 + .38) / .42) ** 2)
            e = (hh - 3)
            d.polygon([T(-hw + 1.5, t0 * e), T(hw - 1.5, t0 * e), T(hw - 1.5, min(1, t1) * e), T(-hw + 1.5, min(1, t1) * e)], fill=tone(colour, k))
        d.line([T(-hw + 3.5, -hh + 5), T(-hw + 3.5, hh - 5)], fill=(255, 255, 255, 60), width=4)
    for p in plates:
        slab(*p)
    far = sorted(plates, key=lambda p: abs(p[0] - 640))
    for p in far[:1 if one else 2]:                                        # collars
        slab(p[0] - math.copysign(p[2] + 7, p[0] - 640), 20, 5, STEEL)


def rack(im, d, keys, active):
    d.rectangle((0, 712 * S, W * S, H * S), fill="#0C0D0E")
    for i, (x, k) in enumerate(zip(NX, keys)):
        on = k == active; r = 78 if on else 64; c = CHALK if on else RACK[i]
        cy = 724
        for q, t in ((r, .6), (r - 3, 1.02), (r - 9, .72), (r - 11, .94)):
            d.ellipse(((x - q) * S, (cy - q) * S, (x + q) * S, (cy + q) * S), fill=tone(c, t))
    for i in range(8):                                                    # the posts and the rail of the rack
        x = NX[0] - 65 + i * 130
        d.rounded_rectangle(((x - 4) * S, 662 * S, (x + 4) * S, 724 * S), radius=4 * S, fill="#5B6068"); d.rectangle(((x - 2) * S, 666 * S, (x - 1) * S, 720 * S), fill="#B4B9C0")
    d.rectangle((150 * S, 710 * S, 1130 * S, 716 * S), fill="#6A6F77"); d.rectangle((150 * S, 710 * S, 1130 * S, 711 * S), fill="#C9CDD2")


def scene(im, d, st, keys, active, title, data):
    floor, line, plates = PAGE[active]
    ground(im, floor, 3 + keys.index(active))
    if active == "starts":
        dust(im, 640, 120, 250, 60, 2); dust(im, 1080, 60, 150, 90, 5)
        chalk(im, 640, 112, "4,087,367", 212, anchor="mm")
        chalk(im, 1120, 470, "STARTS", 60); chalk(im, 1120, 516, "IN ALL", 40)
        barbell(im, line, plates)
    elif active == "women":
        for q in ((1120, 522, 104, -14, 4, False), (1010, 530, 100, 12, 5, True)):
            hand(im, *q)
        barbell(im, line, plates)
        disc(im, 268, 322, 262, BLUE, .52)
        chalk(im, 268, 300, "36%", 176, anchor="mm"); chalk(im, 268, 398, "WOMEN, 2025", 40, anchor="mm", solid=1)
        dust(im, 420, 520, 120, 100, 3)
        chalk(im, 566, 68, "ONE IN EIGHT IN 1990.", 92, "#1B1B1D", solid=.95); chalk(im, 566, 154, "MORE THAN ONE IN THREE NOW.", 92, "#A81720", width=690, solid=.95)
    elif active == "lifts":
        barbell(im, line, plates)
        for x, c, t in ((230, RED, "SQUAT"), (640, YELLOW, "BENCH PRESS"), (1050, BLUE, "DEADLIFT")):
            disc(im, x, 164, 150, c, .44, t)
            chalk(im, x, 118, "AVERAGE", 21, "#C9CDD2", "mm", solid=1); chalk(im, x, 202, "KG", 28, anchor="mm", solid=1)
        dust(im, 435, 60, 110, 90, 8); dust(im, 850, 250, 90, 90, 9)
        chalk(im, 182, 452, "THE LIGHT", 84); chalk(im, 182, 526, "ONES WIN", 84)
    elif active == "raw":
        barbell(im, line, plates)
        chalk(im, 36, 62, "OUT OF THE SUIT, INTO A T-SHIRT", 104, "#1B1B1D", width=960, solid=.95)
        hand(im, 1150, 600, 120, -20, 6)
    elif active == "strongest":
        dust(im, 640, 150, 200, 80, 4)
        chalk(im, 640, 134, "1,225 KG", 148, anchor="mm"); chalk(im, 640, 222, "THE BIGGEST TOTAL HERE: COLTON ENGELBRECHT, 2026", 32, YELLOW, "mm", solid=1)
        barbell(im, line, plates)
    else:
        barbell(im, line, plates)
        chalk(im, 640, 84, "START BY START" if active == "details" else "HOW IT WAS WEIGHED", 74, anchor="mm")
        dust(im, 1000, 90, 90, 70, 3)
    rack(im, ImageDraw.Draw(im), keys, active)
