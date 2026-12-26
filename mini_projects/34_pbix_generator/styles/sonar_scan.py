"""A side-scan sonar record in copper and amber. The sea floor is a height field and the shadows are computed as a sonar makes them: everything behind a tall thing, seen from the track, stays black.
The dark track of the ship runs down the page and carries the pages as survey waypoints; every page has another wreck."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, oval, write

X0, HALF, ALT = 975, 50, 70.0                                                          # the middle of the track, half its width, height of the sonar over the floor
YS = [52, 148, 244, 340, 436, 556, 640]
PALE, AMBER, COPPER, DARK = "#FFE9B4", "#F5A62F", "#B4662A", "#120904"
OCR = "OCRAEXT.TTF,consolab.ttf"
STYLE = dict(tab_boxes=[[X0 - 49, y + 11, 98, 22] for y in YS], tab_size=10, body=[24, 100, 892, 596], font="Consolas", NAVY=DARK, TEAL=AMBER, ACCENT="#FFD36B", INK=PALE, MUTED="#E2B777", BG=DARK, CARD="#1B0E06", EDGE="#5A3214",
             nav_text="#E2B777", nav_active_text="#FFF6DC", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#24120A", "#6E3511", "#B8590F"), heat_text="ink", donut_bottom=True, series=[AMBER, PALE, COPPER, "#FFC766", "#8A4A1C", "#D98A3A", "#6B3814", "#F0D9A0"])


def smooth(rnd, n, m=1):
    """Soft random patches from -1 to 1, n cells across the page."""
    a = Image.fromarray((rnd.random((max(2, n * 9 // 16), n)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
    return (np.asarray(a, dtype="float32") / 127.5 - 1) * m


YY, XX = np.mgrid[0:H, 0:W].astype("float32")


def hull(cx, cy, length, beam, turn):
    """u = -1 .. 1 from the stern to the bow, v = distance from the keel, both for each pixel."""
    a = math.radians(turn)
    dx, dy = XX - cx, YY - cy
    return (dx * math.cos(a) + dy * math.sin(a)) / (length / 2), -dx * math.sin(a) + dy * math.cos(a)


def lay(h, part, where):
    np.maximum(h, np.where(where, part, 0), out=h)


def sailing(h, cx, cy, length, beam, turn, rnd, masts=(), tall=0, bow=2.6):
    u, v = hull(cx, cy, length, beam, turn)
    b = beam / 2 * np.clip(1 - np.abs(u) ** bow, 0, 1) ** .7
    inside = (np.abs(v) < b) & (np.abs(u) < 1)
    lay(h, 5 + 2 * smooth(rnd, 60), inside)
    lay(h, 9.0, inside & (np.mod(u * length / 2, 11) < 3.5))                            # the ribs
    lay(h, 13 + 1.5 * smooth(rnd, 90), inside & (np.abs(v) > b - 4))
    lay(h, 10, inside & (np.abs(v) < 2.4))                                              # the keelson
    lay(h, 9, (np.abs(v) < 1.6) & (u > .97) & (u < 1.18))                               # the bowsprit
    for m in masts:
        lay(h, tall, (np.hypot((u - m) * length / 2, v) < 3.4))


def steamer(h, cx, cy, length, beam, turn, rnd, cut=None, gap=0):
    for part in ((-1, 1),) if cut is None else ((-1, cut), (cut, 1)):
        k = 0 if part[0] == -1 else gap
        a = math.radians(turn)
        u, v = hull(cx + k * math.cos(a + .5), cy + k * math.sin(a + .5), length, beam, turn + k * .35)
        b = beam / 2 * np.clip(1 - np.abs(u) ** 6, 0, 1) ** .6 * np.where(u > .55, 1 - (np.clip(u, .55, 1) - .55) ** 1.5 * 2.2, 1)
        jag = .02 * np.sin(v * 1.1) + .02 * np.sin(v * .37)
        inside = (np.abs(v) < b) & (u > part[0] + (jag if k else 0)) & (u < part[1] + (jag if cut is not None and not k else 0))
        lay(h, 10 + smooth(rnd, 80, .6), inside)
        for q in (-.72, -.42, .3, .6):
            hold = inside & (np.abs(u - q) < .075) & (np.abs(v) < beam * .24)
            h[hold] = 3
        lay(h, 13.5, inside & (np.abs(v) > b - 3.2))
        lay(h, 19, inside & (np.abs(u + .06) < .15) & (np.abs(v) < beam * .36))
        lay(h, 24, inside & (np.abs(u - .05) < .035) & (np.abs(v) < beam * .30))
        lay(h, 29, inside & (np.hypot((u + .08) * length / 2, v) < beam * .13))
        for q in (-.57, .45):
            lay(h, 31, inside & (np.hypot((u - q) * length / 2, v) < 2.6))


def uboat(h, cx, cy, length, beam, turn):
    u, v = hull(cx, cy, length, beam, turn)
    b = beam / 2 * np.clip(1 - np.abs(u) ** 2.4, 0, 1) ** .8
    q = np.clip(1 - (v / np.maximum(b, .1)) ** 2, 0, 1) ** .5
    lay(h, 11 * q, (np.abs(v) < b) & (np.abs(u) < 1))
    lay(h, 13, (np.abs(v) < b * .42) & (np.abs(u) < .86))
    lay(h, 25, (np.abs(u) < .10) & (np.abs(v) < beam * .30))
    lay(h, 33, np.hypot((u - .02) * length / 2, v) < 2.6)
    lay(h, 18, (np.abs(u - .25) < .035) & (np.abs(v) < 3))
    lay(h, 7, (np.abs(u + .93) < .03) & (np.abs(v) < beam * .5))


def debris(h, cx, cy, spread, n, rnd, tall=9):
    for _ in range(n):
        x, y = rnd.normal(cx, spread), rnd.normal(cy, spread * .8)
        r = rnd.uniform(1.2, 4.2)
        lay(h, rnd.uniform(3, tall), np.hypot(XX - x, (YY - y) * rnd.uniform(.5, 1.6)) < r)


def mound(h, cx, cy, rx, ry, tall, rnd):
    q = np.clip(1 - np.hypot((XX - cx) / rx, (YY - cy) / ry), 0, 1)
    h[:] = np.maximum(h, q ** .7 * tall + (q > 0) * smooth(rnd, 200, 1.6))


def record(active, rnd):
    """The echo of every point: 0 = black shadow, 1 = the brightest steel."""
    f = smooth(rnd, 9, 2.0) + smooth(rnd, 26, .8)
    bend = smooth(rnd, 7, 26)
    patch = np.clip(smooth(rnd, 6) * 1.6 + .1, 0, 1)
    f += patch * .55 * np.sin((YY * .92 + XX * .22 + bend) / 2.3)                       # sand ripples
    shade = 1 + smooth(rnd, 5, .30) + smooth(rnd, 14, .16)                              # mud and gravel answer with another strength
    h = np.zeros((H, W), "float32")
    if active == "floor":
        steamer(h, 1118, 548, 250, 44, 82, rnd, cut=.12, gap=14)
        debris(h, 1112, 520, 34, 26, rnd)
    elif active == "storms":
        sailing(h, 745, 118, 285, 58, -17, rnd, masts=(-.42, .30), tall=33)
        debris(h, 720, 150, 60, 14, rnd, 6)
    elif active == "war":
        uboat(h, 700, 158, 400, 40, -21)
        debris(h, 800, 200, 40, 10, rnd, 5)
    elif active == "steam":
        sailing(h, 560, 560, 420, 82, 14, rnd, masts=(-.55, -.05, .45), tall=36, bow=3)
        debris(h, 560, 600, 90, 22, rnd, 6)
    elif active == "voyage":
        steamer(h, 738, 192, 330, 60, 28, rnd, cut=-.18, gap=26)
        mound(h, 664, 262, 74, 46, 15, rnd)
        debris(h, 640, 280, 46, 50, rnd, 7)
    z = f + h
    out = np.zeros_like(z)
    for side in (1, -1):
        m = z[:, X0:] if side == 1 else z[:, X0 - 1::-1]
        r = np.arange(m.shape[1], dtype="float32") + 1
        ang = (m - ALT) / r
        top = np.maximum.accumulate(ang[:, HALF - 14:], axis=1)
        dark = np.zeros_like(m, bool)
        dark[:, HALF - 13:] = ang[:, HALF - 13:] < top[:, :-1] - .0045
        rise = np.zeros_like(m)
        rise[:, 1:] = m[:, 1:] - m[:, :-1]
        echo = (.33 + .10 * np.clip(rise, -3, 0) + .15 * np.clip(rise, 0, 6) + .035 * np.clip(m - 4, 0, 14)) * (1.05 - .22 * r / 900) * (shade[:, X0:] if side == 1 else shade[:, X0 - 1::-1])
        echo = np.where(dark, .035, echo)
        out[:, X0:] = echo if side == 1 else out[:, X0:]
        if side == -1:
            out[:, :X0] = echo[:, ::-1]
    grain = rnd.gamma(5.0, 1 / 5.0, (H, W)).astype("float32")
    grain[:, 1:] = .6 * grain[:, 1:] + .4 * grain[:, :-1]
    out = out * grain * (1 + .07 * rnd.normal(0, 1, (H, 1)))
    out *= np.where(rnd.random((H, 1)) < .012, .55, 1)                                  # a lost ping now and then
    edge = HALF + 5 * np.sin(YY / 61) + 3 * np.sin(YY / 23 + 1) + rnd.normal(0, .8, (H, 1))
    d = np.abs(XX - X0)
    out = np.where(d < edge, .02 + .03 * grain, out)                                     # the water under the ship
    out += np.exp(-((d - edge - 2) / 2.6) ** 2) * .55 * grain * (d > edge - 3)            # the first echo of the floor
    return out


def quiet(active, st):
    """The places of the charts are printed with less gain, so that the read-outs stay clear."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for q in st.get("pages", {}).get(active, {}).get("free", []):
        x, y, w, h, it = q
        d.rectangle((x - 4, y - 4, x + w + 4, y + h + 4), fill=226 if it["kind"] not in ("text", "kpi") else 205)
    if active in ("details", "about"):
        d.rectangle((14, 14, 920, 704), fill=236)
    for x, y, w, h in PLATE.get(active, []):
        d.rectangle((x, y, x + w, y + h), fill=205)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(9)), dtype="float32") / 255


