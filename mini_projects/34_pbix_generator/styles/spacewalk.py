"""A spacewalk: an astronaut on a line in front of a space station, the blue edge of the Earth below; every page is a stitched mission patch (space travellers)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#D7263D", "#1F77D0", "#2E9E5B", "#F2B705", "#7B5CD6", "#FF7A1A", "#12B5C9"]
STYLE = dict(tabs=dict(x=24, y=78, w=160, h=36, dx=177, dy=0), top=130, font="Verdana", NAVY="#0B1E3F", TEAL="#1F77D0", ACCENT="#D7263D", INK="#14233F", MUTED="#56667F", BG="#E3ECF8", CARD="#FFFFFF",
             EDGE="#B9CBE4", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#FFFFFF", "#14233F", "#FFFFFF", "#14233F", "#14233F"], nav_active_text="#14233F", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFE08A", "#FF9A76"), heat_text="ink", donut_bottom=True, series=["#1F77D0", "#D7263D", "#2E9E5B", "#F2B705", "#7B5CD6", "#FF7A1A", "#12B5C9", "#EC4F9B", "#8A97A8"])


def station(d, x, y):
    box(d, x - 118, y - 2, 236, 4, "#AEB9C9")                                                   # the truss
    for i in range(24):
        d.line([((x - 118 + i * 10) * S, (y - 2) * S), ((x - 113 + i * 10) * S, (y + 2) * S)], fill="#66748A", width=S)
    for p in (-112, -80, 66, 98):                                                                # golden wings
        for s in (-1, 1):
            a = y - 27 if s < 0 else y + 4
            box(d, x + p - 6, a, 26, 23, "#E0A030", 0, "#8A5A12", 1)
            for j in range(1, 5):
                d.line([((x + p - 6) * S, (a + j * 4.6) * S), ((x + p + 20) * S, (a + j * 4.6) * S)], fill="#A66F18", width=S)
            d.line([((x + p + 7) * S, a * S), ((x + p + 7) * S, (a + 23) * S)], fill="#8A5A12", width=S)
    for a, b, w, h, c in ((-34, -7, 68, 14, "#E9EEF5"), (-8, -24, 16, 48, "#D5DDE8"), (14, -20, 11, 14, "#F6F8FB"), (-46, -5, 14, 10, "#C3CDDB")):
        box(d, x + a, y + b, w, h, c, 4, "#8D9AAF", 1)
    for i in range(5):
        oval(d, x - 24 + i * 12, y, 1.8, "#24406E")


def astronaut(d, x, y, k=1.0):
    q = lambda *p: [(x + a * k, y + b * k) for a, b in p]
    line = lambda p, w, c: (d.line([(a * S, b * S) for a, b in p], fill=c, width=round(w * k * S), joint="curve"), [oval(d, a, b, w * k / 2, c) for a, b in p])
    box(d, x - 17 * k, y - 11 * k, 13 * k, 24 * k, "#B8C3D3", 3)                                 # pack
    for p in (((-3, 11), (-9, 22), (-19, 27)), ((5, 12), (9, 24), (3, 33)), ((7, -4), (18, -9), (25, -18)), ((-4, -3), (-14, 5), (-20, 1))):
        line(q(*p), 8.5, "#8494AB")
        line(q(*p), 7, "#F7F9FC")
    box(d, x - 9 * k, y - 10 * k, 19 * k, 24 * k, "#FFFFFF", 6, "#8494AB", 1)
    box(d, x - 4 * k, y - 1 * k, 9 * k, 6 * k, "#D7263D", 1)
    box(d, x - 8 * k, y + 8 * k, 17 * k, 2 * k, "#1F77D0")
    oval(d, x + 2 * k, y - 18 * k, 10.5 * k, "#8494AB")
    oval(d, x + 2 * k, y - 18 * k, 9.6 * k, "#FFFFFF")
    d.ellipse([(x - 3 * k) * S, (y - 24 * k) * S, (x + 11 * k) * S, (y - 12.5 * k) * S], fill="#F2B705")
    d.ellipse([(x + 3 * k) * S, (y - 22.5 * k) * S, (x + 8 * k) * S, (y - 19 * k) * S], fill="#FFF1B8")


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 122, "#050B1E", "#10305F")
    rnd = random.Random(11)
    for _ in range(150):
        oval(d, rnd.uniform(0, W), rnd.uniform(1, 74), rnd.choice((0.5, 0.7, 1.1)), rnd.choice(("#FFFFFF", "#BFD8FF", "#FFE9B8")))
    cx, cy, r = 760, 1700, 1640                                                                  # the edge of the Earth
    glow = Image.new("RGBA", (W * S, 122 * S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([(cx - r - 9) * S, (cy - r - 9) * S, (cx + r + 9) * S, (cy + r + 9) * S], fill=(120, 205, 255, 210))
    glow = glow.filter(ImageFilter.GaussianBlur(5 * S))
    im.paste(glow, (0, 0), glow)
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill="#1D6FC4")
    top = lambda x: cy - math.sqrt(r * r - (x - cx) ** 2)
    for x, w, h, c in ((420, 190, 16, "#3E9C5C"), (660, 120, 12, "#C9A65A"), (905, 210, 18, "#3E9C5C"), (1150, 130, 14, "#5FAE5B"), (130, 90, 10, "#C9A65A")):          # land
        poly(d, [(x + w * j / 14 + rnd.uniform(-4, 4), top(min(max(x + w * j / 14, 0), W)) + 14 + (0 if j in (0, 14) else rnd.uniform(-h * 0.45, 0))) for j in range(15)] + [(x + w * j / 14, top(min(max(x + w * j / 14, 0), W)) + 14 + rnd.uniform(4, h)) for j in range(14, -1, -1)], c)
    for _ in range(34):                                                                          # clouds
        x, w = rnd.uniform(0, W), rnd.uniform(18, 80)
        y = top(x) + rnd.uniform(5, 40)
        d.ellipse([(x - w / 2) * S, (y - 1.6) * S, (x + w / 2) * S, (y + 1.6) * S], fill="#E8F4FF")
    station(d, 1120, 33)
    pts = [(1086 - i * 4.4, 36 + 15 * math.sin(i / 9.5) - i * 0.12) for i in range(56)]          # the line
    d.line([(a * S, b * S) for a, b in pts], fill="#FFD23F", width=round(1.8 * S), joint="curve")
    astronaut(d, 836, 38, 0.95)
    write(d, 24, 32, title, fit(d, title, "verdanab.ttf,arialbd.ttf", 25, 740), "#FFFFFF")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):                       # patches
        on, c = k == active, COL[i]
        box(d, x + 1.5, y + 2.5, w, h, "#0A2148", 17)
        box(d, x, y, w, h, "#FFFFFF" if on else c, 17, c if on else "#FFFFFF", 2.5)
        s = c if on else "#FFFFFF"
        for j in range(int((w - 34) / 7)):                                                       # stitches
            for e in (y + 4.6, y + h - 5.8):
                box(d, x + 18 + j * 7, e, 4, 1.2, s)
        for e, up in ((x + 15, i % 3), (x + w - 15, (i + 1) % 3)):
            m = y + h / 2
            if up == 0:                                                                          # a star
                poly(d, [(e + (6 if j % 2 == 0 else 2.6) * math.sin(j * math.pi / 5), m - (6 if j % 2 == 0 else 2.6) * math.cos(j * math.pi / 5)) for j in range(10)], s)
            elif up == 1:                                                                        # a rocket
                poly(d, [(e, m - 8), (e + 3, m - 2), (e + 3, m + 4), (e + 6, m + 8), (e - 6, m + 8), (e - 3, m + 4), (e - 3, m - 2)], s)
            else:                                                                                # a planet
                oval(d, e, m, 4, s)
                d.ellipse([(e - 8) * S, (m - 2.6) * S, (e + 8) * S, (m + 2.6) * S], outline=s, width=round(1.2 * S))
    box(d, 0, 122, W, H, st["BG"])
