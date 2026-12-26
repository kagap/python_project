"""A stadium at night: four floodlight masts throw their light on the pitch, the stands are full, and every page is a scoreboard (stadiums)."""
import random

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

COL = ["#FFD23F", "#4DE38A", "#FF6B6B", "#5AB8FF", "#FF9F45", "#C69BFF", "#5FE3E0"]
STYLE = dict(tabs=dict(x=22, y=74, w=162, h=34, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#0A1024", TEAL="#4DE38A", ACCENT="#FFD23F", INK="#F4F7FF", MUTED="#A9B4D6", BG="#0D1530", CARD="#17224A",
             EDGE="#2F3E78", nav_text="#FFF3C4", nav_texts=COL, nav_active_text="#0A1024", radius=8, border=1, dark=True, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#17224A", "#1F8F5F", "#F2B417"), heat_text="ink", donut_bottom=True, series=["#FF9F45", "#FF6B6B", "#C69BFF", "#5AB8FF", "#4DE38A", "#5FE3E0", "#7C88B3", "#F58FD0", "#FFD23F"])


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#0B1233", "#27418C")
    rnd = random.Random(22)
    for _ in range(70):
        oval(d, rnd.uniform(0, W), rnd.uniform(2, 40), rnd.uniform(0.4, 1.0), "#C9D6FF")
    poly(d, [(560, 70), (600, 40), (700, 28), (960, 22), (1180, 28), (1262, 40), (1290, 70)], "#111B44")          # the bowl of the stands
    poly(d, [(560, 70), (600, 47), (700, 36), (960, 31), (1180, 36), (1262, 47), (1290, 70)], "#1D2B63")
    for row in range(5):                                                                                          # the crowd
        y = 40 + row * 6
        for x in range(610 - row * 10, 1246 + row * 10, 6):
            top = 47 - 16 * (1 - (abs(x - 926) / 330) ** 2)
            if y > top + 2:
                oval(d, x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), 1.5, rnd.choice(["#FFD23F", "#FF6B6B", "#F4F7FF", "#5AB8FF", "#4DE38A", "#FF9F45", "#8391C9"]))
    poly(d, [(600, 118), (660, 66), (1190, 66), (1250, 118)], "#1F9D55")                                            # the pitch in stripes
    for i in range(0, 10, 2):
        a, b, u, v = 660 + i * 53, 660 + (i + 1) * 53, 600 + i * 65, 600 + (i + 1) * 65
        poly(d, [(a, 66), (b, 66), (v, 118), (u, 118)], "#27B565")
    d.line([(925 * S, 66 * S), (925 * S, 118 * S)], fill="#E9FFF2", width=S)
    glow = Image.new("RGBA", (W * S, 118 * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    masts = ((584, 12, 1), (742, 8, 1), (1106, 8, -1), (1266, 12, -1))
    for x, y, f in masts:
        g.polygon([((x - 14) * S, y * S), ((x + 14) * S, y * S), ((x + f * 210 + 90) * S, 112 * S), ((x + f * 210 - 90) * S, 112 * S)], fill=(255, 250, 210, 46))
        g.ellipse([(x - 30) * S, (y - 18) * S, (x + 30) * S, (y + 24) * S], fill=(255, 250, 215, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(6 * S))
    im.paste(glow, (0, 0), glow)
    for x, y, f in masts:
        poly(d, [(x - 2, y + 8), (x + 2, y + 8), (x + 4, 72), (x - 4, 72)], "#8C9AD0")
        box(d, x - 17, y - 7, 34, 16, "#3A4A8C", 2)
        for i in range(4):
            for j in range(2):
                oval(d, x - 12 + i * 8, y - 3 + j * 8, 2.9, "#FFFDE8")
    write(d, 24, 32, title, fit(d, title, "seguibl.ttf,arialbd.ttf", 28, 530), "#FFFFFF")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):                                               # scoreboards on two posts
        on = k == active
        for q in (x + 24, x + w - 28):
            box(d, q, y + h - 2, 4, 14, "#8C9AD0")
        box(d, x - 2, y - 3, w + 4, h + 6, "#5B6AAE", 5)
        box(d, x, y - 1, w, h + 2, c if on else "#0A0F22", 3)
        for q in range(10):                                                                                      # a row of lamps at the top and the bottom
            for e in (y + 2.5, y + h - 2.5):
                oval(d, x + 9 + q * (w - 18) / 9, e, 1.3, "#0A1024" if on else c)
    box(d, 0, 118, W, H, st["BG"])
