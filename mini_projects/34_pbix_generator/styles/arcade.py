"""An arcade at night: a pixel landscape with platforms, coins, hearts and small creatures; every page is a game cartridge (video games)."""
import random

from pbiart_scenes import H, S, W, box, fit, gradient, poly, tabs, write

COL = ["#FF4F79", "#FFC933", "#2EE6A6", "#4DB5FF", "#C77DFF", "#FF9142", "#B6F03C"]
STYLE = dict(tabs=dict(x=24, y=80, w=160, h=34, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#120B2E", TEAL="#2EE6A6", ACCENT="#FFC933", INK="#F6F2FF", MUTED="#B9AEDD", BG="#17103A", CARD="#231955",
             EDGE="#4A3A94", nav_text="#120B2E", nav_active_text="#FFFFFF", radius=2, border=1, dark=True, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#231955", "#7A3CC8", "#FF5C8A"), heat_text="ink", donut_bottom=True,
             series=["#4DB5FF", "#FF4F79", "#FFC933", "#2EE6A6", "#C77DFF", "#FF9142", "#B6F03C", "#FF9EDB", "#7FE7F5", "#9A8FC4"])
# small drawings of my own, one letter = one pixel
BLOB = ["...0....", "...00...", "..0000..", ".000000.", "00200200", "00000000", "00222200", ".000000."]
BAT = ["0......0", "00.00.00", "00000000", "01200120", ".000000.", "..0..0.."]
CRAB = ["0.0..0.0", "00....00", ".000000.", ".010010.", ".000000.", "0.0..0.0"]
HERO = ["..0000..", ".000000.", "..1111..", "..1212..", "..1111..", ".333333.", "1.3333.1", "..3333..", "..0..0..", ".00..00."]
HEART = [".00.00.", "0100000", "0000000", ".00000.", "..000..", "...0..."]
COIN = [".000.", "00100", "00100", "00100", ".000."]
GEM = ["..000..", ".01000.", "0100000", ".00000.", "..000..", "...0..."]


def sprite(d, x, y, art, pal, k=3):
    for j, row in enumerate(art):
        for i, c in enumerate(row):
            if c != ".":
                box(d, x + i * k, y + j * k, k, k, pal[int(c)])


def bricks(d, x, y, n, a, b):
    for i in range(n):
        box(d, x + i * 12, y, 11, 5, a)
        box(d, x + i * 12 - (0 if i == 0 else 6), y + 6, 11 if i else 5, 5, b)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 72, "#1B0F52", "#7B2A8E")
    rnd = random.Random(11)
    for _ in range(90):
        q = rnd.choice((2, 2, 3))
        box(d, rnd.randrange(0, W, 3), rnd.randrange(0, 48, 3), q, q, rnd.choice(["#FFFFFF", "#7FE7F5", "#FFC933", "#FF9EDB"]))
    for i in range(9):                                                                    # a round moon made of steps
        w = (18, 30, 36, 42, 42, 42, 36, 30, 18)[i]
        box(d, 1218 - w / 2, 7 + i * 5, w, 5, "#FFE9A8")
    for x, y in ((1206, 18), (1224, 28), (1212, 38)):
        box(d, x, y, 6, 5, "#F2CF7A")
    for i in range(0, W // 12 + 1):                                                       # hills in steps
        a = 14 + 9 * ((i * 7 % 12) // 3) if (i // 4) % 2 else 10 + 6 * (i % 4)
        box(d, i * 12, 72 - a, 12, a, "#4B1F86")
    for i in range(0, W // 16 + 1):
        a = (6, 12, 18, 12, 6, 1)[i % 6]
        box(d, i * 16, 72 - a, 16, a, "#351670")
    for x, y, n, a, b in ((610, 46, 6, "#FF9142", "#D9622B"), (742, 32, 5, "#4DB5FF", "#2C82D6"), (866, 48, 7, "#2EE6A6", "#17A878"), (1010, 34, 5, "#FF4F79", "#C92F5C"), (1130, 50, 4, "#C77DFF", "#9148D6")):
        bricks(d, x, y, n, a, b)
    sprite(d, 628, 16, HERO, ("#C77DFF", "#FFD9B0", "#120B2E", "#FFC933"))
    sprite(d, 758, 14, CRAB, ("#FFC933", "#120B2E"))
    sprite(d, 892, 24, BLOB, ("#B6F03C", "#FFFFFF", "#120B2E"))
    sprite(d, 1026, 16, BAT, ("#FF9EDB", "#FFFFFF", "#120B2E"))
    sprite(d, 1142, 26, BLOB, ("#7FE7F5", "#FFFFFF", "#120B2E"))
    for x, y in ((672, 26), (690, 18), (708, 26), (826, 10), (844, 6), (936, 30), (954, 30), (1092, 12), (1110, 12)):
        sprite(d, x, y, COIN, ("#FFC933", "#FFF3B8"), 2.4)
    sprite(d, 988, 8, HEART, ("#FF4F79", "#FFD0DB"), 2.6)
    sprite(d, 722, 6, GEM, ("#2EE6A6", "#D6FFF0"), 2.4)
    for i in range(0, W // 20 + 1):                                                       # the ground
        box(d, i * 20, 70, 19, 7, "#2EE6A6" if i % 2 else "#B6F03C")
    box(d, 0, 77, W, 45, "#120B2E")
    write(d, 27, 37, title, fit(d, title, "consolab.ttf,arialbd.ttf", 27, 560), "#FF4F79")
    write(d, 24, 34, title, fit(d, title, "consolab.ttf,arialbd.ttf", 27, 560), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        out = [(x + 8, y), (x + w - 8, y), (x + w - 8, y + 4), (x + w, y + 4), (x + w, y + h), (x, y + h), (x, y + 4), (x + 8, y + 4)]
        poly(d, out, c)
        if on:
            poly(d, [(x + 11, y + 3), (x + w - 11, y + 3), (x + w - 11, y + 7), (x + w - 3, y + 7), (x + w - 3, y + h), (x + 3, y + h), (x + 3, y + 7), (x + 11, y + 7)], "#17103A")
        for i in range(3):                                                                # the grip of the cartridge
            for e in (x + 7 + i * 5, x + w - 9 - i * 5):
                box(d, e, y + 10, 2, h - 17, c if on else "#120B2E")
        for i in range(12):
            box(d, x + 14 + i * (w - 28) / 12, y + h - 3, 6, 3, "#FFE9A8")                   # the contacts
    box(d, 0, 118, W, H, st["BG"])
