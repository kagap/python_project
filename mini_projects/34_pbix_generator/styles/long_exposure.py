"""A photograph with the shutter open for an hour: the stars draw circles around a pole that lies somewhere else on every page, meteors cut across them, firs stand at the foot. The headline runs along one of the trails; the pages are points on one arc."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, oval, tabs, write

THIN, PALE, GOLD, MINT = "GOTHIC.TTF", "#EEF1FF", "#FFD66B", "#5FF0CF"
POINT = [(90 + i * 183, 664 + 14 * (1 - ((i - 3) / 3) ** 2)) for i in range(7)]
STYLE = dict(tab_boxes=[[x - 70, 685, 140, 25] for x, y in POINT], tab_size=12, body=[70, 96, 1140, 540], font="Segoe UI", NAVY="#070A18", TEAL=MINT, ACCENT=GOLD, INK=PALE, MUTED="#C3CAE6", BG="#0B1024", CARD="#111833", EDGE="#232C52",
             nav_text="#C3CAE6", nav_active_text=GOLD, radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#131B3B", "#3E3B86", "#B8566F"), heat_text="ink", donut_bottom=True, series=[GOLD, MINT, "#FF8AC2", "#8FB2FF", "#FFA45C", "#B78CFF", "#8CF08C", "#E6EAFF"])
# the pole, the turn of the trails in degrees, the colours of the sky from the top to the horizon, the seed
SKY = dict(sky=((914, 326), 26, ("#090C22", "#1A1F52", "#5A3C78"), 3), nights=((640, 2000), 9, ("#06131F", "#0C3040", "#2F6B62"), 5), duel=((640, -520), 20, ("#0A0A20", "#26204E", "#A2553F"), 8),
           speed=((-60, 336), 34, ("#050B1E", "#0D2350", "#2C5C94"), 11), midnight=((640, 690), 30, ("#0A0818", "#2B1A48", "#8E3F63"), 14), details=((1400, -100), 16, ("#070A18", "#10173A", "#2B2B58"), 17), about=((-100, -100), 16, ("#070A18", "#10173A", "#2B2B58"), 19))
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], "float32")


def screen(im, layer, k=None):
    a, b = np.asarray(im, "float32"), np.asarray(layer, "float32")
    b = b if k is None else b * k
    im.paste(Image.fromarray(np.clip(255 - (255 - a) * (255 - b) / 255, 0, 255).astype("uint8")))


def meteor(d, x0, y0, x1, y1, w, tint):
    """A straight stroke that swells towards its end; green at first, then white, then the tint."""
    n = 90; L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    for i in range(n):
        t, u = i / n, (i + 1.4) / n; r = w * (math.sin(min(t, .999) ** 1.7 * math.pi) ** .8) / 2 + .15
        g, m, e = rgb("#6CF0B0"), rgb("#FFFFFF"), rgb(tint); c = g + (m - g) * min(1, t / .55) if t < .55 else m + (e - m) * (t - .55) / .45
        c = c * min(1, .15 + t * 2.2) * min(1, (1 - t) * 9); a, b = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
        d.polygon([(q * S, v * S) for q, v in ((a[0] + nx * r, a[1] + ny * r), (b[0] + nx * r, b[1] + ny * r), (b[0] - nx * r, b[1] - ny * r), (a[0] - nx * r, a[1] - ny * r))], fill=tuple(int(q) for q in c))


def along(im, pole, r, mid, text, size, fill, track=.12, under=False):
    """Letters along a trail: r = radius of the base line, mid = angle of the middle (0 = right, 90 = down). under = the pole is above the words."""
    f = font(THIN, size); wide = [f.getlength(c) / S + size * track for c in text]; run = -sum(wide) / 2
    for c, w in zip(text, wide):
        t = (run + w / 2) / r; run += w; a = math.radians(mid) + (-t if under else t)
        if c == " ":
            continue
        q = round(size * 3 * S); g = Image.new("L", (q, q)); ImageDraw.Draw(g).text((q / 2, q / 2), c, font=f, fill=255, anchor="ms")
        g = g.rotate(-(math.degrees(a) + (-90 if under else 90)), Image.BICUBIC); x, y = (pole[0] + r * math.cos(a)) * S, (pole[1] + r * math.sin(a)) * S
        im.paste(Image.new("RGB", (q, q), fill), (round(x - q / 2), round(y - q / 2)), g)


def scene(im, d, st, keys, active, title, data):
    pole, turn, sky, seed = SKY[active]; r = np.random.default_rng(seed); num = next(iter(st["pages"].values())).get("num", {})
    y = np.linspace(0, 1, H * S)[:, None]; a, b, c = map(rgb, sky)
    col = np.where(y < .6, a + (b - a) * (y / .6), b + (c - b) * np.clip((y - .6) / .36, 0, 1) ** 1.5)[:, None, :]
    haze = np.asarray(Image.fromarray((r.random((6, 9)) * 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC), "float32")[..., None] / 255
    grain = r.random((H * S // 2, W * S // 2), "float32").repeat(2, 0).repeat(2, 1)[..., None] - .5
    im.paste(Image.fromarray(np.clip(col * (.82 + .36 * haze) + grain * 9, 0, 255).astype("uint8")))
    # the trails: every star turns by the same angle
    T = Image.new("RGB", im.size); t = ImageDraw.Draw(T); far = max(math.hypot(pole[0] - x, pole[1] - v) for x in (0, W) for v in (0, H)); near = max(0, max(-pole[0], pole[0] - W, -pole[1], pole[1] - H, 0))
    tints = [rgb(q) for q in ("#FFFFFF", "#CFDcff".upper(), "#A9C4FF", "#FFE7BF", "#FFC79A", "#FFFFFF")]; n = int(560 * (1 + near / 900)); span = 360 if near < 300 else 150
    for _ in range(n):
        R = math.sqrt(r.uniform(max(near - 20, 6) ** 2, far ** 2)); at = r.uniform(0, 360) if near < 300 else math.degrees(math.atan2(360 - pole[1], 640 - pole[0])) + r.uniform(-span / 2, span / 2)
        k = min(1, .10 + r.pareto(2.6) * .34); q = tints[r.integers(6)] * k; box_ = [(pole[0] - R) * S, (pole[1] - R) * S, (pole[0] + R) * S, (pole[1] + R) * S]
        t.arc(box_, at, at + turn, fill=tuple(int(v) for v in q), width=round((.7 + 1.5 * k) * S))
    calm = np.ones((H, W), "float32")                                      # the photograph is darker behind the charts, so that they stay readable
    rooms = [q[:4] for q in st["pages"].get(active, {}).get("free", [])] or [st["body"]]
    rooms += [(30, 34, 330, 215)] if active == "sky" else []
    for x, v, w, h in rooms:
        calm[max(0, int(v - 6)):int(v + h + 6), max(0, int(x - 6)):int(x + w + 6)] = .30 if active == "sky" and w == h else .10
    v, x = np.mgrid[0:H, 0:W].astype("float32"); rr, aa = np.hypot(x - pole[0], v - pole[1]), np.degrees(np.arctan2(v - pole[1], x - pole[0]))
    for R, size, lo, hi in dict(nights=[(1912, 58, -103, -77)], duel=[(652, 46, 93, 121), (652, 46, 59, 87)], speed=[(226, 52, -68, 68)], midnight=[(592, 40, -134, -46)]).get(active, []):          # and behind the headline
        calm[(np.abs(rr - R - size * .36) < size * .62) & (aa > lo) & (aa < hi)] = .22
    calm = np.asarray(Image.fromarray((calm * 255).astype("uint8")).filter(ImageFilter.BoxBlur(16)).resize(im.size, Image.BICUBIC), "float32")[..., None] / 255
    glow = T.resize((W, H), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(im.size, Image.BICUBIC)
    screen(im, glow, calm * .8); screen(im, T, calm); im.paste(Image.fromarray(np.clip(np.asarray(im, "float32") * (.55 + .45 * np.clip(calm * 1.3, 0, 1)), 0, 255).astype("uint8")))
    M = Image.new("RGB", im.size); m = ImageDraw.Draw(M)
    for q in dict(sky=[(520, 30, 372, 168, 5, "#FFC36B"), (1262, 330, 1206, 520, 3.4, MINT)], nights=[(1180, 10, 1010, 88, 4.5, GOLD), (90, 20, 210, 76, 3, "#FF9A7A"), (1262, 40, 1168, 142, 2.6, GOLD)], duel=[(20, 246, 330, 160, 6, MINT), (1240, 40, 1130, 72, 4, GOLD)],
                  speed=[(30, 60, 118, 130, 3, "#8FB2FF"), (20, 640, 210, 520, 5, "#FF8AC2")], midnight=[(30, 60, 196, 196, 5.5, "#FFC36B"), (1240, 120, 1100, 232, 4, MINT), (1090, 24, 1034, 66, 2.6, PALE)], details=[(1090, 10, 960, 74, 4, GOLD)], about=[(1090, 10, 960, 74, 4, GOLD)])[active]:
        meteor(m, *q)
    screen(im, M.resize((W, H), Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize(im.size, Image.BICUBIC), 1.6); screen(im, M)
    # firs at the foot
    f = np.random.default_rng(2)
    x = -20.0
    while x < W + 20:
        h = f.uniform(26, 58) * (1 + .35 * math.sin(x / 150 + seed)); w = h * f.uniform(.30, .42); base = 700; p = [(x, base - h)]
        for j in range(1, 7):
            v = base - h + h * j / 6; p += [(x + w * j / 6 * f.uniform(.85, 1.1), v), (x + w * j / 6 * .5, v - h * .03)]
        q = [(2 * x - a, b + f.uniform(-1, 1)) for a, b in p[1:]]
        d.polygon([(a * S, b * S) for a, b in p + [(x, base)] + q[::-1]], fill="#04060E"); x += f.uniform(7, 24)
    box(d, 0, 684, W, 40, "#04060E")
    if active == "sky":
        along(im, pole, 304, 219, "A YEAR OF SHOOTING STARS", 25, PALE)
        write(d, 38, 86, num["all"], font(THIN, 88), PALE); write(d, 44, 156, "meteors filmed in 2025, in all.", font(THIN, 19), PALE)
        for i, line in enumerate(("Each dot is a place in the sky they came", "from. The middle is the north pole of the", "sky. The faint dots belong to no shower.")):
            write(d, 44, 188 + i * 21, line, font(THIN, 14.5), "#D5DBF2")
    elif active == "nights":
        along(im, pole, 1912, -90, "TWO DAYS IN DECEMBER", 58, PALE)
    elif active == "duel":
        along(im, pole, 672, 107, "PERSEIDS", 46, MINT, under=True); along(im, pole, 672, 73, "GEMINIDS", 46, GOLD, under=True)
    elif active == "speed":
        along(im, pole, 226, 0, "THE WAY WE FLY", 52, PALE, .06)
    elif active == "midnight":
        along(im, pole, 592, -90, "TWO OF THREE COME AFTER MIDNIGHT", 40, PALE, .06)
    else:
        write(d, 70, 54, {"details": "Every sum behind the pictures", "about": "How the photograph was made"}[active], font(THIN, 34), PALE)
    names = {k: q["tab"] for k, q in st["pages"].items()}
    x0, y0 = POINT[0]; xs = np.linspace(0, W, 200); d.line([(x * S, (664 + 14 * (1 - ((x - 639) / 549) ** 2)) * S) for x in xs], fill="#7681AE", width=S)
    G_ = Image.new("RGB", im.size); g = ImageDraw.Draw(G_)
    for (x, v), k in zip(POINT, keys):
        if k == active:
            oval(g, x, v, 11, GOLD); meteor(g, x - 78, v - 26, x + 4, v + 1, 4, GOLD)
    screen(im, G_.resize((W, H), Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize(im.size, Image.BICUBIC))
    for (x, v), k in zip(POINT, keys):
        oval(d, x, v, 5.5 if k == active else 3.6, "#FFF6DC" if k == active else "#AEB8DC")
