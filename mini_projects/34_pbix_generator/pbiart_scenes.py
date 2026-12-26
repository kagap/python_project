"""Draw the page backgrounds of the scene styles (one picture a page, with the tab of the open page lit). pbigen.py calls draw() itself; the only extra package is Pillow.

A scene style keeps its colours and the place of its tabs in STYLES (pbigen.py): tabs = dict(x, y, w, h, dx, dy) on the 1280 x 720 grid. The labels of the tabs are real text boxes laid over the picture."""
import importlib
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3                                     # drawn at three times the grid and scaled down, so that the edges are smooth
W, H = 1280, 720
FONTS = Path("C:/Windows/Fonts")


def font(names, size):
    for n in names.split(","):
        if (FONTS / n).exists():
            return ImageFont.truetype(str(FONTS / n), round(size * S))
    return ImageFont.load_default(round(size * S))


def fit(d, text, names, size, width):
    """The largest font up to `size` that keeps the text inside `width`."""
    while size > 8 and d.textlength(text, font=font(names, size)) > width * S:
        size -= 0.5
    return font(names, size)


def box(d, x, y, w, h, fill, r=0, outline=None, line=1):
    d.rounded_rectangle((x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), radius=r * S, fill=fill, outline=outline, width=round(line * S))


def oval(d, cx, cy, r, fill):
    d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=fill)


def write(d, x, y, text, fnt, fill, anchor="lm"):
    d.text((x * S, y * S), text, font=fnt, fill=fill, anchor=anchor)


def gradient(im, x, y, w, h, top, bottom):
    a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (top, bottom))
    strip = Image.new("RGB", (1, h * S))
    for j in range(h * S):
        t = j / (h * S - 1)
        strip.putpixel((0, j), tuple(round(p + (q - p) * t) for p, q in zip(a, b)))
    im.paste(strip.resize((w * S, h * S)), (x * S, y * S))


def tabs(st, n):
    if st.get("tab_boxes"):
        return [tuple(q) for q in st["tab_boxes"][:n]]
    t = st["tabs"]
    return [(t["x"] + i * t["dx"], t["y"] + i * t["dy"], t["w"], t["h"]) for i in range(n)]


def marquee(im, d, st, keys, active, title, data):
    """A cinema front: a white light box with black letters, a frame of glowing bulbs, and the pages as tickets."""
    gradient(im, 0, 0, W, 96, "#3A0A10", "#1C070B")
    for x in range(0, W, 26):                                     # curtain folds
        d.line((x * S, 0, x * S, 96 * S), fill="#2A070C", width=5 * S)
    bw = 650
    box(d, 12, 8, bw, 80, "#8E1B22", 8)
    glow = Image.new("RGB", im.size, "#000000")
    gd = ImageDraw.Draw(glow)
    n = 34
    pts = [(24 + i * (bw - 24) / (n - 1), y) for y in (15.5, 80.5) for i in range(n)] + [(x, y) for x in (19.5, bw + 4.5) for y in (28, 41, 54.5, 68)]
    for x, y in pts:
        oval(gd, x, y, 6, "#6E4A10")
    im.paste(Image.blend(im, Image.composite(Image.new("RGB", im.size, "#FFC94D"), im, glow.filter(ImageFilter.GaussianBlur(4 * S)).convert("L")), 0.9))
    d = ImageDraw.Draw(im)
    for x, y in pts:
        oval(d, x, y, 2.8, "#FFE9A8")
    box(d, 28, 24, bw - 32, 48, "#FFF8E7", 2)
    for y in (39.5, 56):
        d.line((28 * S, y * S, (bw - 4) * S, y * S), fill="#E9DDC2", width=S)
    write(d, 12 + bw / 2, 48.5, title.upper(), fit(d, title.upper(), "ROCKB.TTF,georgiab.ttf", 24, bw - 60), "#1A0B0D", "mm")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        box(d, x, y, w, h, "#FFC94D" if k == active else "#F3E3C8", 3)
        for j in range(5):                                        # the torn edges of a ticket
            for xx in (x, x + w):
                oval(d, xx, y + 4 + j * (h - 8) / 4, 2.2, "#26090D")


