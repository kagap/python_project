"""Pure colour: a different burst of light on each page, from white through yellow, orange and magenta to deep purple; no lines, no frames, huge clear letters of the flare classes; the letters down the left side are the pages."""
import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, font, tabs, write

DEEP = "#1C0433"
STOPS = [(0.0, (255, 255, 250)), (0.13, (255, 246, 170)), (0.27, (255, 200, 40)), (0.42, (255, 122, 20)), (0.57, (232, 32, 92)), (0.72, (150, 12, 132)), (0.87, (70, 8, 98)), (1.0, (28, 4, 51))]
HEAVY = "bahnschrift.ttf"
LETTERS = dict(giants="X", cycles="M", belts="C", hidden="B", regions="A")
STYLE = dict(tab_boxes=[[12, 66 + i * 92, 84, 20] for i in range(5)] + [[12, 556, 84, 24], [12, 596, 84, 24]], tab_size=10, body=[130, 130, 1110, 560], font="Bahnschrift", NAVY=DEEP, TEAL="#E8205C", ACCENT="#FFC828", INK="#FFFFFF", MUTED="#FFE9F2", BG=DEEP, CARD="#2C0A4A",
             EDGE=DEEP, nav_text="#E9CFF2", nav_active_text="#FFF6AA", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#2C0A4A", "#E8205C", "#FFF6AA"), heat_text="ink", donut_bottom=True, series=["#FFFFFF", "#FFC828", "#FF7A14", "#E8205C", "#FFF6AA", "#960C84", "#46085F", "#FFB3C9"])


def glow(im, bursts, rays=0.0, seed=1):
    """bursts = [(x, y, reach across, reach down, strength)]; the light of all bursts is added and turned into colour."""
    n = 2
    x, y = np.meshgrid(np.arange(W * n) / n, np.arange(H * n) / n)
    light = np.zeros_like(x)
    rng = np.random.default_rng(seed)
    for bx, by, rx, ry, k in bursts:
        u, v = (x - bx) / rx, (y - by) / ry
        q = np.hypot(u, v)
        if rays:
            a = np.arctan2(v, u)
            q = q * (1 + rays * sum(rng.uniform(0.3, 1) * np.sin(m * a + rng.uniform(0, 6.28)) for m in (3, 5, 8, 13)) / 2.5 * np.clip(q, 0, 1))
        light = np.maximum(light, 0) + k * np.exp(-1.25 * q * q)
    t = np.clip(1 - light, 0, 1)
    t = np.clip(t - (x < 110) * 0 + 0.9 * np.clip((150 - x) / 150, 0, 1) ** 1.5, 0, 1)                    # the left side stays dark for the letters
    t = np.clip(t + rng.normal(0, 0.0025, t.shape), 0, 1)                                                   # a grain against bands
    at = [s for s, _ in STOPS]
    rgb = np.stack([np.interp(t, at, [c[i] for _, c in STOPS]) for i in range(3)], -1)
    im.paste(Image.fromarray(rgb.astype("uint8")).resize((W * S, H * S), Image.BICUBIC))


def ghost(im, x, y, text, size, alpha=40, fill=(255, 255, 255), anchor="mm"):
    lay = Image.new("L", im.size, 0)
    ImageDraw.Draw(lay).text((x * S, y * S), text, font=font(HEAVY, size), fill=alpha, anchor=anchor)
    im.paste(Image.new("RGB", im.size, fill), (0, 0), lay)


def scene(im, d, st, keys, active, title, data):
    if active == "giants":
        glow(im, [(330, 250, 430, 400, 1.12)], 0.22, 3)
        ghost(im, 860, 380, "X", 900, 34)
        write(d, 176, 412, "X flares in 32 years.", font(HEAVY, 25), DEEP)
    elif active == "cycles":
        glow(im, [(690, 830, 960, 660, 1.18)], 0.12, 8)
        ghost(im, 690, 330, "M", 820, 26)
        write(d, 150, 66, "Three waves of fire", font(HEAVY, 48), "#FFFFFF")
    elif active == "belts":
        glow(im, [(1330, 40, 560, 470, 1.05), (60, 800, 700, 300, 0.42)], 0.2, 5)
        ghost(im, 640, 380, "C", 900, 22)
        write(d, 150, 66, "Two belts that drift", font(HEAVY, 48), "#FFFFFF")
    elif active == "hidden":
        glow(im, [(760, 215, 900, 262, 1.25)], 0.0, 11)
        ghost(im, 1010, 330, "B", 860, 45, (255, 140, 60))
        write(d, 170, 66, "Drowned in light", font(HEAVY, 48), DEEP)
    elif active == "regions":
        glow(im, [(1010, 690, 480, 430, 1.08), (420, -120, 700, 260, 0.45)], 0.25, 21)
        ghost(im, 600, 390, "A", 860, 24)
        write(d, 150, 66, "A few spots do most of it", font(HEAVY, 48), "#FFFFFF")
    else:
        glow(im, [(1330, -80, 420, 330, 0.9)] if active == "details" else [(1180, 860, 560, 300, 0.8)], 0.2, 30)
        write(d, 134, 70, title, font(HEAVY, 34), "#FFFFFF")
    for k, (x, y, w, _) in zip(keys, tabs(st, len(keys))):
        if k in LETTERS:
            write(d, x + w / 2, y - 22, LETTERS[k], font(HEAVY, 46 if k == active else 36), "#FFF6AA" if k == active else "#A866BE", "mm")
