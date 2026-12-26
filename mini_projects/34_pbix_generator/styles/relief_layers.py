"""A relief map glued from sheets of birch and stained plywood: every page is another terrain of contour layers with real shadows, charts lie in pockets milled into it, headlines are cut into the wood, and brass survey pins along a trail at the right are the names of the pages."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

INK, BIRCH, WALNUT, BRASS = "#2B1A10", "#F0E0BC", "#2A1911", "#D2A64B"
F, FL = "GILSANUB.TTF", "trebucbd.ttf"
PX = [1206, 1184, 1210, 1188, 1212, 1186, 1208]
STYLE = dict(tab_boxes=[[x - 46, 62 + i * 97, 92, 22] for i, x in enumerate(PX)], tab_size=10, body=[52, 128, 1062, 550], font="Trebuchet MS", NAVY=INK, TEAL="#1F6A6C", ACCENT="#B5502A", INK=INK, MUTED="#4A3324", BG=BIRCH, CARD=BIRCH, EDGE=BIRCH,
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True, heat=("#F0DFB8", "#E6BE78", "#D98F48"), heat_text="ink", donut_bottom=True,
             series=["#1F6A6C", "#B5502A", "#C98A2E", "#5E3620", "#6F9A7E", "#8E5730", "#3E7F74", "#D9A860"])

# page: stains from the lowest sheet to the top, peaks (x, y, width, height), flat places (x, y, w, h, level), pockets (x, y, w, h, colour)
SEA = ["#123E46", "#1D5A60", "#38797A", "#7FA88C"]
WOOD = ["#E6CD98", "#D4AC6C", "#BC8449", "#955C32", "#6B3F24"]
LAND = dict(
    world=dict(stain=SEA + WOOD, peaks=[(90, 60, 300, .5), (1190, 620, 260, .95), (1230, 40, 200, .6), (20, 700, 160, .5)], flat=[(30, 22, 1090, 80, .52)], pockets=[(30, 122, 1096, 572, WALNUT)]),
    section=dict(stain=["#F3E7CB", "#EAD5A6", "#DDBB7F", "#CDA05F", "#B78045", "#96602F", "#6E4122", "#4A2A18"], peaks=[(1000, 90, 330, .95), (60, 760, 280, .5), (1280, 700, 240, .7)], flat=[(30, 24, 640, 150, .13)], pockets=[(30, 226, 1096, 468, "#F7EED8")]),
    roofs=dict(stain=["#5E3620", "#7D4B2A", "#9C6436", "#B98046", "#D09D5E", "#E0BA7E", "#EDD5A4", "#FAF1DC"], peaks=[(236, 214, 250, 1.05), (1230, 660, 220, .6), (1100, 40, 160, .3)], flat=[], pockets=[(500, 28, 628, 664, BIRCH), (30, 452, 440, 240, "#F7EED8")]),
    alone=dict(stain=SEA + ["#A9C09A", "#E6CD98", "#D4AC6C", "#BC8449", "#955C32"], peaks=[(930, 160, 190, 1.05)], flat=[(30, 20, 600, 86, .06)], pockets=[(30, 124, 660, 570, WALNUT), (716, 330, 410, 364, BIRCH)]),
    climbs=dict(stain=["#2A1911", "#46291A", "#643C23", "#85522D", "#A66E3C", "#C48E53", "#DDB276", "#F0D6A2"], peaks=[(560, 330, 210, .75), (1220, 120, 240, .8), (0, 380, 170, .5), (1130, 740, 170, .5)], flat=[(30, 20, 700, 110, .06)], pockets=[(30, 150, 470, 542, BIRCH), (524, 236, 602, 456, WALNUT)]),
    details=dict(stain=SEA + WOOD, peaks=[(1000, 20, 300, .8), (1240, 640, 240, .9)], flat=[(30, 20, 500, 80, .3)], pockets=[(30, 112, 1096, 582, "#F7EED8")]),
    about=dict(stain=["#F3E7CB", "#EAD5A6", "#DDBB7F", "#CDA05F", "#B78045", "#96602F", "#6E4122"], peaks=[(900, 0, 260, .8), (1260, 420, 260, .9)], flat=[(30, 20, 500, 80, .12)], pockets=[(30, 112, 1096, 582, "#F7EED8")]))
RGB = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def big(a, w, h):
    """A small array made smooth and large."""
    return np.asarray(Image.fromarray(a.astype("float32")).resize((w, h), Image.BICUBIC))


def wood(c, seed, w=W * S, h=H * S):
    """A sheet of plywood: long wavy grain and fine pores over the colour of the stain."""
    r = np.random.default_rng(seed)
    y = np.linspace(0, 1, h)[:, None]
    warp = big(r.normal(size=(7, 5)), w, h)
    g = np.sin((y * 34 + warp * 1.5) * 2 * math.pi) * .022 + np.sin((y * 13 + warp * 1.1) * 2 * math.pi) * .02 + big(r.normal(size=(h // 3, 26)), w, h) * .02
    return Image.fromarray((RGB(c) * (1 + g[..., None])).clip(0, 255).astype("uint8"))


def shade(im, mask, dx, dy, blur, power):
    """Darken the picture under a sheet: the mask moved away from the light and made soft."""
    small = mask.resize((W, H)).filter(ImageFilter.GaussianBlur(blur))
    m = Image.new("L", (W, H), 0); m.paste(small, (dx, dy))
    im.paste(Image.new("RGB", im.size, "#140A05"), (0, 0), m.resize(im.size).point(lambda v: round(v * power)))


def terrain(im, active, seed):
    q = LAND[active]; r = np.random.default_rng(seed); st = q["stain"]
    X, Y = np.meshgrid(np.linspace(0, W, 640), np.linspace(0, H, 360))
    z = big(r.normal(size=(6, 9)), 640, 360) * .085 + big(r.normal(size=(12, 20)), 640, 360) * .025 + .16
    for x, y, s, a in q["peaks"]:
        t = np.arctan2(Y - y, X - x); s = s * (1 + .13 * np.sin(3 * t + x) + .07 * np.sin(5 * t + y))
        z += a * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * (s * .55) ** 2))
    for x, y, w, h, v in q["flat"]:
        gap = np.hypot(np.maximum(np.maximum(x - X, X - x - w), 0), np.maximum(np.maximum(y - Y, Y - y - h), 0))
        k = np.exp(-(gap / 34) ** 2); z = z * (1 - k) + v * k
    z = big(z, W * S, H * S); im.paste(wood(st[0], seed))
    for i, c in enumerate(st[1:], 1):
        lv = i / len(st); m = Image.fromarray(((z > lv) * 255).astype("uint8"))
        if not m.getbbox():
            continue
        shade(im, m, 5, 7, 7, .55); shade(im, m, 2, 2, 2, .4)
        im.paste(wood(c, seed + i), (0, 0), m)
        rim = Image.fromarray(np.uint8((np.asarray(m) > 0) & (np.asarray(m.resize((W, H)).filter(ImageFilter.MinFilter(3)).resize(m.size)) == 0)) * 255)      # the burnt edge of the laser cut
        im.paste(Image.new("RGB", im.size, "#5A3519"), (0, 0), rim.point(lambda v: v * 6 // 10))


def pocket(im, x, y, w, h, c, seed, r=16):
    m = Image.new("L", im.size, 0); box(ImageDraw.Draw(m), x, y, w, h, 255, r)
    im.paste(wood(c, seed), (0, 0), m)
    e = m.resize((W, H)); hole = Image.new("L", (W, H), 0); hole.paste(e.filter(ImageFilter.GaussianBlur(5)), (5, 7))
    dark = np.asarray(e, float) / 255 * (255 - np.asarray(hole, float)) * .8                                    # shadow of the upper and left wall inside
    im.paste(Image.new("RGB", im.size, "#140A05"), (0, 0), Image.fromarray(dark.astype("uint8")).resize(im.size))
    d = ImageDraw.Draw(im); box(d, x, y, w, h, None, r, "#5A3519", 1)


def cut(d, x, y, text, size, width, dark=True, anchor="ls", names=F):
    """Letters milled into the wood (dark) or glued on it (light)."""
    f = fit(d, text, names, size, width)
    if dark:
        write(d, x + 1.6, y + 1.6, text, f, "#FFF6DF", anchor); write(d, x, y, text, f, INK, anchor)
    else:
        for i in range(9, 0, -1):
            write(d, x + i * .5, y + i * .6, text, f, "#160C07", anchor)
        write(d, x, y, text, f, "#F6E7C4", anchor)


def plate(d, x, y, w, h):
    """A brass label with two screws."""
    box(d, x + 3, y + 4, w, h, "#1A0E08", 4)
    for j in range(round(h * S)):
        t = abs(j / (h * S) - .35); c = tuple(round(a + (b - a) * min(1, t * 1.5)) for a, b in zip((250, 224, 150), (186, 138, 52)))
        d.line((x * S, y * S + j, (x + w) * S, y * S + j), fill=c)
    box(d, x, y, w, h, None, 3, "#7A5518", 1)
    for sx in (x + 7, x + w - 7):
        oval(d, sx, y + h / 2, 3, "#8A6420"); d.line(((sx - 2) * S, (y + h / 2 - 1.5) * S, (sx + 2) * S, (y + h / 2 + 1.5) * S), fill="#3B270B", width=S)


def scene(im, d, st, keys, active, title, data):
    n = keys.index(active); terrain(im, active, 40 + n * 17)
    for i, p in enumerate(LAND[active]["pockets"]):
        pocket(im, *p, 300 + n * 5 + i)
    d = ImageDraw.Draw(im)
    if active == "world":
        cut(d, 36, 86, "104,744 MOUNTAINS IN ALL", 66, 1080)
    elif active == "section":
        cut(d, 36, 92, "SAWN THROUGH", 66, 640); cut(d, 36, 158, "FROM POLE TO POLE", 52, 640)
        plate(d, 760, 60, 340, 104)
    elif active == "roofs":
        cut(d, 236, 176, "THE ROOF", 40, 400, anchor="ms"); cut(d, 236, 214, "of every country", 24, 300, anchor="ms", names=FL)
        plate(d, 110, 244, 252, 76)
    elif active == "alone":
        cut(d, 36, 90, "STANDING ALONE", 66, 650, dark=False); plate(d, 740, 128, 360, 140)
    elif active == "climbs":
        cut(d, 36, 76, "FOURTEEN GIANTS", 58, 700, dark=False); cut(d, 36, 126, "climbed in fifteen years", 32, 700, dark=False, names=FL)
        plate(d, 760, 120, 340, 92)
    else:
        cut(d, 36, 84, "DETAILS" if active == "details" else "ABOUT", 60, 600, dark=active == "about")
    # the trail with the survey pins
    q = tabs(st, len(keys)); pts = [(x + w / 2, y - 16) for x, y, w, h in q]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 9)[1:-1]:
            oval(d, x1 + (x2 - x1) * t + 9 * math.sin(t * math.pi), y1 + (y2 - y1) * t, 2.6, "#F6E7C4"); oval(d, x1 + (x2 - x1) * t + 9 * math.sin(t * math.pi), y1 + (y2 - y1) * t, 1.7, "#8E2F16")
    for i, (x, y, w, h) in enumerate(q):
        on = keys[i] == active; cx, cy = pts[i]; R = 15 if on else 11
        if on:
            box(d, x + 3, y + 3, w, h, "#1A0E08", 4); box(d, x, y, w, h, "#A63A1C", 4, "#F6E7C4", 1)
        else:
            plate(d, x, y, w, h); box(d, x + 3, y + 3, 9, h - 6, "#E3BD68"); box(d, x + w - 12, y + 3, 9, h - 6, "#E3BD68")
        oval(d, cx + 4, cy + 5, R, "#1A0E08"); oval(d, cx, cy, R, "#8A6420"); oval(d, cx, cy, R - 1.5, "#A63A1C" if on else BRASS); oval(d, cx - R * .3, cy - R * .35, R * .32, "#FFF0C4")