def dossier(im, d, st, keys, active, title, data):
    """A case file: a dark desk, a manila folder whose tabs are the pages, a typed label with redacted lines and a red stamp."""
    gradient(im, 0, 0, W, 100, "#3B3029", "#2A221D")
    rnd = random.Random(4)
    for _ in range(60):                                           # wood grain of the desk
        y = rnd.random() * 96
        d.line((0, y * S, W * S, (y + rnd.uniform(-3, 3)) * S), fill="#33291F", width=S)
    for (x, y, w, h), k in list(zip(tabs(st, len(keys)), keys)):
        on = k == active
        col = st["BG"] if on else "#A58A52"
        d.polygon([(p * S, q * S) for p, q in ((x - 8, y + h + 1), (x + 4, y), (x + w - 4, y), (x + w + 8, y + h + 1))], fill=col)
    box(d, 0, st["tabs"]["y"] + st["tabs"]["h"], W, H, st["BG"])
    box(d, 16, 9, 790, 44, "#FBF7EA", 1)
    d.line((16 * S, 13 * S, 806 * S, 13 * S), fill="#C8553D", width=2 * S)
    write(d, 30, 32, title, fit(d, title, "courbd.ttf,consolab.ttf", 21, 760), "#1D1A16")
    x = 826
    for w in (70, 34, 96, 52):                                    # redacted lines
        box(d, x, 14, w, 11, "#0D0B0A", 1)
        x += w + 8
    x = 826
    for w in (44, 110, 28, 66):
        box(d, x, 33, w, 11, "#0D0B0A", 1)
        x += w + 8
    st_im = Image.new("RGBA", (150 * S, 46 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st_im)
    sd.rounded_rectangle((3 * S, 3 * S, 147 * S, 43 * S), 5 * S, outline="#E2473C", width=3 * S)
    sd.text((75 * S, 23 * S), "LEAKED", font=font("STENCIL.TTF,impact.ttf", 27), fill="#E2473C", anchor="mm")
    st_im = st_im.rotate(7, expand=True, resample=Image.BICUBIC)
    im.paste(st_im, (1112 * S, 0), st_im)


PIECES = "\u265A\u265B\u265C\u265D\u265E\u265F\u265A"


def gambit(im, d, st, keys, active, title, data):
    """A chessboard: the first file of the board on the left holds the pages (a piece on every square), a strip of two ranks runs along the top."""
    dark, light = "#7A4A1E", "#E8CFA3"
    side = st["scene_left"]
    q = 28
    for i in range(math.ceil((W - side) / q)):
        for j in range(2):
            box(d, side + i * q, j * q, q, q, dark if (i + j) % 2 else light)
    box(d, side, 2 * q, W - side, 4, "#17161A")
    f = font("seguisym.ttf,segoeui.ttf", 25)
    for i, p in ((30, "\u2656"), (31, "\u2658"), (32, "\u2657"), (33, "\u2655"), (34, "\u2654"), (35, "\u2657"), (36, "\u2658"), (37, "\u2656")):   # the back rank on the right
        x = side + i * q + q / 2 + 4
        write(d, x, q * 1.5 + 1, chr(ord(p) + 6), f, "#FFF8E8" if (i + 1) % 2 else "#201A17", "mm")
    box(d, side + 14, 7, 780, 42, "#17161A", 3)
    write(d, side + 32, 28.5, title, fit(d, title, "palab.ttf,georgiab.ttf", 23, 746), "#F8EFD9")
    t = st["tabs"]
    box(d, 0, 0, side, H, "#17161A")
    big = font("seguisym.ttf,segoeui.ttf", 38)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        sq = "#C0392B" if on else (dark if i % 2 else light)
        box(d, 0, y, side, t["dy"], sq)
        write(d, side / 2, y + 38, PIECES[i], big, "#FFF8E8" if on or i % 2 else "#2A1A10", "mm")


def heritage(im, d, st, keys, active, title, data):
    """An aqueduct at dusk: every arch is a page and the open one is lit."""
    gradient(im, 0, 0, W, 112, "#173F73", "#F2B27A")
    oval(d, 1120, 58, 24, "#FFE3B3")
    for pts, col in (([(0, 78), (160, 50), (330, 74), (520, 46), (720, 76), (900, 54), (1080, 78), (1280, 58)], "#8A6F86"), ([(0, 92), (220, 70), (460, 92), (700, 72), (980, 94), (1280, 76)], "#6B5573")):
        d.polygon([(0, 112 * S)] + [(x * S, y * S) for x, y in pts] + [(W * S, 112 * S)], fill=col)
    write(d, 18, 28, title, fit(d, title, "BASKVILL.TTF,georgia.ttf", 28, 900), "#FFFFFF")
    stone, edge = "#D9BE94", "#B8956A"
    y0 = st["tabs"]["y"]
    n = len(keys)
    step = W / n
    box(d, 0, y0 - 14, W, 112 - y0 + 14, stone)
    box(d, 0, y0 - 14, W, 4, "#EBD7B4")
    box(d, 0, y0 - 10, W, 1.4, edge)
    for i in range(int(W / 22) + 1):                              # the small top arches
        x = i * 22 + 4
        d.pieslice((x * S, (y0 - 8) * S, (x + 14) * S, (y0 + 6) * S), 180, 360, fill="#8A6F56")
    for i, k in enumerate(keys):
        x, w = i * step + 7, step - 14
        col = "#FFF3D6" if k == active else "#2B4C74"
        rx, top = w / 2, y0 + 1
        d.pieslice((x * S, top * S, (x + w) * S, (top + 44) * S), 180, 360, fill=col)
        box(d, x, top + 22, w, 112 - top - 22, col)
        d.arc((x * S, top * S, (x + w) * S, (top + 44) * S), 180, 360, fill=edge, width=2 * S)
    box(d, 0, 110, W, 2.5, "#9C7A50")
    box(d, 0, 112.5, W, H, st["BG"])


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g"}


def digits(d, x, y, text, h, on, off):
    """Seven-segment digits, the unlit segments faintly visible."""
    w, t = h * 0.52, h * 0.11
    for ch in text:
        if ch == ".":
            box(d, x - t * 0.6, y + h - t, t, t, on)
            x += t * 1.1
            continue
        segs = {"a": (x + t, y, w - 2 * t, t), "g": (x + t, y + h / 2 - t / 2, w - 2 * t, t), "d": (x + t, y + h - t, w - 2 * t, t), "f": (x, y + t * 0.6, t, h / 2 - t), "b": (x + w - t, y + t * 0.6, t, h / 2 - t),
                "e": (x, y + h / 2 + t * 0.4, t, h / 2 - t), "c": (x + w - t, y + h / 2 + t * 0.4, t, h / 2 - t)}
        for s, (a, b, p, q) in segs.items():
            box(d, a, b, p, q, on if s in SEG.get(ch, "") else off, 0.6)
        x += w + h * 0.16


def station(im, d, st, keys, active, title, data):
    """A petrol station: a price totem on the left with lit digits (the prices come from the data) and the pages under them, and the edge of the canopy along the top."""
    side = st["scene_left"]
    box(d, 0, 0, W, H, st["BG"])
    box(d, side, 0, W - side, 46, "#F47B20")
    box(d, side, 46, W - side, 6, "#FFFFFF")
    box(d, side, 52, W - side, 4, "#0B4F6C")
    write(d, side + 18, 23.5, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 25, 1000), "#FFFFFF")
    box(d, 0, 0, side, H, "#0B2E3F")
    box(d, 8, 8, side - 16, 40, "#F47B20", 5)
    d.polygon([(p * S, q * S) for p, q in ((36, 15), (46, 30), (44, 38), (36, 42), (28, 38), (26, 30))], fill="#FFFFFF")      # a drop
    write(d, 58, 28.5, "EUR / litre", font("bahnschrift.ttf,arialbd.ttf", 15), "#FFFFFF")
    y = 56
    for label, value in data or []:
        box(d, 8, y, side - 16, 46, "#050B0F", 4)
        write(d, 16, y + 23, label, font("bahnschrift.ttf,arialbd.ttf", 13), "#D7E3EA")
        digits(d, side - 86, y + 9, value, 28, "#FFB31A", "#1C1609")
        y += 51
    write(d, side / 2, y + 7, st.get("board_note", ""), font("segoeui.ttf", 8.5), "#9DB4C0", "mm")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        box(d, x, y, w, h, "#F47B20" if k == active else "#143F54", 5)


