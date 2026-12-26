"""A side-scrolling world in 8 bits: every page is another level on a grid of 256 x 144 blocks (meadow, cave, castle, ice, night). The charts stand on the ground, the numbers hang in the sky. The pages are a level map at the bottom."""
import random

from PIL import Image, ImageDraw

from pbiart_scenes import S, box, font, write

PX = 5                                                                                               # page units for one block
DARK, CREAM, GOLD, RED, SKY, LEAF = "#17122B", "#FFF6DC", "#FFC629", "#D8432E", "#6FC7EE", "#4FAE4A"
NAV = [20 + 36 * i for i in range(7)]                                                                # the middle of the seven stops, in blocks
STYLE = dict(tab_boxes=[[x * PX - 75, 690, 150, 24] for x in NAV], tab_size=12, body=[70, 104, 1140, 496], font="Consolas", NAVY=DARK, TEAL=RED, ACCENT=RED, INK=DARK, MUTED="#4B4468", BG="#FFF1C9", CARD=CREAM, EDGE="#E5D3A0",
             nav_text=CREAM, nav_active_text=GOLD, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#2A2540", "#C4472B", "#FFD84A"), heat_text="ink", donut_bottom=True, series=[RED, GOLD, "#3E7BE0", LEAF, "#A45BD6", "#FF8A3C", "#35C4B5", "#F07AAE"])

# seven rows of five bits for each letter, drawn for this report
G = {"A": "0E1111111F1111", "B": "1E11111E11111E", "C": "0E11101010110E", "D": "1E11111111111E", "E": "1F10101E10101F", "F": "1F10101E101010", "G": "0E11101713110F", "H": "1111111F111111", "I": "0E04040404040E", "J": "0702020202120C", "K": "11121418141211",
     "L": "1010101010101F", "M": "111B1515111111", "N": "11191915131311", "O": "0E11111111110E", "P": "1E11111E101010", "Q": "0E11111115120D", "R": "1E11111E141211", "S": "0F10100E01011E", "T": "1F040404040404", "U": "1111111111110E", "V": "11111111110A04", "W": "11111115151B11",
     "X": "11110A040A1111", "Y": "11110A04040404", "Z": "1F01020408101F", "0": "0E11131519110E", "1": "040C040404040E", "2": "0E11010204081F", "3": "1F02040201110E", "4": "02060A121F0202", "5": "1F101E0101110E", "6": "0608101E11110E", "7": "1F010204080808",
     "8": "0E11110E11110E", "9": "0E11110F01020C", "-": "0000001F000000", "'": "0C040800000000", "%": "18190204081303", ".": "00000000000C0C", "?": "0E110102040004", "!": "04040404040004", ":": "000C0C000C0C00", " ": "00000000000000", ",": "000000000C0408"}


def words(d, x, y, text, c, k=1, shade=None, anchor="l"):
    """Bitmap letters; k = blocks for one bit."""
    n = (len(text) * 6 - 1) * k
    x -= n // 2 if anchor == "m" else n if anchor == "r" else 0
    for q, col in ([(k if k > 1 else 1, shade)] if shade else []) + [(0, c)]:
        for i, t in enumerate(text):
            for r in range(7):
                bits = int(G[t][r * 2:r * 2 + 2], 16)
                for b in range(5):
                    if bits >> (4 - b) & 1:
                        a, z = x + (i * 6 + b) * k + q, y + r * k + q
                        d.rectangle((a, z, a + k - 1, z + k - 1), fill=col)


def art(d, x, y, rows, pal, flip=False):
    """A small picture out of letters; a dot is empty."""
    for j, r in enumerate(rows):
        for i, t in enumerate(r[::-1] if flip else r):
            if t != ".":
                d.point((x + i, y + j), fill=pal[t])


ROBOT = ["...a....", "...b....", ".bbbbbb.", ".bwkwkb.", ".bbbbbb.", "..cccc..", "bccaaccb", "b.cccc.b", "..c..c..", ".bb..bb."]
RPAL = dict(a=GOLD, b="#C9D3E6", w="#FFFFFF", k=DARK, c="#3E7BE0")
GEM = ["..aaa..", ".abbba.", "abbcbba", "abbbbba", ".abbba.", "..aba..", "...a..."]
CHEST = [".kkkkkkkk.", "kbbbbbbbbk", "kbbbyybbbk", "kkkkyykkkk", "kbbbyybbbk", "kbbbbbbbbk", "kkkkkkkkkk"]
BAT = ["k......k", "kk.kk.kk", "kkkrrkkk", ".kkkkkk.", "..k..k.."]
SNAIL = ["...sss....", "..stsss.e.", "..sstss.e.", "..sssss.gg", "gggggggggg", ".gggggggg."]


def cloud(d, x, y, c="#FFFFFF", low="#D7F0FA"):
    for a, b, w in ((4, 0, 8), (2, 2, 16), (0, 4, 22), (0, 6, 22)):
        d.rectangle((x + a, y + b, x + a + w, y + b + 1), fill=c)
    d.rectangle((x + 2, y + 8, x + 20, y + 8), fill=low)


def bands(d, colours, y0=0, y1=124):
    n = len(colours)
    for i, c in enumerate(colours):
        a, b = y0 + (y1 - y0) * i // n, y0 + (y1 - y0) * (i + 1) // n
        d.rectangle((0, a, 256, b), fill=c)
        if i:                                                                                        # a dithered edge
            for x in range(0, 256, 2):
                d.point((x, a - 1), fill=c)
                d.point((x + 1, a), fill=colours[i - 1])


def ground(d, y, top, light, body, line, seed=1):
    rnd = random.Random(seed)
    d.rectangle((0, y, 256, 124), fill=body)
    for j, yy in enumerate(range(y + 3, 124, 6)):
        d.line((0, yy, 256, yy), fill=line)
        for x in range(-6 + (j % 2) * 6, 256, 12):
            d.line((x, yy, x, yy + 6), fill=line)
    d.rectangle((0, y, 256, y + 2), fill=top)
    d.line((0, y, 256, y), fill=light)
    for x in range(0, 256, 3):
        if rnd.random() < .6:
            d.point((x, y + 3), fill=top)


def hill(d, x, y, r, c, dot):
    for j in range(r):
        w = int((r * r - (r - j) ** 2) ** .5 * 1.25)
        d.line((x - w, y - r + j, x + w, y - r + j), fill=c)
    for a, b in ((-r // 3, r // 2), (r // 4, r // 3), (0, r * 3 // 4)):
        d.rectangle((x + a, y - r + b, x + a + 1, y - r + b + 3), fill=dot)


def meadow(d):
    bands(d, [SKY, "#8AD2F1", "#A6DEF5", "#C4EAF8", "#DFF4FA"], 0, 108)
    for x, y in ((104, 8), (150, 40), (10, 92)):
        cloud(d, x, y)
    hill(d, 24, 108, 26, "#8FCF7E", "#7ABF6B")
    hill(d, 112, 108, 32, "#9BD78A", "#84C674")
    hill(d, 176, 108, 22, "#8FCF7E", "#7ABF6B")
    ground(d, 108, LEAF, "#8BE07A", "#B5713A", "#8E5329")
    words(d, 9, 8, "VIDEO", RED, 3, "#7E1F18")
    words(d, 9, 32, "GAMES", GOLD, 3, "#A8661B")
    for i, (t, n, c) in enumerate((("WITH A PAGE", "38575", RED), ("STEAM ONLY", "96826", GOLD), ("NEITHER", "7777", "#FFFFFF"))):
        y = 60 + i * 10
        d.rectangle((9, y, 15, y + 6), fill=DARK)
        d.rectangle((10, y + 1, 14, y + 5), fill=c)
        words(d, 20, y, t, DARK)
        words(d, 122, y, n, DARK, anchor="r")
    for i, y in ((6, 1980), (16, 1990), (26, 2000), (36, 2010), (46, 2020)):
        words(d, round((LEFT + 13 + (i - .5) * STEP) / PX), 114, str(y), CREAM, shade="#6B3A1B", anchor="m")


LEFT, STEP = 20, (1240 - 26) / 52                                                                    # the years 1975 to 2026 on the first page


def cave(d):
    rnd = random.Random(4)
    bands(d, ["#1D1638", "#241B45", "#2B2152", "#33285F"], 0, 108)
    for x in range(0, 256, 8):
        h = rnd.choice([3, 5, 8, 11, 4])
        for j in range(h):
            w = max(0, 4 - j * 4 // h)
            d.line((x + 4 - w, j, x + 3 + w, j), fill="#0F0B20")
    for _ in range(26):
        x, y = rnd.randrange(256), rnd.randrange(20, 104)
        d.rectangle((x, y, x + 5, y + 2), fill="#2A2050")
        d.line((x, y, x + 5, y), fill="#3E3170")
    ground(d, 108, "#5B4A8A", "#8A76C4", "#1A1430", "#2A2148", 3)
    words(d, 10, 16, "SHOOT 'EM UPS FALL", "#3FD6E8", 1, "#0F0B20")
    words(d, 10, 28, "ROLE-PLAYING RISES", GOLD, 1, "#0F0B20")
    for x, y in ((236, 20), (224, 27), (244, 33)):
        art(d, x, y, BAT, dict(k="#0B0818", r=RED))


def castle(d):
    d.rectangle((0, 0, 256, 124), fill="#3A3552")
    for j, y in enumerate(range(0, 124, 6)):
        d.line((0, y, 256, y), fill="#2C2842")
        for x in range((j % 2) * 7, 256, 14):
            d.line((x, y, x, y + 6), fill="#2C2842")
    for x in range(0, 256, 16):                                                                       # the top of the wall against a red sky
        d.rectangle((x, 0, x + 7, 3), fill="#B23A2A")
    words(d, 128, 7, "THE LIFE OF THE MACHINES", GOLD, 1, "#1A1628", "m")
    for x in (12, 238):
        d.rectangle((x + 2, 10, x + 4, 15), fill="#7A4A22")
        d.rectangle((x + 1, 6, x + 5, 10), fill="#FF8A3C")
        d.rectangle((x + 2, 4, x + 4, 9), fill=GOLD)
    d.rectangle((3, 17, 252, 122), fill="#12101F")
    d.rectangle((4, 18, 251, 121), fill=PIT)


PIT = "#1C182C"


def ice(d):
    bands(d, ["#F7A98F", "#FBC3A0", "#FDDAB8", "#FFEBD0"], 0, 108)
    for x, h in ((20, 40), (74, 58), (140, 46), (204, 62), (250, 38)):
        for j in range(h):
            w = j * 5 // 6
            d.line((x - w, 108 - h + j, x + w, 108 - h + j), fill="#FFFFFF" if j < h // 3 - (j % 2) else "#C9B6DA")
    ground(d, 108, "#FFFFFF", "#FFFFFF", "#6FB6E0", "#4F97C6", 5)
    d.rectangle((0, 108, 256, 113), fill="#FFFFFF")
    words(d, 10, 7, "JAPAN LEADS", RED, 2, "#FFF6DC")
    words(d, 10, 25, "SINCE 1985", DARK, 2, "#FFF6DC")


def night(d):
    rnd = random.Random(8)
    bands(d, ["#0E1138", "#151A4C", "#1E2460", "#2B3075"], 0, 108)
    for _ in range(110):
        x, y, c = rnd.randrange(256), rnd.randrange(80), rnd.choice(["#FFFFFF", "#8E9BE8", GOLD])
        if y > 42 or x > 214:
            d.point((x, y), fill=c)
    d.ellipse((222, 6, 244, 28), fill="#FFF1B8")
    d.ellipse((216, 3, 236, 23), fill="#0E1138")
    for x in range(0, 256, 13):                                                                       # a far town
        h = rnd.randrange(12, 34)
        d.rectangle((x, 108 - h, x + 11, 108), fill="#1A1F55")
        for a in range(x + 2, x + 10, 3):
            for b in range(110 - h, 106, 4):
                if rnd.random() < .3:
                    d.point((a, b), fill="#6D74C4")
    ground(d, 108, "#4B53A8", "#8E9BE8", "#141842", "#232A66", 6)
    words(d, 10, 8, "THE LONGEST", CREAM, 2, "#070922")
    words(d, 10, 25, "SERIES", GOLD, 2, "#070922")


def library(d, title):
    bands(d, ["#8AD2F1", "#A6DEF5", "#C4EAF8"], 0, 114)
    ground(d, 114, LEAF, "#8BE07A", "#B5713A", "#8E5329")
    cloud(d, 200, 3), cloud(d, 226, 9)
    words(d, 13, 7, title, RED, 1, "#FFF6DC")
    d.rectangle((10, 17, 245, 121), fill=DARK)
    d.rectangle((11, 18, 244, 120), fill="#B5713A")
    d.rectangle((13, 20, 242, 118), fill=CREAM)


ICON = dict(flood="#4FAE4A", genres="#5B4A8A", machines="#7A7596", countries="#6FB6E0", series="#2B3075", details="#B5713A", about="#D8432E")


def strip(d, keys, active):
    d.rectangle((0, 124, 256, 144), fill=DARK)
    d.line((0, 124, 256, 124), fill="#4B4468")
    for x in range(NAV[0], NAV[-1], 3):
        d.point((x, 131), fill="#FFF6DC")
    for i, k in enumerate(keys):
        x, on = NAV[i], k == active
        d.rectangle((x - 6, 126, x + 6, 136), fill=GOLD if on else "#8E88A8")
        d.rectangle((x - 5, 127, x + 5, 135), fill=ICON.get(k, RED))
        words(d, x - 2, 128, "?!"[i - 5] if i > 4 else str(i + 1), "#FFFFFF")
        if on:
            art(d, x + 9, 126, ROBOT, RPAL)


def scene(im, d, st, keys, active, title, data):
    small = Image.new("RGB", (256, 144), DARK)
    p = ImageDraw.Draw(small)
    if active == "flood":
        meadow(p)
        for i in range(5):                                                                           # a floating bridge with a snail and gems
            p.rectangle((136 + i * 9, 74, 143 + i * 9, 80), fill="#8E5329")
            p.rectangle((136 + i * 9, 74, 142 + i * 9, 79), fill="#C77B3B")
            p.line((137 + i * 9, 75, 141 + i * 9, 75), fill="#F0B273")
        art(p, 139, 68, SNAIL, dict(s="#A45BD6", t="#E3C2F5", g="#F2C38B", e=DARK))
        for i in range(3):
            art(p, 154 + i * 10, 62, GEM, dict(a=DARK, b="#35C4B5", c="#FFFFFF"))
    elif active == "genres":
        cave(p)
    elif active == "machines":
        castle(p)
    elif active == "countries":
        ice(p)
    elif active == "series":
        night(p)
    else:
        library(p, "DETAILS" if active == "details" else "ABOUT")
        art(p, 128, 7, CHEST, dict(k=DARK, b="#8E5329", y=GOLD))
        for i in range(3):
            art(p, 146 + i * 11, 7, GEM, dict(a=DARK, b="#35C4B5", c="#FFFFFF"))
    strip(p, keys, active)
    im.paste(small.resize((256 * PX * S, 144 * PX * S), Image.NEAREST), (0, 0))
    if active == "countries":
        for x, t, c in ((724, "Japan", "#F0705A"), (820, "United States", "#5B9BF0"), (984, "United Kingdom", "#B58AE0"), (1156, "France", "#3DBBA8")):
            box(d, x, 122, 15, 15, DARK)
            box(d, x + 2.5, 124.5, 10, 10, c)
            write(d, x + 22, 130, t, font("consolab.ttf", 15), DARK)
