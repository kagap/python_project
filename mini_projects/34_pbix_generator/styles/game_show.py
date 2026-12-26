"""A television game show of the 1970s: brown, orange and cream rainbow ribbons, letters built of stripes and light bulbs, a glass drum full of glossy balls; the pages are numbered balls that wait in a glass chute."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, write

BROWN, COCOA, RUST, ORANGE, MUSTARD, CREAM, TEAL, OLIVE, PINK = "#3B1A10", "#5C2A17", "#B83A1B", "#EC6A1E", "#F4B02C", "#FFF0D2", "#1F7F7B", "#7F8E2C", "#D9596B"
RAINBOW = [RUST, ORANGE, MUSTARD, CREAM]
BALLS = [[798 + i * 66, 24, 62, 62] for i in range(7)]
STYLE = dict(tab_boxes=[[x - 1, y + 21, 64, 26] for x, y, _, _ in BALLS], tab_size=10, body=[62, 150, 1156, 520], font="Trebuchet MS", NAVY=BROWN, TEAL=TEAL, ACCENT=ORANGE, INK=BROWN, MUTED="#6B3A22", BG=CREAM, CARD=CREAM, EDGE="#E3C38F",
             nav_text=CREAM, nav_active_text=BROWN, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#4FA5A0", "#FFF0D2", "#F07A2E"), heat_text="ink", donut_bottom=True, series=["#FFF3C9", "#FFE79A", "#FFD766", "#FBC23B", "#F7A92C", "#F48F25", "#F0741F", "#E65A22", "#E2486A", "#E88CA0", "#8FC9C0", "#3FA39C"])


# ---- letters: every sign is a set of paths, height 1, y down
def arc(cx, cy, rx, ry, a, b, n=40):
    return [(cx + rx * math.cos(math.radians(t)), cy + ry * math.sin(math.radians(t))) for t in np.linspace(a, b, n)]


def ring(w=.62, r=.31):
    return arc(r, r, r, r, 180, 360) + arc(r, 1 - r, r, r, 0, 180) + [(0, r)]


BOWL = lambda y0, y1, x=.28: [(0, y0), (x, y0)] + arc(x, (y0 + y1) / 2, (y1 - y0) / 2 * 1.08, (y1 - y0) / 2, -90, 90) + [(0, y1)]
GLYPH = {
    "A": (.68, [[(0, 1), (0, .34)] + arc(.34, .34, .34, .34, 180, 360) + [(.68, 1)], [(0, .64), (.68, .64)]]), "B": (.56, [[(0, 0), (0, 1)], BOWL(0, .48), BOWL(.48, 1, .29)]),
    "C": (.6, [arc(.31, .31, .31, .31, -25, -180) + arc(.31, .69, .31, .31, 180, 25)]), "D": (.62, [[(0, 0), (0, 1)], [(0, 0), (.25, 0)] + arc(.25, .37, .37, .37, -90, 0) + arc(.25, .63, .37, .37, 0, 90) + [(0, 1)]]),
    "E": (.5, [[(.5, 0), (0, 0), (0, 1), (.5, 1)], [(0, .5), (.42, .5)]]), "G": (.64, [arc(.31, .31, .31, .31, -25, -180) + arc(.31, .69, .31, .31, 180, 0) + [(.62, .54), (.38, .54)]]),
    "H": (.62, [[(0, 0), (0, 1)], [(.62, 0), (.62, 1)], [(0, .5), (.62, .5)]]), "I": (0, [[(0, 0), (0, 1)]]), "K": (.58, [[(0, 0), (0, 1)], [(.56, 0), (.03, .54)], [(.2, .4), (.58, 1)]]),
    "L": (.48, [[(0, 0), (0, 1), (.48, 1)]]), "M": (.8, [[(0, 1), (0, 0), (.4, .58), (.8, 0), (.8, 1)]]), "N": (.62, [[(0, 1), (0, 0), (.62, 1), (.62, 0)]]), "O": (.62, [ring()]),
    "P": (.56, [[(0, 1), (0, 0)], BOWL(0, .54)]), "R": (.58, [[(0, 1), (0, 0)], BOWL(0, .52), [(.26, .52), (.58, 1)]]), "S": (.6, [arc(.3, .25, .3, .25, -20, -270) + arc(.3, .75, .3, .25, -90, 160)]),
    "T": (.6, [[(0, 0), (.6, 0)], [(.3, 0), (.3, 1)]]), "U": (.62, [[(0, 0)] + arc(.31, .69, .31, .31, 180, 0) + [(.62, 0)]]), "V": (.64, [[(0, 0), (.32, 1), (.64, 0)]]),
    "W": (.86, [[(0, 0), (.2, 1), (.43, .3), (.66, 1), (.86, 0)]]), "Y": (.62, [[(0, 0), (.31, .5), (.62, 0)], [(.31, .5), (.31, 1)]]),
    "0": (.62, [ring()]), "1": (.24, [[(0, .2), (.24, 0), (.24, 1)]]), "2": (.6, [arc(.3, .3, .3, .3, 190, 385) + [(0, 1), (.6, 1)]]), "7": (.58, [[(0, 0), (.58, 0), (.18, 1)]]),
    "9": (.6, [arc(.3, .3, .3, .3, 0, 360) + [(.6, .6)] + arc(.3, .7, .3, .3, 0, 140)]), "%": (.78, [arc(.17, .2, .17, .2, 0, 360), arc(.61, .8, .17, .2, 0, 360), [(.68, 0), (.1, 1)]]), " ": (.2, []),
}


def dense(p, step):
    p = np.array(p, float); L = np.hypot(*np.diff(p, axis=0).T); c = np.r_[0, np.cumsum(L)]; n = max(2, int(round(c[-1] / step)) + 1); t = np.linspace(0, c[-1], n)
    return np.c_[np.interp(t, c, p[:, 0]), np.interp(t, c, p[:, 1])]


def length(text, h, k=.2, gap=.13):
    return sum(GLYPH[c][0] + k + gap for c in text) * h - gap * h


def letters(im, x, y, text, h, k=.2, face=(RUST, ORANGE, MUSTARD), edge=CREAM, side=BROWN, depth=.07, bulbs=True, gap=.13):
    """(x, y) = top left of the word; h = height without the thickness of the stroke k."""
    d = ImageDraw.Draw(im); r = k * h / 2; paths = []; cx = x + r
    for c in text:
        w, ps = GLYPH[c]; paths += [[(cx + a * h, y + r + b * h) for a, b in p] for p in ps]; cx += (w + k + gap) * h
    pts = [dense(p, 1) for p in paths]

    def run(rad, col, dx=0, dy=0):
        for p in pts:
            for a, b in p:
                oval(d, a + dx, b + dy, rad, col)
    if depth:
        for i in range(max(1, int(depth * h)), 0, -1):
            run(r + 2.2, side, i, i)
    run(r + 2.2, edge)
    for i, c in enumerate(face):
        run(r * (1 - i / len(face) * .82), c)
    if bulbs:
        spots = [q for p in paths for q in dense(p, max(9, r * 1.12))]; lamps(im, spots, max(2, r * .26))


def lamps(im, spots, r, glow=1):
    m = Image.new("L", im.size); q = ImageDraw.Draw(m)
    for a, b in spots:
        oval(q, a, b, r * 1.9, 165)
    m = m.filter(ImageFilter.GaussianBlur(r * S * .9)); im.paste("#FFE9A0", (0, 0), m) if glow else None
    d = ImageDraw.Draw(im)
    for a, b in spots:
        oval(d, a, b, r, "#FFF6D0"); oval(d, a - r * .25, b - r * .25, r * .55, "#FFFFFF")


# ---- ribbons and balls
def strip(d, p, a, b, col):
    """A stripe between the distances a and b to the right of the path."""
    p = np.array(p, float); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
    d.polygon([tuple(v) for v in np.r_[p + n * a, (p + n * b)[::-1]] * S], fill=col)


def rainbow(d, p, width, cols=RAINBOW, start=0):
    p = dense(p, 3)
    for i, c in enumerate(cols):
        strip(d, p, start + i * width, start + (i + 1) * width + (.5 if i < len(cols) - 1 else 0), c)


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


@lru_cache(None)
def sprite(r, col):
    n = int(2 * r * S) + 2; y, x = (np.mgrid[0:n, 0:n] - (n - 1) / 2) / (r * S); q = np.hypot(x, y); c = rgb(col)
    z = np.sqrt(np.clip(1 - q ** 2, 0, 1)); light = np.clip((-.45 * x - .6 * y + .66 * z), 0, 1); px = c * (.42 + .72 * light)[..., None]
    px += (255 - px) * (np.clip(1 - np.hypot((x + .33) / .36, (y + .47) / .22), 0, 1) ** .55 * .85)[..., None]
    px += (rgb("#FFD9A0") - px) * (np.clip((q - .72) / .28, 0, 1) * np.clip(.7 * x + .7 * y, 0, 1) * .45)[..., None]
    return Image.fromarray(np.clip(px, 0, 255).astype("uint8")), Image.fromarray((np.clip((1 - q) * r * S + .5, 0, 1) * 255).astype("uint8"))


def ball(im, x, y, r, col, text=None, size=None, disc=True):
    a, m = sprite(r, col); im.paste(a, (round(x * S - a.width / 2), round(y * S - a.height / 2)), m)
    if text:
        d = ImageDraw.Draw(im)
        if disc:
            oval(d, x, y, r * .58, CREAM)
        write(d, x, y, text, font("trebucbd.ttf", size or r * .72), BROWN if disc else CREAM, "mm")


def shade(im, shape, fill, alpha, blur=0):
    m = Image.new("L", im.size); shape(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(blur * S)) if blur else m
    im.paste(fill, (0, 0), m.point(lambda v: int(v * alpha)))


def chute(im, keys, active):
    x0, x1, y0, y1 = 786, 1300, 18, 92; e = lambda q, g=0: q.rounded_rectangle(((x0 + g) * S, (y0 + g) * S, (x1 - g) * S, (y1 - g) * S), (y1 - y0) / 2 * S - g * S, fill=255)
    shade(im, lambda q: q.rounded_rectangle((x0 * S, (y0 + 7) * S, x1 * S, (y1 + 9) * S), 37 * S, fill=255), "#1C0A05", .4, 5)
    shade(im, e, "#2A120B", .82)
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), 37 * S, outline="#F6DDB0", width=6)
    cols = [RUST, TEAL, "#A8560F", OLIVE, "#A33548", "#7A4424", "#7A4424"]
    for i, ((x, y, w, _), k) in enumerate(zip(BALLS, keys)):
        on = k == active; cx, cy = x + w / 2, y + 31
        if on:
            shade(im, lambda q: oval(q, cx, cy, 37, 255), "#FFD76A", .9, 5)
        ball(im, cx, cy, 32, MUSTARD if on else cols[i % 7]); d = ImageDraw.Draw(im)
        if on:
            oval(d, cx, cy, 26, CREAM)
        write(d, cx, y + 13 if on else y + 13, str(i + 1), font("trebucbd.ttf", 12), RUST if on else CREAM, "mm")
    shade(im, lambda q: q.rounded_rectangle(((x0 + 26) * S, (y0 + 5) * S, (x1 - 10) * S, (y0 + 9) * S), 2 * S, fill=255), "#FFFFFF", .28, .6)


def drum(im, a):
    cx, cy, r = a["cx"], a["cy"], a["r"]; d = ImageDraw.Draw(im)
    d.polygon([((cx - 120) * S, 640 * S), ((cx + 120) * S, 640 * S), ((cx + 190) * S, 722 * S), ((cx - 190) * S, 722 * S)], fill=RUST); d.polygon([((cx - 104) * S, 640 * S), ((cx + 104) * S, 640 * S), ((cx + 160) * S, 722 * S), ((cx - 160) * S, 722 * S)], fill=ORANGE)
    shade(im, lambda q: oval(q, cx + 6, cy + 10, r + 16, 255), "#1C0A05", .5, 8); d = ImageDraw.Draw(im)
    oval(d, cx, cy, r + 17, CREAM); oval(d, cx, cy, r + 14, RUST); oval(d, cx, cy, r + 3, MUSTARD)
    lamps(im, [(cx + (r + 8.5) * math.cos(t), cy + (r + 8.5) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)], 3)
    n = 2 * r * S; y, x = (np.mgrid[0:n, 0:n] - n / 2) / (r * S); q = np.hypot(x, y); px = rgb("#FFF6E2") + (rgb("#F2C98C") - rgb("#FFF6E2")) * np.clip(q ** 2.4 * .9 + .12 * y, 0, 1)[..., None]
    im.paste(Image.fromarray(np.clip(px, 0, 255).astype("uint8")), (round((cx - r) * S), round((cy - r) * S)), Image.fromarray(((q < 1) * 255).astype("uint8")))
    d = ImageDraw.Draw(im); y = a["chance_y"]; half = math.sqrt(r * r - (y - cy) ** 2) - 4
    for t in np.arange(-half, half, 11):
        d.line(((cx + t) * S, y * S, (cx + t + 6) * S, y * S), fill="#C98B4E", width=4)
    for x, y, c, n in a["balls"]:                                            # glossy balls exactly under the live points
        shade(im, lambda q: oval(q, x + 2, y + 4, 17, 255), "#7A3E14", .35, 2); ball(im, x, y, 17.3, c, str(n), 13.5)
    d = ImageDraw.Draw(im)
    for i in (0, 1):
        d.arc(((cx - r + 12 + i * 9) * S, (cy - r + 12 + i * 9) * S, (cx + r - 12 - i * 9) * S, (cy + r - 12 - i * 9) * S), 200 + i * 4, 236 - i * 6, fill="#FFFFFF", width=12 - 6 * i)


def p_drum(im, d, a):
    box(d, 0, 0, W, H, BROWN)
    cx, cy, r = a["cx"], a["cy"], a["r"]; w = 21; R = r + 17 + 4 * w                       # the ribbon comes along the floor and runs round the drum
    rainbow(d, [(-10, cy + R), (cx, cy + R)] + arc(cx, cy, R, R, 90, -270, 240), w, RAINBOW, -4 * w)
    drum(im, a)
    for i, t in enumerate(("NO", "LUCKY", "NUMBER")):
        letters(im, 40, 34 + i * 122, t, [76, 76, 76][i], .27)
    d = ImageDraw.Draw(im)
    for (n, v, t), y, c in zip(a["two"], (440, 440), (ORANGE, TEAL)):
        x = 74 if n == a["two"][0][0] else 306
        ball(im, x, y, 34, c, str(n), 26); d = ImageDraw.Draw(im); write(d, x + 46, y - 9, f"{v}", font("ariblk.ttf", 34), CREAM); write(d, x + 47, y + 19, t, font("trebuc.ttf", 14), "#F3D2A2")


def p_sums(im, d, a):
    box(d, 0, 0, W, H, ORANGE)
    rainbow(d, [(860, 740), (860, 330)] + arc(1010, 330, 150, 150, 180, 270, 60) + [(1300, 180)], 26, [CREAM, MUSTARD, RUST, BROWN], 0)
    d.rectangle((965 * S, 285 * S, W * S, H * S), fill=BROWN); d.polygon([(964 * S, H * S), (964 * S, 330 * S)] + [(x * S, y * S) for x, y in arc(1010, 330, 46, 46, 180, 270)] + [(W * S, 284 * S), (W * S, H * S)], fill=BROWN)
    letters(im, 36, 26, "7 IN 10", 88, .25, (RUST, MUSTARD, CREAM), CREAM)
    write(ImageDraw.Draw(im), 506, 60, "end up in", font("ariblk.ttf", 32), BROWN); write(ImageDraw.Draw(im), 506, 102, "the middle", font("ariblk.ttf", 32), CREAM)
    for x, lab, n in zip(a["xs"], a["labs"], a["n"]):                       # six glass tubes, the live balls lie in them
        t, b, h = a["top"], a["floor"], a["half"]; f = lambda q, g=0: q.rounded_rectangle(((x - h + g) * S, (t + g) * S, (x + h - g) * S, (b + 6 - g) * S), (h - g) * S * .8, fill=255)
        shade(im, lambda q: q.rounded_rectangle(((x - h + 5) * S, (t + 8) * S, (x + h + 7) * S, (b + 13) * S), h * S * .8, fill=255), "#6A2408", .35, 4); shade(im, f, CREAM, .93); d = ImageDraw.Draw(im)
        d.rounded_rectangle(((x - h) * S, t * S, (x + h) * S, (b + 6) * S), h * S * .8, outline=BROWN, width=7); d.rounded_rectangle(((x - h - 5) * S, (t - 6) * S, (x + h + 5) * S, (t + 12) * S), 7 * S, fill=BROWN)
        write(d, x, b + 24, lab, font("trebucbd.ttf", 16), BROWN, "mm"); [ball(im, x, b - 18 - 36 * i, 17.6, a["cols"][a["xs"].index(x)]) for i in range((n + 25) // 50)]; write(ImageDraw.Draw(im), x, t + 3, f"{n:,}", font("trebucbd.ttf", 14), CREAM, "mm")


def p_wheel(im, d, a):
    box(d, 0, 0, W, H, MUSTARD)
    rainbow(d, arc(a["cx"], a["cy"], 520, 520, -90, 90, 160), 24, [ORANGE, RUST, BROWN, CREAM])
    cx, cy, r, n = a["cx"], a["cy"], a["r"], 26
    shade(im, lambda q: oval(q, cx + 8, cy + 12, r + 46, 255), "#5A2405", .5, 8); d = ImageDraw.Draw(im); oval(d, cx, cy, r + 46, BROWN); oval(d, cx, cy, r + 42, RUST)
    for i in range(n):
        d.pieslice(((cx - r - 32) * S, (cy - r - 32) * S, (cx + r + 32) * S, (cy + r + 32) * S), -90 + i * 360 / n, -90 + (i + 1) * 360 / n, fill=CREAM if i % 2 else MUSTARD)
        d.pieslice(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), -90 + i * 360 / n, -90 + (i + 1) * 360 / n, fill="#4A2214" if i % 2 else BROWN)
    lamps(im, [(cx + (r + 37) * math.cos(t), cy + (r + 37) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 78, endpoint=False)], 2.4); d = ImageDraw.Draw(im)
    for i in range(n):
        t = math.radians(-90 + (i + .5) * 360 / n); write(d, cx + (r + 16) * math.cos(t), cy + (r + 16) * math.sin(t), str(i + 1), font("trebucbd.ttf", 16), BROWN, "mm")
    q = a["chance_r"]
    for i in range(0, 360, 3):
        d.arc(((cx - q) * S, (cy - q) * S, (cx + q) * S, (cy + q) * S), i, i + 1.6, fill="#FFFFFF", width=4)
    ball(im, cx, cy, 34, RUST); write(ImageDraw.Draw(im), cx, cy, "GO", font("ariblk.ttf", 20), CREAM, "mm"); d = ImageDraw.Draw(im)
    d.polygon([((cx - 17) * S, (cy - r - 58) * S), ((cx + 17) * S, (cy - r - 58) * S), (cx * S, (cy - r - 20) * S)], fill=CREAM, outline=BROWN, width=6)
    letters(im, a["tx"], 116, "ROUND WE GO", 46, .26)
    d = ImageDraw.Draw(im)
    x = a["lx"]; write(d, x, a["ly"], "2015", font("trebucbd.ttf", 13), BROWN, "rm")
    for i, c in enumerate(a["cols"]):
        oval(d, x + 14 + i * 14, a["ly"], 6.5, BROWN); oval(d, x + 14 + i * 14, a["ly"], 5, c)
    write(d, x + 26 + 11 * 14, a["ly"], "2026", font("trebucbd.ttf", 13), BROWN, "lm")


def p_pairs(im, d, a):
    box(d, 0, 0, W, H, TEAL)
    rainbow(d, [(-20, 300), (560, 300)] + arc(560, 180, 120, 120, 90, 0, 40) + [(680, -20)], 24, [BROWN, RUST, ORANGE, MUSTARD], 0)
    box(d, 0, 396, W, 330, CREAM)
    letters(im, 44, 44, a["big"], 180, .27, (RUST, ORANGE, MUSTARD), CREAM)
    x = 812
    for n, c in zip(a["five"], (RUST, ORANGE, ORANGE, MUSTARD, OLIVE)):
        dx = 72 if n != a["five"][1] else 66
        ball(im, x, 330, 33, c, n, 24); x += dx + (0 if n == a["five"][1] else 24 if n in (a["five"][0], a["five"][2]) else 12)
    d = ImageDraw.Draw(im); d.line((770 * S, 366 * S, 1206 * S, 366 * S), fill=CREAM, width=9)


def p_years(im, d, a):
    box(d, 0, 0, W, H, RUST)
    rainbow(d, [(-20, 440), (1300, 440)], 12, [BROWN, ORANGE, MUSTARD, CREAM], 0)
    letters(im, 36, 26, "LUCK TAKES TURNS", 48, .24)
    x, y, w, h = a["board"]; shade(im, lambda q: q.rounded_rectangle(((x + 6) * S, (y + 9) * S, (x + w + 6) * S, (y + h + 9) * S), 22 * S, fill=255), "#2A0D05", .5, 6); d = ImageDraw.Draw(im)
    box(d, x, y, w, h, BROWN, 22); box(d, x + 16, y + 16, w - 32, h - 32, CREAM, 10)
    lamps(im, [(q, y + 8) for q in np.linspace(x + 18, x + w - 18, 62)] + [(q, y + h - 8) for q in np.linspace(x + 18, x + w - 18, 62)] + [(x + 8, q) for q in np.linspace(y + 26, y + h - 26, 17)] + [(x + w - 8, q) for q in np.linspace(y + 26, y + h - 26, 17)], 3)
    x, y, w, h = a["low"]; box(ImageDraw.Draw(im), x, y, w, h, CREAM, 14)


def calm(im, d, word, face):
    box(d, 0, 0, W, H, BROWN); rainbow(d, [(-20, 118), (600, 118)] + arc(600, 20, 98, 98, 90, 0, 30) + [(698, -20)], 9, [RUST, ORANGE, MUSTARD], 0)
    box(d, 36, 134, 1208, 552, CREAM, 18); letters(im, 36, 24, word, 52, .24, face)


def scene(im, d, st, keys, active, title, data):
    a = st["pages"].get(active, {}).get("art", {})
    if active in ("details", "about"):
        calm(im, d, "ALL THE BALLS" if active == "details" else "THE RULES", (RUST, ORANGE, MUSTARD))
    else:
        globals()["p_" + active](im, d, a)
    chute(im, keys, active)