def departures(im, d, st, keys, active, title, data):
    """An airport: the title on a split-flap board, the pages as yellow gate signs under it."""
    box(d, 0, 0, W, 60, "#14181C")
    box(d, 0, 60, W, 46, "#2A3138")
    text = title.upper()
    n = len(text)
    cw = min(26, (W - 32) / n)
    x = 16
    f = font("bahnschrift.ttf,arialbd.ttf", min(27, cw * 1.12))
    for ch in text:
        box(d, x + 0.8, 9, cw - 1.6, 42, "#262C32", 2)
        box(d, x + 0.8, 9, cw - 1.6, 20.5, "#30373E", 2)
        write(d, x + cw / 2, 30.5, ch, f, "#FFD21F" if ch.isdigit() else "#F4F6F7", "mm")
        d.line(((x + 0.8) * S, 30 * S, (x + cw - 0.8) * S, 30 * S), fill="#0C0F12", width=round(1.2 * S))
        x += cw
    while x < W - 16 - cw * 0.5:                                  # empty flaps to the end of the board
        box(d, x + 0.8, 9, cw - 1.6, 42, "#1E2328", 2)
        d.line(((x + 0.8) * S, 30 * S, (x + cw - 0.8) * S, 30 * S), fill="#0C0F12", width=round(1.2 * S))
        x += cw
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        box(d, x, y, w, h, "#FFD21F" if on else "#3A434B", 4)
        box(d, x + 5, y + 5, 26, h - 10, "#14181C" if on else "#FFD21F", 3)
        write(d, x + 18, y + h / 2 + 0.5, f"A{i + 1}", font("bahnschrift.ttf,arialbd.ttf", 14), "#FFD21F" if on else "#14181C", "mm")
    box(d, 0, 106, W, H, st["BG"])


def poly(d, pts, fill):
    d.polygon([(a * S, b * S) for a, b in pts], fill=fill)


def kennel(im, d, st, keys, active, title, data):
    """A park: the title on a wooden sign, the pages as bones on the lawn and paw prints between them."""
    gradient(im, 0, 0, W, 66, "#BFE3EE", "#E9F5EC")
    for x, r in ((700, 46), (770, 34), (900, 52), (985, 36), (1100, 50), (1190, 40), (1262, 46)):      # bushes
        oval(d, x, 74, r, "#7FB36B")
    for x, r in ((735, 34), (845, 38), (945, 34), (1045, 38), (1150, 36), (1230, 30)):
        oval(d, x, 76, r, "#5E9A52")
    box(d, 0, 62, W, 50, "#3F7D3B")
    rnd = random.Random(3)
    for _ in range(420):                                          # blades of grass
        x = rnd.uniform(0, W)
        d.line((x * S, 64 * S, (x + rnd.uniform(-2, 2)) * S, (62 - rnd.uniform(1, 6)) * S), fill="#3F7D3B", width=2 * S)
    box(d, 60, 44, 10, 26, "#7A5230")
    box(d, 590, 44, 10, 26, "#7A5230")
    box(d, 16, 8, 640, 42, "#A8743F", 6)
    for y in (18, 31, 41):
        d.line((22 * S, y * S, 650 * S, y * S), fill="#9A6836", width=S)
    write(d, 34, 29.5, title, fit(d, title, "georgiab.ttf", 23, 606), "#FFF6E2")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        col = "#F6B93B" if k == active else "#FFF6E2"
        for xx in (x + 7, x + w - 7):
            for yy in (y + 8, y + h - 8):
                oval(d, xx, yy, 10, col)
        box(d, x + 6, y + 5, w - 12, h - 10, col, 3)
    box(d, 0, 112, W, H, st["BG"])


def flock(im, d, st, keys, active, title, data):
    """The sky over an airfield: an aeroplane, a V of birds and the pages as clouds."""
    gradient(im, 0, 0, W, 116, "#2F7FC1", "#BFE0F2")
    oval(d, 1232, 6, 40, "#FFE08A")
    write(d, 20, 28, title, fit(d, title, "GILB____.TTF,bahnschrift.ttf,arialbd.ttf", 27, 780), "#FFFFFF")
    for i in range(-4, 5):                                        # the flock
        x, y = 1040 - abs(i) * 17, 30 + i * 5.5
        for a in (-1, 1):
            d.line(((x) * S, y * S, (x - 4) * S, (y + a * 5) * S), fill="#12324C", width=round(1.8 * S))
    px, py = 876, 30                                              # the aeroplane
    poly(d, ((px + 74, py), (px + 64, py - 5), (px, py - 5), (px - 14, py - 16), (px - 20, py - 16), (px - 14, py), (px, py + 5), (px + 64, py + 5)), "#FFFFFF")
    poly(d, ((px + 40, py + 1), (px + 18, py + 22), (px + 9, py + 22), (px + 20, py + 1)), "#D9E6EF")
    poly(d, ((px + 38, py - 5), (px + 22, py - 19), (px + 14, py - 19), (px + 20, py - 5)), "#D9E6EF")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        col = "#FF8A3D" if k == active else "#FFFFFF"
        for cx, cy, r in ((0.16, 0.62, 13), (0.34, 0.36, 17), (0.58, 0.32, 19), (0.8, 0.5, 15)):
            oval(d, x + w * cx, y + h * cy, r, col)
        box(d, x, y + h * 0.42, w, h * 0.58, col, h * 0.29)
    box(d, 0, 116, W, H, st["BG"])


