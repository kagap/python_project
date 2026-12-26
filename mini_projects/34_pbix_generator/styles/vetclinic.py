"""The waiting room of a vet: a cat in a cone, a dog, a parrot on its perch, and the pages are sticking plasters (medicines for animals)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

TEAL = "#0E6B74"
COL = ["#E8743B", "#2E86DE", "#8E44AD", "#1E9E6A", "#D6336C", "#B7791F", "#0E8A98"]
STYLE = dict(tabs=dict(x=24, y=72, w=164, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=TEAL, TEAL="#0E8A98", ACCENT="#D6336C", INK="#17383D", MUTED="#55757A", BG="#EAF7F3", CARD="#FFFFFF",
             EDGE="#B9DDD3", nav_text="#5A3413", nav_active_text="#FFFFFF", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFD9A8", "#F08A8A"), heat_text="ink", donut_bottom=True, series=["#E8743B", "#8E44AD", "#1E9E6A", "#2E86DE", "#D6336C", "#0E8A98", "#E0A100", "#6B7C93", "#A0522D", "#7CB518"])


def ell(d, cx, cy, a, b, c):
    d.ellipse(((cx - a) * S, (cy - b) * S, (cx + a) * S, (cy + b) * S), fill=c)


def paw(d, x, y, k, c):
    ell(d, x, y + 3 * k, 5 * k, 4 * k, c)
    for a, b in ((-6, -2), (-2.3, -5.5), (2.3, -5.5), (6, -2)):
        ell(d, x + a * k, y + b * k, 1.9 * k, 2.6 * k, c)


def cat(d, x, y):
    ell(d, x, y - 9, 12, 13, "#F2994A")
    d.arc(((x + 4) * S, (y - 18) * S, (x + 26) * S, (y + 2) * S), 20, 170, fill="#F2994A", width=4 * S)
    for q in (-6, 0, 6):
        box(d, x + q - 1, y - 14, 2, 8, "#D97B26")
    poly(d, ((x - 8, y - 20), (x + 8, y - 20), (x + 23, y - 46), (x - 23, y - 46)), "#D8F1FA")          # the cone
    ell(d, x, y - 46, 23, 6, "#F4FCFF")
    oval(d, x, y - 36, 10.5, "#F2994A")
    poly(d, ((x - 10, y - 38), (x - 9, y - 52), (x - 2, y - 45)), "#F2994A")
    poly(d, ((x + 10, y - 38), (x + 9, y - 52), (x + 2, y - 45)), "#F2994A")
    for q in (-4, 4):
        oval(d, x + q, y - 37, 1.7, "#17383D")
        box(d, x + q - 2.4, y - 40.5, 4.8, 1.6, "#D97B26")          # not amused
    oval(d, x, y - 33, 1.3, "#D6336C")
    d.arc(((x - 3) * S, (y - 31) * S, (x + 3) * S, (y - 27) * S), 180, 360, fill="#17383D", width=S)


def dog(d, x, y):
    ell(d, x + 6, y - 12, 14, 16, "#A9713F")
    box(d, x - 5, y - 14, 6, 14, "#A9713F", 3)
    box(d, x + 8, y - 8, 7, 8, "#8A5A30", 3)
    ell(d, x - 3, y - 32, 13, 11, "#A9713F")
    ell(d, x - 11, y - 28, 8, 6, "#E8C9A0")
    oval(d, x - 17, y - 30, 2.4, "#17383D")
    oval(d, x - 6, y - 36, 1.8, "#17383D")
    ell(d, x + 7, y - 30, 4.5, 10, "#7A4A24")
    ell(d, x - 11, y - 20.5, 2.4, 4, "#E8637F")
    box(d, x - 4, y - 23, 16, 3.5, "#D6336C", 2)
    box(d, x - 6, y - 6, 8, 5, "#FFFFFF", 1)          # a bandage on the paw
    box(d, x - 3, y - 6, 2, 5, "#D6336C")


def parrot(d, x, y):
    box(d, x - 1.5, y - 34, 3, 34, "#8A5A30")
    box(d, x - 14, y - 36, 28, 3, "#8A5A30", 1)
    poly(d, ((x + 2, y - 38), (x + 9, y - 38), (x + 12, y - 18), (x + 7, y - 20)), "#2E86DE")
    ell(d, x + 2, y - 45, 7, 11, "#E5383B")
    ell(d, x + 5, y - 43, 4.5, 8, "#F5B700")
    oval(d, x - 1, y - 55, 6, "#E5383B")
    poly(d, ((x - 5, y - 58), (x - 12, y - 53), (x - 5, y - 51)), "#33434A")
    oval(d, x - 2, y - 56, 1.8, "#FFFFFF")
    oval(d, x - 2, y - 56, 0.9, "#17383D")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 62, "#C9EEE4", "#E3F7F0")
    for i in range(24):
        paw(d, 30 + i * 54, 12 + (i % 2) * 28, 0.75, "#B9E3D7")
    box(d, 0, 60, W, 60, "#7CC4B7")
    box(d, 0, 58, W, 3.5, "#4FA396")
    for q in range(0, W, 40):
        box(d, q, 62, 20, 29, "#86CCBF")
        box(d, q + 20, 91, 20, 29, "#86CCBF")
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,tahomabd.ttf", 27, 620), TEAL)
    box(d, 690, 8, 30, 30, "#FFFFFF", 5, "#1E9E6A", 2)          # the green cross
    box(d, 701.5, 12, 7, 22, "#1E9E6A")
    box(d, 694, 19.5, 22, 7, "#1E9E6A")
    oval(d, 752, 23, 14, TEAL)
    oval(d, 752, 23, 11.5, "#FFFFFF")
    for a, r in ((math.radians(-60), 6), (math.radians(20), 9)):
        d.line(((752 * S, 23 * S), ((752 + r * math.cos(a)) * S, (23 + r * math.sin(a)) * S)), fill=TEAL, width=2 * S)
    box(d, 790, 53, 330, 7, "#D9A05B", 3)          # the bench
    for q in (800, 950, 1100):
        box(d, q, 60, 7, 8, "#A9713F")
    cat(d, 832, 54)
    dog(d, 920, 54)
    box(d, 985, 28, 50, 26, "#8E44AD", 5)          # a carrier with somebody inside
    box(d, 1000, 23, 20, 6, None, 3, "#6C3483", 2)
    box(d, 991, 33, 38, 17, "#2C1338", 3)
    for q in (1003, 1013):
        oval(d, q, 41, 2.4, "#F5E663")
    for q in range(996, 1028, 6):
        box(d, q, 33, 1.4, 17, "#C39BD3")
    box(d, 1060, 35, 14, 19, "#F5B700", 3)          # medicine
    box(d, 1062, 30.01, 10, 6, "#FFFFFF", 1)
    box(d, 1062, 41, 10, 7, "#FFFFFF")
    box(d, 1080, 40, 11, 14, "#2E86DE", 3)
    box(d, 1081.5, 36, 8, 5, "#FFFFFF", 1)
    parrot(d, 1165, 66)
    box(d, 1212, 40, 26, 22, "#D35400", 3)          # a plant
    for a in (-60, -30, 0, 30, 60):
        t = math.radians(a - 90)
        ell(d, 1225 + 15 * math.cos(t), 40 + 18 * math.sin(t), 5, 10, "#1E9E6A")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i % 7]
        box(d, x + 1, y + 2.5, w, h, "#3F8F83", h / 2)
        box(d, x, y, w, h, c if on else "#F6CFA6", h / 2)
        e = c if on else "#EDB988"
        box(d, x + 26, y, w - 52, h, "#FFFFFF" if not on else c, 3)
        if not on:
            box(d, x + 26, y, w - 52, h, "#FCE6CF", 3)
            box(d, x + 26, y + h - 4, w - 52, 4, c)
        for a in (9, 17):
            for b in (0.28, 0.5, 0.72):
                for px in (x + a, x + w - a):
                    oval(d, px, y + h * b, 1.4, "#FFFFFF" if on else "#D39A63")
    box(d, 0, 118, W, H, st["BG"])
