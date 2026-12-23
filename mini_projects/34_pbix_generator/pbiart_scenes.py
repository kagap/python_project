"""Draw the page backgrounds of the scene styles (one picture a page, with the tab of the open page lit). pbigen.py calls draw() itself; the only extra package is Pillow.

A scene style keeps its colours and the place of its tabs in STYLES (pbigen.py): tabs = dict(x, y, w, h, dx, dy) on the 1280 x 720 grid. The labels of the tabs are real text boxes laid over the picture."""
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


SCENES = {"marquee": marquee, "dossier": dossier, "gambit": gambit, "heritage": heritage, "station": station, "departures": departures}


def draw(name, st, keys, title, out, data=None):
    """Write scene_<page>.jpg for every page key into the folder `out`; data = [(label, "1.74"), ...] for a scene that shows numbers."""
    Path(out).mkdir(parents=True, exist_ok=True)
    for k in keys:
        im = Image.new("RGB", (W * S, H * S), st["BG"])
        SCENES[name](im, ImageDraw.Draw(im), st, keys, k, title, data)
        im.resize((1920, 1080), Image.LANCZOS).save(Path(out) / f"scene_{k}.jpg", quality=91, subsampling=0, optimize=True)
