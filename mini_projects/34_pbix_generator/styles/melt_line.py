"""One white floe on a dark sea. The floe of each page has the area of the Arctic ice on the lowest day of an average year of one decade, in the same scale, so it shrinks from page to page.
Cracks run through it, charts lie on the ice and in the water. The pages are splinters that broke off and drift on an arc around the floe."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, font, write

SEA, ICE, INK, RED, FOAM = "#05192A", "#F5FAFC", "#0A2740", "#E0392B", "#DCEFF6"
BIG, SMALL = "FRAMDCN.TTF,bahnschrift.ttf", "segoeui.ttf"
R0 = 430                                                                                                    # the floe of the 1980s
LOW = dict(calendar=("1980s", 6.963), september=("1990s", 6.425), south=("2000s", 5.468), records=("2010s", 4.425), seas=("2020s", 4.407))          # mean of the lowest days, million km2 (clean CSV)
AT = dict(calendar=(405, 360), september=(700, 235), south=(735, 440), records=(400, 360), seas=(735, 360))
RAD = {k: R0 * math.sqrt(v[1] / LOW["calendar"][1]) for k, v in LOW.items()}
CAP = dict(calendar=(850, 712), september=(700, 697), south=(28, 712), records=(762, 712), seas=(28, 712))                                       # where the caption of the floe stands
TAB = [(405 + 757 * math.cos(math.asin(dy / 757)), 360 + dy) for dy in range(-297, 298, 99)]
STYLE = dict(tab_boxes=[[x, y - 17, 112, 34] for x, y in TAB], tab_size=11, body=[44, 120, 960, 545], font="Segoe UI", NAVY=INK, TEAL="#1F5E93", ACCENT=RED, INK=INK, MUTED="#3F5B70", BG=SEA, CARD=ICE, EDGE="#BBD5E1",
             nav_text=FOAM, nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#B9DBE9", "#5FA5C6"), heat_text="ink", donut_bottom=True, series=["#1F5E93", RED, "#5E9BC0", "#0A2740", "#E98A6B", "#7FA8BC", "#14808C", "#A3123A"])


def noise(rng, cells, octaves=4):
    out, k = np.zeros((H, W), "float32"), 1.0
    for _ in range(octaves):
        a = Image.fromarray((rng.random((max(2, cells * 9 // 16), cells)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
        out += (np.asarray(a, "float32") / 127.5 - 1) * k
        cells, k = cells * 2, k * 0.55
    return out


def rim(rng, cx, cy, r, rough=0.012, n=420):
    """The outline of a floe: a circle with a rough edge of the same area."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    w = sum(rng.normal() / k ** 0.8 * np.sin(k * a + rng.random() * 6.28) for k in range(3, 40))
    w = w / np.abs(w).max() * rough + rng.normal(0, rough * 0.16, n)
    rr = r * (1 + w)
    rr *= r / math.sqrt((rr ** 2).mean())
    return [(cx + p * math.cos(t), cy + p * math.sin(t)) for p, t in zip(rr, a)]


def walk(rng, x, y, ang, length, step=11, turn=0.33):
    pts, base = [(x, y)], ang
    for _ in range(int(length / step)):
        ang = base + rng.normal(0, turn)
        x, y = x + step * math.cos(ang), y + step * math.sin(ang)
        pts.append((x, y))
    return pts


def shard(cx, cy, w, h, seed):
    """A splinter with sharp ends and a flat middle for the word."""
    r = np.random.default_rng(seed)
    q = lambda a, b: float(r.uniform(a, b))
    return [(cx - w / 2 - q(4, 12), cy + q(-5, 5)), (cx - w * q(.36, .44), cy - h * q(.46, .56)), (cx - w * q(-.05, .1), cy - h * q(.56, .72)), (cx + w * q(.34, .42), cy - h * q(.42, .52)),
            (cx + w / 2 - q(0, 6), cy + q(-6, 6)), (cx + w * q(.28, .4), cy + h * q(.46, .6)), (cx - w * q(.1, .25), cy + h * q(.5, .7))]


