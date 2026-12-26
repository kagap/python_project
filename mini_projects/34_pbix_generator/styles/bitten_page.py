"""The page itself is bitten: flat mustard paper with big bites out of its edges, its headings and the frames of the charts, a second colour under every page, and one dog in a thick black line that runs from page to page with the stolen piece; the names of the pages lie on a small heap of bones."""
import math

from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

INK, PAPER, SCUFF, CREAM = "#17130E", "#E9B22C", "#D59C17", "#FFF6E0"
UNDER = dict(bites="#B9A0F2", breeds="#6FCBA6", age="#F58F7C", calendar="#7CC4EC", places="#17130E", details="#6FCBA6", about="#B9A0F2")
C, T = "COOPBL.TTF", "trebucbd.ttf"
STYLE = dict(tab_boxes=[[1098, 584, 100, 25], [1034, 616, 100, 25], [1162, 616, 100, 25], [1026, 648, 100, 25], [1154, 648, 100, 25], [1036, 680, 100, 25], [1164, 680, 100, 25]], tab_size=13, body=[40, 106, 1200, 464], font="Trebuchet MS",
             NAVY=INK, TEAL="#2F8F6D", ACCENT="#D9482F", INK=INK, MUTED="#3D3323", BG=PAPER, CARD=CREAM, EDGE=CREAM, nav_text=INK, nav_active_text=CREAM, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(CREAM, "#A9D8F2", "#2E86C1"), heat_text="ink", donut_bottom=True, series=[INK, "#D9482F", "#2F8F6D", "#7A5BC7", "#2E86C1", "#A0522D", "#C2477F", "#6B6150"])


def path(pts, n=26):
    """A smooth curve (Catmull-Rom) through (x, y, r) points."""
    p, out = [pts[0]] + list(pts) + [pts[-1]], []
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1:i + 3]
        for k in range(n + 1):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in range(3)))
    return out


def bites(d, holes, grow, fill):
    """Every hole = a big circle with a row of tooth marks round it."""
    for x, y, r in holes:
        t = max(14, r * .2); n = max(7, round(2 * math.pi * r / (t * 1.7)))
        oval(d, x, y, r + grow, fill)
        for i in range(n):
            a = 2 * math.pi * i / n + .2
            oval(d, x + math.cos(a) * r, y + math.sin(a) * r, t + grow, fill)


POSES = dict(
    run=dict(far=[[(66, -106, 18), (128, -88, 11), (170, -62, 9), (188, -66, 8)], [(-56, -104, 24), (-80, -60, 13), (-118, -40, 9), (-138, -12, 8), (-128, -8, 7)]],
             body=[[(-88, -130, 9), (-124, -156, 7), (-138, -196, 4)], [(68, -118, 40), (8, -126, 31), (-60, -116, 34)], [(76, -128, 28), (112, -166, 24)], [(76, -106, 20), (112, -66, 12), (138, -30, 9), (156, -30, 9)], [(-66, -108, 27), (-108, -72, 14), (-140, -58, 10), (-166, -26, 9), (-156, -20, 8)]],
             spot=[(-34, -130, 15), (-60, -128, 20)], collar=[(78, -164), (116, -130)], head=(126, -178), tilt=0, ear=[(-8, -20, 8), (-38, -26, 14), (-62, -12, 9)]),
    sit=dict(far=[[(20, -100, 15), (44, -50, 10), (50, -10, 9), (62, -8, 9)]],
             body=[[(-58, -18, 9), (-98, -12, 7), (-124, -38, 4)], [(-26, -38, 36), (-8, -84, 34), (14, -122, 30)], [(14, -122, 28), (30, -164, 23)], [(10, -104, 18), (24, -50, 11), (26, -10, 10), (40, -8, 9)], [(-34, -32, 30), (-10, -20, 22), (4, -9, 10), (16, -8, 9)]],
             spot=[(-34, -66, 13), (-42, -44, 16)], collar=[(-2, -146), (50, -140)], head=(42, -182), tilt=-4, ear=[(-10, -18, 9), (-26, 2, 14), (-22, 24, 9)]),
    sleep=dict(far=[], body=[[(-100, -30, 9), (-128, -12, 8), (-92, -7, 5)], [(-70, -36, 34), (0, -46, 36), (54, -34, 30)], [(54, -30, 26), (88, -28, 24)], [(-66, -28, 26), (-30, -12, 13), (-8, -8, 9)], [(50, -16, 13), (100, -8, 9), (124, -8, 9)]],
               spot=[(-50, -48, 14), (-22, -54, 18)], collar=[(70, -58), (78, -8)], head=(104, -36), tilt=8, ear=[(-14, -16, 9), (-30, 4, 14), (-28, 22, 8)]))


