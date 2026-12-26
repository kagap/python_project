"""A printed circuit board seen from above: green black, glowing copper traces that tie the charts together, chips with silkscreen lettering; the pages are the pins of a connector at the left edge."""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

BOARD, CHIP, COPPER, GLOW, LIME, PALE = "#06231A", "#0B0F0E", "#D98245", "#FFB27A", "#C6FF3D", "#EAF7E4"
STYLE = dict(tab_boxes=[[14, 153 + i * 72, 108, 44] for i in range(6)], tab_size=11, body=[172, 96, 1080, 606], font="Bahnschrift", NAVY="#03130E", TEAL=LIME, ACCENT=COPPER, INK=PALE, MUTED="#B9D3C0", BG=BOARD, CARD=CHIP, EDGE="#1E5A44",
             nav_text="#F6D9BF", nav_active_text="#0B0F0E", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#0B0F0E", "#7A4A25", "#C6FF3D"), heat_text="ink", donut_bottom=True, series=["#55B98B", "#F0A060", "#C6FF3D", "#6FD6E8", "#E8D26A", "#D98245", "#9AD07A", "#7FA8FF"])
MONO, COND = "consolab.ttf", "bahnschrift.ttf"


def trace(im, runs, w=3.0, col=COPPER, glow=True):
    """Lines of copper with 45 degree corners, a soft light around them and a pad at both ends."""
    if glow:
        g = Image.new("RGB", (im.width // 6, im.height // 6), "black")
        q = ImageDraw.Draw(g)
        for r in runs:
            q.line([(x * S / 6, y * S / 6) for x, y in r], fill="#A85A22", width=max(2, round((w + 3) * S / 6)), joint="curve")
        im.paste(ImageChops.screen(im, g.filter(ImageFilter.GaussianBlur(5)).resize(im.size)))
    d = ImageDraw.Draw(im)
    for r in runs:
        d.line([(x * S, y * S) for x, y in r], fill=col, width=round(w * S), joint="curve")
        for x, y in (r[0], r[-1]):
            oval(d, x, y, w + 2.6, col)
            oval(d, x, y, w - 0.6, BOARD)
    return d


def chip(d, x, y, w, h, legs="lr", step=22, label=None, fill=CHIP):
    for k in range(int((h - 16) // step)):
        for side in legs:
            if side in "lr":
                box(d, x - 11 if side == "l" else x + w, y + 14 + k * step, 11, 9, "#C9CFC8", r=1)
    for k in range(int((w - 16) // step)):
        for side in legs:
            if side in "tb":
                box(d, x + 14 + k * step, y - 11 if side == "t" else y + h, 9, 11, "#C9CFC8", r=1)
    box(d, x, y, w, h, fill, r=4, outline="#2C3734", line=1.5)
    oval(d, x + 13, y + 13, 4, "#2C3734")
    if label:
        write(d, x + w - 10, y + h - 12, label, font(MONO, 9), "#7F938B", "rm")


def resistor(d, x, y, bands, w=54):
    d.line(((x - 14) * S, (y + 8) * S, (x + w + 14) * S, (y + 8) * S), fill="#C9CFC8", width=2 * S)
    box(d, x, y, w, 16, "#D9C39A", r=7)
    for i, c in enumerate(bands):
        box(d, x + 10 + i * 10, y, 5, 16, c)


def board(im, d, seed):
    """The bare board: ground plane, thin dark traces and drill holes."""
    box(d, 0, 0, W, H, BOARD)
    rnd = random.Random(seed)
    for _ in range(70):
        x, y, a, b = rnd.randrange(150, W, 10), rnd.randrange(0, H, 10), rnd.choice([40, 80, 140]), rnd.choice([-30, 30, 50])
        d.line([(x * S, y * S), ((x + a) * S, y * S), ((x + a + abs(b)) * S, (y + b) * S), ((x + 2 * a + abs(b)) * S, (y + b) * S)], fill="#0B3226", width=3 * S, joint="curve")
    for x, y in ((1262, 18), (1262, 702), (18, 18), (18, 702)):
        oval(d, x, y, 10, COPPER)
        oval(d, x, y, 6, "#020806")


def pins(d, st, keys, active):
    bs = tabs(st, len(keys))
    box(d, 0, 118, 60, 494, CHIP, r=4)
    write(d, 30, 134, "J1", font(MONO, 11), "#7F938B", "mm")
    for k, (x, y, w, h) in zip(keys, bs):
        y -= 3
        on = k == active
        box(d, 0, y - 1, x + w + 2, h + 2, LIME if on else "#6B3C1C", r=3)
        box(d, 0, y, x + w, h, LIME if on else "#4A2A14", r=3)
        if not on:
            box(d, x + w - 6, y, 6, h, COPPER, r=1)


def socket(d, cx, cy, r, holes, ring):
    oval(d, cx, cy, r, ring)
    oval(d, cx, cy, r - 5, CHIP)
    for x, y, q in holes:
        oval(d, cx + x, cy + y, q + 2.5, COPPER)
        oval(d, cx + x, cy + y, q, "#020806")


def scene(im, d, st, keys, active, title, data):
    board(im, d, keys.index(active) + 3)
    x, y, w, h = tabs(st, len(keys))[keys.index(active)]
    my = y - 3 + h / 2
    if active == "map":
        d = trace(im, [[(x + w + 10, my), (150, my), (176, my + 26), (176, 330), (190, 344)]] + [[(520, 262 + i * 26), (548 + i * 5, 262 + i * 26), (576 + i * 5, 234 + i * 26), (606, 234 + i * 26)] for i in range(7)], 3)
        d = trace(im, [[(240 + i * 36, 458), (240 + i * 36, 500 + i * 6), (262 + i * 36, 522 + i * 6)] for i in range(7)], 2.4)
        chip(d, 186, 236, 332, 218, "lrtb", 26, "FR-IRVE 2026")
        write(d, 176, 62, "France,", font(COND, 66), PALE)
        write(d, 176, 128, "plugged in", font(COND, 66), LIME)
        box(d, 604, 14, 650, 692, "#041A13", r=10, outline=COPPER, line=2)
    elif active == "power":
        d = trace(im, [[(x + w + 10, my), (146, my), (160, my + 14), (160, 296)]] + [[(300 + i * 150, 244 + (i % 2) * 6), (300 + i * 150, 262), (290 + i * 150, 272), (290 + i * 150, 296)] for i in range(5)], 3)
        box(d, 172, 292, 1080, 412, "#041A13", r=10, outline=COPPER, line=2)
        for i in range(19):                                             # a heat sink
            box(d, 930 + i * 17, 26, 9, 196, "#AEB9B4" if i % 2 else "#D5DDD8", r=1)
        box(d, 922, 206, 326, 26, "#8C9893", r=2)
        for i in range(5):
            box(d, 940 + i * 62, 232, 12, 14, "#C9CFC8")
    elif active == "plugs":
        rows = [(290, 150, "#55B98B"), (290, 372, "#F0A060"), (290, 590, LIME)]          # the colours of the three lines
        d = trace(im, [[(x + w + 10, my), (150, my), (168, my + 18), (168, 372), (194, 372)], [(168, 372), (168, 176), (194, 150)], [(168, 372), (168, 564), (194, 590)]] + [[(384, q), (470, q), (500, q + (372 - q) * 0.12), (534, q + (372 - q) * 0.12)] for _, q, _ in rows], 4)
        for cx, cy, c in rows[:1]:                                      # CCS: seven holes and two big ones
            box(d, cx - 88, cy - 88, 176, 176, "#123A2C", r=24)
            socket(d, cx, cy - 26, 52, [(-15, -22, 4), (15, -22, 4), (-26, 2, 7), (0, 2, 7), (26, 2, 7), (-14, 25, 7), (14, 25, 7)], c)
            box(d, cx - 58, cy + 30, 116, 46, c, r=20)
            box(d, cx - 53, cy + 35, 106, 36, CHIP, r=16)
            for q in (-26, 26):
                oval(d, cx + q, cy + 53, 13, COPPER)
                oval(d, cx + q, cy + 53, 10, "#020806")
        cx, cy, c = rows[1]                                             # CHAdeMO: a round plug with two big holes
        socket(d, cx, cy, 86, [(-34, 0, 17), (34, 0, 17), (0, -44, 9), (0, 44, 9)], c)
        cx, cy, c = rows[2]                                             # a socket of a house
        box(d, cx - 88, cy - 88, 176, 176, c, r=18)
        socket(d, cx, cy, 72, [(-26, 8, 10), (26, 8, 10)], "#4F6B12")
        oval(d, cx, cy - 34, 9, "#C9CFC8")
        write(d, 520, 62, "The plug that lost", fit(d, "The plug that lost", COND, 62, 720), PALE)
    elif active == "networks":
        cx, cy = 372, 372
        for i in range(11):                                             # a flat coil
            r = 206 - i * 9
            d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), outline=GLOW if i % 3 == 0 else COPPER, width=round(4 * S))
        d = trace(im, [[(x + w + 10, my), (146, my), (172, 372)]] + [[(cx + math.sqrt(206 ** 2 - (q - cy) ** 2) + 4, q), (610, q)] for q in (252, 300, 348, 396, 444, 492)], 3)
        write(d, 176, 60, "Who runs the", font(COND, 54), PALE)
        write(d, 176, 116, "fast lane?", font(COND, 54), LIME)
        box(d, 616, 14, 638, 692, "#041A13", r=10, outline=COPPER, line=2)
        for i in range(3):
            resistor(d, 200 + i * 118, 660, [("#8A3B12", "#111111", "#C0392B"), ("#C0392B", "#C0392B", "#111111"), ("#2E7D32", "#1F4E9E", "#8A3B12")][i])
    else:
        d = trace(im, [[(x + w + 10, my), (140, my), (152, my - 12), (152, 60), (166, 46)]], 3)
        box(d, 166, 84, 1092, 624, "#041A13", r=8, outline=COPPER, line=2)
        write(d, 180, 46, "Parts list" if active == "details" else "Data sheet", font(COND, 46), PALE)
        write(d, 1250, 50, title, fit(d, title, COND, 18, 700), LIME, "rm")
    pins(d, st, keys, active)
