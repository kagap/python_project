"""A physics laboratory of the sixties: a green phosphor screen, a paper strip with a pen, an amber radar tube, a scope photograph on squared paper and a nixie counter. The pages are the positions of a rotary switch."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

CX, CY = 1145, 592                                                                    # the middle of the switch
ANG = [-150, -100, -50, 0, 50, 100, 150]
SPOT = [(-46, 74), (-88, 14), (-74, -46), (0, -76), (74, -46), (88, 14), (46, 74)]
INK, METAL, RED = "#1C2626", "#C8CCC2", "#C22F2A"
STYLE = dict(tab_boxes=[[CX + x - 37, CY + y - 11, 74, 22] for x, y in SPOT], tab_size=11, body=[62, 122, 916, 556], font="Bahnschrift", NAVY=INK, TEAL="#2B7A5B", ACCENT=RED, INK=INK, MUTED="#4A5656", BG="#DDE0D6", CARD="#F7F6EC", EDGE="#C9CABB",
             nav_text=INK, nav_active_text="#B3231F", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F7F6EC", "#BFE5CC", "#7CCB9B"), heat_text="ink", donut_bottom=True, series=["#C22F2A", "#FFE45C", "#FF7B4A", "#8FD3FF", "#C9A0FF", "#FFFFFF", "#7FB069", "#355070"])


def dymo(im, x, y, text, size, colour="#1B1B1E", turn=0):
    """A strip of embossed label tape: white raised capitals on glossy plastic."""
    f, step = font("bahnschrift.ttf", size), size * 0.17 * S
    d0 = ImageDraw.Draw(im)
    w = sum(d0.textlength(c, font=f) + step for c in text) + size * 1.1 * S
    h = size * 1.62 * S
    t = Image.new("RGBA", (round(w) + 24, round(h) + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle((16, 18, 12 + w, 16 + h), fill=(0, 0, 0, 90))
    d.rectangle((8, 8, 8 + w, 8 + h), fill=colour)
    d.rectangle((8, 8, 8 + w, 8 + h * 0.10), fill=(255, 255, 255, 50))
    d.rectangle((8, 8 + h * 0.90, 8 + w, 8 + h), fill=(0, 0, 0, 70))
    px = 8 + size * 0.55 * S
    for c in text:
        d.text((px + 2, 8 + h / 2 + 3), c, font=f, fill=(0, 0, 0, 120), anchor="lm")
        d.text((px, 8 + h / 2), c, font=f, fill="#F6F6F2", anchor="lm")
        px += d.textlength(c, font=f) + step
    t = t.rotate(turn, expand=True, resample=Image.BICUBIC)
    im.paste(t, (round(x * S), round(y * S)), t)


def screw(d, x, y, r=6):
    oval(d, x, y + 1, r + 1, "#6E746C")
    oval(d, x, y, r, "#E3E5DD")
    a = random.random() * 3
    d.line(((x - r * .7 * math.cos(a)) * S, (y - r * .7 * math.sin(a)) * S, (x + r * .7 * math.cos(a)) * S, (y + r * .7 * math.sin(a)) * S), fill="#6E746C", width=5)


def switch(im, d, st, keys, active):
    """The box with the rotary switch: a dot for each position, the pointer on the open page."""
    x0, y0 = CX - 131, CY - 106
    box(d, x0 + 4, y0 + 5, 262, 214, "#3A403C", 10)
    box(d, x0, y0, 262, 214, METAL, 10, "#8D938A", 1.5)
    for x, y in ((12, 12), (250, 12), (12, 202), (250, 202)):
        screw(d, x0 + x, y0 + y, 5)
    i = keys.index(active)
    for k in range(len(keys)):
        a = math.radians(ANG[k])
        oval(d, CX + 45 * math.sin(a), CY - 45 * math.cos(a), 3.4 if k == i else 2.2, RED if k == i else INK)
    oval(d, CX + 2, CY + 4, 38, "#7F857D")
    pts = [((CX + (37 if j % 2 else 34.5) * math.cos(j * math.pi / 24)) * S, (CY + (37 if j % 2 else 34.5) * math.sin(j * math.pi / 24)) * S) for j in range(48)]
    d.polygon(pts, fill="#17191A")
    oval(d, CX, CY, 28, "#2B2E30")
    oval(d, CX, CY, 25, "#1D1F21")
    a = math.radians(ANG[i])
    d.line((CX * S, CY * S, (CX + 33 * math.sin(a)) * S, (CY - 33 * math.cos(a)) * S), fill="#F6F6F2", width=12)


def glow(im, x, y, w, h, colour, strength, blur):
    """A soft light inside a box."""
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((x, y, x + w, y + h), fill=strength)
    im.paste(Image.new("RGB", im.size, colour), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)).resize(im.size))


def line(d, x1, y1, x2, y2, fill, w=1.0):
    d.line((x1 * S, y1 * S, x2 * S, y2 * S), fill=fill, width=max(1, round(w * S)))


def dash(d, x1, y1, x2, y2, fill, w=1.0, on=7, off=6):
    n = math.hypot(x2 - x1, y2 - y1)
    k = 0
    while k < n:
        e = min(n, k + on)
        line(d, x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n, x1 + (x2 - x1) * e / n, y1 + (y2 - y1) * e / n, fill, w)
        k += on + off


def knob(d, x, y, r, a):
    oval(d, x + 1, y + 3, r + 1, "#858B82")
    oval(d, x, y, r, "#17191A")
    oval(d, x, y, r * .7, "#303436")
    line(d, x, y, x + r * .9 * math.sin(a), y - r * .9 * math.cos(a), "#F6F6F2", 2.4)


# where the plot areas of the hidden axes lie on the page (measured on the screenshots): x0, x1, y0, y1 of the page for the ends of the ranges
TUBE = dict(x0=62, x1=957.6, y0=651.7, y1=126.6, a=(-3, 2), b=(-22.5, -9))
STRIP = dict(x0=57, x1=1223, y0=418, a=(-3, 2))


def tx(v, q=TUBE):
    return q["x0"] + (v - q["a"][0]) / (q["a"][1] - q["a"][0]) * (q["x1"] - q["x0"])


def ty(v, q=TUBE):
    return q["y0"] + (v - q["b"][0]) / (q["b"][1] - q["b"][0]) * (q["y1"] - q["y0"])


def scope(im, d):
    box(d, 0, 0, W, H, "#4E7580")
    box(d, 10, 10, W - 20, H - 20, METAL, 14, "#8D938A", 2)
    box(d, 30, 84, 960, 614, "#8F958C", 58)
    box(d, 34, 88, 952, 606, "#121615", 54)
    box(d, 46, 100, 928, 582, "#052015", 42)
    glow(im, 130, 180, 760, 420, "#0C4A2C", 170, 90)
    for v in range(-3, 3):
        if -3 < v < 2:
            line(d, tx(v), 118, tx(v), 656, "#1C5A3C", 1)
    for v in range(-22, -9, 2):
        line(d, 62, ty(v), 958, ty(v), "#1C5A3C", 1)
    g = "#8FE8B2"
    for v, t in ((-2, "10 ms"), (-1, "0.1 s"), (0, "1 s"), (1, "10 s")):
        write(d, tx(v) + 5, 667, t, font("consola.ttf", 12.5), g, "lm")
    write(d, 508, 111, "SLOWS DOWN FASTER  \u25b2", font("consola.ttf", 12), g, "mm")
    write(d, tx(-1) + 50, 667, "TIME FOR ONE TURN \u25ba", font("consola.ttf", 11), g, "lm")
    for yr, t in ((1e3, "1,000 years old"), (1e6, "1 million"), (1e9, "1 billion")):
        c = math.log10(1 / (2 * yr * 31557600))                                          # age = P / (2 Pdot)
        pa, pb = max(-3, -22.5 - c), min(2, -9 - c)
        pa, pb = pa + .05, pb - .05
        dash(d, tx(pa), ty(pa + c), tx(pb), ty(pb + c), "#4FA777", 1)
    write(d, tx(-2.86), ty(-14.05), "1,000 years old", font("consola.ttf", 13), g, "lm")
    write(d, tx(-2.86), ty(-17.0), "1 million", font("consola.ttf", 13), g, "lm")
    write(d, tx(1.02), ty(-16.45), "1 billion years", font("consola.ttf", 13), g, "lm")
    write(d, tx(1.2), ty(-10.1), "MAGNETARS", font("consolab.ttf", 15), "#FF9A72", "lm")
    write(d, tx(-1.62), ty(-20.3), "SPUN UP AGAIN", font("consolab.ttf", 15), "#FFE45C", "lm")
    write(d, tx(-2.2), ty(-14.75), "ORDINARY", font("consolab.ttf", 15), "#7DFFB0", "lm")
    write(d, tx(-2.2), ty(-15.25), "PULSARS", font("consolab.ttf", 15), "#7DFFB0", "lm")
    dymo(im, 28, 24, "4,503 DEAD STARS THAT TICK", 31, "#1B1B1E")
    dymo(im, 1014, 32, "PULSE COUNTER", 13, "#1F4E8C")
    box(d, 1014, 70, 262 - 8, 96, "#121615", 8, "#8F958C", 3)
    for i, (x, a) in enumerate(((1050, -1.0), (1140, .5), (1230, 1.8))):
        knob(d, x, 412, 24, a)
        write(d, x, 451, ("FOCUS", "GAIN", "SWEEP")[i], font("bahnschrift.ttf", 11), INK, "mm")
    for x, y in ((20, 20), (1260, 20), (20, 700), (1260, 700)):
        screw(d, x, y, 5)


def strip(im, d):
    rnd = random.Random(4)
    for i in range(6):                                                                    # the bench
        box(d, 0, i * 120, W, 119, ("#7A4E2D", "#704626", "#81532F", "#744929", "#7C5030", "#6C4425")[i])
        for _ in range(26):
            y, x, l = i * 120 + rnd.random() * 116, rnd.random() * W, 60 + rnd.random() * 320
            line(d, x, y, x + l, y + rnd.random() * 2 - 1, "#643D20", .7)
        line(d, 0, i * 120 + 119, W, i * 120 + 119, "#4C2D16", 2)
    box(d, 0, 96, W, 374, "#4C2D16")
    box(d, 0, 88, W, 374, "#F5F0DC")
    for x in range(0, W, 12):
        line(d, x, 112, x, 438, "#D6E3CB" if x % 60 else "#A9CBAE", .8 if x % 60 else 1.2)
    for y in range(112, 440, 12):
        line(d, 0, y, W, y, "#D6E3CB" if (y - 112) % 60 else "#A9CBAE", .8 if (y - 112) % 60 else 1.2)
    for x in range(14, W, 26):
        oval(d, x, 100, 4.6, "#5C391E")
        oval(d, x, 450, 4.6, "#5C391E")
    dymo(im, 30, 22, "THEY TICK IN TWO RHYTHMS", 27, RED)
    f = font("segoeprb.ttf", 17)
    write(d, tx(-2.62, STRIP) - 20, 150, "the recycled ones:", f, "#1F4E8C", "lm")
    write(d, tx(-2.62, STRIP) - 20, 176, "hundreds of turns a second", font("segoepr.ttf", 15), "#1F4E8C", "lm")
    write(d, tx(-1.75, STRIP), 330, "almost nobody here", font("segoepr.ttf", 15), "#1F4E8C", "lm")
    write(d, tx(0.62, STRIP), 150, "the ordinary ones:", f, "#1F4E8C", "lm")
    write(d, tx(0.62, STRIP), 176, "about one turn a second", font("segoepr.ttf", 15), "#1F4E8C", "lm")
    for v, t in ((-3, "1 ms"), (-2, "10 ms"), (-1, "0.1 s"), (0, "1 s"), (1, "10 s"), (2, "100 s")):
        x = tx(v, STRIP)
        line(d, x, 412, x, 422, INK, 1.4)
        write(d, min(max(x, 26), W - 30), 431, t, font("consolab.ttf", 13.5), INK, "mm")


def radar(im, d):
    box(d, 0, 0, W, H, "#15171A")
    rnd = random.Random(9)
    for _ in range(9000):
        x, y = rnd.random() * W * S, rnd.random() * H * S
        d.ellipse((x, y, x + 4, y + 4), fill="#1F2226")
    oval(d, 366, 366, 352, "#33373B")
    oval(d, 366, 363, 349, "#9A7B3F")
    oval(d, 366, 363, 341, "#0B0A07")
    oval(d, 366, 363, 334, "#241503")
    t = Image.new("RGBA", im.size, (0, 0, 0, 0))
    q = ImageDraw.Draw(t)
    bb = ((366 - 334) * S, (363 - 334) * S, (366 + 334) * S, (363 + 334) * S)
    for i in range(60):
        q.pieslice(bb, -64 - i, -63 - i, fill=(255, 150, 20, max(0, 74 - i)))
    im.paste(t, (0, 0), t)
    for r in (5, 10, 15):
        k = r * RAD * S
        d.ellipse((366 * S - k, 363 * S - k, 366 * S + k, 363 * S + k), outline="#8A5510", width=4)
    line(d, 32, 363, 700, 363, "#5C390C", 1)
    line(d, 366, 29, 366, 697, "#5C390C", 1)
    dymo(im, 742, 34, "HALF OF THEM ARE", 27, "#1B1B1E")
    dymo(im, 742, 90, "CLOSER THAN", 27, "#1B1B1E")


RAD = 19.8                                                                             # page units for 1 kiloparsec on the radar


def radar_words(d):
    a = "#FFD08A"
    for r, t in ((5, "16,300 ly"), (10, "32,600 ly")):
        write(d, 366 + 4, 363 - r * RAD - 8, t, font("consolab.ttf", 11.5), a, "lm")


def photo(im, d):
    box(d, 0, 0, W, H, "#FBFAF3")
    for x in range(0, W, 16):
        line(d, x, 0, x, H, "#CFE0EC", .8)
    for y in range(0, H, 16):
        line(d, 0, y, W, y, "#CFE0EC", .8)
    line(d, 1000, 0, 1000, H, "#E58C86", 1.6)
    box(d, 40, 40, 938, 660, "#C9CCC6", 4)
    box(d, 34, 32, 938, 660, "#FFFFFF", 4, "#DDDCD2", 1)
    box(d, 58, 56, 890, 540, "#071625", 3)
    glow(im, 160, 200, 700, 330, "#0D355A", 150, 80)
    for i in range(1, 10):
        line(d, 58 + i * 89, 56, 58 + i * 89, 596, "#143A5C", .8)
    for i in range(1, 6):
        line(d, 58, 56 + i * 90, 948, 56 + i * 90, "#143A5C", .8)
    write(d, 60, 644, "2025: the best year so far. 563 finds, 516 of them with FAST.", fit(d, "2025: the best year so far. 563 finds, 516 of them with FAST.", "segoeprb.ttf", 26, 880), "#1C2A4A", "lm")
    t = Image.new("RGBA", (200 * S, 40 * S), (238, 220, 150, 170)).rotate(-4, expand=True)
    im.paste(t, (400 * S, 6 * S), t)
    write(d, 1016, 120, "1968", font("segoeprb.ttf", 40), "#1F4E8C", "lm")
    write(d, 1016, 160, "20 pulsars", font("segoepr.ttf", 20), "#1C2A4A", "lm")
    write(d, 1016, 300, "2026", font("segoeprb.ttf", 40), "#1F4E8C", "lm")
    write(d, 1016, 340, "4,503 pulsars", font("segoepr.ttf", 20), "#1C2A4A", "lm")
    for a in (0, 1):                                                                      # an arrow by hand
        line(d, 1070 + a, 184, 1062 + a, 262, "#C22F2A", 2)
    line(d, 1062, 264, 1050, 250, "#C22F2A", 2)
    line(d, 1062, 264, 1077, 252, "#C22F2A", 2)


def nixie(im, d, x, y, w, h, c):
    box(d, x, y, w, h, "#3B2A20", w / 2.3, "#6D5444", 2)
    box(d, x + 6, y + 8, w - 12, h - 16, "#1A0F0A", w / 2.5)
    for i in range(1, 9):
        line(d, x + 9, y + 20 + i * (h - 40) / 9, x + w - 9, y + 20 + i * (h - 40) / 9, "#2C1B13", .8)
    g = Image.new("L", (w + 80, h + 80), 0)
    f = font("GIL_____.TTF", h * .60 / S)
    ImageDraw.Draw(g).text(((w + 80) / 2, (h + 80) / 2), c, font=f, fill=255, anchor="mm", stroke_width=5)
    m = g.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5))).resize(((w + 80) * S, (h + 80) * S))
    im.paste(Image.new("RGB", m.size, "#E8541A"), (round((x - 40) * S), round((y - 40) * S)), m)
    F = font("GIL_____.TTF", h * .60)
    d.text(((x + w / 2) * S, (y + h / 2) * S), c, font=F, fill="#FFB05C", anchor="mm", stroke_width=5, stroke_fill="#FF7A2A")
    line(d, x + 14, y + 40, x + 14, y + h - 60, "#8E7564", 1.6)
    box(d, x + 8, y + h - 14, w - 16, 18, "#0F0C0A", 3)


def counter(im, d):
    box(d, 0, 0, W, H, "#2D4A46")
    for y in range(0, H, 6):
        line(d, 0, y, W, y, "#2A4541", .8)
    box(d, 30, 34, 964, 336, "#132422", 12)
    box(d, 24, 26, 964, 336, "#D9D2BC", 12, "#A79F86", 2)
    box(d, 48, 50, 640, 288, "#17120F", 10, "#8E866F", 3)
    for i, c in enumerate("716"):
        nixie(im, d, 72 + i * 202, 66, 186, 254, c)
    write(d, 714, 82, "turns", font("GILB____.TTF", 48), INK, "lm")
    write(d, 714, 130, "a second", font("GILB____.TTF", 48), INK, "lm")
    write(d, 714, 182, "PSR J1748-2446ad, the fastest", font("GIL_____.TTF", 17), INK, "lm")
    write(d, 714, 206, "star in the catalogue", font("GIL_____.TTF", 17), INK, "lm")
    for i, x in enumerate((752, 836, 920)):
        knob(d, x, 280, 22, -.8 + i)
        write(d, x, 317, ("GATE", "RANGE", "RESET")[i], font("bahnschrift.ttf", 10.5), INK, "mm")
    for x in (24, 520):
        box(d, x + 5, 392, 468, 270, "#132422", 3)
        box(d, x, 386, 468, 270, "#F7F6EC", 3)
    dymo(im, 40, 372, "THE FASTEST", 15, RED)
    dymo(im, 536, 372, "THE SLOWEST", 15, "#1F4E8C")


def sheet(im, d, title):
    """Continuous paper from a line printer, for the table and the text."""
    box(d, 0, 0, W, H, "#8FA39A")
    box(d, 26, 20, 976, 690, "#5F716A", 2)
    box(d, 20, 14, 976, 692, "#F7F6EC", 2)
    for y in range(28, 700, 22):
        oval(d, 34, y, 5, "#8FA39A")
        oval(d, 982, y, 5, "#8FA39A")
    dash(d, 48, 14, 48, 706, "#C9CABB", 1)
    dash(d, 968, 14, 968, 706, "#C9CABB", 1)
    write(d, 62, 64, title, fit(d, title, "consolab.ttf", 30, 890), INK)
    line(d, 62, 98, 954, 98, INK, 1.4)


def scene(im, d, st, keys, active, title, data):
    random.seed(7)
    if active == "screen":
        scope(im, d)
    elif active == "rhythm":
        strip(im, d)
    elif active == "radar":
        radar(im, d)
        radar_words(d)
    elif active == "finds":
        photo(im, d)
    elif active == "records":
        counter(im, d)
    else:
        sheet(im, d, title)
    switch(im, d, st, keys, active)
