"""A page of a wizard's book at night: five glowing orbs in a ring of dust, the pages are ribbons of the book, one colour each (trading cards)."""
import math
import random

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

ORB = ["#F2C14E", "#3A86FF", "#5B4B7A", "#EF3E36", "#2FA84F"]
RIB = ["#F2C14E", "#5AA9FF", "#B79CED", "#FF7B6B", "#5FCF80", "#FF9EC7", "#C9D1DC"]
STYLE = dict(tabs=dict(x=22, y=72, w=162, h=40, dx=178, dy=0), top=130, font="Georgia", NAVY="#0F3D3E", TEAL="#8E3B8A", ACCENT="#C8553D", INK="#2A2333", MUTED="#6F6478", BG="#FBF4E4", CARD="#FFFEFA", EDGE="#E8D9B5",
             nav_text="#22192E", nav_active_text="#22192E", radius=10, border=1, dark=False, title_card=False, top_slicers=False, callout="TEAL", heat=("#FFF7DC", "#FFC98A", "#E58BB8"), heat_text="ink", donut_bottom=True,
             series=["#8E3B8A", "#2F80ED", "#E9A820", "#2E9E4F", "#E5383B", "#17A2A2", "#F15BB5", "#8D99AE"])


def star(d, x, y, r, c):
    poly(d, [(x + (r if i % 2 == 0 else r * 0.32) * math.cos(math.pi * i / 4), y + (r if i % 2 == 0 else r * 0.32) * math.sin(math.pi * i / 4)) for i in range(8)], c)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#0B2B33", "#17595A")
    rnd = random.Random(5)
    for _ in range(70):
        oval(d, rnd.uniform(0, W), rnd.uniform(3, 66), rnd.uniform(0.6, 1.5), rnd.choice(["#F7E7B0", "#8FD6D0", "#F7B7D2"]))
    for i in range(130):                                                     # a trail of dust behind the orbs
        t = i / 130
        oval(d, 790 + 470 * t, 36 + 17 * math.sin(t * 9) + rnd.uniform(-6, 6), rnd.uniform(0.8, 2.2), rnd.choice(ORB + ["#FFF3C4"]))
    for i, c in enumerate(ORB):
        x, y = 830 + i * 92, 35 + (9 if i % 2 else -4)
        oval(d, x, y, 25, "#2B7473")
        oval(d, x, y, 21, c)
        oval(d, x - 6, y - 8, 6, "#FFFFFF")
        star(d, x + 25, y - 17, 6, "#FFF3C4")
    write(d, 28, 36, title, fit(d, title, "georgiab.ttf,seguisb.ttf", 27, 730), "#FFF6DC")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        c = "#FFFFFF" if on else RIB[i % 7]
        poly(d, [(x + 2, y + 3), (x + w + 2, y + 3), (x + w + 2, y + h + 12), (x + w / 2 + 2, y + h + 3), (x + 2, y + h + 12)], "#072026")
        poly(d, [(x, y), (x + w, y), (x + w, y + h + 9), (x + w / 2, y + h), (x, y + h + 9)], c)
        box(d, x, y, w, 4, RIB[i % 7] if on else "#FFFFFF")
        if on:
            star(d, x + 14, y + 22, 6, "#C8553D"); star(d, x + w - 14, y + 22, 6, "#C8553D")
    box(d, 0, 122.5, W, H, st["BG"])
