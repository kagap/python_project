"""A street in Toronto by day: bicycles in many colours at their posts, one post with only a front wheel left; every page is a padlock with its shackle (bicycle thefts)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

NAVY = "#1F2D3A"
COL = ["#E0233E", "#1C86B8", "#F2BE22", "#2E9E5B", "#7E57C2", "#F28C1B", "#D63A8B"]
STYLE = dict(tabs=dict(x=26, y=84, w=156, h=32, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=NAVY, TEAL="#2E9E5B", ACCENT="#E0233E", INK="#1F2D3A", MUTED="#5B6B77", BG="#EAF6EF", CARD="#FFFFFF",
             EDGE="#BFE0CC", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#1F2D3A", "#FFFFFF", "#FFFFFF", "#1F2D3A", "#FFFFFF"], nav_active_text="#1F2D3A", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFE08A", "#F58A6B"), heat_text="ink", donut_bottom=True, series=["#E0233E", "#3FA7D6", "#F2BE22", "#2E9E5B", "#7E57C2", "#F28C1B", "#E0489A", "#1FA8A0"])


def line(d, a, b, c, w):
    d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=c, width=max(1, round(w * S)))


def ring(d, x, y, r, c, w):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=c, width=max(1, round(w * S)))


def wheel(d, x, y, r):
    for i in range(6):
        a = i * math.pi / 6
        line(d, (x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a)), "#A9B7C0", 0.5)
    ring(d, x, y, r, NAVY, 1.8)
    oval(d, x, y, 1.6, NAVY)


def bike(d, x, y, c, k=1.0):
    """x, y = the ground under the rear wheel."""
    p = lambda a, b: (x + a * k, y - b * k)
    r = 11 * k
    rear, front, crank, seat, head = p(0, 11), p(36, 11), p(15, 11), p(10, 27), p(31, 27)
    wheel(d, *rear, r)
    wheel(d, *front, r)
    for a, b in ((rear, crank), (rear, seat), (seat, crank), (crank, head), (seat, head), (head, front)):
        line(d, a, b, c, 2.4 * k)
    line(d, seat, p(9, 31), NAVY, 1.6)
    line(d, p(4, 31), p(13, 31), NAVY, 2.6)
    line(d, head, p(30, 32), c, 2)
    line(d, p(30, 32), p(36, 33), NAVY, 2)
    ring(d, *crank, 3.2 * k, NAVY, 1.4)


def post(d, x, y):
    """The ring and post bike stand of the city."""
    line(d, (x, y), (x, y - 32), "#5B6B77", 3)
    ring(d, x, y - 24, 7, "#5B6B77", 2.4)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 60, "#BDE7F5", "#F4FBF6")
    oval(d, 612, 16, 9, "#FFD34D")
    x = 660
    for i, h in enumerate((20, 28, 16, 34, 24, 30, 18, 26, 36, 22, 30, 16, 26, 20, 32, 24, 18, 28, 22, 34, 20, 26, 16, 24)):          # the towers of the city
        w = 18 + (i * 5) % 10
        box(d, x, 62 - h, w, h, ("#CFE6DD", "#BFDCE6", "#DCEBD3", "#E6DDEB")[i % 4])
        x += w + 2
    box(d, 1012, 6, 3, 56, "#9DB9C6")                                                         # the tall tower
    oval(d, 1013.5, 24, 7, "#9DB9C6")
    box(d, 1005, 23, 17, 4, "#E0233E", 2)
    poly(d, ((1009, 62), (1012, 34), (1015, 34), (1018, 62)), "#9DB9C6")
    box(d, 0, 62, W, 58, "#CBD6D3")
    box(d, 0, 62, W, 3, "#8FA19E")
    for i, q in enumerate((664, 748, 832, 1000, 1084, 1168)):
        post(d, q + 50, 64)
        bike(d, q, 64, ("#E0233E", "#1C86B8", "#F28C1B", "#2E9E5B", "#D63A8B", "#7E57C2")[i], 1.0)
    post(d, 966, 64)                                                                          # only the wheel is left
    wheel(d, 954, 53, 11)
    line(d, (958, 45), (966, 41), "#F2BE22", 2.4)
    write(d, 24, 31, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 28, 565), NAVY)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i]
        up = 7 if on else 0                                                                    # the open page is an open lock
        cx = x + 24
        d.arc([(cx - 11) * S, (y - 13 - up) * S, (cx + 11) * S, (y + 9 - up) * S], 180, 360, fill="#5B6B77", width=round(4 * S))
        line(d, (cx - 9.2, y - 3 - up), (cx - 9.2, y + 3), "#5B6B77", 4)
        line(d, (cx + 9.2, y - 3 - up), (cx + 9.2, y + (3 if not on else -7)), "#5B6B77", 4)
        box(d, x + 1.5, y + 2, w, h, "#93A5A1", 8)
        box(d, x, y, w, h, "#FFFFFF" if on else c, 8, c, 3 if on else 1)
        kx, kc = x + w - 14, c if on else st["nav_texts"][i]                                   # the keyhole
        oval(d, kx, y + 13, 3.2, kc)
        poly(d, ((kx - 1.3, y + 13), (kx + 1.3, y + 13), (kx + 2.6, y + 23), (kx - 2.6, y + 23)), kc)
    box(d, 0, 122, W, H, st["BG"])
