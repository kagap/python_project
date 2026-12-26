"""Film noir title sequence in cut paper: black, white and one blood orange; jagged shapes, a cone of light on the chart that matters, long shadows, uneven hand-cut letters; the pages are paper strips at odd angles."""
import random

from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, font, oval, write

BLACK, WHITE, ORANGE, GREY = "#0C0B0B", "#F5F1E8", "#E8431A", "#8D8780"
STYLE = dict(tab_boxes=[[1144, 24 + i * 46, 124, 32] for i in range(7)], tab_size=11, body=[44, 130, 1060, 560], font="Franklin Gothic Medium", NAVY=BLACK, TEAL=BLACK, ACCENT=ORANGE, INK=BLACK, MUTED="#4A4642", BG=BLACK, CARD=WHITE, EDGE=WHITE,
             nav_text=BLACK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#1B1918", "#8A2E16", "#FF5A2B"), heat_text="ink", donut_bottom=True, series=[BLACK, ORANGE, GREY, "#C9C2B6", "#5B5550", "#F08A6A", "#3A3633", "#B53210"])


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def cut(d, pts, fill, seed=1, rough=5, step=46):
    """A shape cut by hand: the edges run in short straight snips that miss the line a little."""
    r, out = random.Random(seed), []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 / step))
        for i in range(n):
            t = i / n
            out.append((x0 + (x1 - x0) * t + r.uniform(-rough, rough), y0 + (y1 - y0) * t + r.uniform(-rough, rough)))
    poly(d, out, fill)


def letters(im, x, y, text, size, fill, seed=1, face="ariblk.ttf", tight=0.94, tilt=5, shadow=None):
    """Hand-cut letters: each one has its own size, angle and height; returns the x where the word ends. y = middle of the line."""
    r = random.Random(seed)
    for c in text:
        if c == " ":
            x += size * 0.32
            continue
        f = font(face, size * r.uniform(0.92, 1.08))
        l, t, q, b = f.getbbox(c)
        pad = round(size * S * 0.25)
        m = Image.new("L", (q - l + 2 * pad, b - t + 2 * pad))
        ImageDraw.Draw(m).text((pad - l, pad - t), c, font=f, fill=255)
        m = m.rotate(r.uniform(-tilt, tilt), Image.BICUBIC)
        px, py = round(x * S) - pad, round((y + r.uniform(-0.03, 0.03) * size) * S) - m.height // 2
        if c in ",.":
            py += round(size * 0.33 * S)
        if shadow:
            im.paste(shadow, (px + round(size * S * 0.06), py + round(size * S * 0.07)), m)
        im.paste(fill, (px, py), m)
        x += (q - l) / S * tight + size * 0.09
    return x