def dog(im, d, x, y, s, pose="run", flip=False, scrap=None, collar="#D9482F"):
    """The dog stands with its feet on (x, y), looks to the right (flip: to the left); scrap = the stolen piece of the page, an RGBA picture, hangs from its mouth."""
    p, m, o = POSES[pose], -1 if flip else 1, 5.2
    a = math.radians(p["tilt"]); hx, hy = p["head"]
    P = lambda q: (x + m * q[0] * s, y + q[1] * s)
    hd = lambda q: (hx + q[0] * math.cos(a) - q[1] * math.sin(a), hy + q[0] * math.sin(a) + q[1] * math.cos(a), *q[2:])

    def group(parts, fill=CREAM, line=True):
        parts = [path(q) for q in parts]
        for g, c in ([(o, INK)] if line else []) + [(0, fill)]:
            for q in parts:
                for u in q:
                    oval(d, *P(u), (u[2] + g) * s, c)

    group(p["far"], "#D9CDB2"); group(p["body"])
    group([p["spot"]], INK, False)
    asleep = pose == "sleep"
    group([[hd((8, 14, 14)), hd((50, 25 if not asleep else 14, 7))]])                          # lower jaw
    if scrap:
        q = scrap.transpose(Image.FLIP_LEFT_RIGHT) if flip else scrap
        cx, cy = P(hd((56, 34)))
        im.paste(q, (round(cx * S - q.width / 2), round(cy * S - q.height * .3)), q)
    group([[hd((0, 0, 30)), hd((4, 0, 29))], [hd((12, 4, 21)), hd((36, 8, 15)), hd((58, 9, 12))]])
    nx, ny = p["body"][2][0][:2]; kx, ky = p["body"][2][1][:2]
    group([[(nx, ny, p["body"][2][0][2] - 1), (kx, ky, p["body"][2][1][2] - 1)]], CREAM, False)     # no line between the neck and the head
    c0, c1 = P(p["collar"][0]), P(p["collar"][1])
    for w, c in ((17, INK), (9, collar)):
        d.line([(q * S) for q in (*c0, *c1)], fill=c, width=round(w * s * S))
    oval(d, *P((p["collar"][1][0] + 1, p["collar"][1][1] + 9)), 9 * s, INK); oval(d, *P((p["collar"][1][0] + 1, p["collar"][1][1] + 9)), 5 * s, PAPER)
    group([[hd(q) for q in p["ear"]]], INK, False)
    oval(d, *P(hd((64, 2))), 9.5 * s, INK)
    if asleep:
        e = [P(hd(q)) for q in ((10, -6), (15, -2), (21, -2), (26, -6))]
        d.line([(u * S, v * S) for u, v in e], fill=INK, width=round(4 * s * S), joint="curve")
    else:
        oval(d, *P(hd((15, -8))), 5.6 * s, INK); oval(d, *P(hd((17, -10))), 1.8 * s, CREAM)


def paw(d, x, y, r, ang, fill):
    a = math.radians(ang)
    for u, v, q in ((0, .35, .62), (-.35, .62, .42), (.35, .62, .42), (-.9, -.25, .27), (-.33, -.75, .3), (.33, -.75, .3), (.9, -.25, .27)):
        oval(d, x + (u * math.cos(a) - v * math.sin(a)) * r, y + (u * math.sin(a) + v * math.cos(a)) * r, q * r, fill)