def briefing(im, d, st, keys, active, title, data):
    """A staff map: contour lines and a grid in the margins, the pages as typed strips pinned to the left edge."""
    side = st["scene_left"]
    box(d, 0, 0, W, H, st["BG"])
    paper = Image.new("RGB", im.size, "#CFC9AE")
    pd_ = ImageDraw.Draw(paper)
    for cx, cy, n, sq in ((60, 640, 15, 0.8), (150, 90, 12, 0.6), (900, -20, 12, 0.35), (1230, 40, 10, 0.5)):   # hills as contour lines
        for i in range(1, n):
            r = i * 15
            pts = []
            for a in range(0, 361, 6):
                t = math.radians(a)
                q = r * (1 + 0.10 * math.sin(3 * t + i * 0.25) + 0.07 * math.sin(5 * t + 1))
                pts.append(((cx + q * math.cos(t)) * S, (cy + q * sq * math.sin(t)) * S))
            pd_.line(pts, fill="#A89F78" if i % 4 else "#8C825B", width=round((1 if i % 4 else 1.7) * S))
    for x in range(0, W, 64):
        pd_.line((x * S, 0, x * S, H * S), fill="#B9C2B4", width=S)
    for y in range(0, H, 64):
        pd_.line((0, y * S, W * S, y * S), fill="#B9C2B4", width=S)
    im.paste(paper.crop((0, 0, W * S, 58 * S)), (0, 0))
    im.paste(paper.crop((0, 0, side * S, H * S)), (0, 0))
    d = ImageDraw.Draw(im)
    box(d, side - 1.5, 58, 1.5, H, "#4B4A3A")
    box(d, 0, 57, W, 1.5, "#4B4A3A")
    box(d, side, 9, 700, 40, "#F4F1E3", 1, "#4B4A3A", 1)
    write(d, side + 14, 30, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 22, 670), "#2B2A20")
    oval(d, 74, 34, 17, "#F4F1E3")                                # a compass
    poly(d, ((74, 19), (79, 34), (69, 34)), "#8E2F23")
    poly(d, ((74, 49), (79, 34), (69, 34)), "#4B4A3A")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        box(d, x + 2, y + 2, w, h, "#8C825B", 1)
        box(d, x, y, w, h, "#4B4A3A" if on else "#F4F1E3", 1)
        oval(d, x + 9, y + h / 2, 3.6, "#C0392B" if on else "#8C825B")


def brigade(im, d, st, keys, active, title, data):
    """A fire engine seen from the side: a ladder with a cat on it, a chequered line and the pages as lockers."""
    box(d, 0, 0, W, 116, "#C8202B")
    box(d, 0, 0, W, 8, "#A3161F")
    write(d, 22, 32, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 27, 800), "#FFFFFF")
    for y in (26, 42):                                            # the ladder on the roof
        d.line((850 * S, y * S, W * S, y * S), fill="#E8ECEF", width=3 * S)
    for x in range(860, W, 20):
        d.line((x * S, 26 * S, x * S, 42 * S), fill="#E8ECEF", width=2 * S)
    c = "#1B1D22"                                                 # the cat
    d.ellipse((1020 * S, 10 * S, 1050 * S, 27 * S), fill=c)
    oval(d, 1053, 11, 7.5, c)
    poly(d, ((1047, 7), (1048, -1), (1053, 4)), c)
    poly(d, ((1054, 4), (1059, -1), (1060, 8)), c)
    d.arc((1002 * S, 0, 1026 * S, 24 * S), 60, 200, fill=c, width=3 * S)
    oval(d, 1052, 10.5, 1.2, "#FFD21F")
    oval(d, 1057, 10.5, 1.2, "#FFD21F")
    for i in range(W // 14 + 1):                                  # the chequered line
        for j in range(2):
            box(d, i * 14, 52 + j * 7, 14, 7, "#FFD21F" if (i + j) % 2 else "#1F4E9E")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        box(d, x, y, w, h, "#FFD21F" if on else "#DDE2E6", 3)
        if not on:
            for j in range(1, 6):
                d.line(((x + 3) * S, (y + j * h / 6) * S, (x + w - 3) * S, (y + j * h / 6) * S), fill="#C7CED4", width=S)
        box(d, x + w / 2 - 12, y + h - 5, 24, 2.4, "#6B747C", 1)
    box(d, 0, 112, W, 4, "#1B1D22")
    box(d, 0, 116, W, H, st["BG"])


def summit(im, d, st, keys, active, title, data):
    """The Himalaya before sunrise: snow peaks under stars and the pages as prayer flags on a string."""
    gradient(im, 0, 0, W, 118, "#0B1530", "#3C4F86")
    rnd = random.Random(8)
    for _ in range(90):
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 50), rnd.uniform(0.4, 1.1), "#DCE6FF")
    back = [(0, 84), (110, 52), (190, 74), (300, 40), (420, 78), (560, 48), (680, 72), (760, 44), (860, 22), (930, 46), (1010, 8), (1090, 50), (1160, 34), (1280, 70)]
    poly(d, [(0, 118)] + back + [(W, 118)], "#5B6FA8")
    for x, y, a, b in ((860, 22, 26, 22), (1010, 8, 34, 30), (1160, 34, 22, 14), (300, 40, 26, 18), (560, 48, 24, 14)):       # snow
        poly(d, ((x, y), (x + a, y + b), (x + a * 0.45, y + b * 0.8), (x + 3, y + b * 1.15), (x - a * 0.5, y + b * 0.75), (x - a, y + b)), "#F2F6FF")
    poly(d, [(0, 118), (0, 104), (160, 86), (330, 108), (520, 90), (700, 110), (900, 88), (1090, 108), (1280, 90), (W, 118)], "#1B2A52")
    write(d, 20, 28, title, fit(d, title, "GILB____.TTF,bahnschrift.ttf,arialbd.ttf", 27, 780), "#FFFFFF")
    t = tabs(st, len(keys))
    y0 = st["tabs"]["y"]
    line = [(x, y0 - 3 + 3.5 * math.sin(math.pi * x / 1280)) for x in range(0, W + 1, 16)]
    d.line([(a * S, b * S) for a, b in line], fill="#E8E2D0", width=round(1.6 * S))
    flags = ["#2F6FD0", "#F4F6FA", "#D8342B", "#2E9E5B", "#F2C230"]
    for i, ((x, y, w, h), k) in enumerate(zip(t, keys)):
        col = "#FF9F43" if k == active else flags[i % 5]
        poly(d, ((x, y), (x + w, y), (x + w, y + h), (x + w * 0.75, y + h - 4), (x + w / 2, y + h), (x + w / 4, y + h - 4), (x, y + h)), col)
    box(d, 0, 118, W, H, st["BG"])


