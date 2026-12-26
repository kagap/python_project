"""The page is flooded: brown water that turns blue, higher on every page; a white staff gauge at the left edge carries the pages, each at its own water level; giant numbers stand half in the water."""
import math

from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, tabs, write

SAND, INK, MUD, DEEP = "#F1E7D6", "#2B2119", "#7A4526", "#0C3A52"
LEVEL = dict(record=648, march=504, season=360, wild=252, dams=144, details=84, about=40)
SLAB, TEXT = "ROCKB.TTF,georgiab.ttf", "ROCK.TTF,georgia.ttf"
STYLE = dict(tab_boxes=[[8, y - 14, 98, 28] for y in LEVEL.values()], tab_size=11, body=[190, 128, 1050, 560], font="Trebuchet MS", NAVY=DEEP, TEAL="#2F7F9A", ACCENT=MUD, INK=INK, MUTED="#6A5A4B", BG=SAND, CARD="#FBF6EC", EDGE=SAND,
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FBF6EC", "#B4DAE3", "#4FA3BA"), heat_text="ink", donut_bottom=True, series=["#5A3218", "#C27A3A", "#58A6BC", "#0F4F70", "#8FC1CE", "#D9B48A", "#2F7F9A", "#7A4526"])


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def wave(x, y, k=0):
    return y + 5 * math.sin(x / 47 + k) + 3 * math.sin(x / 19 + 2 * k)


def water(im, y, top="#4E9DB3", bottom="#06314A", alpha=0.82):
    """Lay the water over the finished picture, so that everything below the level shines through."""
    mask, tint = Image.new("L", im.size, 0), Image.new("RGB", (1, im.size[1]))
    a, b = rgb(top), rgb(bottom)
    for j in range(im.size[1]):
        t = min(1, max(0, (j / S - y) / (H - y + 1))) ** 0.7
        tint.putpixel((0, j), tuple(round(p + (q - p) * t) for p, q in zip(a, b)))
    edge = [(x * S, wave(x, y) * S) for x in range(0, W + 9, 8)]
    ImageDraw.Draw(mask).polygon(edge + [(W * S, H * S), (0, H * S)], fill=round(255 * alpha))
    im.paste(tint.resize(im.size), (0, 0), mask)
    d = ImageDraw.Draw(im)
    d.line(edge, fill="#FFFFFF", width=3 * S)
    for i, (dy, c) in enumerate(((13, "#8CC4D2"), (27, "#74B4C5"))):                   # two broken ripples under the surface
        for x0 in range(170 + 90 * i, W, 260):
            if y + dy < H - 6:
                d.line([(x * S, wave(x, y + dy, i + 1) * S) for x in range(x0, x0 + 120, 8)], fill=c, width=2 * S)


def giant(d, x, y, text, size, width, colour=MUD, anchor="lm"):
    f = fit(d, text, SLAB, size, width)
    l, t, r, b = d.textbbox((0, 0), text, font=f, anchor=anchor)
    d.text((x * S, y * S - (t + b) / 2), text, font=f, fill=colour, anchor=anchor)          # the middle of the letters is the water line


def staff(d, st, keys, active):
    y0 = LEVEL[active]
    box(d, 0, 0, 150, H, "#FFFFFF")
    box(d, 112, y0, 38, H - y0, "#58A6BC")
    for i, y in enumerate(range(0, H, 12)):
        w = 30 if i % 6 == 0 else 18 if i % 3 == 0 else 10
        box(d, 150 - w, y, w, 4 if i % 6 == 0 else 2, INK)
    box(d, 148, 0, 4, H, INK)
    x, y, w, h = tabs(st, len(keys))[keys.index(active)]
    d.polygon([(0, y * S), ((x + w) * S, y * S), (172 * S, (y + h / 2) * S), ((x + w) * S, (y + h) * S), (0, (y + h) * S)], fill=MUD)


def scene(im, d, st, keys, active, title, data):
    y = LEVEL[active]
    box(d, 0, 0, W, H, SAND)
    if active == "record":
        for i, t in enumerate(("624 river", "gauges,", "one worst", "day each")):
            write(d, 186, 62 + 46 * i, t, font(SLAB, 42), INK if i < 2 else MUD)
        giant(d, 184, y, "2,310,000", 150, 700)
    elif active == "march":
        write(d, 186, 62, "One month,", font(SLAB, 46), INK)
        write(d, 186, 114, "28 records", font(SLAB, 46), MUD)
        giant(d, 180, y, "1913", 230, 400)
    elif active == "season":
        write(d, 186, 58, "When do rivers", font(SLAB, 36), INK)
        write(d, 186, 100, "run highest?", font(SLAB, 36), MUD)
        giant(d, 180, y, "May", 230, 340)
    elif active == "wild":
        write(d, 186, 62, "Small on most days,", font(SLAB, 46), INK)
        write(d, 186, 114, "monstrous once", font(SLAB, 46), MUD)
        giant(d, 1244, y, "416×", 220, 460, anchor="rm")
    elif active == "dams":
        giant(d, 180, y - 12, "-67%", 170, 400)
        write(d, 600, 46, "A dam took the floods", font(SLAB, 38), INK)
        write(d, 600, 92, "out of the Colorado River", font(SLAB, 38), MUD)
    water(im, y if active not in ("details", "about") else 100)
    if active == "season":
        q = st["pages"][active]["free"][0]
        box(d, q[0] - 10, q[1] - 8, q[2] + 20, q[3] + 14, "#FBF6EC")
    if active in ("details", "about"):
        x, yy, w, h = st["body"]
        write(d, 190, 54, "Every yearly peak" if active == "details" else "How to read the gauge", font(SLAB, 38), INK)
        box(d, x - 16, yy - 10, w + 32, h + 22, "#FBF6EC")
    staff(d, st, keys, active)
