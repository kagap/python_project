"""A public sign system: very big white pictograms and arrows on flat blue and yellow, very big numbers, few elements; the pages are the arrows with words of an airport sign, in a yellow column at the right edge."""
import math

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

BLUE, DEEP, YEL, WHITE, INK = "#0A4FB4", "#083C8C", "#FFCB05", "#FFFFFF", "#101418"
HEL = "arialbd.ttf"
STYLE = dict(tab_boxes=[[1128, 66 + i * 86, 140, 40] for i in range(7)], tab_size=14, body=[60, 130, 960, 550], font="Arial", NAVY=BLUE, TEAL="#2F80ED", ACCENT=BLUE, INK=INK, MUTED="#3B4550", BG=WHITE, CARD=WHITE, EDGE=WHITE,
             nav_text=INK, nav_active_text=YEL, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(WHITE, "#9CC3F5", BLUE), heat_text="ink", donut_bottom=True, series=[BLUE, YEL, INK, "#2F80ED", "#7DB2F5", "#B58B00", "#5B6B7C", "#C9DDF7"])
P = lambda q: [(x * S, y * S) for x, y in q]
TURN = dict(overview=90, far=0, access=180, free=45, pit=270, details=0, about=0)              # degrees, against the clock, from "right"


def limb(d, pts, w, c):
    """A thick line with round ends."""
    d.line(P(pts), fill=c, width=round(w * S), joint="curve")
    for x, y in pts:
        oval(d, x, y, w / 2, c)


def arrow(d, cx, cy, r, deg, c):
    a = math.radians(-deg)
    f = lambda x, y: (cx + r * (x * math.cos(a) - y * math.sin(a)), cy + r * (x * math.sin(a) + y * math.cos(a)))
    d.polygon(P([f(-1, -.17), (f(.45, -.17)), f(.45, .17), f(-1, .17)]), fill=c)
    d.polygon(P([f(1, 0), f(.12, -.88), f(-.3, -.88), f(.58, 0), f(-.3, .88), f(.12, .88)]), fill=c)


def man(d, x, y, h, c, gap):
    """x = middle, y = top, h = height; gap = colour of the ground, for the slit between the legs."""
    u = h / 100
    oval(d, x, y + 9 * u, 8.6 * u, c)
    box(d, x - 18 * u, y + 20 * u, 36 * u, 40 * u, c, 7 * u)
    box(d, x - 11 * u, y + 34 * u, 22 * u, 66 * u, c, 4 * u)
    box(d, x - 12.2 * u, y + 28 * u, 1.6 * u, 34 * u, gap); box(d, x + 10.6 * u, y + 28 * u, 1.6 * u, 34 * u, gap)
    box(d, x - .9 * u, y + 60 * u, 1.8 * u, 41 * u, gap)


def woman(d, x, y, h, c, gap):
    u = h / 100
    oval(d, x, y + 9 * u, 8.6 * u, c)
    limb(d, [(x - 12 * u, y + 25 * u), (x - 21 * u, y + 55 * u)], 7 * u, c); limb(d, [(x + 12 * u, y + 25 * u), (x + 21 * u, y + 55 * u)], 7 * u, c)
    box(d, x - 14 * u, y + 20 * u, 28 * u, 14 * u, c, 6 * u)
    d.polygon(P([(x - 8 * u, y + 26 * u), (x + 8 * u, y + 26 * u), (x + 19 * u, y + 71 * u), (x - 19 * u, y + 71 * u)]), fill=c)
    box(d, x - 9 * u, y + 66 * u, 7.6 * u, 34 * u, c, 3 * u); box(d, x + 1.4 * u, y + 66 * u, 7.6 * u, 34 * u, c, 3 * u)


def runner(d, x, y, h, c):
    u = h / 100; f = lambda *q: [(x + a * u, y + b * u) for a, b in q]
    oval(d, x + 14 * u, y + 9 * u, 8.6 * u, c)
    limb(d, f((6, 26), (-4, 55)), 15 * u, c)
    limb(d, f((8, 24), (24, 38), (37, 31)), 7 * u, c); limb(d, f((3, 24), (-17, 27), (-25, 43)), 7 * u, c)
    limb(d, f((-2, 57), (17, 68), (13, 93), (22, 95)), 9 * u, c); limb(d, f((-6, 57), (-12, 76), (-34, 80), (-37, 73)), 9 * u, c)