def boulevard(im, d, st, keys, active, title, data):
    """A Paris boulevard: zinc roofs and the tower behind a row of trees whose crowns are the pages."""
    gradient(im, 0, 0, W, 118, "#F3D9C0", "#FBF1E2")
    x = 640
    rnd = random.Random(11)
    while x < W:                                                  # houses with grey roofs
        w = rnd.choice((58, 72, 86))
        h = rnd.uniform(34, 48)
        top = 84 - h
        box(d, x, top + 12, w - 2, H, "#E9DCC3")
        poly(d, ((x, top + 12), (x + 6, top), (x + w - 8, top), (x + w - 2, top + 12)), "#7C8A97")
        for cx in range(int(x) + 8, int(x + w) - 10, 13):
            box(d, cx, top + 18, 5, 9, "#B7A98B")
            box(d, cx, top + 4, 4, 5, "#D7DEE4")
        box(d, x + w * 0.7, top - 6, 5, 7, "#B5563C")
        x += w
    c = "#6E6A66"                                                 # the tower
    poly(d, ((1016, 0), (1019, 0), (1024, 40), (1040, 84), (1030, 84), (1017.5, 56), (1005, 84), (995, 84), (1011, 40)), c)
    box(d, 1006, 38, 23, 3, c)
    write(d, 20, 28, title, fit(d, title, "GARABD.TTF,georgiab.ttf", 30, 600), "#2C3A2B")
    box(d, 0, 108, W, 10, "#CBBFA6")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        box(d, x + w / 2 - 4, y + h - 4, 8, 114 - y - h, "#6B4A2F")
        a, b = ("#D9772B", "#C5631C") if on else ("#4E8A4A", "#3F7640")
        for cx, cy, r in ((0.12, 0.6, 14), (0.3, 0.36, 15), (0.52, 0.3, 17), (0.74, 0.38, 15), (0.9, 0.6, 13)):
            oval(d, x + w * cx, y + h * cy, r, b if cx in (0.12, 0.9) else a)
        box(d, x, y + h * 0.36, w, h * 0.64, a, h * 0.3)
    box(d, 0, 118, W, H, st["BG"])


def lineage(im, d, st, keys, active, title, data):
    """A family tree: a branch with leaves runs over old paper and the pages hang on it as wooden name plates."""
    gradient(im, 0, 0, W, 118, "#EBDCBC", "#F6ECD8")
    rnd = random.Random(4)
    curve = [(x, 50 + 9 * math.sin(x / 150) - 6 * math.sin(x / 61)) for x in range(0, W + 1, 10)]
    for a, b in zip(curve, curve[1:]):
        d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill="#6B4A2C", width=round((8 - 4 * a[0] / W) * S))
    for x, y in curve[86::2]:
        for side in (-1, 1):
            ln, an = rnd.uniform(12, 24), rnd.uniform(0.5, 1.1)
            ex, ey = x + ln * math.cos(an), y + side * ln * math.sin(an)
            d.line([(x * S, y * S), (ex * S, ey * S)], fill="#6B4A2C", width=round(1.2 * S))
            nx, ny = -math.sin(an) * side * 4.5, math.cos(an) * 4.5
            mx, my = (x + ex) / 2 + 5, (y + ey) / 2
            poly(d, ((x + 5, y + side * 3), (mx + nx, my + ny), (ex + 6, ey), (mx - nx, my - ny)), rnd.choice(["#6F8F45", "#8CA658", "#587A3A", "#C48A3A", "#A9582F"]))
    write(d, 22, 24, title, fit(d, title, "georgiab.ttf,arialbd.ttf", 26, 900), "#4A3422")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        for px in (x + 22, x + w - 22):
            d.line([(px * S, 52 * S), (px * S, y * S)], fill="#8A7048", width=round(1.2 * S))
        on = k == active
        box(d, x + 2, y + 3, w, h, "#CDB98F", 6)
        box(d, x, y, w, h, "#7A4E2B" if on else "#E2C592", 6, "#5A3A20" if on else "#B4915A", 1.2)
        for j in (9, h - 9):
            d.line([((x + 10) * S, (y + j) * S), ((x + w - 10) * S, (y + j) * S)], fill="#8C5D37" if on else "#D6B57D", width=S)
    box(d, 0, 118, W, H, st["BG"])


def scrapyard(im, d, st, keys, active, title, data):
    """A scrapyard at dusk: piles of crushed cars, a crane with a magnet and the pages as yellow British number plates."""
    gradient(im, 0, 0, W, 118, "#4B545C", "#B98A63")
    rnd = random.Random(21)
    cols = ["#8E3B2F", "#2F5D7C", "#C99A2E", "#5B6B5A", "#8C9298", "#5A3E57", "#A65A2A", "#3E4A52"]
    x = 700
    while x < W + 20:
        for lv in range(rnd.randint(2, 5)):
            w, y, col = rnd.uniform(62, 76), 104 - lv * 14, rnd.choice(cols)
            ox = x + rnd.uniform(-5, 5)
            poly(d, ((ox, y), (ox + 2, y - 7), (ox + 14, y - 9), (ox + 20, y - 13), (ox + w - 22, y - 13), (ox + w - 12, y - 8), (ox + w, y - 6), (ox + w - 1, y)), col)
            poly(d, ((ox + 21, y - 9), (ox + 24, y - 12), (ox + w - 26, y - 12), (ox + w - 20, y - 9)), "#C5CDD1")
        x += 80
    d.line([(1010 * S, 0), (1010 * S, 22 * S)], fill="#23272B", width=2 * S)
    box(d, 990, 20, 40, 8, "#23272B", 3)
    box(d, 0, 100, W, 18, "#3A332D")
    write(d, 22, 34, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 27, 660), "#FFFFFF")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        box(d, x + 1, y + 3, w, h, "#1B1814", 5)
        box(d, x, y, w, h, "#FFD400" if on else "#D9D3C0", 5, "#15171A", 1.6 if on else 1)
        box(d, x + 3, y + 3, 9, h - 6, "#1D4FA0" if on else "#7C8894", 2)
    box(d, 0, 118, W, H, st["BG"])


