"""A fan of paint colour cards: long blades in the colours of the data open from another corner on each page, much white around them, small neat type; the pages are the blades of a closed fan at the right edge."""
import colorsys
import math

from PIL import Image, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, oval, tabs, write

INK, GROUND, SOFT = "#1D1D1F", "#F7F7F5", "#5C5C60"
DECK = ["#E50000", "#0343DF", "#7E1E9C", "#653700", "#C20078", "#027A70", "#48494B"]
LIGHT, PLAIN, BOLD = "segoeuil.ttf", "segoeui.ttf", "seguisb.ttf"
STYLE = dict(tab_boxes=[[1140, 34 + i * 34, 104, 30] for i in range(7)], tab_size=11, body=[36, 128, 1050, 560], font="Segoe UI", NAVY=INK, TEAL="#029386", ACCENT="#C20078", INK=INK, MUTED="#3F3F43", BG=GROUND, CARD="#FFFFFF", EDGE=GROUND,
             nav_text="#FFFFFF", nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#F3B5DA", "#C20078"), heat_text="ink", donut_bottom=True, series=["#029386", "#C20078", "#0343DF", "#F97306", "#15B01A", "#7E1E9C", "#653700", "#929591"])


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def on(h):
    """Black or white letters, what reads better."""
    a = [v / 12.92 if v <= 0.04 else ((v + 0.055) / 1.055) ** 2.4 for v in (q / 255 for q in rgb(h))]
    return "#FFFFFF" if 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2] < 0.25 else INK


def word(im, x, y, text, f, fill, deg, anchor):
    """Text along a blade; x, y = its outer end (anchor "end") or its middle."""
    l, t, r, b = f.getbbox(text)
    m = Image.new("L", (r - l + 8, b - t + 8))
    ImageDraw.Draw(m).text((4 - l, 4 - t), text, font=f, fill=255)
    ln, a = m.width / S, math.radians(deg)
    if anchor == "end":
        x, y = x - math.cos(a) * ln / 2, y + math.sin(a) * ln / 2
    flip = 180 if math.cos(a) < -0.001 else 0
    m = m.rotate(deg + flip, Image.BICUBIC, expand=True)
    im.paste(fill, (round(x * S - m.width / 2), round(y * S - m.height / 2)), m)


def fan(im, d, px, py, R, a0, a1, cards, size=14, r0=-26):
    """The blades from angle a0 to a1 (degrees, 0 = right, 90 = up) around the rivet; cards = [[colour, name, small text]]."""
    n = len(cards)
    step = (a1 - a0) / max(1, n - 1)
    w1 = abs(math.radians(step)) * R * 1.16
    w1 = min(w1, 120)
    for i, (col, name, small) in enumerate(cards):
        deg = a0 + i * step
        a = math.radians(deg)
        u, v = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
        place = lambda r, s: ((px + u[0] * r + v[0] * s) * S, (py + u[1] * r + v[1] * s) * S)
        q, wi = 9, max(12, w1 * 0.24)

        def shape(g):
            e, c = R + g, w1 / 2 + g
            arc = [(e - q + q * math.cos(t), c - q + q * math.sin(t)) for t in [k * math.pi / 16 for k in range(9)]]
            return [place(r0, -wi / 2 - g), place(r0, wi / 2 + g)] + [place(r, s) for r, s in arc[::-1]] + [place(r, -s) for r, s in arc]
        m = Image.new("L", im.size)
        ImageDraw.Draw(m).polygon(shape(1.2), fill=255)
        sh = m.resize((W, H)).filter(ImageFilter.GaussianBlur(4)).resize(im.size).point(lambda z: round(z * 0.30))
        im.paste("#000000", (2 * S, 3 * S), sh)
        d.polygon(shape(1.2), fill="#FFFFFF")
        d.polygon(shape(0), fill=col)
        side = 1 if step > 0 else -1                 # the next blade covers the other side
        k = w1 * 0.07 * side
        f, g = font(BOLD, size), font(PLAIN, size * 0.72)
        t = place(R - 14, k - (size * 0.36 if small else 0) * (1 if u[0] >= -0.001 else -1))
        word(im, t[0] / S, t[1] / S, name, f, on(col), deg, "end")
        if small:
            t = place(R - 14, k + size * 0.62 * (1 if u[0] >= -0.001 else -1))
            word(im, t[0] / S, t[1] / S, small, g, on(col), deg, "end")
    oval(d, px, py, 17, "#8C8C8C")
    oval(d, px, py, 14, "#D9D9D9")
    oval(d, px, py, 5, "#6E6E6E")


def deck(im, d, st, keys, active):
    """The closed fan: one blade a page, the open page is pulled out."""
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        a = keys[i] == active
        x0 = x - 44 if a else x - 12
        box(d, x0 + 2, y + 3, W - x0 + 20, h, "#D3D3D0", 6)
        box(d, x0 - 1, y - 1, W - x0 + 20, h + 2, "#FFFFFF", 7)
        box(d, x0, y, W - x0 + 20, h, DECK[i], 6)
        if a:
            oval(d, x0 + 16, y + h / 2, 5, "#FFFFFF")
    box(d, 1256, 24, 6, 250, "#B9B9B7", 3)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        oval(d, 1259, y + h / 2, 7, "#E6E6E4")
        oval(d, 1259, y + h / 2, 3, "#8A8A8A")


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, GROUND)
    p = st["pages"].get(active, {})
    c = p.get("fan", [])
    if active == "fan":
        fan(im, d, 14, 706, 678, 3, 87, c, 16)
        write(d, 452, 66, "What colour is this?", font(LIGHT, 64), INK)
        write(d, 566, 134, p["line"], font(BOLD, 18), INK)
    elif active == "map":
        fan(im, d, 1262, 700, 420, 93, 178, c, 11.5)
        write(d, 40, 56, "Green is the widest word", font(LIGHT, 56), INK)
        write(d, 44, 104, p["line"], font(BOLD, 16), INK)
    elif active == "agree":
        fan(im, d, 12, 12, 440, -3, -87, c, 15)
        write(d, 484, 58, "Black is black.", font(LIGHT, 54), INK)
        write(d, 484, 116, "Leaf green starts a quarrel.", font(LIGHT, 42), "#3F7A17")
    elif active == "who":
        fan(im, d, 556, 706, 470, 104, 76, c, 13)
        write(d, 556, 62, "Light red or spring green?", font(LIGHT, 54), INK, "mm")
        write(d, 556, 112, "The Y chromosome was one question of the survey", font(BOLD, 16), INK, "mm")
    elif active == "fuchsia":
        fan(im, d, 14, 360, 600, 34, -34, c, 21)
        write(d, 640, 62, "fuchsia", font(BOLD, 74), "#C20078")
        write(d, 642, 130, "One in seven spells it right.", font(LIGHT, 32), INK)
    else:
        fan(im, d, 1262, 704, 330, 98, 150, [["#%02x%02x%02x" % tuple(round(255 * v) for v in colorsys.hsv_to_rgb(i / 9, 0.75, 0.9)), "", ""] for i in range(9)], 12)
        box(d, 24, 116, 1076, 584, "#FFFFFF", 6)
        write(d, 36, 62, "Every count" if active == "details" else "How we counted", font(LIGHT, 54), INK)
    deck(im, d, st, keys, active)
