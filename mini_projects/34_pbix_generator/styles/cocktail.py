"""A bar at night: bottles on a lit shelf, cocktail glasses on the counter under a neon sign; every page is a bottle label with a neon rim (alcohol sales)."""
import math

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, fit, font, gradient, oval, poly, tabs, write

COL = ["#FF4FA3", "#FFB52E", "#35E0D0", "#B388FF", "#FF7A4D", "#8BE04E", "#5AB8FF"]
STYLE = dict(tabs=dict(x=22, y=78, w=162, h=32, dx=177, dy=0), top=130, font="Segoe UI", NAVY="#140A24", TEAL="#35E0D0", ACCENT="#FF4FA3", INK="#FBF3FF", MUTED="#C3AEDC", BG="#1C0F33", CARD="#2A1849",
             EDGE="#573689", nav_text="#1A0C2E", nav_active_text="#FFFFFF", radius=12, border=1, dark=True, title_card=False, top_slicers=False,
             callout="TEAL", heat=("#2A1849", "#8A2C8F", "#E8563F"), heat_text="ink", donut_bottom=True,
             series=["#FFB52E", "#FF4FA3", "#35E0D0", "#B388FF", "#8BE04E", "#FF7A4D", "#5AB8FF", "#E0457F"])


def bottle(d, x, y, h, w, c, label, kind):
    """A bottle that stands on y, in one of four shapes."""
    neck = w * (0.3 if kind != 2 else 0.42)
    sh = (0.42, 0.55, 0.3, 0.62)[kind] * h                                                # height of the shoulder from the top
    cx = x + w / 2
    poly(d, [(cx - neck / 2, y - h + 3), (cx + neck / 2, y - h + 3), (cx + neck / 2, y - h + sh * 0.6), (x + w, y - h + sh), (x + w, y), (x, y), (x, y - h + sh), (cx - neck / 2, y - h + sh * 0.6)], c)
    box(d, cx - neck / 2 - 0.6, y - h, neck + 1.2, 4, label)
    box(d, x + 1, y - (h - sh) * 0.75, w - 2, (h - sh) * 0.45, label)
    box(d, x + 1.6, y - h + sh + 1, 1.2, (h - sh) - 3, "#FFFFFF")


def martini(d, x, y, c, k=1.0):
    q = lambda *p: [(x + a * k, y + b * k) for a, b in p]
    poly(d, q((-15, -34), (15, -34), (0, -15)), "#EADFFF")
    poly(d, q((-12.4, -31), (12.4, -31), (0, -15.6)), c)
    box(d, x - 0.9 * k, y - 16 * k, 1.8 * k, 15 * k, "#EADFFF")
    box(d, x - 8 * k, y - 2 * k, 16 * k, 2 * k, "#EADFFF")
    d.line([(x + a * k) * S if i % 2 == 0 else (y + a * k) * S for i, a in enumerate((-6, -21, 11, -40))], fill="#FFFFFF", width=int(1.3 * S))
    oval(d, x + 3 * k, y - 31 * k, 3 * k, "#8BE04E")


def tumbler(d, x, y, c, top):
    poly(d, [(x - 10, y - 25), (x + 10, y - 25), (x + 8, y), (x - 8, y)], "#EADFFF")
    poly(d, [(x - 8.8, y - 19), (x + 8.8, y - 19), (x + 7, y - 2), (x - 7, y - 2)], c)
    for a, b in ((-6, -17), (0, -13), (1, -19)):
        box(d, x + a, y + b, 6, 6, "#FFFFFF", 1)
    d.line(((x + 2) * S, (y - 4) * S, (x + 8) * S, (y - 34) * S), fill=top, width=int(1.8 * S))


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 66, "#2B0F4A", "#5A1C66")
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for i in range(6):                                                                     # lamps over the counter
        x = 640 + i * 118
        g.polygon([(p * S, q * S) for p, q in ((x - 5, 8), (x + 5, 8), (x + 46, 66), (x - 46, 66))], fill=(255, 190, 90, 70))
    im.paste(Image.alpha_composite(im.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(5 * S))).convert("RGB"))
    for i in range(6):
        x = 640 + i * 118
        box(d, x - 0.7, 0, 1.4, 5, "#140A24")
        poly(d, [(x - 4, 4), (x + 4, 4), (x + 10, 11), (x - 10, 11)], COL[i % 7])
        oval(d, x, 11.5, 3, "#FFF3C4")
    box(d, 730, 61, W - 730, 5, "#3A1240")
    x, C = 742, ["#1F9E6E", "#C23B5A", "#E8A13A", "#4E7FE0", "#A65BD8", "#D9632F", "#2FB7B0"]
    for i, (h, w) in enumerate(((40, 12), (34, 15), (44, 11), (37, 13), (30, 17), (42, 12), (46, 11), (35, 14), (39, 13), (31, 17), (44, 11), (38, 14), (41, 12), (33, 15), (45, 11), (36, 14))):
        bottle(d, x, 61, h, w, C[(i * 3) % 7], ("#FFF1D6", "#F9D7E8", "#D6F5F0")[i % 3], (0, 1, 3, 2)[i % 4])
        x += w + 5
    for i, (q, c) in enumerate(((1080, "#FF7A4D"), (1132, "#FF4FA3"), (1180, "#35E0D0"), (1228, "#FFB52E"))):
        martini(d, q, 61, c, 1.05) if i % 2 == 0 else tumbler(d, q, 61, c, COL[i])
    f = font("segoescb.ttf,segoeprb.ttf,trebucbd.ttf", 24)                                  # the neon sign
    n = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(n).text((650 * S, 35 * S), "Cocktails", font=f, fill="#FF4FA3", anchor="mm")
    im.paste(Image.alpha_composite(im.convert("RGBA"), n.filter(ImageFilter.GaussianBlur(4 * S))).convert("RGB"))
    d.text((650 * S, 35 * S), "Cocktails", font=f, fill="#FFD3E8", anchor="mm")
    write(d, 24, 33, title, fit(d, title, "segoeuib.ttf,trebucbd.ttf", 27, 540), "#FFFFFF")
    gradient(im, 0, 66, W, 54, "#7A3B22", "#4A1F16")                                       # the wooden counter
    box(d, 0, 66, W, 2, "#C77B45")
    for j, y in enumerate((74, 87, 101, 113)):
        d.line([(q * S, (y + 1.5 * math.sin(q / 60 + j * 2)) * S) for q in range(0, W + 1, 8)], fill="#6A3220", width=S)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i]
        bg = "#1C0F33" if on else c
        box(d, x + 2, y + 3, w, h, "#2E110B", 6)
        pts = [(x + a, y) for a in (0, w)] + [(x + w, y + h), (x, y + h)]
        poly(d, pts, bg)
        for e, s in ((x, -1), (x + w, 1)):                                                  # scalloped ends of a label
            for j in range(4):
                oval(d, e, y + h / 8 + j * h / 4, h / 8, bg)
        box(d, x + 5, y + 3.5, w - 10, h - 7, None, 0, c if on else "#1A0C2E", 1)
        s, mx, my = c if on else "#1A0C2E", x + 16, y + h / 2                                # a tiny glass on each label
        poly(d, [(mx - 6, my - 7), (mx + 6, my - 7), (mx, my + 1)], s)
        box(d, mx - 0.7, my, 1.4, 6, s)
        box(d, mx - 4, my + 5.5, 8, 1.5, s)
    box(d, 0, 118, W, H, st["BG"])
    box(d, 0, 118, W, 2, "#FF4FA3")