def barbell(im, d, st, keys, active, title, data):
    """A gym at night: a loaded bar across the page, every coloured plate a page; the open one is chalk yellow."""
    gradient(im, 0, 0, W, 118, "#101114", "#24272E")
    for x in range(0, W, 64):
        d.line([(x * S, 0), ((x - 30) * S, 118 * S)], fill="#1D2026", width=S)
    rnd = random.Random(2)
    for _ in range(140):                                         # chalk dust
        oval(d, rnd.gauss(1130, 90), rnd.gauss(34, 16), rnd.uniform(0.4, 1.6), "#4A4D55")
    write(d, 24, 30, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 28, 1100), "#FFFFFF")
    ts = tabs(st, len(keys))
    mid = ts[0][1] + ts[0][3] / 2
    box(d, 0, mid - 5, W, 10, "#8D929B", 0)
    box(d, 0, mid - 4, W, 3, "#D5D8DD", 0)
    plates = ["#C62A2D", "#2467B0", "#F0C02C", "#2C8B57", "#ECECE8", "#3C4048", "#8D2F63"]
    for i, ((x, y, w, h), k) in enumerate(zip(ts, keys)):
        on = k == active
        col = "#FFC629" if on else plates[i % 7]
        box(d, x, y - (4 if on else 0), w, h + (8 if on else 0), col, 9, "#FFFFFF" if on else "#0E0F12", 2 if on else 1.4)
        box(d, x - 6, mid - 9, 6, 18, "#B9BDC5", 2)
    box(d, ts[-1][0] + ts[-1][2] + 2, mid - 13, 14, 26, "#B9BDC5", 3)
    box(d, 0, 118, W, H, st["BG"])


def beacon(im, d, st, keys, active, title, data):
    """A coast at night: a striped lighthouse on a rock; its beam runs over the sea to the tab of the open page."""
    gradient(im, 0, 0, W, 118, "#0A1730", "#24508A")
    rnd = random.Random(5)
    for _ in range(110):
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 60), rnd.uniform(0.4, 1.1), "#C9D6EA")
    ts = tabs(st, len(keys))
    ax, ay, aw, ah = ts[keys.index(active)]
    poly(d, ((66, 26), (ax, ay + 2), (ax, ay + ah - 2)), "#2C4A7A")
    poly(d, ((66, 26), (ax, ay + 10), (ax, ay + ah - 10)), "#4F6080")
    for j, (y, c) in enumerate(((98, "#123A66"), (105, "#0F3158"), (112, "#0F2140"))):                        # the sea
        poly(d, [(0, 120)] + [(x, y + 2.4 * math.sin(x / 17 + j)) for x in range(0, W + 1, 8)] + [(W, 120)], c)
    poly(d, ((18, 120), (30, 104), (48, 97), (86, 97), (108, 106), (124, 120)), "#0A1222")
    for i in range(5):
        a, b = 52 + i * 0.0, 98 - i * 12
        poly(d, ((53 + 1.5 * (4 - i) * -1, b), (79 + 1.5 * (4 - i), b), (79 + 1.5 * (3 - i), b - 12), (53 - 1.5 * (3 - i), b - 12)), "#E4572E" if i % 2 == 0 else "#F3EFE6")
    box(d, 52, 34, 28, 4, "#0A1222")
    box(d, 57, 20, 18, 14, "#F4C95D", 2)
    poly(d, ((54, 20), (78, 20), (66, 10)), "#E4572E")
    write(d, 150, 34, title, fit(d, title, "georgiab.ttf,arialbd.ttf", 27, 1080), "#FFFFFF")
    for (x, y, w, h), k in zip(ts, keys):
        box(d, x, y, w, h, "#F4C95D" if k == active else "#1D3C6B", 18, "#F9E2A2" if k == active else "#3E659C", 1.2)
    box(d, 0, 118, W, H, st["BG"])


def highrise(im, d, st, keys, active, title, data):
    """A city at dusk: every page is a tower, the open one has all its lights on."""
    gradient(im, 0, 0, W, 118, "#2B2550", "#F0915E")
    oval(d, 1130, 64, 26, "#FFD9A0")
    rnd = random.Random(12)
    x = 0
    while x < W:
        w = rnd.uniform(18, 44)
        box(d, x, rnd.uniform(56, 96), w, 70, "#6B4C74")
        x += w + 1
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        top = y - (6 if on else 0)
        col = "#FFE3A3" if on else "#2A2647"
        box(d, x + w / 2 - 1.5, top - 9, 3, 10, col)
        box(d, x + 18, top - 1, w - 36, 9, col)
        box(d, x, top + 6, w, 120 - top, col, 1)
        for a in range(9):
            lit = on or rnd.random() < 0.55
            box(d, x + 10 + a * (w - 20) / 9 + 2, top + 11, 9, 6, "#D98A2B" if on else "#F6CF7A" if lit else "#403A66", 1)
    write(d, 22, 27, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 27, 1040), "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])


