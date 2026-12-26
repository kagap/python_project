"""A chip-shop kitchen wall: glossy white and mint tiles with the grout as the grid, words in hand-cut vinyl, one box of chips, plate, cleaver, cloche or chopping board a page; the pages are order tickets on a rail."""
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, oval, write

INK, GREEN, RED, YOLK, MINT, WHITE, STEEL = "#12302C", "#0E5A4F", "#D3302A", "#F2B22C", "#BFE4D4", "#F8FBF8", "#C9D1D3"
STYLE = dict(tab_boxes=[[508 + i * 106, 20, 98, 34] for i in range(7)], tab_size=10, body=[60, 150, 1160, 520], font="Trebuchet MS", NAVY=INK, TEAL=GREEN, ACCENT=RED, INK=INK, MUTED="#3E5A55", BG=WHITE, CARD="#FFFFFF", EDGE="#D8E4DF",
             nav_text=INK, nav_active_text="#B3201B", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#FFE3A3", "#E8604F"), heat_text="ink", donut_bottom=True, series=[YOLK, GREEN, RED, "#5AA9A0", "#8B5E3C", "#7A8C8A", "#E88D67", "#2E6F9E"])
HEAD = "COOPBL.TTF,georgiab.ttf"


def mix(a, b, t):
    a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return tuple(round(p + (q - p) * t) for p, q in zip(a, b))


def soft(im, shapes, blur=7, alpha=90, colour=(10, 40, 36)):
    """A blurred shadow: shapes(d, k) draws in white on a mask of one pixel for each unit."""
    m = Image.new("L", (W, H), 0)
    shapes(ImageDraw.Draw(m))
    m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255).resize(im.size, Image.BILINEAR)
    im.paste(Image.new("RGB", im.size, colour), (0, 0), m)


