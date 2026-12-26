"""Travel posters for a holiday on Mars: layered dunes in terracotta and peach, a blue sunset, a small rover, big poster letters at a new place on each page. The pages are the arrows of a signpost in the sand."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, gradient, oval, tabs, write

NIGHT, TEAL, MIST, CREAM = "#123A45", "#2F7480", "#8DBDB8", "#FFF1DA"
PEACH, SAND, TERRA, RUST, DARK = "#F6C79B", "#E99E63", "#CF6A3C", "#A8452A", "#5A2219"
STYLE = dict(tab_boxes=[[1112, 418 + i * 33, 128, 26] for i in range(7)], tab_size=11, body=[60, 128, 950, 552], font="Trebuchet MS", NAVY=DARK, TEAL=TEAL, ACCENT=TERRA, INK="#3B1A14", MUTED="#5F3A2E", BG="#FBE9D2", CARD="#FFF7EA", EDGE="#E8CBA6",
             nav_text="#3B1A14", nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#2F7480", "#F7DDB5", "#CF5A32"), heat_text="ink", donut_bottom=True, series=["#CF6A3C", "#2F7480", "#F2B45F", "#5A2219", "#8DBDB8", "#A8452A", "#E99E63", "#123A45"])
TALL, SCRIPT, PLAIN = "TCCEB.TTF", "BRUSHSCI.TTF", "TCCB____.TTF"


def sky(im, stops, y0=0, y1=H):
    """Flat bands of colour, as in a screen print."""
    d = ImageDraw.Draw(im)
    n = len(stops)
    for i, c in enumerate(stops):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        box(d, 0, a, W, b - a + 1, c)


def dune(d, y, amp, wave, phase, fill, shade=None, x0=0, x1=W, sharp=.35):
    """One ridge; the lee side gets a darker flank."""
    f = lambda x: y - amp * (math.sin(x / wave + phase) + sharp * math.sin(2.1 * x / wave + phase * 1.7))
    p = [(x * S, f(x) * S) for x in range(x0, x1 + 4, 4)]
    d.polygon(p + [(x1 * S, H * S), (x0 * S, H * S)], fill=fill)
    if shade:
        for k in range(int((x1 - x0) / (wave * 6.28)) + 3):
            top = max(((f(x), x) for x in range(int(k * wave * 6.28 - phase * wave), int((k + 1) * wave * 6.28 - phase * wave), 4)), key=lambda q: -q[0], default=None)
            if top and x0 - 50 < top[1] < x1 + 50:
                x = top[1]
                ridge = [(x * S, f(x) * S)] + [((x + j) * S, f(x + j) * S) for j in range(0, int(wave * 2.6), 6)]
                back = [((x + wave * 2.6 - j * 1.0) * S, (f(x + wave * 2.6) + (j / (wave * 2.6)) ** .7 * amp * 1.6) * S) for j in range(0, int(wave * 2.4), 6)]
                d.polygon(ridge + back, fill=shade)
    return f


def rover(d, x, y, k=1.0, c=DARK, eye=MIST):
    """Curiosity, very small: six wheels, a body, a mast with a head, an arm."""
    ln = lambda a, b, e, f, w: d.line(((x + a * k) * S, (y + b * k) * S, (x + e * k) * S, (y + f * k) * S), fill=c, width=max(1, round(w * k * S)))
    for wx in (-26, -4, 24):
        oval(d, x + wx * k, y - 7 * k, 8 * k, c)
        oval(d, x + wx * k, y - 7 * k, 3 * k, eye)
    ln(-26, -9, -12, -22, 3); ln(-4, -9, -12, -22, 3); ln(-12, -22, 24, -9, 3)
    box(d, x - 28 * k, y - 38 * k, 50 * k, 15 * k, c, 2 * k)
    d.polygon([((x + a * k) * S, (y + b * k) * S) for a, b in ((-28, -38), (-44, -50), (-36, -54), (-18, -38))], fill=c)
    ln(14, -38, 14, -66, 4)
    box(d, x + 5 * k, y - 76 * k, 20 * k, 11 * k, c, 2 * k)
    oval(d, x + 19 * k, y - 70.5 * k, 3 * k, eye)
    ln(22, -31, 40, -42, 3); ln(40, -42, 48, -24, 3)


def post(im, d, st, keys, active):
    """The signpost: an arrow for each page, the open one is lit."""
    boxes = tabs(st, len(keys))
    d.polygon([(1106 * S, 712 * S), (1140 * S, 668 * S), (1178 * S, 658 * S), (1222 * S, 672 * S), (1262 * S, 712 * S)], fill="#B9552F")
    box(d, 1172, 396, 13, 290, DARK, 3)
    box(d, 1172, 396, 5, 290, "#7A3324", 2)
    oval(d, 1178.5, 393, 9, DARK)
    for i, (x, y, w, h) in enumerate(boxes):
        lit, left = keys[i] == active, i % 2
        c = "#C4482A" if lit else CREAM
        a, b = x - 4, x + w + 4
        p = [(a, y), (b, y), (b + 13, y + h / 2), (b, y + h), (a, y + h)] if not left else [(b, y), (a, y), (a - 13, y + h / 2), (a, y + h), (b, y + h)]
        d.polygon([(q[0] * S + 8, q[1] * S + 9) for q in p], fill="#7A3324")
        d.polygon([(q[0] * S, q[1] * S) for q in p], fill=c)
        for nx in (a + 6, b - 6):
            oval(d, nx, y + h / 2, 1.8, DARK)


def grain(im, k=9):
    """The paper of an old print."""
    n = Image.effect_noise((W, H), k * 2).resize(im.size)
    im.paste(Image.blend(im, Image.merge("RGB", (n, n, n)), .045), (0, 0))


def halo(im, x, y, r, colour, strength, blur):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((x - r, y - r, x + r, y + r), fill=strength)
    im.paste(Image.new("RGB", im.size, colour), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)).resize(im.size))


def poster(im, d):
    sky(im, ["#1E5562", "#28636F", "#33717C", "#5C969B", "#74A5A5", "#86B0AA", "#8DB0A9", "#ACC0AF", "#CDCFB2", "#EBD3AE", "#F6CDA0", "#F6C391"], 0, 620)
    halo(im, 1120, 208, 120, "#BFE6EE", 210, 45)
    oval(d, 1120, 208, 44, "#F4FDFF")
    dune(d, 560, 26, 210, 1.1, "#E7A06B", "#D88A55")
    dune(d, 592, 22, 150, 3.6, "#D97C48", "#C56839")
    f = dune(d, 632, 20, 230, .3, "#B9552F", "#A0432A")
    dune(d, 690, 16, 170, 2.2, "#7A2F22", "#672519")
    rover(d, 860, f(860) + 3, .95, DARK)
    write(d, 38, 92, "GALE CRATER", fit(d, "GALE CRATER", TALL, 142, 760), CREAM)
    write(d, 44, 186, "Four thousand sunny days on Mars", fit(d, "Four thousand sunny days on Mars", SCRIPT, 38, 700), "#FFD9A6")


def packing(im, d):
    sky(im, ["#FBDDB4", "#F9D2A4", "#F7C795", "#F4BB86"], 0, 390)
    oval(d, 905, 128, 122, "#FCEBCF")
    oval(d, 905, 128, 102, "#FFF8E8")
    box(d, 0, 360, W, 360, NIGHT)
    rnd = random.Random(3)
    dune(d, 372, 14, 190, 2.0, "#E08A54", "#CF7644")
    dune(d, 398, 13, 160, .6, NIGHT)
    for _ in range(90):
        x, y = rnd.random() * W, 430 + rnd.random() * 280
        oval(d, x, y, rnd.choice((.7, .9, 1.3)), "#7FB0B5")
    write(d, 40, 78, "SANDALS", font(TALL, 88), RUST)
    write(d, 352, 86, "for the afternoon", font(SCRIPT, 38), DARK)
    write(d, 906, 104, "25 °C", font(TALL, 86), RUST, "mm")
    write(d, 906, 484, "-136 °C", font(TALL, 86), "#F2B45F", "mm")
    write(d, 40, 662, "SLEEPING BAG", font(TALL, 88), "#F2B45F")
    write(d, 536, 670, "for the night", font(SCRIPT, 38), CREAM)


def storm(im, d):
    sky(im, ["#8A3B24", "#9A4529", "#AC522F", "#BC6037", "#C96E41", "#D37D4D", "#DB8C5B", "#E29C6B"], 0, H)
    rnd = random.Random(5)
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    q = ImageDraw.Draw(t)
    for _ in range(150):                                                                   # the wind
        x, y, l = rnd.random() * W - 100, rnd.random() * 700, 80 + rnd.random() * 420
        q.rounded_rectangle((x, y, x + l, y + 3 + rnd.random() * 9), 5, fill=(255, 214, 160, rnd.randint(8, 30)))
    t = t.resize(im.size)
    im.paste(t, (0, 0), t)
    write(d, 38, 96, "FORECAST: SUNNY", fit(d, "FORECAST: SUNNY", TALL, 128, 900), CREAM)
    write(d, 46, 184, "The dust storm of 2018 did not agree.", font(SCRIPT, 36), "#FFD9A6")
    box(d, 30, 232, 1010, 462, "#FBE3C3", 6)
    oval(d, 1165, 120, 60, "#D98B58")
    oval(d, 1165, 120, 42, "#E7A877")
    write(d, 764, 322, "28 °C", font(TALL, 96), RUST)
    rover(d, 1156, 352, 1.0, "#6E2A1D", "#E29C6B")
    box(d, 1096, 352, 130, 5, "#6E2A1D", 2)


def thin(im, d):
    sky(im, ["#F9E7CC", "#F3E2C8", "#E6DCC5", "#D3D4C1", "#BFCCBD", "#A9C2B9"], 0, 640)
    p = [(0, 660), (190, 590), (420, 560), (640, 600), (860, 520), (1010, 380), (1090, 300), (1150, 262), (1215, 300), (1280, 352), (1280, 720), (0, 720)]
    d.polygon([(x * S, y * S) for x, y in p], fill="#8FB3AE")
    d.polygon([(x * S, y * S) for x, y in ((1150, 262), (1215, 300), (1280, 352), (1280, 720), (1190, 720), (1165, 480), (1130, 380))], fill="#76A09D")
    dune(d, 640, 14, 200, .4, "#E99E63", "#DB8A50")
    dune(d, 694, 10, 150, 2.4, TERRA, "#B9552F")
    rover(d, 1068, 326, .62, DARK)
    for i, c in enumerate("THIN AIR"):
        write(d, 84, 108 + i * 74 - (28 if i > 4 else 0), c, font(TALL, 86), RUST if i < 4 else TEAL, "mm")


def towel(im, d):
    box(d, 0, 0, W, H, "#EDB27A")
    rnd = random.Random(2)
    for i in range(54):                                                                    # ripples seen from above
        y, a, ph = i * 14, 4 + rnd.random() * 3, rnd.random() * 6
        d.line([(x * S, (y + a * math.sin(x / 70 + ph) + 2 * math.sin(x / 23 + ph)) * S) for x in range(0, W + 8, 8)], fill="#E3A266", width=5)
    for k in (0, 34):                                                                      # the tracks of the rover
        for i in range(46):
            x = 1052 + i * 6 + k * .2
            y = 24 + k + i * 5.4
            d.line((x * S, y * S, (x + 7) * S, (y - 9) * S), fill="#C98247", width=9)
    box(d, 48, 166, 978, 416, "#C98A50", 4)
    for i in range(80):                                                                    # the fringe
        for y0, y1 in ((144, 160), (570, 588)):
            x = 44 + i * 12.2
            d.line((x * S, y0 * S, (x + rnd.random() * 4 - 2) * S, y1 * S), fill="#FFF7EA", width=7)
    for sx in (84, 146):                                                                 # a pair of sandals
        box(d, sx + 5, 612, 42, 92, "#C98A50", 21)
        box(d, sx, 606, 42, 92, TEAL, 21)
        d.line((((sx + 5) * S), 650 * S, (sx + 21) * S, 626 * S, (sx + 37) * S, 650 * S), fill=CREAM, width=15, joint="curve")
    box(d, 40, 156, 978, 416, "#FFF7EA", 3)
    for y in (160, 562):
        box(d, 40, y, 978, 6, TERRA)
    write(d, 40, 60, "BEST TIME TO COME: MONTH 8", fit(d, "BEST TIME TO COME: MONTH 8", TALL, 84, 960), RUST)
    write(d, 46, 118, "Afternoons of minus 2 degrees. As warm as it gets.", font(SCRIPT, 30), DARK)
    cx, cy, r = 1190, 262, 104                                                             # a sunshade from above
    oval(d, cx + 14, cy + 16, r, "#C98A50")
    for i in range(12):
        a = i * 30
        d.pieslice(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), a, a + 30, fill="#2F7480" if i % 2 else "#FFF1DA")
    oval(d, cx, cy, 7, DARK)


def card(im, d, title):
    """The back of a postcard, for the table and the text."""
    box(d, 0, 0, W, H, "#E99E63")
    dune(d, 640, 18, 210, 1.0, TERRA, "#B9552F")
    box(d, 36, 28, 1000, 670, "#A8552F", 4)
    box(d, 30, 20, 1000, 670, "#FFF7EA", 4)
    write(d, 60, 74, title, fit(d, title, TALL, 50, 820), RUST)
    box(d, 60, 112, 940, 2.4, TEAL)
    box(d, 924, 36, 78, 66, "#FFFFFF", 0, "#D9B58C", 1)
    box(d, 929, 41, 68, 56, "#8DBDB8")
    oval(d, 963, 62, 11, "#F4FDFF")
    d.polygon([(929 * S, 84 * S), (950 * S, 74 * S), (975 * S, 86 * S), (996 * S, 78 * S), (996 * S, 96 * S), (929 * S, 96 * S)], fill=TERRA)
    for i in range(4):
        d.arc(((880 - i * 5) * S, (38 - i * 5) * S, (926 + i * 5) * S, (84 + i * 5) * S), 0, 360, fill="#8FA9A6", width=3) if i in (0, 3) else None


def scene(im, d, st, keys, active, title, data):
    {"poster": poster, "packing": packing, "storm": storm, "thin": thin, "towel": towel}.get(active, lambda a, b: card(a, b, title))(im, d)
    post(im, d, st, keys, active)
    grain(im)