def tidal(im, d, st, keys, active, title, data):
    """The great wave with a small volcano behind it; the pages float on the crest."""
    gradient(im, 0, 0, W, 118, "#F3E3C3", "#DDE6DF")
    poly(d, ((960, 76), (1036, 22), (1050, 26), (1062, 21), (1150, 76)), "#7B8FA6")
    poly(d, ((1012, 39), (1036, 22), (1050, 26), (1062, 21), (1086, 37), (1066, 34), (1050, 40), (1034, 34)), "#C2412F")
    for cx, cy, r in ((1050, 14, 8), (1062, 8, 10), (1080, 6, 9), (1098, 9, 7)):
        oval(d, cx, cy, r, "#A99F95")
    for j, (y, a, c) in enumerate(((60, 7, "#7FB2CF"), (72, 6, "#2F7DB3"), (92, 5, "#12355B"))):
        f = lambda x: y + a * math.sin(x / 58 + j * 1.7) + 3 * math.sin(x / 23 + j)
        poly(d, [(0, 120)] + [(x, f(x)) for x in range(0, W + 1, 6)] + [(W, 120)], c)
        for x in range(0, W, 9):                                  # foam
            oval(d, x, f(x), 2.2 + 1.3 * math.sin(x * 1.3 + j), "#FFFFFF")
    write(d, 22, 30, title, fit(d, title, "georgiab.ttf,arialbd.ttf", 27, 900), "#12355B")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        box(d, x, y, w, h, "#D1495B" if on else "#F7FBFB", 18, "#FFFFFF" if on else "#12355B", 1.6)
    box(d, 0, 118, W, H, st["BG"])


def bolide(im, d, st, keys, active, title, data):
    """A night sky: every page is a fireball with a tail, the open one burns."""
    gradient(im, 0, 0, W, 118, "#050814", "#1B2450")
    rnd = random.Random(31)
    for _ in range(260):
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 116), rnd.uniform(0.3, 1.2), rnd.choice(["#FFFFFF", "#BFCBEE", "#FFE6C0"]))
    for x, y, n in ((1010, 8, 150), (1180, 26, 90)):                                                    # two shooting stars
        poly(d, ((x, y + 26), (x + n, y - 1), (x + n, y + 1)), "#5B6694")
        oval(d, x, y + 26, 2.2, "#FFF3D6")
    poly(d, [(0, 120)] + [(x, 113 - 5 * math.sin(x / 90) - 3 * math.sin(x / 37)) for x in range(0, W + 1, 10)] + [(W, 120)], "#04060F")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        for g, c in enumerate(("#5A2E14", "#A04D16", "#E67A22") if on else ("#1B2550", "#24306A")):
            poly(d, ((x + 18, y + 2 + g * 4), (x - 30 + g * 9, y + h / 2 - 9), (x + 18, y + h - 2 - g * 4)), c)
        box(d, x, y, w, h, "#FF9A3C" if on else "#24306A", h / 2, "#FFE0A8" if on else "#4A5AA0", 1.6 if on else 1)
    write(d, 24, 30, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 28, 940), "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])


def clapper(im, d, st, keys, active, title, data):
    """A film clapper: the striped arm over a black slate and the pages in the boxes of the slate."""
    box(d, 0, 0, W, 118, "#17181B")
    box(d, 0, 0, W, 17, "#F2F2EE")
    for x in range(-20, W, 74):
        poly(d, ((x, 0), (x + 37, 0), (x + 20, 17), (x - 17, 17)), "#17181B")
    box(d, 0, 17, W, 2, "#5B5C60")
    write(d, 24, 43, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 27, 940), "#F2F2EE")
    for i, (a, b) in enumerate((("SCENE", str(keys.index(active) + 1)), ("TAKE", "1"))):
        write(d, 1080 + i * 90, 36, a, font("bahnschrift.ttf", 9), "#A7A8AC")
        write(d, 1080 + i * 90, 53, b, font("bahnschrift.ttf,arialbd.ttf", 20), "#F2F2EE")
    d.line([(1066 * S, 26 * S), (1066 * S, 64 * S)], fill="#5B5C60", width=S)
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        box(d, x, y, w, h, "#F2F2EE" if on else "#24262A", 3, "#F2F2EE" if on else "#77797E", 1.2)
        if on:
            box(d, x, y + h - 4, w, 4, "#C8102E")
    box(d, 0, 118, W, H, st["BG"])


def crossing(im, d, st, keys, active, title, data):
    """A crossing seen from above: the pages are its white stripes, people walk between them."""
    box(d, 0, 0, W, 118, "#3A3D43")
    rnd = random.Random(9)
    for _ in range(900):
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 118), rnd.uniform(0.3, 0.8), rnd.choice(["#45484F", "#33363B", "#50535A"]))
    d.line([(0, 4 * S), (W * S, 4 * S)], fill="#F6AE2D", width=round(1.6 * S))
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        box(d, x, y, w, h, "#0C7C59" if on else "#F0F0EC", 2)
        if not on:
            for _ in range(16):
                oval(d, x + rnd.uniform(3, w - 3), y + rnd.uniform(3, h - 3), rnd.uniform(0.4, 1), "#D5D6D2")
    for _ in range(34):                                            # people from above: shoulders and a head
        x, y = rnd.uniform(700, W - 20), rnd.uniform(14, 50)
        c = rnd.choice(["#F26419", "#2F6690", "#F6AE2D", "#C44536", "#94C595", "#E8E6DF", "#86629C"])
        d.ellipse(((x - 6) * S, (y - 3) * S, (x + 6) * S, (y + 3) * S), fill=c)
        oval(d, x, y, 2.5, rnd.choice(["#3B2A20", "#6B4A32", "#1E1A18", "#C9A46B"]))
    write(d, 22, 33, title, fit(d, title, "bahnschrift.ttf,arialbd.ttf", 27, 660), "#FFFFFF")
    box(d, 0, 118, W, H, st["BG"])