def trail(d, x, y, dx, dy, n, r=15, fill=SCUFF):
    a, l = math.degrees(math.atan2(dy, dx)) + 90, math.hypot(dx, dy)
    for i in range(n):
        k = 1 if i % 2 else -1
        paw(d, x + i * dx - k * dy / l * r, y + i * dy + k * dx / l * r, r, a, fill)


def scratch(d, x, y, l, fill=SCUFF):
    for i in range(4):
        d.line(((x + i * 15) * S, (y + abs(i - 1.5) * 9) * S, (x + i * 15 - l * .35) * S, (y + l - abs(i - 1.5) * 9) * S), fill=fill, width=5 * S)


def bone(d, x, y, w, h, fill, line=INK):
    for g, c in ((3, line), (0, fill)):
        r = h * .42
        for cx in (x + 2, x + w - 2):
            for cy in (y + r * .62, y + h - r * .62):
                oval(d, cx, cy, r + g, c)
        box(d, x - 1, y + 2 - g, w + 2, h - 4 + 2 * g, c)


def frame(im, d, x, y, w, h, bitten=()):
    """A sheet with a thick black edge; the bites in it show the paper of the page."""
    box(d, x, y, w, h, CREAM, 0, INK, 6)
    for g, c in ((6, INK), (0, PAPER)):
        m = Image.new("L", im.size, 0); bites(ImageDraw.Draw(m), bitten, g, 255)
        e = 0 if g else 1; b = (int((x - e) * S), int((y - e) * S), int((x + w + e) * S), int((y + h + e) * S))
        im.paste(c, b, m.crop(b))


