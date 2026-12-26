"""A wooden table radio of the 1950s seen from very near: walnut, woven speaker cloth, brass and ivory; the charts light up behind the dial glass; the pages are the stations of a long amber scale and the needle stands at the open one."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, oval, write

AMBER, IVORY, DARK, BRASS, NEEDLE, EYE = "#FFB648", "#F1E6CB", "#1A0D06", "#C99A45", "#FF4A2B", "#7BE39A"
SCRIPT, PLAIN = "MAGNETOB.TTF", "TCCB____.TTF"
XS = [92 + i * 160 + o for i, o in enumerate((0, 14, -10, 8, -6, 12, 4))]
STYLE = dict(tab_boxes=[[x, 679, 116, 28] for x in XS], tab_size=13, body=[190, 112, 900, 496], font="Trebuchet MS", NAVY=DARK, TEAL="#2F7F79", ACCENT="#B5371D", INK=IVORY, MUTED="#E3C99A", BG="#2A140A", CARD="#24130A", EDGE="#6B4524",
             nav_text="#FFC873", nav_active_text="#FFFFFF", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#2A1608", "#7E3F12", "#D24A1C"), heat_text="ink", donut_bottom=True, series=[AMBER, "#F0744A", EYE, "#6EC3D9", IVORY, "#E05A5A", "#C99A45", "#9FA8DA"])
MAPKEY = [("News and talk", AMBER), ("Pop and hits", "#FF5F7E"), ("Faith", EYE), ("Rock and metal", "#6FA8FF"), ("Country and folk", "#FFF3D0"), ("Latin", "#FF7A2F"), ("Electronic and dance", "#3FD6D0"), ("Any other, or none given", "#8A6A48")]
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
P = lambda v: round(v * S)


def noise(gen, a, b, w, h):
    return np.asarray(Image.fromarray((gen.random((max(2, a), max(2, b))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255


def pic(a):
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def shade(im, x, y, w, h, r=0, depth=160, blur=12, dy=6, ell=False):
    b = 3 * blur; m = Image.new("L", (P(w) + 2 * b, P(h) + 2 * b)); q = ImageDraw.Draw(m)
    (q.ellipse if ell else lambda z, fill: q.rounded_rectangle(z, P(r), fill=fill))((b, b, b + P(w), b + P(h)), fill=depth)
    im.paste(Image.new("RGB", m.size, "#080301"), (P(x) - b, P(y + dy) - b), m.filter(ImageFilter.GaussianBlur(blur)))


def wood(w, h, tone="#7A4322", seed=1, upright=False):
    """Varnished walnut."""
    a, b = (P(h), P(w)) if upright else (P(w), P(h)); gen = np.random.default_rng(seed)
    yy = np.mgrid[0:b, 0:a][0] / S; q = noise(gen, max(3, b // 420), 5, a, b) * 95 + noise(gen, max(3, b // 160), 9, a, b) * 16
    ring = np.sin((yy + q) / 7.5) * .5 + np.sin((yy * 1.7 + q * 2.1) / 4.1) * .3
    grain = noise(gen, b // 3, a // 150 + 2, a, b) - .5; pore = np.clip(noise(gen, b // 2, a // 60 + 2, a, b) - .74, 0, 1)
    px = rgb(tone) * (1 + .20 * ring + .34 * grain - 1.3 * pore + .22 * (noise(gen, 3, 4, a, b) - .5))[..., None]
    return pic(px.transpose(1, 0, 2) if upright else px)


def cloth(w, h, a="#B99B63", b="#7D5F35", seed=2):
    """The woven cloth in front of the speaker, with a gold thread."""
    yy, xx = np.mgrid[0:P(h), 0:P(w)]; gen = np.random.default_rng(seed); n = 9
    i, j, u, v = xx // n, yy // n, xx % n / n, yy % n / n; over = (i // 1 + j) % 2 == 0
    t = np.where(over, np.sin(u * math.pi) * .35 + .7, np.sin(v * math.pi) * .35 + .62)
    base = np.where(over[..., None], rgb(a), rgb(b)); gold = (i % 9 == 4) & over; px = np.where(gold[..., None], rgb("#F0CE7C"), base) * t[..., None]
    rowk = 1 + .16 * (gen.random(P(h) // n + 2)[j] - .5) + .16 * (gen.random(P(w) // n + 2)[i] - .5)
    return pic(px * rowk[..., None])


def rounded(w, h, r):
    m = Image.new("L", (P(w), P(h))); ImageDraw.Draw(m).rounded_rectangle((0, 0, P(w) - 1, P(h) - 1), P(r), fill=255); return m


def arch(w, h, r=0):
    """A window with a round top."""
    m = Image.new("L", (P(w), P(h))); q = ImageDraw.Draw(m); k = P(r or w / 2)
    q.rounded_rectangle((0, 0, P(w) - 1, P(h) + 2 * k), k, fill=255); return m


def glass(im, x, y, w, h, r=16, lit=False, glow=(.5, 1.1), mask=None, frame=9):
    """The lit window: a brass frame, light from the lamps behind it, a pale reflection."""
    mk = mask or rounded; shade(im, x - frame, y - frame, w + 2 * frame, h + 2 * frame, r + frame, 190, 16, 7)
    yy, xx = np.mgrid[0:P(h + 2 * frame), 0:P(w + 2 * frame)]; t = (xx / P(w) * .7 + yy / P(h)) * 5.2
    im.paste(pic(rgb("#C08F3E") * (.86 + .34 * np.sin(t) + .16 * np.sin(t * 2.7 + 1))[..., None]), (P(x - frame), P(y - frame)), mk(w + 2 * frame, h + 2 * frame, r + frame))
    im.paste(Image.new("RGB", (P(w + 4), P(h + 4)), "#2A1406"), (P(x - 2), P(y - 2)), mk(w + 4, h + 4, r + 2))
    yy, xx = np.mgrid[0:P(h), 0:P(w)]; u, v = xx / P(w), yy / P(h); far = np.hypot((u - glow[0]) * 1.1, (v - glow[1]) * .95)
    if lit:
        k = np.exp(-(far / .95) ** 2)[..., None]; px = rgb("#E2A94F") * (1 - k) + rgb("#FFF0C4") * k
        px = px * (1 - .22 * np.clip(1 - np.minimum(np.minimum(xx, P(w) - xx), np.minimum(yy, P(h) - yy)) / P(22), 0, 1) ** 2)[..., None]
    else:
        k = np.exp(-(far / .52) ** 2)[..., None]; px = rgb("#1B0E07") * (1 - k) + rgb("#5E2F0C") * k
    px = px + 9 * ((u + v * .55 > .62) & (u + v * .55 < .8))[..., None] * (1 - v)[..., None]
    im.paste(pic(px), (P(x), P(y)), mk(w, h, r))


def knob(im, cx, cy, r, colour="#EBDDBB", turn=-40, flutes=48):
    shade(im, cx - r, cy - r, 2 * r, 2 * r, 0, 200, max(8, int(r / 5)), r * .12, True)
    n = P(r) * 2; yy, xx = np.mgrid[0:n, 0:n]; u, v = (xx - n / 2) / (n / 2), (yy - n / 2) / (n / 2); rad, ang = np.hypot(u, v), np.arctan2(v, u)
    side = 1 - .22 * (u + v); rim = 1 + .20 * np.cos(ang * flutes) * (rad > .84)
    k = np.select([rad > .985, rad > .84, rad > .81, rad > .56, rad > .53], [.55, .86, .52, 1.0 - .10 * np.cos((rad - .56) * 9), .62], .96) * side * rim
    k = k + .13 * np.clip(np.cos(2 * (ang + .8)), 0, 1) ** 8 * (rad < .81)
    gold = (rad > .53) & (rad < .57); px = np.where(gold[..., None], rgb("#CFA24E"), rgb(colour)) * k[..., None]
    m = Image.new("L", (n, n)); ImageDraw.Draw(m).ellipse((1, 1, n - 2, n - 2), fill=255); im.paste(pic(px), (P(cx) - n // 2, P(cy) - n // 2), m)
    a = math.radians(turn - 90); d = ImageDraw.Draw(im); c, s = math.cos(a), math.sin(a)
    d.line((P(cx + c * r * .60), P(cy + s * r * .60), P(cx + c * r * .79), P(cy + s * r * .79)), fill="#A62C16", width=max(6, P(r * .035)))


def brass(im, x, y, text, size, width=None, anchor="lm", face=SCRIPT, tone="#E9BE62"):
    """Metal letters pinned on the case."""
    d = ImageDraw.Draw(im); f = font(face, size)
    while width and d.textlength(text, font=f) > width * S:
        size -= 1; f = font(face, size)
    b = d.textbbox((P(x), P(y)), text, font=f, anchor=anchor); p = 40; w, h = int(b[2] - b[0]) + 2 * p, int(b[3] - b[1]) + 2 * p
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((P(x) - b[0] + p, P(y) - b[1] + p), text, font=f, fill=255, anchor=anchor); at = (round(b[0]) - p, round(b[1]) - p)
    im.paste(Image.new("RGB", (w, h), "#0C0502"), (at[0] + 7, at[1] + 11), m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 8 // 10))
    im.paste(Image.new("RGB", (w, h), "#6B4311"), (at[0] + 3, at[1] + 4), m); v = np.linspace(0, 1, h)[:, None, None]
    im.paste(pic(np.repeat(rgb(tone) * (1.12 - .42 * np.abs(np.sin(v * 5.2 + .6)) + .16 * (v < .45)), w, 1)), at, m)


def lamp(im, x, y, r, colour, k=.6):
    n = P(r) * 2; yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; a = np.clip(1 - np.hypot(xx, yy), 0, 1) ** 1.8 * 255 * k
    im.paste(Image.new("RGB", (n, n), colour), (P(x) - n // 2, P(y) - n // 2), Image.fromarray(a.astype("uint8")))


def eye(im, cx, cy, r, gap=50):
    """The green tuning eye."""
    d = ImageDraw.Draw(im); lamp(im, cx, cy, r * 2.4, "#2F9E5A", .5); oval(d, cx, cy, r + 5, BRASS); oval(d, cx, cy, r + 2, "#0A1A10"); oval(d, cx, cy, r, "#3CC46C")
    d.pieslice((P(cx - r), P(cy - r), P(cx + r), P(cy + r)), 90 - gap / 2, 90 + gap / 2, fill="#0C3A1E"); oval(d, cx, cy, r * .62, "#7BF0A0")
    d.pieslice((P(cx - r * .62), P(cy - r * .62), P(cx + r * .62), P(cy + r * .62)), 90 - gap / 2, 90 + gap / 2, fill="#0F4A27"); oval(d, cx, cy, r * .34, "#07130C")


def valve(im, cx, base, w, h, k=1.0):
    """A glowing valve."""
    lamp(im, cx, base - h * .5, h * .95, "#FF8A2A", .55 * k); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((P(cx - w * .55), P(base - 14), P(cx + w * .55), P(base + 26)), P(5), fill="#15100E"); d.rectangle((P(cx - w * .55), P(base - 4), P(cx + w * .55), P(base - 1)), fill="#4A3B33")
    d.rounded_rectangle((P(cx - w / 2), P(base - h), P(cx + w / 2), P(base - 8)), P(w * .46), fill=(255, 190, 110, 46), outline=(255, 226, 180, 150), width=4)
    d.ellipse((P(cx - 5), P(base - h - 7), P(cx + 5), P(base - h + 6)), fill=(255, 226, 180, 120))
    d.rectangle((P(cx - w * .27), P(base - h * .74), P(cx + w * .27), P(base - h * .24)), fill="#34302F"); d.rectangle((P(cx - w * .27), P(base - h * .74), P(cx - w * .16), P(base - h * .24)), fill="#6A6260")
    for i in (-1, 0, 1):
        d.line((P(cx + i * w * .13), P(base - h * .24), P(cx + i * w * .13), P(base - 12)), fill="#FFB35C", width=5)
    d.rounded_rectangle((P(cx - w * .34), P(base - h * .79), P(cx + w * .34), P(base - h * .74)), 5, fill="#8D8480"); d.rounded_rectangle((P(cx - w * .34), P(base - h * .24), P(cx + w * .34), P(base - h * .19)), 5, fill="#8D8480")
    lamp(im, cx, base - h * .2, w * .7, "#FFD08A", .9 * k)
    d.line((P(cx - w * .37), P(base - h * .82), P(cx - w * .37), P(base - h * .22)), fill=(255, 255, 255, 120), width=7)


def scale(im, keys, active):
    """The long tuning scale: the stations are the pages."""
    glass(im, 26, 654, 1228, 58, 10, glow=(.5, .9), frame=5); d = ImageDraw.Draw(im); hx = XS[keys.index(active)] + 58
    lamp(im, hx, 684, 120, "#FFA63A", .55)
    for i in range(118):
        x = 52 + i * 10; big = i % 10 == 0; d.line((P(x), P(659), P(x), P(671 if big else 668 if i % 5 == 0 else 665)), fill=AMBER if big else "#B87A2C", width=5 if big else 3)
    for i, n in enumerate(("55", "60", "65", "70", "80", "90", "100", "110", "120", "140", "150", "160")):
        write(d, 58 + i * 100, 669, n, font(PLAIN, 11), "#D99A45", "lm")
    for x in XS:
        d.polygon([(P(x + 53), P(674)), (P(x + 63), P(674)), (P(x + 58), P(680))], fill=AMBER)
    box(d, hx - 1.4, 654, 2.8, 26, NEEDLE); box(d, hx - 1.4, 705, 2.8, 7, NEEDLE); oval(d, hx, 676, 4.5, NEEDLE)


def paste(im, x, y, w, h, tex, mask=None):
    im.paste(tex, (P(x), P(y)), mask)


def scene(im, d, st, keys, active, title, data):
    if active == "dial":
        im.paste(wood(W, H, "#7D4422", 3)); shade(im, 0, 470, W, 180, 0, 120, 30)
        paste(im, 34, 540, 1212, 98, cloth(1212, 98), rounded(1212, 98, 14)); d = ImageDraw.Draw(im); d.rounded_rectangle((P(34), P(540), P(1246), P(638)), P(14), outline="#3A1D0C", width=9)
        glass(im, 34, 24, 1212, 492, 26, glow=(.5, 1.05)); d = ImageDraw.Draw(im)
        for i in range(1, 8):                                          # wave bands on the glass, very faint
            d.line((P(60), P(24 + i * 61), P(1220), P(24 + i * 61)), fill="#3A2010", width=2)
        for i, (t, c) in enumerate(MAPKEY):
            oval(d, 66, 330 + i * 21, 5.5, c); write(d, 80, 330 + i * 21, t, font("TCM_____.TTF", 16), "#F4DDB0")
        shade(im, 300, 552, 680, 74, 12, 130, 12, 2); paste(im, 300, 550, 680, 78, wood(680, 78, "#5A2D15", 8), rounded(680, 78, 12))
        brass(im, 640, 588, "70,542 stations in all", 58, 640, "mm")
        knob(im, 150, 580, 66, turn=-50); knob(im, 1130, 580, 66, turn=65)
    elif active == "genres":
        im.paste(cloth(W, H, "#A8452E", "#6B2217", 5)); paste(im, 500, 0, 780, H, wood(780, H, "#8A4E28", 6)); shade(im, 488, 0, 14, H, 0, 220, 18, 0)
        knob(im, 166, 436, 330, "#EADBB6", 82, 90); d = ImageDraw.Draw(im)
        write(d, 166, 366, "32.5", font(PLAIN, 116), "#8E2A15", "mm")
        for i, t in enumerate(("listens a day for each station of", "reggae, Bollywood and world music.", "A pop station gets 11.")):
            write(d, 166, 444 + i * 24, t, font("TCB_____.TTF", 19), "#3A2213", "mm")
        paste(im, 26, 22, 440, 68, wood(440, 68, "#5A2D15", 8), rounded(440, 68, 12)); brass(im, 44, 55, "Few, but loud", 58, 404)
        glass(im, 532, 40, 714, 578, 20, True, (.5, .5))
    elif active == "languages":
        gen = random.Random(4); im.paste(Image.new("RGB", im.size, "#8FB3A6"))          # the wallpaper of the room
        for j in range(-1, 8):
            for i in range(-1, 15):
                x, y = i * 96 + (48 if j % 2 else 0), j * 92 + 30; c = ("#E8DDB9", "#D98B4A", "#527E75")[(i + j) % 3]
                d.polygon([(P(x), P(y - 34)), (P(x + 13), P(y)), (P(x), P(y + 34)), (P(x - 13), P(y))], fill=c); d.polygon([(P(x - 34), P(y)), (P(x), P(y - 8)), (P(x + 34), P(y)), (P(x), P(y + 8))], fill=c); oval(d, x, y, 5, "#8FB3A6")
        paste(im, 0, 616, W, 104, wood(W, 104, "#5A2D17", 9)); shade(im, 150, 590, 980, 30, 20, 210, 22, 14)
        for w, h, t, s in ((1072, 602, "#5A2A12", 11), (1040, 586, "#8E4F28", 12)):
            x, y = 640 - w / 2, 624 - h; paste(im, x, y, w, h, wood(w, h, t, s, True), arch(w, h, 250))
        glass(im, 164, 84, 440, 512, 190, True, (.5, .6), arch); glass(im, 640, 196, 478, 400, 18, True, (.5, .5))
        brass(im, 640, 86, "English fills the air,", 44, 400); brass(im, 640, 142, "Hindi fills the ears", 44, 440)
    elif active == "decades":
        im.paste(wood(W, H, "#5B1F18", 14)); paste(im, 0, 0, W, 150, cloth(W, 150, "#C8AE78", "#8F7143", 7)); d = ImageDraw.Draw(im); box(d, 0, 148, W, 7, BRASS); box(d, 0, 154, W, 3, "#2A1108")
        shade(im, 40, 26, 1080, 100, 14, 140, 12, 3); paste(im, 40, 24, 1080, 102, wood(1080, 102, "#5B1F18", 15), rounded(1080, 102, 14))
        brass(im, 66, 74, "The 80s play on", 72, 590)
        glass(im, 40, 186, 700, 332, 16, glow=(.5, 1.0)); glass(im, 776, 186, 466, 422, 16, glow=(.5, 1.1)); d = ImageDraw.Draw(im)
        for i in range(9):                                              # the push buttons, the one of the eighties is down
            x, on = 73 + i * 71.1, i == 5; y, h = 540 + (12 if on else 0), 84 - (12 if on else 0); shade(im, x, y, 62, h, 8, 170, 9, 5)
            c = "#E23A20" if on else IVORY; box(d, x, y, 62, h, "#8F7F5E" if not on else "#7A1A0C", 9); box(d, x, y, 62, h - 9, c, 9); box(d, x + 5, y + 4, 52, 9, "#FFFDF2" if not on else "#FF7A5C", 4)
        eye(im, 1190, 76, 34)
    elif active == "onair":
        im.paste(pic(np.repeat((rgb("#120A07") + (rgb("#3A1B0C") - rgb("#120A07")) * np.linspace(0, 1, H * S)[:, None] ** 1.4)[:, None], W * S, 1)))
        for x, w, h in ((78, 74, 250), (184, 58, 190), (276, 46, 140)):
            valve(im, x, 560, w, h)
        d = ImageDraw.Draw(im); box(d, 0, 584, W, 54, "#8C8F8E"); box(d, 0, 584, W, 5, "#D5D8D4"); box(d, 0, 630, W, 20, "#4A4C4B")
        for i in range(22):
            oval(d, 30 + i * 58, 612, 5, "#3B3D3C"); oval(d, 29.3 + i * 58, 611, 3, "#B9BCB8")
        random.seed(6)
        for i, c in enumerate(("#B5371D", "#D9A441", "#2F7F79", "#D8CDB2")):   # the wires under the lid
            y = 14 + i * 9; d.line([(P(x), P(y + 7 * math.sin(x / 150 + i))) for x in range(-10, W + 20, 10)], fill="#050302", width=14); d.line([(P(x), P(y - 1 + 7 * math.sin(x / 150 + i))) for x in range(-10, W + 20, 10)], fill=c, width=9)
        glass(im, 344, 66, 566, 498, 14, glow=(.45, 1.1)); glass(im, 942, 66, 306, 498, 14, True, (.5, .5))
        for i, t in enumerate(("Christmas", "tunes in", "first")):
            write(d, 26, 92 + i * 52, t, font(SCRIPT, 48), "#FFC873")
    else:
        im.paste(wood(W, H, "#6E3A1D" if active == "details" else "#5B1F18", 20)); x, y, w, h = st["body"]
        if active == "about":                                          # vents of the back wall
            d = ImageDraw.Draw(im)
            for sx in (30, 1124):
                for i in range(15):
                    box(d, sx, 40 + i * 40, 126, 13, "#160A05", 6)
        else:
            paste(im, 0, 0, 150, H, cloth(150, H)); paste(im, 1130, 0, 150, H, cloth(150, H)); d = ImageDraw.Draw(im); box(d, 148, 0, 6, H, BRASS); box(d, 1126, 0, 6, H, BRASS)
        brass(im, 640, 48, "The station book" if active == "details" else "Inside the set", 54, 800, "mm")
        glass(im, x - 18, y - 16, w + 36, h + 28, 14, glow=(.5, 1.2))
    scale(im, keys, active)