def bookcase(im, d, st, keys, active, title, data):
    """A library shelf: thin books on both sides and seven thick ones lying down, the pages; the open one is pulled out."""
    gradient(im, 0, 0, W, 118, "#4A2E1D", "#6B452C")
    rnd = random.Random(14)
    cols = ["#8C2F39", "#2F6B5E", "#C98A2B", "#355C7D", "#7B5E7B", "#6E7B45", "#B0603A"]
    x = 830
    while x < W - 6:                                                # standing books behind the title
        w, h = rnd.uniform(9, 20), rnd.uniform(30, 43)
        box(d, x, 50 - h, w, h, rnd.choice(cols), 1)
        box(d, x, 50 - h * 0.8, w, 2.4, "#E9CF9A")
        x += w + 0.8
    box(d, 0, 50, W, 6, "#2A180E")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        top = y + 14 - (7 if on else 0)
        col = "#F3DFAF" if on else cols[i % 7]
        box(d, x, top, w, 40, col, 4)
        for a in (9, 14, w - 16, w - 11):
            box(d, x + a, top, 2, 40, "#B8862E" if on else "#E9CF9A")
    box(d, 0, 112, W, 6, "#2A180E")
    write(d, 22, 26, title, fit(d, title, "georgiab.ttf,arialbd.ttf", 27, 780), "#FFF3DA")
    box(d, 0, 118, W, H, st["BG"])


def paw(d, x, y, r, col):
    oval(d, x, y + r * 0.35, r * 0.62, col)
    for a, b in ((-0.75, -0.25), (-0.28, -0.75), (0.28, -0.75), (0.75, -0.25)):
        oval(d, x + a * r, y + b * r, r * 0.27, col)


def shelter(im, d, st, keys, active, title, data):
    """An animal shelter: paw prints cross a green wall and every page is a name tag on a collar."""
    gradient(im, 0, 0, W, 118, "#D6E8DF", "#B9D6CB")
    for i in range(13):
        paw(d, 760 + i * 40, 26 + (11 if i % 2 else -3), 9, "#9CC4B6")
    for bx, c in ((1196, "#E07A3F"), (1120, "#2C7A73")):                                                  # a cat and a dog look over the edge
        oval(d, bx, 48, 21, c)
    poly(d, ((1177, 40), (1180, 16), (1194, 30)), "#E07A3F")
    poly(d, ((1215, 40), (1212, 16), (1198, 30)), "#E07A3F")
    d.ellipse((1096 * S, 30 * S, 1108 * S, 62 * S), fill="#1D5B55")
    d.ellipse((1132 * S, 30 * S, 1144 * S, 62 * S), fill="#1D5B55")
    for bx in (1196, 1120):
        for e in (-7, 7):
            oval(d, bx + e, 45, 2.6, "#1B2422")
        oval(d, bx, 53, 2.8, "#1B2422")
    ts = tabs(st, len(keys))
    box(d, 0, 74, W, 9, "#8A4B2A")
    for (x, y, w, h), k in zip(ts, keys):
        on = k == active
        box(d, x, y, w, h, "#E07A3F" if on else "#FFFFFF", 20, "#23504C", 1.6)
        oval(d, x + 14, y + h / 2, 3, "#23504C")
        paw(d, x + w - 18, y + h / 2, 6, "#FFD9C2" if on else "#CADAD3")
    write(d, 22, 34, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 720), "#23504C")
    box(d, 0, 118, W, H, st["BG"])


def menuboard(im, d, st, keys, active, title, data):
    """A chalk menu board with a checked cloth under it; the pages are the courses."""
    box(d, 0, 0, W, 118, "#1F2A26")
    rnd = random.Random(3)
    for _ in range(420):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 104)
        d.line([(x * S, y * S), ((x + rnd.uniform(4, 22)) * S, (y + rnd.uniform(-2, 2)) * S)], fill="#26342F", width=S)
    for i in range(0, W, 12):
        for j in range(2):
            if (i // 12 + j) % 2:
                box(d, i, 109 + j * 5, 12, 5, "#C8453B")
            else:
                box(d, i, 109 + j * 5, 12, 5, "#F4F2EA")
    for cx in (1130, 1215):                                          # plates with cutlery, in chalk
        d.ellipse(((cx - 24) * S, 8 * S, (cx + 24) * S, 56 * S), outline="#DAD7CB", width=round(1.6 * S))
        d.ellipse(((cx - 15) * S, 17 * S, (cx + 15) * S, 47 * S), outline="#8FA398", width=S)
    for a in (-3, 0, 3):
        d.line([((1172 + a) * S, 12 * S), ((1172 + a) * S, 26 * S)], fill="#DAD7CB", width=S)
    d.line([(1172 * S, 26 * S), (1172 * S, 54 * S)], fill="#DAD7CB", width=round(2 * S))
    write(d, 24, 33, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 1040), "#F4F2EA")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        on = k == active
        box(d, x, y, w, h, "#8FD694" if on else "#2B3A34", 4, "#DAD7CB", 1.2)
    box(d, 0, 118, W, H, st["BG"])


SCENES = {"marquee": marquee, "dossier": dossier, "gambit": gambit, "heritage": heritage, "station": station, "departures": departures,
          "kennel": kennel, "flock": flock, "briefing": briefing, "brigade": brigade, "summit": summit, "boulevard": boulevard,
          "lineage": lineage, "scrapyard": scrapyard, "barbell": barbell,
          "beacon": beacon, "highrise": highrise, "tidal": tidal, "bolide": bolide, "clapper": clapper, "crossing": crossing, "bookcase": bookcase, "shelter": shelter, "menuboard": menuboard}


def draw(name, st, keys, title, out, data=None):
    """Write scene_<page>.jpg for every page key into the folder `out`; data = [(label, "1.74"), ...] for a scene that shows numbers."""
    Path(out).mkdir(parents=True, exist_ok=True)
    scene = SCENES.get(name) or importlib.import_module(f"styles.{name}").scene
    for k in keys:
        im = Image.new("RGB", (W * S, H * S), st["BG"])
        scene(im, ImageDraw.Draw(im), st, keys, k, title, data)
        im.resize((1920, 1080), Image.LANCZOS).save(Path(out) / f"scene_{k}.jpg", quality=91, subsampling=0, optimize=True)
