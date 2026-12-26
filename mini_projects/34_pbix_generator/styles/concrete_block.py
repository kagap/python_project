"""Brutalism: board-marked concrete in monumental blocks with steep shadows, numbers cast into it, a sheet of turquoise water behind the wall that stands at another level on each page; the pages are the sluice gates at the foot, and the open one lets the water out."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, fit, oval, tabs, write

INK, PALE, WATER, RUST = "#16191B", "#F1EEE6", "#12B3B0", "#D9480F"
BLACK = "ariblk.ttf"
FOOT = 640                                 # the wall ends here, the gates begin
GATES = [[14 + i * 179, 655, 164, 40] for i in range(7)]
STYLE = dict(tab_boxes=GATES, tab_size=12, body=[60, 104, 1160, 510], font="Arial", NAVY=INK, TEAL="#0B7F80", ACCENT=RUST, INK=INK, MUTED="#33383B", BG="#B9B5AC", CARD="#CFCBC2", EDGE="#8F8B83",
             nav_text="#FFFFFF", nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#CFCBC2", "#7FD0CC", "#0B7F80"), heat_text="ink", donut_bottom=True, series=["#0B7F80", RUST, "#2B3033", "#F2B705", "#5E6A6E", "#8A3B12", "#12B3B0", "#F1EEE6"])


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def concrete(w, h, tone, seed, board=46, ties=False):
    """A poured surface: the print of the boards, long grain, blotches and the holes of the ties."""
    r = np.random.default_rng(seed); w, h = round(w * S), round(h * S); b = board * S
    a = np.zeros((h, w), np.float32)
    n = w // b + 2
    a += np.repeat(r.normal(0, 4.2, n), b)[:w]
    grain = Image.fromarray(np.uint8(np.clip(r.normal(128, 46, (max(2, h // 90), w // 4 + 1)), 0, 255))).resize((w, h), Image.BICUBIC)
    a += (np.asarray(grain, np.float32) - 128) * 0.045
    blot = Image.fromarray(np.uint8(np.clip(r.normal(128, 52, (max(2, h // 260 + 2), w // 260 + 2)), 0, 255))).resize((w, h), Image.BICUBIC)
    a += (np.asarray(blot, np.float32) - 128) * 0.10
    a += r.normal(0, 2.2, (h, w))
    for x in range(0, w, b):                                  # the seam between two boards: a dark line with a lit edge
        a[:, x:x + 2] -= 17; a[:, x + 2:x + 5] += 8
    im = Image.fromarray(np.uint8(np.clip(np.array(rgb(tone), np.float32) + a[..., None], 0, 255)))
    d = ImageDraw.Draw(im)
    for y in range(4 * b, h, 4 * b):                          # day joints
        d.line((0, y, w, y), fill=tuple(int(q * .84) for q in rgb(tone)), width=3)
    for x, y, q in zip(r.integers(0, w, w * h // 26000), r.integers(0, h, w * h // 26000), r.exponential(2.2, w * h // 26000)):      # air bubbles
        d.ellipse((x, y, x + 2 + q, y + 1 + q), fill=tuple(int(v * .72) for v in rgb(tone)))
    for y in range(2 * b, h if ties else 0, 4 * b):
        for x in range(b + b // 2, w - b // 2, 5 * b):
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=tuple(int(q * .55) for q in rgb(tone))); d.arc((x - 9, y - 9, x + 9, y + 9), 20, 160, fill=tuple(min(255, int(q * 1.2)) for q in rgb(tone)), width=3)
    return im


def smear(m, dx, dy, n):
    """The mask drawn out along the light: a hard shadow of n steps."""
    out, k = m, 1
    while k < n:
        k2 = min(k, n - k); out = ImageChops.lighter(out, shift(out, round(dx * k2), round(dy * k2))); k += k2
    return out


def shift(m, x, y):
    out = Image.new("L", m.size, 0); out.paste(m, (x, y)); return out


def shade(im, mask, dark, soft=2):
    """Darken the picture under the mask; dark = 0 to 1."""
    m = mask.filter(ImageFilter.GaussianBlur(soft)).point(lambda v: int(v * dark))
    im.paste(Image.new("RGB", im.size, "#0C1417"), (0, 0), m)


def rect(im, x, y, w, h):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle((x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), fill=255); return m


def block(im, x, y, w, h, tone, seed, deep=60, dark=.5, ties=False):
    """A block that stands forward: it throws a steep shadow to the right and down."""
    if deep:
        shade(im, smear(rect(im, x, y, w, h), .62, 1, deep * S), dark)
    im.paste(concrete(w, h, tone, seed, ties=ties), (round(x * S), round(y * S)))
    d = ImageDraw.Draw(im)
    light = tuple(min(255, int(q * 1.17)) for q in rgb(tone)); dim = tuple(int(q * .7) for q in rgb(tone))
    d.rectangle((x * S, y * S, (x + w) * S - 1, y * S + 8), fill=light); d.rectangle((x * S, y * S, x * S + 5, (y + h) * S), fill=light)
    d.rectangle(((x + w) * S - 7, y * S, (x + w) * S - 1, (y + h) * S), fill=dim)


def recess(im, x, y, w, h, fill, deep=22, seed=1):
    """An opening in the wall; the upper and the left edge throw their shadow into it."""
    hole = rect(im, x, y, w, h)
    if fill == "water":
        water(im, x, y, w, h, seed)
    else:
        im.paste(concrete(w, h, fill, seed, 60), (x * S, y * S))
    rim = ImageChops.multiply(smear(ImageChops.invert(hole), .62, 1, deep * S), hole)
    shade(im, rim, .52)
    d = ImageDraw.Draw(im); d.rectangle((x * S, (y + h) * S, (x + w) * S, (y + h) * S + 7), fill="#E9E5DB"); d.rectangle(((x + w) * S, y * S, (x + w) * S + 6, (y + h) * S + 7), fill="#E0DCD2")


def water(im, x, y, w, h, seed=1, top="#1CC3BD", low="#0A8C90"):
    """A still sheet: turquoise that gets deeper, with few thin glints."""
    r = np.random.default_rng(seed); ww, hh = round(w * S), round(h * S)
    t = np.linspace(0, 1, hh)[:, None, None]
    im.paste(Image.fromarray(np.uint8(np.broadcast_to(np.array(rgb(top)) * (1 - t) + np.array(rgb(low)) * t, (hh, ww, 3)))), (round(x * S), round(y * S)))
    d = ImageDraw.Draw(im); d.rectangle((x * S, y * S, (x + w) * S - 1, y * S + 7), fill="#D8FFFA")
    for _ in range(int(w * h / 5200)):
        a, b, l = r.uniform(0, w - 20), r.uniform(.03, 1) ** 1.6 * h, r.uniform(14, 70)
        d.line(((x + a) * S, (y + b) * S, min(x + a + l, x + w - 2) * S, (y + b) * S), fill="#45CFC8" if b < h * .5 else "#22A5A6", width=3)


def cast(im, x, y, text, size, width=1200, anchor="ls", deep=15, dark=.80, tint=None):
    """Letters cast into the concrete: a lower floor, a steep shadow from the upper edge and a lit lower edge."""
    m = Image.new("L", im.size, 0); q = ImageDraw.Draw(m)
    q.text((x * S, y * S), text, font=fit(q, text, BLACK, size, width), fill=255, anchor=anchor)
    im.paste(Image.new("RGB", im.size, "#FFFDF4"), (0, 0), ImageChops.subtract(shift(m, 7, 8), m).point(lambda v: int(v * .75)))
    im.paste(Image.new("RGB", im.size, tint or "#4A4C4B"), (0, 0), m.point(lambda v: int(v * (1 if tint else .55))))
    shade(im, ImageChops.multiply(smear(ImageChops.invert(m), .62, 1, deep * S), m), dark, 1)


def gates(im, st, keys, active):
    """The foot of the wall: a pier between two gates; the plate of the open page is pulled up."""
    im.paste(concrete(W, H - FOOT, "#77746E", 77, 60), (0, FOOT * S)); d = ImageDraw.Draw(im)
    d.rectangle((0, FOOT * S, W * S, FOOT * S + 12), fill="#D5D1C7")
    water(im, 0, 704, W, 16, 5, "#0F9DA0", "#0B7F84")
    r = np.random.default_rng(3)
    for k, (x, y, w, h) in zip(keys, tabs(st, len(keys))):
        d.rectangle(((x - 3) * S, (y - 5) * S, (x + w + 3) * S, 706 * S), fill="#15191B")
        if k == active:
            d.rectangle(((x + 2) * S, (y - 1) * S, (x + w - 2) * S, 712 * S), fill="#7FE6DF")
            for _ in range(70):
                a = r.uniform(x + 4, x + w - 5); b = r.uniform(y, 690)
                d.line((a * S, b * S, a * S, min(710, b + r.uniform(8, 30)) * S), fill=("#A9F3ED", "#69DAD4", "#C9FBF6")[r.integers(3)], width=4)
            for _ in range(60):
                a, b, q = r.uniform(x - 5, x + w + 5), r.uniform(704, 716), r.uniform(2, 5)
                d.ellipse(((a - q) * S, (b - q * .6) * S, (a + q) * S, (b + q * .6) * S), fill="#F2FFFD")
            d.rectangle(((x - 3) * S, (y - 9) * S, (x + w + 3) * S, (y - 1) * S), fill=RUST)
        else:
            d.rectangle(((x + 1) * S, (y - 2) * S, (x + w - 1) * S, 701 * S), fill="#30393D")
            for j in (y + 1, y + h - 2):
                d.rectangle(((x + 1) * S, j * S, (x + w - 1) * S, (j + 2) * S), fill="#4B575C")


def scene(im, d, st, keys, active, title, data):
    im.paste(Image.new("RGB", im.size, "#E9E3D5"))
    say = lambda x, y, t, size, ink=INK, f="arialbd.ttf", w=1200: write(ImageDraw.Draw(im), x, y, t, fit(d, t, f, size, w), ink, "ls")
    if active == "overview":                                    # almost full: the water stands just under the crest
        water(im, 0, 34, W, 200, 2)
        block(im, 440, 78, 860, FOOT - 78, "#BDB9B0", 11, 0, ties=True)
        block(im, 0, 0, 440, FOOT, "#ACA89F", 12, 100)
        cast(im, 20, 192, "91,", 215, 400, deep=20); cast(im, 20, 398, "622", 215, 400, deep=20)
        say(28, 442, "dams in the USA, in all", 25)
        recess(im, 484, 116, 768, 440, "water", 24, 4)
        for x, c, t in ((492, "#FFFFFF", "Recreation"), (636, "#0B2545", "Flood control"), (796, "#FFD43B", "Farm ponds"), (936, "#D9480F", "Irrigation"), (1064, "#075E63", "Other purpose")):
            oval(ImageDraw.Draw(im), x + 6, 594, 8.4, INK); oval(ImageDraw.Draw(im), x + 6, 594, 7, c); say(x + 22, 600, t, 16)
    elif active == "purpose":                                   # half full, two slabs stand in it
        water(im, 0, 262, W, 380, 6)
        block(im, 40, 0, 540, FOOT, "#BDB9B0", 21, 110); block(im, 690, 214, 550, FOOT - 214, "#B3AFA6", 22, 90)
        cast(im, 64, 112, "1 IN 3", 112, 480, deep=13)
        say(68, 152, "is there for recreation (of all dams)", 19)
        say(690, 70, "The water is", 44, w=560, f=BLACK); say(690, 122, "somewhere else", 44, "#0B7F80", w=560, f=BLACK)
    elif active == "age":                                       # the flood of building: the highest water
        water(im, 0, 180, W, 470, 7, "#17A9A8", "#087479")
        block(im, 0, 0, 716, 236, "#B5B1A8", 31, 70); block(im, 824, 0, 456, 236, "#C2BEB5", 32, 60)
        cast(im, 34, 156, "1960s", 178, 420, deep=17)
    elif active == "hazard":                                    # the shadow side, the water almost gone
        block(im, 0, 0, W, FOOT, "#3E4243", 41, 0)
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon([(0, 0), (300 * S, 0), (560 * S, 412 * S), (560 * S, FOOT * S), (0, FOOT * S)], fill=255)
        im.paste(concrete(W, H, "#B5B1A8", 42), (0, 0), m)
        cast(im, 30, 412, "16,367", 150, 455, deep=15, tint="#8F2F0A")
        water(im, 0, 622, W, 18, 8)
    elif active == "giants":                                    # towers of the same height as the numbers
        water(im, 0, 560, W, 90, 9)
        block(im, 24, 40, 806, FOOT - 40, "#C6C2B9", 51, 90); block(im, 900, 0, 380, FOOT, "#A9A59C", 52, 0)
        cast(im, 922, 146, "789", 170, 336, deep=17)
        say(926, 184, "feet: the tallest in all", 23, w=330)
    else:                                                       # quiet pages: one calm slab
        water(im, 0, 60 if active == "details" else 300, W, 600, 10)
        block(im, 0, 0, 470, 96, "#ACA89F", 61, 60)
        block(im, 40, 84, 1200, FOOT - 84, "#CBC7BE", 62, 60)
        cast(im, 60, 64, "EVERY DAM" if active == "details" else "SMALL PRINT", 52, 390, deep=6)
    gates(im, st, keys, active)
