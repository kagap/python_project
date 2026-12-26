"""Pure light: a black page, a smooth band of the spectrum that crosses it at another angle on every page and leaves a glass wedge, stars as soft glows, ultra light type; the pages are the dark lines of a spectrum along the foot."""
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, font, write

HUES = ["#6A35FF", "#2F6BFF", "#19C8FF", "#35F0A0", "#FFE84A", "#FF8A2B", "#FF2F45"]
STAR = ["#A56BFF", "#4F9BFF", "#8FE6FF", "#F7F3D0", "#FFE04A", "#FF9A3C", "#FF4F5E"]          # the seven classes O B A F G K M
STYLE = dict(tab_boxes=[[40 + i * 171, 690, 172, 24] for i in range(7)], tab_size=11, body=[60, 120, 1160, 520], font="Segoe UI", NAVY="#1B2436", TEAL="#8FE6FF", ACCENT="#FFE04A", INK="#F2F4F8", MUTED="#B4BBC8", BG="#000000", CARD="#07080C", EDGE="#1B1E27",
             nav_text="#A9B0BE", nav_active_text="#FFFFFF", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#07080C", "#1D3A66", "#2F6BFF"), heat_text="ink", donut_bottom=True, series=["#A56BFF", "#4F9BFF", "#8FE6FF", "#F7F3D0", "#FFE04A", "#FF9A3C", "#FF4F5E", "#5FE08A"])
THIN = "segoeuil.ttf,calibril.ttf"


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def spectrum(n, stops):
    """One row of n pixels that runs smoothly through the colours."""
    row = Image.new("RGB", (n, 1))
    for i in range(n):
        p = i / max(n - 1, 1) * (len(stops) - 1)
        j = min(int(p), len(stops) - 2)
        a, b, t = rgb(stops[j]), rgb(stops[j + 1]), p - int(p) if p < len(stops) - 1 else 1
        t = t * t * (3 - 2 * t)
        row.putpixel((i, 0), tuple(round(u + (v - u) * t) for u, v in zip(a, b)))
    return row


def light(im, layer):
    """Add a layer drawn at one pixel for each unit, as light."""
    im.paste(ImageChops.screen(im, layer.resize(im.size, Image.BICUBIC)))


def quad(im, pts, stops=HUES, power=1.0, blur=1.2, halo=26):
    """A beam between two edges: pts = start of edge A, start of edge B, end of edge B, end of edge A; the colours run from edge A to edge B."""
    layer, n = Image.new("RGB", (W, H)), 260
    d, row = ImageDraw.Draw(layer), spectrum(n, stops)
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = pts
    m = lambda p, q, t: p + (q - p) * t
    for i in range(n):
        t, u = i / n, (i + 1.6) / n
        d.polygon([(m(ax, bx, t), m(ay, by, t)), (m(ax, bx, u), m(ay, by, u)), (m(dx, cx, u), m(dy, cy, u)), (m(dx, cx, t), m(dy, cy, t))], fill=tuple(round(v * power) for v in row.getpixel((i, 0))))
    light(im, layer.filter(ImageFilter.GaussianBlur(halo)).point(lambda v: round(v * .55)))
    light(im, layer.filter(ImageFilter.GaussianBlur(blur)))


def ray(im, x0, y0, x1, y1, width=3):
    layer = Image.new("RGB", (W, H))
    ImageDraw.Draw(layer).line((x0, y0, x1, y1), fill="#FFFFFF", width=width)
    light(im, layer.filter(ImageFilter.GaussianBlur(9)))
    light(im, layer.filter(ImageFilter.GaussianBlur(.8)))


def wedge(im, pts):
    """A glass wedge: nearly clear, with bright edges."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in pts], fill=70)
    im.paste(Image.new("RGB", im.size, "#C9DDF2"), (0, 0), m)
    d = ImageDraw.Draw(im)
    for i, c in zip(range(3), ("#F4FAFF", "#8FA6BF", "#D3E2F2")):
        a, b = pts[i], pts[(i + 1) % 3]
        d.line((a[0] * S, a[1] * S, b[0] * S, b[1] * S), fill=c, width=5)


def glows(im, places):
    layer = Image.new("RGB", (W, H))
    for x, y, r, c in places:
        one = Image.new("RGB", (W, H))
        ImageDraw.Draw(one).ellipse((x - r, y - r, x + r, y + r), fill=c)
        layer = ImageChops.screen(layer, one.filter(ImageFilter.GaussianBlur(r * .9)))
        core = Image.new("RGB", (W, H))
        k = max(r * .22, 1)
        ImageDraw.Draw(core).ellipse((x - k, y - k, x + k, y + k), fill="#FFFFFF")
        layer = ImageChops.screen(layer, core.filter(ImageFilter.GaussianBlur(k * .7)))
    light(im, layer)


def foot(im, st, keys, active):
    """The spectrum along the foot; a dark line for each page, the open page is the bright one."""
    strip = spectrum(W, HUES).resize((W * S, 18 * S))
    im.paste(strip, (0, 668 * S))
    d, rnd = ImageDraw.Draw(im), random.Random(12)
    for _ in range(46):
        x = rnd.random() * W
        d.line((x * S, 668 * S, x * S, 686 * S - 1), fill=tuple(v // 2 for v in strip.getpixel((min(int(x * S), W * S - 1), 0))), width=2)
    for (x, y, w, h), k in zip(st["tab_boxes"], keys):
        c = x + w / 2
        on = k == active
        d.rectangle(((c - 4) * S, 664 * S, (c + 4) * S, 690 * S), fill="#000000")
        if on:
            d.rectangle(((c - 1.6) * S, 656 * S, (c + 1.6) * S, 691 * S), fill="#FFFFFF")


def scene(im, d, st, keys, active, title, data):
    im.paste((0, 0, 0), (0, 0, W * S, H * S))
    big = lambda x, y, s, size, c="#FFFFFF": write(ImageDraw.Draw(im), x, y, s, font(THIN, size), c)
    if active == "overview":
        # the colours stand where the columns of the seven classes stand; the columns are dark lines in the light
        x0, x1, foot_y = 268, 1261, 590
        layer = Image.new("RGB", (W, H))
        step = (x1 - x0) / 7
        row = spectrum(round(step * 6), STAR)
        full = Image.new("RGB", (W, 1))
        for x in range(W):
            full.putpixel((x, 0), row.getpixel((min(max(round(x - x0 - step / 2), 0), row.width - 1), 0)))
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([(216, 400), (W + 40, 90), (W + 40, foot_y), (216, foot_y)], fill=255)
        layer.paste(full.resize((W, H)), (0, 0), mask)
        light(im, layer.filter(ImageFilter.GaussianBlur(34)).point(lambda v: round(v * .5)))
        light(im, layer.filter(ImageFilter.GaussianBlur(1)))
        im.paste((0, 0, 0), (0, foot_y * S, W * S, H * S))
        ray(im, -10, 560, 178, 505, 4)
        wedge(im, [(196, 380), (284, foot_y), (108, foot_y)])
        big(36, 92, "Starlight, sorted", 86)
        for i, (a, b) in enumerate((("O", "violet-blue"), ("B", "blue"), ("A", "blue-white"), ("F", "white"), ("G", "yellow"), ("K", "orange"), ("M", "red"))):
            x = x0 + step * (i + .5)
            write(ImageDraw.Draw(im), x, 612, a, font("segoeui.ttf", 24), STAR[i], "mm")
            write(ImageDraw.Draw(im), x, 638, b, font("segoeui.ttf", 15), "#DDE2EC", "mm")
    elif active == "diagram":
        glows(im, [(70, 610, 26, "#4F9BFF"), (214, 560, 12, "#FF9A3C")])
        quad(im, [(402, -10), (452, -10), (386, 676), (296, 676)])
        big(36, 84, "Hot is blue,", 50)
        big(36, 144, "cool is red", 50)
    elif active == "milky":
        glows(im, [(1190, 40, 20, "#8FE6FF")])
        quad(im, [(1010, 118), (1004, 138), (1290, 330), (1290, 226)])
        ray(im, 800, -10, 998, 122, 3)
        wedge(im, [(1004, 74), (1042, 156), (966, 156)])
        layer = Image.new("RGB", (W, H))
        ImageDraw.Draw(layer).ellipse((90, 372, 890, 424), fill="#26304A")
        light(im, layer.filter(ImageFilter.GaussianBlur(26)))
        big(36, 78, "Blue keeps to the Milky Way", 54)
    elif active == "light":
        quad(im, [(-10, 196), (-10, 246), (1290, 132), (1290, 40)])
        glows(im, [(1130, 28, 10, "#FFE04A")])
        big(36, 72, "Tonight's light is old", 60)
    elif active == "constellations":
        quad(im, [(618, 214), (662, 214), (716, 676), (564, 676)])
        ray(im, 640, -10, 640, 150, 3)
        wedge(im, [(640, 116), (694, 214), (586, 214)])
        big(60, 80, "The bluest", 60, "#8FC0FF")
        write(ImageDraw.Draw(im), 1220, 80, "The reddest", font(THIN, 60), "#FF8F7A", "rm")
    else:
        quad(im, [(560, 30), (560, 38), (1290, 104), (1290, 20)], power=.9)
        big(56, 66, "Star by star" if active == "details" else "About the light", 50)
        ImageDraw.Draw(im).rectangle((40 * S, 108 * S, 1240 * S, 652 * S), fill="#07080C")
    foot(im, st, keys, active)