def scene(im, d, st, keys, active, title, data):
    u = UNDER.get(active, "#6FCBA6")
    box(d, 0, 0, W, H, PAPER)
    end = lambda t, size: 36 + d.textlength(t, font=font(C, size)) / S
    big = lambda x, y, t, size, w, c=INK: write(d, x, y, t, fit(d, t, C, size, w), c, "ls")
    holes, loot = [], None                                     # loot = (x, y, r) of the piece that the dog carries
    if active == "bites":
        trail(d, 590, 316, 62, -5, 5); scratch(d, 912, 470, 90)
        big(34, 204, "39,082", 300, 826)
        big(42, 292, "dog bites in New York", 44, 700)
        write(d, 44, 324, "reported in eleven years, 2015 to 2025, in all", font(T, 19), INK)
        holes, loot = [(1130, 186, 240), (872, 24, 56)], (820, 90, 62)
    elif active == "breeds":
        big(36, 104, "What kind of dog?", 92, 900)
        frame(im, d, 34, 140, 720, 564, [(764, 330, 66)])
        holes, loot = [(800, 640, 116), (716, 0, 52)], (716, 70, 56)
    elif active == "age":
        trail(d, 520, 162, 58, -3, 5)
        big(36, 104, "Two years old", 96, 700)
        write(d, 40, 146, "is the age that the reports name most often", font(T, 21), INK)
        write(d, 40, 174, "of all bites with a known age, 2015 to 2025", font(T, 15), INK)
        frame(im, d, 34, 200, 850, 504)
        holes, loot = [(1096, 176, 262), (884, 330, 60), (0, 470, 26)], (640, 70, 62)
    elif active == "calendar":
        big(36, 96, "Summer Saturdays", 88, 880)
        frame(im, d, 34, 124, 916, 386, [(950, 124, 34)])
        trail(d, 640, 546, 48, 4, 3, 11)
        holes, loot = [(820, 726, 152), (906, 14, 56), (1290, 330, 34)], (850, 80, 56)
    elif active == "places":
        big(766, 98, "Staten Island", 74, 480); big(766, 168, "leads", 74, 480)
        write(d, 768, 204, "in bites for every 10,000 people", font(T, 20), INK)
        scratch(d, 728, 580, 90)
        holes, loot = [(350, 362, 334), (350, 326, 326), (1292, 44, 58)], (1210, 80, 52)
    elif active == "details":
        big(36, 84, "The paper trail", 66, 700); e = end("The paper trail", 66)
        frame(im, d, 26, 98, 1228, 478)
        trail(d, 60, 650, 74, -4, 6)
        holes, loot = [(e + 6, 14, 48), (1290, 20, 60)], (e - 44, 70, 50)
    else:
        big(36, 84, "Read before you pet", 66, 900); e = end("Read before you pet", 66)
        frame(im, d, 26, 98, 1228, 478)
        holes, loot = [(e + 6, 14, 48), (0, 720, 60)], (e - 44, 70, 50)
    # the piece in the mouth: cut out of the page before the hole is made
    x, y, r = loot
    mk = Image.new("L", (W * S, H * S), 0); bites(ImageDraw.Draw(mk), [loot], 0, 255)
    g = r * 1.35; b = [round(max(0, x - g) * S), round(max(0, y - g) * S), round((x + g) * S), round((y + g) * S)]
    small = active not in ("bites", "age"); k = .62 if small else .85
    piece, pm = im.crop(b).convert("RGB"), mk.crop(b)
    edge = Image.new("L", (W * S, H * S), 0); bites(ImageDraw.Draw(edge), [loot], 2.5 / k, 255); edge = edge.crop(b)
    scrap = Image.new("RGBA", piece.size, (0, 0, 0, 0)); scrap.paste(Image.new("RGB", piece.size, INK), (0, 0), edge); scrap.paste(piece, (0, 0), pm)
    scrap = scrap.resize((round(scrap.width * k), round(scrap.height * k)), Image.LANCZOS).rotate(-14, expand=True, resample=Image.BICUBIC)
    # the holes: the colour under the page, the flat shadow of the page and the pale edge of the torn paper
    rim, cut = Image.new("L", im.size, 0), Image.new("L", im.size, 0)
    bites(ImageDraw.Draw(rim), holes, 4, 255); bites(ImageDraw.Draw(cut), holes, 0, 255)
    im.paste(CREAM, (0, 0), rim)
    dark = tuple(round(int(u[i:i + 2], 16) * .74) for i in (1, 3, 5)) if u != INK else (0, 0, 0)
    under = Image.new("RGB", im.size, dark); lit = Image.new("L", im.size, 0); lit.paste(cut, (7 * S, 8 * S))
    ld = ImageDraw.Draw(lit)
    for hx, hy, hr in holes:                                    # no shadow along the edges of the page
        if hy - hr < 0: ld.rectangle((max(0, hx - hr) * S, 0, (hx + hr * .9) * S, 9 * S), fill=255)
    under.paste(u, (0, 0), lit); im.paste(under, (0, 0), cut)
    col = "#D9482F" if active != "age" else "#2E86C1"
    if active == "bites":
        dog(im, d, 1056, 392, .94, "run", False, scrap, col)
    elif active == "breeds":
        dog(im, d, 800, 700, .74, "sit", False, scrap, col)
    elif active == "age":
        dog(im, d, 1052, 430, .86, "run", False, scrap, col)
    elif active == "calendar":
        dog(im, d, 822, 706, .66, "run", False, scrap, col)
    elif active == "places":
        dog(im, d, 856, 706, .6, "run", False, scrap, col)
    elif active == "details":
        dog(im, d, 760, 704, .58, "run", False, scrap, col)
    else:
        dog(im, d, 760, 704, .95, "sleep", False, None, col)
        im.paste(scrap, (900 * S, 640 * S), scrap)
        for i, q in enumerate((20, 28, 38)):
            write(d, 850 + i * 24, 640 - i * 16, "z", font(C, q * .9), INK)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        bone(d, x, y, w, h, INK if keys[i] == active else CREAM)