def wheel(d, x, y, h, c):
    u = h / 100; f = lambda *q: [(x + a * u, y + b * u) for a, b in q]
    oval(d, x - 8 * u, y + 9 * u, 8.6 * u, c)
    d.arc(((x - 34 * u) * S, (y + 40 * u) * S, (x + 24 * u) * S, (y + 98 * u) * S), 20, 262, fill=c, width=round(7.5 * u * S))
    limb(d, f((-7, 27), (-4, 60), (22, 60), (34, 88), (42, 85)), 9.5 * u, c); limb(d, f((-5, 41), (18, 41)), 7 * u, c)


def roll(d, x, y, r, c, gap):
    """Toilet paper from the side, with its sheet hanging down."""
    box(d, x - r, y, r * .8, r * 2.05, c)
    oval(d, x, y, r, c)
    for q in (.84, .7, .56):
        d.arc(((x - r * q) * S, (y - r * q) * S, (x + r * q) * S, (y + r * q) * S), 200, 520, fill=gap, width=round(2.5 * S))
    oval(d, x, y, r * .3, gap)
    for k in range(5):
        box(d, x - r * (.96 - k * .15), y + r * 1.52, r * .07, 3, gap)


def scene(im, d, st, keys, active, title, data):
    big = lambda x, y, t, s, c, w=1000: write(d, x, y, t, fit(d, t, HEL, s, w), c)
    box(d, 0, 0, W, H, dict(overview=BLUE, far=YEL, access=BLUE, free=WHITE, pit=YEL).get(active, WHITE))
    if active == "overview":
        woman(d, 118, 330, 340, WHITE, BLUE); man(d, 296, 330, 340, WHITE, BLUE); box(d, 204, 330, 6, 340, WHITE)
        big(40, 62, "Toilets, Australia", 44, WHITE, 420)
    elif active == "far":
        runner(d, 196, 366, 300, INK); arrow(d, 390, 540, 52, 0, INK)
        big(52, 62, "The farthest point from a toilet on the map", 34, INK, 980)
    elif active == "access":
        wheel(d, 200, 160, 460, WHITE)
        big(430, 66, "Can a wheelchair get in?", 46, WHITE, 640)
    elif active == "free":
        box(d, 0, 0, W, 470, BLUE); roll(d, 930, 190, 128, WHITE, BLUE)
        big(52, 64, "Bring no coins", 46, WHITE, 640)
    elif active == "pit":
        box(d, 0, 470, W, 250, INK)
        box(d, 84, 190, 220, 280, INK); d.polygon(P([(56, 200), (194, 108), (332, 200)]), fill=INK); box(d, 118, 226, 152, 244, YEL)      # the little house over the hole
        oval(d, 194, 290, 27, INK); oval(d, 206, 283, 23, YEL); oval(d, 250, 366, 6, INK); box(d, 150, 470, 88, 190, YEL, 0); arrow(d, 194, 566, 60, 270, INK)
        big(400, 62, "A hole in the ground?", 46, INK, 660)
    else:
        box(d, 0, 0, 1100, 106, BLUE); big(60, 54, "All the rows" if active == "details" else "Information", 46, WHITE, 800)
        (woman if active == "details" else man)(d, 1030, 14, 80, WHITE, BLUE)
    box(d, 1088, 0, W - 1088, H, YEL); box(d, 1080, 0, 8, H, INK)
    for k, (x, y, w, h) in zip(keys, tabs(st, len(keys))):
        on = k == active
        if on:
            box(d, 1088, y - 16, W - 1088, h + 32, INK)
        arrow(d, 1110, y + h / 2, 13, TURN.get(k, 0), YEL if on else INK)
        if not on:
            box(d, 1088, y + h + 22, W - 1088, 2, INK)