def tiles(d, tw, th, pick, grout, brick=False, y0=0):
    """The wall: pick(row, col) gives the colour of a tile; every tile has a lit upper edge, a dark lower edge and a streak of light."""
    rnd = random.Random(4)
    for r in range(-1, H // th + 2):
        for c in range(-1, W // tw + 2):
            x, y = c * tw + (tw / 2 if brick and r % 2 else 0), r * th + y0
            col = pick(r, c)
            col = "#%02X%02X%02X" % mix(col, "#7FA69A", rnd.random() * 0.07)
            box(d, x, y, tw, th, grout)
            box(d, x + 1.5, y + 1.5, tw - 3, th - 3, mix(col, "#3B5F57", 0.16), r=3)
            box(d, x + 1.5, y + 1.5, tw - 3, th - 5, mix(col, "#FFFFFF", 0.65), r=3)
            box(d, x + 3, y + 4, tw - 6, th - 9, col, r=2)
            q = mix(col, "#FFFFFF", 0.38)
            d.polygon([(k * S, v * S) for k, v in ((x + tw * .10, y + th * .12), (x + tw * .30, y + th * .12), (x + tw * .14, y + th * .42), (x + tw * .10, y + th * .42))], fill=q)


def vinyl(im, x, y, text, size, fill, seed=1, wobble=2.2, space=0):
    """Letters cut by hand from coloured foil: each a little turned, with a thin shadow; returns the right end."""
    rnd, f = random.Random(seed), font(HEAD, size)
    for a in text:
        w = f.getlength(a)
        if a != " ":
            p = round(size * S * 0.5)
            t = Image.new("L", (round(w) + 2 * p, round(size * S * 1.6) + 2 * p), 0)
            ImageDraw.Draw(t).text((p, p), a, font=f, fill=255)
            t = t.rotate(rnd.uniform(-wobble, wobble), Image.BICUBIC)
            at = (round(x * S) - p, round((y + rnd.uniform(-1, 1) * size * 0.02) * S) - p)
            im.paste(Image.new("RGB", t.size, (70, 105, 97)), (at[0] + 5, at[1] + 6), t.point(lambda v: v * 5 // 10))
            im.paste(Image.new("RGB", t.size, fill), at, t)
        x += w / S + space
    return x


def rail(im, d, st, keys, active):
    x0, x1 = 494, 1262
    soft(im, lambda m: m.rectangle((x0, 24, x1, 34), fill=255), 5, 110)
    box(d, x0, 14, x1 - x0, 13, "#8C989B", r=3)
    box(d, x0, 14, x1 - x0, 5, "#EEF3F4", r=3)
    for (x, y, w, h), k in zip(st["tab_boxes"], keys):
        on = k == active
        drop = 16 if on else 4
        soft(im, lambda m: m.rectangle((x + 3, y + 6, x + w + 2, y + h + drop + 4), fill=255), 3, 70)
        col = "#FFE07A" if on else "#FFFFFF"
        z = [(x, y)] + [(x + w, y)] + [(x + w - i * w / 14, y + h + drop + (4 if i % 2 else 0)) for i in range(15)]
        d.polygon([(p * S, q * S) for p, q in z], fill=col)
        if on:
            box(d, x + 10, y + h + 4, w - 20, 2, RED)
            box(d, x + 10, y + h + 9, w - 46, 2, RED)
        box(d, x + w / 2 - 9, 11, 18, 11, "#5F6B6E", r=2)
        oval(d, x + w / 2, 16.5, 2.4, "#DDE4E6")


def plate(im, d, cx, cy, r):
    soft(im, lambda m: m.ellipse((cx - r + 8, cy - r + 14, cx + r + 8, cy + r + 14), fill=255), 12, 120)
    oval(d, cx, cy, r, "#E4ECE9")
    oval(d, cx, cy - 1, r - 2, "#FFFFFF")
    oval(d, cx, cy, r - 12, GREEN)
    oval(d, cx, cy, r - 16, "#FFFFFF")


def chipbox(im, d):
    top, bot = [(536, 497), (1252, 497)], [(1206, 740), (582, 740)]
    soft(im, lambda m: m.polygon([(548, 510), (1264, 510), (1218, 740), (594, 740)], fill=255), 12, 130)
    d.polygon([(x * S, y * S) for x, y in top + bot], fill="#FFFFFF")
    n = 15
    for i in range(0, n, 2):
        a, b = 536 + 716 * i / n, 536 + 716 * (i + 1) / n
        e, f = 582 + 624 * i / n, 582 + 624 * (i + 1) / n
        d.polygon([(x * S, y * S) for x, y in ((a, 497), (b, 497), (f, 740), (e, 740))], fill=RED)
    d.polygon([(x * S, y * S) for x, y in ((536, 497), (1252, 497), (1241, 556), (547, 556))], fill="#FFFFFF")
    box(d, 536, 494, 716, 4, "#A9211C")
    box(d, 690, 592, 408, 92, "#FFFFFF", r=46, outline="#A9211C", line=3)


def cutlery(im, d):
    for part in ("fork", "knife"):
        x = 52 if part == "fork" else 690
        soft(im, lambda m: m.rounded_rectangle((x + 2, 250, x + 20, 640), radius=8, fill=255), 6, 90)
        if part == "fork":
            for i in range(4):
                box(d, x - 11 + i * 11, 196, 6, 90, STEEL, r=3)
            box(d, x - 11, 268, 39, 46, STEEL, r=16)
        else:
            d.polygon([(p * S, q * S) for p, q in ((x, 200), (x + 14, 214), (x + 24, 270), (x + 24, 420), (x, 420))], fill=STEEL)
        box(d, x + 1, 300, 15, 340, STEEL, r=7)
        box(d, x + 4, 330, 3, 290, "#F4F7F7", r=1)


def cleaver(im, d):
    pts = [(44, 176), (930, 176), (944, 214), (944, 560), (110, 586), (62, 566), (44, 520)]
    soft(im, lambda m: (m.polygon([(x + 12, y + 16) for x, y in pts], fill=255), m.rounded_rectangle((950, 226, 1272, 312), radius=30, fill=255)), 12, 140)
    d.polygon([(x * S, y * S) for x, y in pts], fill="#E6ECEC")
    d.polygon([(x * S, y * S) for x, y in ((44, 520), (944, 520), (944, 560), (110, 586), (62, 566))], fill="#F9FCFC")
    d.line([(44 * S, 520 * S), (944 * S, 520 * S)], fill="#B7C2C4", width=4)
    d.line([(44 * S, 177 * S), (930 * S, 177 * S)], fill="#9AA7A9", width=9)
    oval(d, 898, 218, 16, "#7FB9A8")
    oval(d, 899, 220, 13, MINT)
    box(d, 940, 216, 34, 88, "#9AA7A9", r=6)
    box(d, 966, 210, 330, 100, "#5A3322", r=26)
    box(d, 972, 218, 330, 16, "#7D4B33", r=8)
    for x in (1010, 1110, 1210):
        oval(d, x, 262, 9, "#D8B25A")
        oval(d, x - 2, 260, 4, "#F6E3A8")


def cloche(im, d):
    cx, base, rx, ry = 700, 636, 520, 470
    soft(im, lambda m: (m.pieslice((cx - rx, base - ry + 10, cx + rx + 20, base + ry), 180, 360, fill=255), m.rounded_rectangle((130, 650, 1270, 690), radius=20, fill=255)), 14, 130)
    q = lambda k, c: d.pieslice(((cx - rx + k) * S, (base - ry + k) * S, (cx + rx - k) * S, (base + ry - k) * S), 180, 360, fill=c)
    q(0, "#8E9A9D"), q(4, "#DDE4E5"), q(20, "#F3F7F7")
    d.arc(((cx - rx + 34) * S, (base - ry + 34) * S, (cx + rx - 34) * S, (base + ry - 34) * S), 196, 236, fill="#FFFFFF", width=14 * S)
    box(d, cx - 12, base - ry - 16, 24, 22, "#8E9A9D", r=4)
    oval(d, cx, base - ry - 24, 17, "#B9C4C6")
    oval(d, cx - 5, base - ry - 30, 6, "#FFFFFF")
    box(d, 130, base, 1140, 14, "#9AA7A9", r=7)
    box(d, 150, base + 12, 1100, 20, "#D5DDDE", r=10)
    box(d, 150, base + 13, 1100, 5, "#FFFFFF", r=2)


def board(im, d):
    soft(im, lambda m: m.rounded_rectangle((52, 190, 862, 690), radius=28, fill=255), 14, 140)
    box(d, 40, 176, 810, 500, "#B97F45", r=26)
    box(d, 40, 176, 810, 492, "#E7BE86", r=26)
    rnd = random.Random(8)
    for i in range(26):
        y = 190 + i * 18
        d.line([((52 + 798 * j / 40) * S, (y + 2.5 * __import__("math").sin(j / 6 + i * .7)) * S) for j in range(40)], fill=mix("#E7BE86", "#B97F45", 0.10 + rnd.random() * 0.2), width=3)
    box(d, 74, 214, 742, 424, "#FFFDF6", r=6)
    oval(d, 830, 200, 0, "#E7BE86")


def bottle(im, d):
    soft(im, lambda m: m.rounded_rectangle((916, 210, 1012, 400), radius=20, fill=255), 9, 110)
    box(d, 938, 150, 34, 26, RED, r=4)
    box(d, 948, 134, 14, 20, RED, r=3)
    box(d, 930, 174, 50, 26, "#7CCB62", r=8)
    box(d, 906, 192, 98, 206, "#7CCB62", r=22)
    box(d, 914, 204, 10, 170, "#C4EDB4", r=5)
    box(d, 906, 262, 98, 84, "#FFFFFF")
    write(d, 955, 292, "SOAP", font(HEAD, 24), GREEN, "mm")
    write(d, 955, 322, "FIRST", font(HEAD, 17), RED, "mm")
    for x, y, r in ((1028, 176, 15), (1056, 142, 9), (1016, 136, 6), (1074, 186, 6)):
        oval(d, x, y, r, "#8FC9B8")
        oval(d, x, y, r - 1.5, "#E9F8F3")


def scene(im, d, st, keys, active, title, data):
    if active == "overview":
        tiles(d, 80, 80, lambda r, c: MINT, "#DDEBE5")
        chipbox(im, d)
        write(d, 894, 638, "CHIP SHOPS AND CO.", font(HEAD, 27), "#A9211C", "mm")
        vinyl(im, 36, 88, "WOULD", 82, RED, 3)
        vinyl(im, 36, 172, "YOU EAT", 82, RED, 5)
        vinyl(im, 36, 256, "HERE?", 82, GREEN, 7)
    elif active == "ratings":
        tiles(d, 128, 60, lambda r, c: WHITE if r % 11 else "#1C7A6B", "#C9D8D2", True)
        cutlery(im, d)
        plate(im, d, 372, 420, 270)
        vinyl(im, 772, 120, "Mostly fives", 62, GREEN, 4)
    elif active == "councils":
        tiles(d, 60, 60, lambda r, c: "#1C7A6B" if r >= 10 else WHITE, "#C4D8D0")
        box(d, 44, 598, 1192, 116, "#FFFFFF", r=10)
        box(d, 47, 601, 1186, 110, GREEN, r=8)
        cleaver(im, d)
        vinyl(im, 44, 96, "The sharp end", 56, RED, 2)
    elif active == "chains":
        tiles(d, 80, 80, lambda r, c: WHITE if (r + c) % 2 else MINT, "#CFE0D9")
        cloche(im, d)
        vinyl(im, 36, 80, "Same menu,", 54, GREEN, 6)
        vinyl(im, 36, 138, "same mark?", 54, RED, 9)
    elif active == "why":
        tiles(d, 160, 80, lambda r, c: "#F6D77E" if r == 1 else WHITE, "#D9D9CC", True)
        board(im, d)
        bottle(im, d)
        vinyl(im, 44, 96, "What went wrong?", 50, RED, 11)
    else:
        tiles(d, 80, 80, lambda r, c: MINT if r < 2 or r > 7 else WHITE, "#D3E3DC")
        x, y, w, h = st["body"]
        soft(im, lambda m: m.rectangle((x - 14, y - 12, x + w + 22, y + h + 22), fill=255), 9, 110)
        box(d, x - 20, y - 20, w + 40, h + 40, GREEN)
        box(d, x - 14, y - 14, w + 28, h + 28, "#FFFFFF")
        vinyl(im, 44, 76, "All the orders" if active == "details" else "Small print", 46, RED, 5)
    rail(im, ImageDraw.Draw(im), st, keys, active)