def man(d, x, y, k, fill):
    """A figure in a coat and a hat; x, y = the middle of the feet, k = the height."""
    p = lambda pts: poly(d, [(x + a * k, y - b * k) for a, b in pts], fill)
    p([(-0.17, 0.86), (0.18, 0.845), (0.17, 0.875), (0.10, 0.88), (0.085, 0.985), (0.0, 0.965), (-0.08, 0.99), (-0.10, 0.89), (-0.18, 0.89)])
    p([(-0.075, 0.87), (0.08, 0.87), (0.07, 0.77), (0.02, 0.73), (-0.05, 0.75)])
    p([(-0.05, 0.79), (0.05, 0.78), (0.17, 0.72), (0.21, 0.42), (0.15, 0.41), (0.13, 0.55), (0.17, 0.16), (0.08, 0.17), (0.10, 0.0), (0.02, 0.0), (0.0, 0.17), (-0.03, 0.0), (-0.11, 0.0), (-0.08, 0.17), (-0.18, 0.18), (-0.13, 0.55), (-0.17, 0.42), (-0.22, 0.44), (-0.17, 0.73)])


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, BLACK)
    if active == "spot":
        cut(d, [(370, -30), (560, -30), (1122, 420), (1122, 740), (300, 740)], "#2A2725", 3, 4)
        cut(d, [(392, -30), (520, -30), (1104, 404), (1104, 740), (336, 740)], WHITE, 4, 4)
        poly(d, [(170, 700), (240, 700), (520, 742), (330, 742)], "#1E1C1B")
        man(d, 190, 706, 210, ORANGE)
        letters(im, 26, 128, "18", 210, ORANGE, 5, tight=0.9)
        letters(im, 30, 270, "PEOPLE", 58, WHITE, 8)
        letters(im, 30, 332, "IN THE", 58, WHITE, 9)
        letters(im, 30, 394, "DARK", 72, WHITE, 11)
    elif active == "crowd":
        box(d, 0, 0, W, H, WHITE)
        cut(d, [(480, -20), (1300, -20), (1300, 420), (1010, 250), (905, 330), (770, 150)], ORANGE, 7, 9)
        cut(d, [(-20, 688), (1300, 676), (1300, 740), (-20, 740)], BLACK, 9, 4)
        letters(im, 40, 62, "HALF LEFT", 84, BLACK, 2)
        letters(im, 40, 150, "IN 12 YEARS", 60, BLACK, 6)
        man(d, 1048, 676, 150, BLACK)
        poly(d, [(1030, 676), (1066, 676), (1310, 690), (1230, 690)], "#CFC8BB")
    elif active == "map":
        cut(d, [(372, 26), (640, 150), (668, 330), (640, 660), (420, 700), (130, 660), (150, 420), (18, 250), (200, 170)], "#3A3633", 15, 6)
        cut(d, [(352, 14), (616, 134), (650, 330), (618, 640), (410, 684), (116, 640), (132, 420), (8, 236), (190, 156)], WHITE, 14, 6)
        letters(im, 690, 60, "2,060", 92, ORANGE, 3)
        letters(im, 694, 132, "CINEMAS", 54, WHITE, 4)
        cut(d, [(686, 232), (1120, 214), (1128, 708), (680, 696)], WHITE, 21, 4)
    elif active == "giants":
        cut(d, [(-20, -20), (560, -20), (430, 740), (-20, 740)], ORANGE, 12, 8)
        cut(d, [(-20, 330), (190, 372), (404, 330), (452, 740), (-20, 740)], BLACK, 17, 7)
        letters(im, 22, 92, "12%", 118, BLACK, 5, tight=0.9)
        letters(im, 28, 186, "OF THE CINEMAS", 34, BLACK, 6)
        letters(im, 28, 262, "57%", 96, WHITE, 8, tight=0.9)
        letters(im, 262, 262, "OF THE", 30, WHITE, 9)
        letters(im, 262, 298, "TICKETS", 30, WHITE, 10)
        cut(d, [(596, 24), (1120, 40), (1112, 700), (520, 690)], WHITE, 19, 5)
    elif active == "blackout":
        cut(d, [(-20, -20), (720, -20), (560, 150), (-20, 118)], WHITE, 22, 7)
        letters(im, 30, 56, "LIGHTS OUT", 74, BLACK, 7)
        cut(d, [(1136, 396), (1300, 380), (1300, 740), (1160, 740)], ORANGE, 23, 5)
        man(d, 1218, 706, 250, BLACK)
    else:
        box(d, 0, 0, W, H, WHITE)
        cut(d, [(-20, -20), (1300, -20), (1300, 60), (700, 112), (-20, 92)], BLACK, 31 if active == "details" else 32, 7)
        letters(im, 40, 44, "THE EVIDENCE" if active == "details" else "HOW WE KNOW", 50, ORANGE if active == "about" else WHITE, 13)
    cut(d, [(1126, -20), (1300, -20), (1300, 356), (1138, 348)], "#4A4541", 40, 4)
    r = random.Random(77)
    for i, k in enumerate(keys):
        x, y, w, h = st["tab_boxes"][i]
        a, b = (r.uniform(3, 6) * (1 if i % 2 else -1) for _ in range(2))
        s = [(x - 5, y - 2 + a), (x + w + 4, y - 2 - a), (x + w + 1, y + h + 2 - b), (x - 2, y + h + 2 + b)]
        poly(d, [(p + 5, q + 6) for p, q in s], "#161413")
        poly(d, s, ORANGE if k == active else WHITE)