PLATE = dict(floor=[(12, 12, 116, 696), (1034, 262, 240, 100)], storms=[(16, 16, 520, 224)], war=[(16, 16, 440, 238)], steam=[(16, 16, 896, 84), (1034, 16, 240, 90)], voyage=[(16, 16, 440, 100), (1034, 16, 240, 90)])


def corners(d, x, y, w, h, c=AMBER, n=14, t=1.4):
    for px, sx in ((x, 1), (x + w, -1)):
        for py, sy in ((y, 1), (y + h, -1)):
            d.line((px * S, py * S, (px + sx * n) * S, py * S), fill=c, width=round(t * S))
            d.line((px * S, py * S, px * S, (py + sy * n) * S), fill=c, width=round(t * S))


def upright(im, text, size, x, y, h, fill):
    """Lettering that runs up the page."""
    f = font(OCR, size)
    b = f.getbbox(text)
    t = Image.new("RGBA", (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((4 - b[0], 4 - b[1]), text, font=f, fill=fill)
    t = t.rotate(90, expand=True)
    k = h * S / t.height
    t = t.resize((round(t.width * k), round(h * S)), Image.LANCZOS)
    im.paste(t, (round(x * S), round(y * S)), t)


def track(im, d, keys, active):
    i = keys.index(active)
    y = 0
    while y < H:
        d.line((X0 * S, y * S, X0 * S, (y + 5) * S), fill="#7A4318", width=3)
        y += 11
    for k, y in enumerate(YS[:len(keys)]):
        on = k == i
        r = 9 if on else 6
        q = [(X0 * S, (y - r) * S), ((X0 + r) * S, y * S), (X0 * S, (y + r) * S), ((X0 - r) * S, y * S)]
        d.polygon(q, fill=AMBER if on else "#0C0602", outline=AMBER if on else "#E2B777", width=5)
        if on:
            for a in (-1, 1):
                d.line(((X0 + a * 15) * S, y * S, (X0 + a * 44) * S, y * S), fill=AMBER, width=5)
            box(d, X0 - 46, y + 32, 92, 2, AMBER)


def scene(im, d, st, keys, active, title, data):
    rnd = np.random.default_rng(31 + keys.index(active) * 7)
    e = record(active, rnd)
    q = quiet(active, st)
    e = e * (1 - q) + q * (.035 + .13 * e)
    stop = np.array([0, .10, .30, .55, .80, 1.15])
    ramp = np.array([(10, 5, 2), (38, 18, 8), (126, 64, 22), (212, 126, 38), (250, 196, 98), (255, 243, 206)], dtype="float32")
    rgb = np.stack([np.interp(e, stop, ramp[:, c]) for c in range(3)], axis=-1).astype("uint8")
    im.paste(Image.fromarray(rgb).resize((W * S, H * S), Image.BICUBIC), (0, 0))
    v = Image.new("L", (1, H * S), 0)                                                    # the fine lines of the printer
    v.putdata([46 if y % 9 < 2 else 0 for y in range(H * S)])
    im.paste(Image.new("RGB", im.size, "#0A0502"), (0, 0), v.resize(im.size))
    for x, y, w, h, it in st.get("pages", {}).get(active, {}).get("free", []):
        if it["kind"] not in ("text", "kpi"):
            corners(d, x - 3, y - 3, w + 6, h + 6)
    t = lambda x, y, s, size, c=PALE, a="ls": write(d, x, y, s, font(OCR, size), c, a)
    if active == "floor":
        upright(im, "17,981 WRECKS", 150, 24, 26, 668, PALE)
        t(802, 294, "IRELAND", 22, "#8A4A1C", "ms")
        t(330, 560, "ATLANTIC", 60, "#4A2610", "ms")
        for y, c, s in ((276, "#FFF6D8", "1914 to 1918"), (300, "#FF9A1F", "1939 to 1945"), (324, "#FFD36B", "U-boats sunk later"), (348, "#B8662C", "all other years")):
            oval(d, 1050, y, 5, c)
            write(d, 1064, y, s, font("consolab.ttf", 15), PALE)
    elif active == "storms":
        t(28, 82, "WINTER", 78)
        t(28, 148, "TAKES THEM", 58, AMBER)
        t(1044, 112, "121", 118)
    elif active == "war":
        t(24, 168, "1917", 178)
    elif active == "steam":
        t(24, 76, "FROM SAIL TO STEAM", 58)
        t(1044, 76, "MARY", 88, AMBER)
    elif active == "voyage":
        t(24, 86, "THE LAST VOYAGE", 47)
        t(1044, 76, "COAL", 88, AMBER)
    else:
        t(28, 66, {"details": "THE SURVEY LOG", "about": "ABOUT THIS SCAN"}[active], 44)
    track(im, d, keys, active)
