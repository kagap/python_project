"""A street at night: a speed camera flashes at a red car; every page is a traffic light lying on its side (speed cameras)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

LAMP = ["#FF4B4B", "#FFC72C", "#3DDC84"]
STYLE = dict(tabs=dict(x=22, y=76, w=166, h=34, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#0A0F24", TEAL="#36C5F0", ACCENT="#FF4B4B", INK="#F5F7FF", MUTED="#AEB8DA", BG="#12193A", CARD="#1C2550",
             EDGE="#3A4785", nav_text="#FFFFFF", nav_active_text="#12193A", radius=10, border=1, dark=True, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#1C2550", "#B0418F", "#FF8A3D"), heat_text="ink", donut_bottom=True,
             series=["#FF4B4B", "#36C5F0", "#FFC72C", "#3DDC84", "#B388FF", "#FF8A3D", "#FF7AC6", "#9BE7FF"])


def car(d, x, y, c):
    poly(d, [(x, y - 5), (x + 4, y - 13), (x + 22, y - 15), (x + 34, y - 25), (x + 62, y - 25), (x + 78, y - 14), (x + 98, y - 11), (x + 102, y - 3), (x + 100, y), (x, y)], c)
    poly(d, [(x + 27, y - 15), (x + 36, y - 23), (x + 47, y - 23), (x + 47, y - 15)], "#BFE9FF")
    poly(d, [(x + 50, y - 15), (x + 50, y - 23), (x + 61, y - 23), (x + 72, y - 15)], "#BFE9FF")
    box(d, x + 95, y - 9, 6, 4, "#FFF3B0", 1)
    box(d, x, y - 10, 4, 4, "#FFB3B3", 1)
    for q in (x + 20, x + 80):
        oval(d, q, y, 8, "#05070F")
        oval(d, q, y, 4, "#C9D1E8")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#1B1450", "#3C1F6B")
    rnd = random.Random(4)
    for _ in range(50):
        oval(d, rnd.uniform(0, W), rnd.uniform(0, 26), rnd.uniform(0.4, 1.0), "#FFFFFF")
    x = 570
    while x < W:                                                                   # houses with lit windows
        w, h = rnd.randint(22, 44), rnd.randint(18, 48)
        box(d, x, 52 - h, w, h, rnd.choice(["#120E38", "#1A1547", "#0D0B2C"]))
        for a in range(int(x) + 4, int(x + w) - 4, 7):
            for b in range(52 - h + 4, 48, 8):
                if rnd.random() < 0.5:
                    box(d, a, b, 3, 4, rnd.choice(["#FFD66B", "#FF9F5A", "#8FE3FF"]))
        x += w + 2
    box(d, 0, 50, W, 68, "#23263A")
    box(d, 0, 50, W, 2.5, "#6B7090")
    for q in range(0, W, 46):
        box(d, q, 69, 26, 2.2, "#FFD23F")
    light = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(light)
    cx, cy = 1196, 19
    g.polygon([(cx * S, cy * S), (880 * S, 34 * S), (880 * S, 68 * S)], fill=(255, 255, 255, 80))
    for r, a in ((40, 60), (24, 130), (12, 240)):
        g.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=(255, 250, 215, a))
    for i, c in enumerate(((255, 75, 75), (255, 199, 44), (54, 197, 240), (255, 122, 198))):          # trails of light behind the car
        g.rectangle([590 * S, (45 + i * 5) * S, 912 * S, (46.6 + i * 5) * S], fill=c + (220,))
    light = light.filter(ImageFilter.GaussianBlur(1.6 * S))
    im.paste(light, (0, 0), light)
    for i in range(12):
        a = i * math.pi / 6
        r = 30 if i % 2 else 18
        d.line([((cx + 8 * math.cos(a)) * S, (cy + 8 * math.sin(a)) * S), ((cx + r * math.cos(a)) * S, (cy + r * math.sin(a)) * S)], fill="#FFFFFF", width=round(1.4 * S))
    oval(d, cx, cy, 8, "#FFFFFF")
    box(d, 1222, 18, 5, 44, "#8E96B8")                                              # the camera on its pole
    box(d, 1204, 8, 40, 20, "#E9EDF8", 4)
    box(d, 1204, 22, 40, 4, "#36C5F0")
    oval(d, 1210, 16, 5, "#0A0F24")
    car(d, 896, 61, "#FF3B4E")
    oval(d, 1110, 24, 17, "#FFFFFF")                                                # a sign of 30 miles
    oval(d, 1110, 24, 15.5, "#FF3B4E")
    oval(d, 1110, 24, 11.5, "#FFFFFF")
    box(d, 1108.6, 41, 2.8, 20, "#8E96B8")
    write(d, 1110, 24, "30", fit(d, "30", "arialbd.ttf", 14, 20), "#12193A", "mm")
    write(d, 24, 30, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 27, 535), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, LAMP[i % 3]
        box(d, x, y, w, h, "#FFE27A" if on else "#0A0F24", h / 2, "#FFFFFF" if on else c, 2)
        for j, l in enumerate(LAMP):
            dim = ("#6E2230", "#6B5620", "#1F5E43")[j]
            oval(d, x + 12 + j * 10.5, y + h / 2, 4.3, l if on or j == i % 3 else dim)
    box(d, 0, 118, W, H, st["BG"])
