"""A street in New York at dusk made into a film set: spotlights, a camera and a cab; the pages are the neon arrow signs that crews tape to lamp posts (film permits)."""
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NEON = ["#FFE14D", "#FF8AC2", "#6BE3FF", "#8DF07A", "#FFB057", "#C8A6FF", "#7CF2D0"]
STYLE = dict(tabs=dict(x=22, y=75, w=160, h=35, dx=178, dy=0), top=130, font="Trebuchet MS", NAVY="#1E2A5A", TEAL="#0F8B8D", ACCENT="#F0468A", INK="#1F2340", MUTED="#666B89", BG="#FFF5EE", CARD="#FFFFFF", EDGE="#F5D6C6",
             nav_text="#1A1B33", nav_active_text="#FFFFFF", radius=8, border=1, dark=False, title_card=False, top_slicers=False, callout="ACCENT", heat=("#FFF6D8", "#FFBE76", "#FF7BAC"), heat_text="ink", donut_bottom=True,
             series=["#F0468A", "#F5A300", "#1FA2D6", "#3DB55B", "#8B5CF6", "#0F8B8D", "#FF7043", "#9AA0B8"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 72, "#34227A", "#FF7E79")
    for x, c, dx in ((700, "#FF9FB0", -70), (742, "#FFD28A", 40), (1236, "#9FD8FF", -110)):                                   # spotlight beams
        poly(d, [(x, 70), (x + dx - 26, 0), (x + dx + 26, 0)], c)
    rnd = random.Random(9)
    x = 690
    while x < W:                                                               # the skyline with lit windows
        w, h = rnd.choice((26, 32, 40)), rnd.uniform(20, 48)
        c = rnd.choice(("#2B2A6B", "#3B2F85", "#23356F"))
        box(d, x, 70 - h, w, h, c)
        for a in range(int(w // 8)):
            for b in range(int(h // 9)):
                if rnd.random() < 0.55:
                    box(d, x + 3 + a * 8, 73 - h + b * 9, 3.4, 4.4, rnd.choice(("#FFE680", "#FFB4D2", "#8FE8FF")))
        x += w + rnd.choice((0, 3))
    poly(d, [(866, 22), (872, 4), (878, 22)], "#23356F"); box(d, 858, 22, 28, 48, "#23356F")                                  # a tall tower with a spire
    for b in range(5):
        box(d, 863, 27 + b * 8, 18, 3, "#FFE680")
    cam = "#14152B"                                                            # the camera on its tripod
    for dx in (-15, 0, 15):
        poly(d, [(760 - 1.6, 44), (760 + 1.6, 44), (760 + dx + 1.6, 71), (760 + dx - 1.6, 71)], cam)
    box(d, 742, 28, 34, 18, cam, 3); poly(d, [(776, 33), (788, 27), (788, 47), (776, 41)], cam); oval(d, 751, 22, 8, "#F0468A"); oval(d, 768, 22, 7, "#FFE14D"); oval(d, 751, 22, 2.6, cam); oval(d, 768, 22, 2.4, cam)
    for cx in (1010, 1160):                                                    # two cabs
        box(d, cx, 54, 58, 12, "#FFC928", 4); poly(d, [(cx + 10, 55), (cx + 18, 45), (cx + 40, 45), (cx + 48, 55)], "#FFC928"); poly(d, [(cx + 15, 54), (cx + 20, 47.5), (cx + 28, 47.5), (cx + 28, 54)], "#BFEFFF"); poly(d, [(cx + 31, 54), (cx + 31, 47.5), (cx + 38, 47.5), (cx + 43, 54)], "#BFEFFF")
        for a in range(7):
            box(d, cx + 5 + a * 7, 58, 3.5, 3, cam)
        for a in (13, 45):
            oval(d, cx + a, 66, 5, cam); oval(d, cx + a, 66, 2, "#E5E7F2")
        box(d, cx + 25, 42, 9, 3.4, "#FFFFFF", 1)
    box(d, 0, 70, W, 52, "#2A2D4F")                                            # the road with its dashes
    for a in range(0, W, 46):
        box(d, a, 115.5, 24, 2, "#FFE14D")
    write(d, 28, 35, title, fit(d, title, "trebucbd.ttf,seguisb.ttf", 27, 640), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        c = "#F0468A" if on else NEON[i % 7]
        poly(d, [(x + 2, y + 3), (x + w - 14, y + 3), (x + w + 4, y + h / 2 + 3), (x + w - 14, y + h + 3), (x + 2, y + h + 3)], "#14152B")
        poly(d, [(x, y), (x + w - 16, y), (x + w + 2, y + h / 2), (x + w - 16, y + h), (x, y + h)], "#B8195C" if on else c)
        box(d, x - 4, y + 3, 13, 5, "#F7F1DC"); box(d, x - 4, y + h - 8, 13, 5, "#F7F1DC")                                     # tape
    box(d, 0, 122, W, H, st["BG"])