def scene(im, d, st, keys, active, title, data):
    rng = np.random.default_rng(70 + keys.index(active))
    close = active not in AT
    cx, cy, r = (150, 360, 890) if close else (*AT[active], RAD[active])
    yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    far = np.hypot(np.abs(xx - cx) - 24 if active == "records" else xx - cx, yy - cy) - r
    swell = noise(rng, 7, 5)
    sea = np.array([5, 25, 42], "float32") + swell[..., None] * np.array([1.6, 4.5, 6.5])
    glow = np.exp(-np.clip(far, 0, None) / 26)[..., None]                                                   # the foot of the ice under water
    sea = sea + glow * np.array([14, 84, 104])
    im.paste(Image.fromarray(np.clip(sea, 0, 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC))
    tone = noise(rng, 9, 6)                                                                                 # the snow: almost white, bluer at the rim
    edge = np.exp(-np.clip(-far, 0, None) / 13)[..., None]
    snow = np.array([246, 250, 252], "float32") + np.clip(tone, -1.5, 1.5)[..., None] * np.array([3.2, 1.9, 1.2]) - edge * np.array([64, 28, 16])
    snow = Image.fromarray(np.clip(snow, 0, 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC)
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    up = lambda pts: [(x * S, y * S) for x, y in pts]
    shape = rim(rng, cx, cy, r, 0.006 if close else 0.013)
    if active == "records":                                                                                 # the floe has broken into two halves that drift apart
        cut, y = [], cy - r - 30
        while y < cy + r + 40:
            cut.append((cx + float(rng.normal(0, 9)) + 12 * math.sin(y / 70), y))
            y += 17
        for side in (-1, 1):
            half, hd = Image.new("L", im.size, 0), None
            hd = ImageDraw.Draw(half)
            hd.polygon(up(shape), fill=255)
            hd.polygon(up(cut + [(cx - side * 700, cy + r + 40), (cx - side * 700, cy - r - 30)]), fill=0)
            mask.paste(255, (round(side * 24 * S), round(side * 5 * S)), half)
    else:
        md.polygon(up(shape), fill=255)
    if active == "records":                                                                                 # the water in the gap is dark, only its banks shine
        soft = np.asarray(mask.resize((W, H)).filter(ImageFilter.GaussianBlur(13)), "float32")[..., None] / 255
        deep = np.array([5, 25, 42], "float32") + swell[..., None] * np.array([1.6, 4.5, 6.5]) + np.clip(soft * 1.5 - 0.25, 0, 1) * np.array([14, 84, 104])
        gap = Image.fromarray(((far < -2) * 255).astype("uint8")).resize(im.size, Image.BICUBIC)
        im.paste(Image.fromarray(np.clip(deep, 0, 255).astype("uint8")).resize(im.size, Image.BICUBIC), (0, 0), gap)
    lay = ImageDraw.Draw(snow)
    for i in range(9 if not close else 5):                                                                  # cracks start at the rim and run inwards; under the charts they fade
        a = i * 6.283 / 9 + float(rng.uniform(-.25, .25)) if not close else float(rng.uniform(-.38, .38))
        pts = walk(rng, cx + r * math.cos(a), cy + r * math.sin(a), a + math.pi + float(rng.uniform(-.4, .4)), r * float(rng.uniform(.14, .27)) if not close else 70)
        for k in range(len(pts) - 1):
            t = 1 - k / len(pts)
            c = tuple(round(246 + (b - 246) * t * 0.9) for b in (70, 140, 172))
            lay.line(up(pts[k:k + 2]), fill=c, width=max(1, round((0.7 + 3.4 * t * t) * S)))
            if k and k % 6 == 0:
                side = walk(rng, *pts[k], a + math.pi + float(rng.choice([-1, 1])) * 0.9, 44 * t + 10, 9)
                lay.line(up(side), fill=tuple(round(246 + (b - 246) * t * 0.55) for b in (70, 140, 172)), width=S)
    im.paste(snow, (0, 0), mask)
    d = ImageDraw.Draw(im)
    for _ in range(46):                                                                                     # crumbs close to the rim
        a, off = float(rng.uniform(0, 6.283)), float(rng.exponential(13)) + 9
        x, y, q = cx + (r + off) * math.cos(a), cy + (r + off) * math.sin(a), float(rng.uniform(1, 4.2))
        if active == "records" and abs(x - cx) < 40:
            continue
        d.polygon(up([(x + q * math.cos(t + a), y + q * float(rng.uniform(.5, 1)) * math.sin(t + a)) for t in (0, 1.3, 2.4, 3.6, 5)]), fill="#CBE4EE")
    now = keys.index(active)
    for i, (x, y) in enumerate(TAB[:len(keys)]):
        pts = shard(x + 56, y, 118, 40, 300 + i)
        if i == now:
            d.polygon(up([(a + 1, b + 5) for a, b in pts]), fill="#2F8CA6")
            d.polygon(up(pts), fill=ICE)
        else:
            d.polygon(up(pts), fill="#174A66")
            d.line(up(pts[:5]), fill="#5FA9C4", width=round(1.2 * S))
    big = lambda x, y, t, size, c=FOAM, anchor="ls": write(d, x, y, t, font(BIG, size), c, anchor)
    if active in CAP:
        dec, v = LOW[active]
        write(d, *CAP[active], f"White floe = Arctic ice on the lowest day, mean of the {dec}: {v:.1f} million km²", font(SMALL, 10.5), "#A9CBDA", "ls")
    if active == "calendar":
        for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()):
            a = math.radians(i * 30 + 15)
            write(d, cx + 338 * math.sin(a), cy - 338 * math.cos(a), m, font(BIG, 15), "#3F6C86", "mm")
        big(1080, 82, "THE RIM", 70, anchor="rs")
        big(1080, 146, "TURNS RED", 61, "#FF6A55", "rs")
        for i, (t, c) in enumerate(BANDS.values()):
            y = 306 + i * 23
            d.ellipse(((872 - 6) * S, (y - 6) * S, (872 + 6) * S, (y + 6) * S), fill=c, outline="#8FB8C9", width=S)
            write(d, 888, y, t, font(SMALL, 13), FOAM)
    elif active == "september":
        big(28, 84, "SEPTEMBER", 57)
        big(28, 136, "IS THE LOW", 54, "#8CC6DA")
    elif active == "south":
        big(28, 84, "THE SOUTH", 82)
        big(28, 148, "HELD. THEN IT FELL.", 54, "#FF6A55")
    elif active == "records":
        big(178, 148, "ARCTIC", 38, INK)
        big(452, 158, "ANTARCTIC", 38, INK)
        big(800, 74, "WHO HOLDS", 58)
        big(800, 126, "THE RECORDS", 50, "#8CC6DA")
        big(796, 228, "261", 94, "#FF6A55")
        write(d, 950, 180, "of all 365 lows in", font(SMALL, 15), FOAM)
        write(d, 950, 201, "the Antarctic fell", font(SMALL, 15), FOAM)
        write(d, 950, 222, "in 2023", font(SMALL, 15), FOAM)
    elif active == "seas":
        big(28, 84, "BARENTS SEA", 68)
        big(28, 142, "ALMOST EMPTY", 53, "#FF6A55")
    else:
        write(d, 44, 88, title.upper(), fit(d, title.upper(), BIG, 54, 880), INK, "ls")


BANDS = {"1 Over 2 less": ("over 2 million km² less", "#8E0F2E"), "2 1 to 2 less": ("1 to 2 million less", "#E0392B"), "3 0.5 to 1 less": ("0.5 to 1 million less", "#F4A07C"),
         "4 Near the average": ("near the average", "#C3DAE5"), "5 0.5 to 1 more": ("0.5 to 1 million more", "#4C9CCB"), "6 Over 1 more": ("over 1 million more", "#17508F")}
