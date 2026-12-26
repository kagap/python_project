"""The wall of an old subway station: glazed tiles in running bond, name tablets of small glass tesserae laid along the letters, advertising posters in bronze frames, a yellow platform edge at the foot. The tabs are round enamel signs that hang from a black beam."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

INK, CREAM, TEAL, DEEP, OCHRE, WINE, SAGE, RUST, PLATE = "#1B2A2E", "#FBF5E6", "#14655F", "#0F4744", "#D9962B", "#8E2A3C", "#8FB3A0", "#B9552B", "#17262C"
HEAVY = "FRAHV.TTF,ariblk.ttf"
D0, STEP = 72, 78                                                          # signs: width and distance
CX = [750 + i * STEP for i in range(7)]
CY = 62
STYLE = dict(tab_boxes=[[x - 39, CY - 13, 78, 26] for x in CX], tab_size=13, body=[84, 128, 1112, 508], font="Arial", NAVY=INK, TEAL=TEAL, ACCENT=WINE, INK=INK, MUTED="#46565A", BG="#EDEFEA", CARD=CREAM, EDGE="#D8D2BF",
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FBF5E6", "#EFC572", "#DB7350"), heat_text="ink", donut_bottom=True, series=[TEAL, OCHRE, WINE, SAGE, RUST, "#4F6D7A", "#7A5C3E", "#5E7F52"])
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)


def wall(im, colour, grout, seed=1, tw=48, th=24, gloss=1.0):
    """Glazed tiles: every one a little different, a bright bevel above and a dark one below."""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:H * S, 0:W * S].astype("float32") / S
    row = (y // th).astype(int); x = x + (row % 2) * tw / 2; col = (x // tw).astype(int)
    u, v = x % tw, y % th; e = np.minimum(np.minimum(u, tw - u), np.minimum(v, th - v))
    shade = r.normal(0, 4.5, (row.max() + 1, col.max() + 1))[row, col]; warm = r.normal(0, 2.2, (row.max() + 1, col.max() + 1))[row, col]
    tilt = r.normal(0, 1, (row.max() + 1, col.max() + 1))[row, col]
    z = shade + 9 * gloss * np.clip(1 - (v - 1) / 3.2, 0, 1) - 13 * np.clip(1 - (th - 1 - v) / 3.0, 0, 1) - 6 * np.clip(1 - (tw - 1 - u) / 2.5, 0, 1)
    z += gloss * 9 * np.exp(-((v - 7 - tilt) / 2.4) ** 2) * np.clip((u - 6) / 10, 0, 1) * np.clip((tw * .62 + tilt * 5 - u) / 8, 0, 1)      # the reflection of the lamps
    z += 5 - 20 * (y / H) ** 1.6 - 8 * np.abs(x / W - .5) ** 2
    a = rgb(colour) + z[..., None] + np.stack([warm, 0 * warm, -warm], -1)
    k = np.clip((e - .75) * S, 0, 1)[..., None]
    a = rgb(grout) * (1 - k) + a * k
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype("uint8")))


def shadow(im, x, y, w, h, r=0, dy=6, blur=7, dark=130, round_=False):
    p = 30; m = Image.new("L", ((w + 2 * p) * S, (h + 2 * p) * S)); d = ImageDraw.Draw(m); q = (p * S, (p + dy) * S, (p + w) * S, (p + dy + h) * S)
    d.ellipse(q, fill=dark) if round_ else d.rounded_rectangle(q, r * S, fill=dark)
    im.paste("#0A1214", ((x - p) * S, (y - p) * S), m.filter(ImageFilter.GaussianBlur(blur * S / 2)))


def mosaic(im, x, y, w, h, plan, t=6.0, seed=1, grout="#D8D2C2", vary=11, mask=None):
    """plan(d) paints flat colours (in page units from the corner of the tablet); each field is then laid with tesserae that follow its outline."""
    r = np.random.default_rng(seed); A, B = w * S, h * S; T = t * S
    pic = Image.new("RGB", (A, B)); d = ImageDraw.Draw(pic); d.fontmode = "1"; plan(d)
    a = np.asarray(pic).astype(int); code = a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]
    edge = np.zeros((B, A), bool); edge[:, 1:] |= code[:, 1:] != code[:, :-1]; edge[1:] |= code[1:] != code[:-1]
    edge[[0, -1]] = True; edge[:, [0, -1]] = True
    far = distance_transform_edt(~edge); out = np.zeros((B, A, 3)); cell = T * .9
    for c in np.unique(code):
        here = code == c; grid, pts = {}, []
        def lay(ys, xs, gap):
            for p, q in zip(ys, xs):
                i, j = int(p // cell), int(q // cell)
                if all((p - m) ** 2 + (q - n) ** 2 >= gap for s in (-1, 0, 1) for u in (-1, 0, 1) for m, n in grid.get((i + s, j + u), ())):
                    grid.setdefault((i, j), []).append((p, q)); pts.append((p, q))
        for k in range(4):
            lay(*np.nonzero(here & (np.abs(far - (k + .5) * T) < .75)), (T * .9) ** 2 * (.999 if k == 0 else .96))
        gy, gx = np.mgrid[T / 2:B:T, T / 2:A:T]; gy, gx = gy.ravel(), gx.ravel(); ok = here[gy.astype(int), gx.astype(int)] & (far[gy.astype(int), gx.astype(int)] > 3.6 * T)
        lay(gy[ok] + r.normal(0, .7, ok.sum()), gx[ok] + r.normal(0, .7, ok.sum()), (T * .62) ** 2)
        ys, xs = np.nonzero(here & (far > 1.2))                             # thin slivers without a tile get one
        if not pts:
            pts = [(ys[len(ys) // 2], xs[len(xs) // 2])] if len(ys) else [(0, 0)]
        P = np.array(pts, float); tree = cKDTree(P); yy, xx = np.nonzero(here); q = np.c_[yy, xx]
        dist, idx = tree.query(q, k=2, workers=-1)
        two = len(P) > 1; j = idx[:, 0]; n = len(P)
        gap = dist[:, 1] - dist[:, 0] if two else np.full(len(q), 99.)
        tone = r.normal(0, vary, n) + np.where(r.random(n) < .07, 22, 0); hue = r.normal(0, vary * .45, (n, 3))
        rel = (q - P[j]) / T; light = -(rel[:, 0] + rel[:, 1] * .6) * 20   # lit from above
        colour = rgb(f"#{c:06x}") + (tone[j] + light)[:, None] + hue[j]
        k = np.clip((np.minimum(gap, (far[yy, xx] - .2) * 2) - 1.4) / 2.0, 0, 1)[:, None]
        joint = rgb(("#8F8775" if t > 5 else "#B9B09A") if min(rgb(f"#{c:06x}")) > 170 else grout)   # pale glass needs a darker joint
        out[yy, xx] = joint * (1 - k) + colour * k
    tile = Image.fromarray(np.clip(out, 0, 255).astype("uint8"))
    im.paste(tile, (x * S, y * S), mask)


def tablet(im, x, y, w, h, words, field=DEEP, letters=CREAM, trim=OCHRE, band=(TEAL, CREAM), t=6.0, seed=1, edge=24):
    """A name tablet: a border of triangles, a line and words = [text, size, middle x, base line, colour or None]."""
    shadow(im, x - 5, y - 5, w + 10, h + 10, 2, 4, 5, 110); box(ImageDraw.Draw(im), x - 5, y - 5, w + 10, h + 10, "#2B3A3D", 2)
    def plan(d):
        box(d, 0, 0, w, h, trim); b = 6; box(d, b, b, w - 2 * b, h - 2 * b, band[0]); g = edge - 2 * b
        nx, ny = round((w - 2 * b) / (g * 1.7)), round((h - 2 * b) / (g * 1.7))
        for i in range(nx):
            p, u = b + i * (w - 2 * b) / nx, (w - 2 * b) / nx
            for q, s in ((b, 1), (h - b, -1)):
                d.polygon([(p * S, q * S), ((p + u) * S, q * S), ((p + u / 2) * S, (q + s * g) * S)], fill=band[1])
        for i in range(ny):
            p, u = b + i * (h - 2 * b) / ny, (h - 2 * b) / ny
            for q, s in ((b, 1), (w - b, -1)):
                d.polygon([(q * S, p * S), (q * S, (p + u) * S), ((q + s * g) * S, (p + u / 2) * S)], fill=band[1])
        box(d, edge - 6, edge - 6, w - 2 * edge + 12, h - 2 * edge + 12, trim); box(d, edge, edge, w - 2 * edge, h - 2 * edge, field)
        for text, size, cx, base, colour in words:
            write(d, cx, base, text, fit(d, text, HEAVY, size, w - 2 * edge - 12), colour or letters, "ms")
    mosaic(im, x, y, w, h, plan, t, seed)


def poster(im, x, y, w, h, paper=CREAM, frame="#4A3A22", light="#A88A50"):
    """An advertising frame: bronze with mitred corners, paper behind glass."""
    shadow(im, x - 9, y - 9, w + 18, h + 18, 1, 7, 8, 150); d = ImageDraw.Draw(im); P = lambda *p: [(a * S, b * S) for a, b in p]; f = 9
    box(d, x - f, y - f, w + 2 * f, h + 2 * f, frame)
    d.polygon(P((x - f, y - f), (x + w + f, y - f), (x + w, y), (x, y)), fill=light); d.polygon(P((x - f, y - f), (x, y), (x, y + h), (x - f, y + h + f)), fill="#7D6438")
    d.polygon(P((x + w + f, y - f), (x + w + f, y + h + f), (x + w, y + h), (x + w, y)), fill="#5B4728")
    for k in (3, 6):
        d.rectangle(((x - k) * S, (y - k) * S, (x + w + k) * S, (y + h + k) * S), outline="#3A2D1A" if k == 3 else "#C6A868", width=2)
    r = np.random.default_rng(w); n = Image.fromarray((r.random((h // 2, w // 2)) * 255).astype("uint8")).resize((w * S, h * S), Image.BICUBIC)
    a = rgb(paper) + (np.asarray(n, float)[..., None] / 255 - .5) * 5
    yy, xx = np.mgrid[0:h * S, 0:w * S] / S; e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy * .8, h - yy)); a -= (14 * np.exp(-e / 7))[..., None]
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype("uint8")), (x * S, y * S))


def plate(im, x, y, w, h, colour=PLATE):
    """A dark enamel plate with a cream line and four screws."""
    shadow(im, x, y, w, h, 8, 4, 5, 120); d = ImageDraw.Draw(im); box(d, x, y, w, h, colour, 8); box(d, x + 3, y + 3, w - 6, h - 6, None, 6, "#E9E2CD", 1.4)
    for a, b in ((x + 9, y + 9), (x + w - 9, y + 9), (x + 9, y + h - 9), (x + w - 9, y + h - 9)):
        oval(d, a, b, 2.6, "#B9B7AC"); d.line(((a - 1.6) * S, (b - 1.2) * S, (a + 1.6) * S, (b + 1.2) * S), fill="#55585A", width=2)


def floor(im):
    d = ImageDraw.Draw(im); box(d, 0, 656, W, 14, "#24474A")
    mosaic(im, 0, 657, W, 12, lambda q: (box(q, 0, 0, W, 12, TEAL), [q.polygon([(a * S, 6 * S), ((a + 9) * S, 0), ((a + 18) * S, 6 * S), ((a + 9) * S, 12 * S)], fill=OCHRE) for a in range(0, W, 36)]), 4.2, 9)
    r = np.random.default_rng(6); n = np.asarray(Image.fromarray((r.random((12 * S, W * S // 2)) * 255).astype("uint8")).resize((W * S, 12 * S)), float)[..., None] / 255
    im.paste(Image.fromarray(np.clip(rgb("#8B8F8C") + (n - .5) * 30 - 26 * np.linspace(1, 0, 12 * S)[:, None, None], 0, 255).astype("uint8")), (0, 669 * S))
    box(d, 0, 680, W, 30, "#F4C21B"); box(d, 0, 680, W, 1.5, "#FBE07A")
    for j in range(3):
        for i in range(W // 11 + 1):
            a, b = i * 11 + 4, 687 + j * 8; oval(d, a + .7, b + 1.1, 2.7, "#B98A08"); oval(d, a, b, 2.6, "#F9D142"); oval(d, a - .7, b - .8, 1, "#FFF0A8")
    box(d, 0, 710, W, 10, "#101617"); box(d, 0, 709, W, 2, "#8A6A08")


def beam(im, keys, active):
    shadow(im, -30, 0, W + 60, 13, 0, 5, 6, 150); d = ImageDraw.Draw(im); box(d, 0, 0, W, 13, "#15191B"); box(d, 0, 2, W, 1.2, "#4A5256"); box(d, 0, 11, W, 2, "#050708")
    for a in range(14, W, 38):
        oval(d, a, 7, 1.9, "#3B4246"); oval(d, a - .4, 6.5, .8, "#7B858A")
    for cx, k in zip(CX, keys):
        on = k == active; r = D0 // 2; shadow(im, cx - r, CY - r, 2 * r, 2 * r, 0, 5, 6, 120, True); d = ImageDraw.Draw(im)
        for s in (-14, 14):
            box(d, cx + s - 1.2, 10, 2.4, 22, "#15191B")
        a, b, line = ("#17262C", "#FBF5E6", "#17262C") if on else ("#17262C", "#F7F7F1", "#17262C")
        oval(d, cx, CY, r, a); oval(d, cx, CY, r - 3, b); oval(d, cx, CY, r - (6 if on else 4.5), PLATE if on else "#F7F7F1")
        if not on:
            oval(d, cx, CY, r - 4.5, "#F7F7F1")
        for s in (-1, 1):
            oval(d, cx, CY + s * (r - 11), 1.7, "#A9ADA8")


def column(im, x, w=40):
    """A riveted steel column in many coats of green paint."""
    shadow(im, x, 0, w, 668, 0, 0, 12, 170); d = ImageDraw.Draw(im); a = np.zeros((672 * S, w * S, 3)); u = np.linspace(0, w, w * S)
    z = np.where(u < 9, 8 - u, np.where(u > w - 9, -6 - (u - w + 9) * 1.5, -20 + 18 * np.exp(-((u - w * .4) / 5) ** 2)))
    r = np.random.default_rng(2); n = np.asarray(Image.fromarray((r.random((90, 8)) * 255).astype("uint8")).resize((w * S, 672 * S), Image.BICUBIC), float) / 255
    a[:] = rgb("#2F6B4C") + (z[None] + (n - .5) * 14)[..., None]
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype("uint8")), (x * S, 0))
    for e in (9, w - 9):
        box(d, x + e - .7, 0, 1.4, 672, "#173B2A")
    for y in range(26, 660, 22):
        for e in (4.5, w - 4.5):
            oval(d, x + e + .5, y + 1, 2.9, "#17382A"); oval(d, x + e, y, 2.7, "#3F8260"); oval(d, x + e - .8, y - .9, 1, "#9CC9AE")
    box(d, x - 7, 640, w + 14, 32, "#224F39"); box(d, x - 7, 640, w + 14, 2, "#5E9C7B")


def turkey(d):
    """The bird of the holiday, 300 x 300."""
    P = lambda *p: [(a * S, b * S) for a, b in p]; cx, cy = 150, 168
    box(d, 0, 0, 300, 300, OCHRE); oval(d, 150, 150, 142, DEEP); oval(d, 150, 150, 130, "#CFE0CF")
    d.polygon(P((20, 236), (280, 236), (280, 300), (20, 300)), fill=SAGE)
    n = 9
    for i in range(n):
        a = math.radians(-172 + i * 164 / (n - 1)); g = lambda r, s: (cx + r * math.cos(a + s), cy + r * math.sin(a + s))
        for r, wide, c in ((112, .165, CREAM), (103, .15, WINE), (84, .15, OCHRE), (62, .16, "#5B2A1B")):
            d.polygon(P((cx, cy), g(r * .9, -wide), g(r, -wide * .45), g(r, wide * .45), g(r * .9, wide)), fill=c if i % 2 or c != WINE else RUST)
    for s in (-1, 1):
        d.line(P((cx + s * 14, 218), (cx + s * 18, 252)), fill=OCHRE, width=7 * S)
        d.line(P((cx + s * 18 - 15, 254), (cx + s * 18 + 15, 254)), fill=OCHRE, width=7 * S)
    d.ellipse(((cx - 46) * S, (cy - 34) * S, (cx + 46) * S, (cy + 60) * S), fill="#7A3E22")
    d.ellipse(((cx - 26) * S, (cy - 6) * S, (cx + 26) * S, (cy + 48) * S), fill="#C98A4B")
    box(d, cx - 12, 106, 24, 50, "#7FA7B5", 10); oval(d, cx, 104, 21, "#7FA7B5")
    for s in (-1, 1):
        oval(d, cx + s * 9, 100, 5.5, "#FFFFFF"); oval(d, cx + s * 9, 100, 2.6, "#101617")
    d.polygon(P((cx - 9, 109), (cx + 9, 109), (cx, 122)), fill="#F0B429"); d.polygon(P((cx + 2, 117), (cx + 13, 117), (cx + 9, 146), (cx + 3, 146)), fill="#C22F2F")


LEGEND = [("1 2 3", "#EE352E"), ("4 5 6", "#00933C"), ("7", "#B933AD"), ("A C E", "#0039A6"), ("B D F M", "#FF6319"), ("G", "#6CBE45"), ("J Z", "#996633"), ("L", "#8E9194"), ("N Q R W", "#FCCC0A"), ("Shuttle", "#4D4F53"), ("Staten Island", "#00A3E0"), ("Several colours", "#1A1A1A")]


def scene(im, d, st, keys, active, title, data):
    if active == "hours":
        wall(im, "#1F5B50", "#0E2D29", 4, gloss=1.7)
    elif active == "days":
        wall(im, "#F1E6C9", "#A89B7C", 5)
    else:
        wall(im, "#EDF0EB", "#A3AAA5", 1 + len(active))
    floor(im)
    if active == "rides":
        tablet(im, 36, 32, 650, 312, [("108", 236, 325, 208, "#F2B33D"), ("MILLION RIDES", 72, 325, 274, None)], DEEP, CREAM, OCHRE, (WINE, CREAM), 6.2, 3)
        poster(im, 36, 366, 420, 278); plate(im, 474, 362, 216, 286); poster(im, 718, 116, 524, 528, "#F6F8F5")
        d = ImageDraw.Draw(im); write(d, 734, 142, "Every station,", font("FRADM.TTF", 21), INK); write(d, 734, 166, "in the colour of its lines", font("FRADM.TTF", 21), INK)
        for i, (n, c) in enumerate(LEGEND):
            oval(d, 743, 204 + i * 23, 6.5, c); write(d, 757, 204 + i * 23, n, font("arialbd.ttf", 13.5), INK)
    elif active == "stations":
        poster(im, 38, 32, 670, 612); tablet(im, 748, 116, 494, 180, [("TIMES SQ", 118, 247, 126, None)], WINE, CREAM, OCHRE, (DEEP, "#F2B33D"), 6, 5)
        plate(im, 744, 304, 502, 58); poster(im, 750, 380, 490, 264)
    elif active == "hours":
        tablet(im, 36, 28, 654, 82, [("RUSH HOUR", 60, 327, 61, None)], "#F2B33D", WINE, CREAM, (WINE, CREAM), 4.6, 7, 16)
        poster(im, 38, 128, 1204, 262); poster(im, 38, 414, 762, 230); plate(im, 820, 408, 426, 242)
    elif active == "weekend":
        for y, h, a, b, f, c in ((34, 300, "93%", "THE L", DEEP, "#F2B33D"), (352, 292, "46%", "4 5 6", WINE, CREAM)):
            tablet(im, 38, y, 212, h, [(a, 100, 106, h // 2 + 4, c), (b, 44, 106, h // 2 + 64, CREAM)], f, CREAM, OCHRE, (SAGE, DEEP), 5.4, y, 16)
            poster(im, 268, y + 2, 304, h - 4)
        column(im, 592); poster(im, 650, 116, 592, 528)
    elif active == "days":
        m = Image.new("L", (300 * S, 300 * S)); ImageDraw.Draw(m).ellipse((8 * S, 8 * S, 292 * S, 292 * S), fill=255)
        shadow(im, 48, 34, 292, 292, 0, 5, 6, 130, True); oval(ImageDraw.Draw(im), 194, 180, 147, "#2B3A3D"); mosaic(im, 44, 30, 300, 300, turkey, 5, 8, mask=m)
        tablet(im, 372, 32, 318, 78, [("TURKEY DAY", 50, 159, 56, None)], DEEP, CREAM, OCHRE, (WINE, CREAM), 4, 6, 14)
        plate(im, 368, 120, 326, 82); poster(im, 464, 218, 778, 426); poster(im, 38, 368, 402, 276)
    else:
        tablet(im, 36, 30, 420, 76, [("DETAILS" if active == "details" else "ABOUT", 50, 210, 55, None)], DEEP, CREAM, OCHRE, (WINE, CREAM), 4.2, 6, 14)
        poster(im, 64, 124, 1152, 520, "#FCFAF3")
    beam(im, keys, active)
