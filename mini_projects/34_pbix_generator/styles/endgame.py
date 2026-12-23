"""A rainbow chessboard that runs off the page, with the last few pieces on it; the pages are coloured squares (chess puzzles)."""
from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

HUE = ["#FF5D73", "#FF9F1C", "#FFD23F", "#3DDC97", "#2EC4F1", "#6C7BFF", "#D65DF2"]
STYLE = dict(tabs=dict(x=22, y=74, w=160, h=36, dx=178, dy=0), top=130, font="Verdana", NAVY="#1D2B64", TEAL="#0E9AA7", ACCENT="#E8436E", INK="#1B2140", MUTED="#5F6788", BG="#F1FBF8", CARD="#FFFFFF", EDGE="#C9E9E1",
             nav_text="#141A38", nav_active_text="#FFFFFF", radius=4, border=1, dark=False, title_card=False, top_slicers=False, callout="ACCENT", heat=("#FFFBE0", "#FFC46B", "#FF7F93"), heat_text="ink", donut_bottom=True,
             series=["#E8436E", "#2EA8DF", "#F59E0B", "#22B07D", "#6C63FF", "#C44DDB", "#94A3B8", "#0E9AA7"])
DARK = "#1B2140"


def pawn(d, x, y, k, c):
    oval(d, x, y - 27 * k, 7 * k, c); box(d, x - 8 * k, y - 20 * k, 16 * k, 3 * k, c, 1)
    poly(d, [(x - 4 * k, y - 18 * k), (x + 4 * k, y - 18 * k), (x + 8 * k, y - 5 * k), (x - 8 * k, y - 5 * k)], c); box(d, x - 11 * k, y - 5 * k, 22 * k, 5 * k, c, 2)


def rook(d, x, y, k, c):
    for i in (-10, -3, 4):
        box(d, x + i * k, y - 38 * k, 6 * k, 7 * k, c)
    box(d, x - 10 * k, y - 32 * k, 20 * k, 6 * k, c); box(d, x - 7 * k, y - 27 * k, 14 * k, 22 * k, c); box(d, x - 12 * k, y - 5 * k, 24 * k, 5 * k, c, 2)


def king(d, x, y, k, c):
    box(d, x - 1.7 * k, y - 50 * k, 3.4 * k, 12 * k, c); box(d, x - 5 * k, y - 47 * k, 10 * k, 3.2 * k, c)
    poly(d, [(x - 11 * k, y - 37 * k), (x, y - 40 * k), (x + 11 * k, y - 37 * k), (x + 6 * k, y - 22 * k), (x - 6 * k, y - 22 * k)], c)
    poly(d, [(x - 5 * k, y - 22 * k), (x + 5 * k, y - 22 * k), (x + 10 * k, y - 5 * k), (x - 10 * k, y - 5 * k)], c); box(d, x - 13 * k, y - 5 * k, 26 * k, 5 * k, c, 2)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 122, "#FFF1C9", "#FFE0D2")
    edge = lambda r, i: 700 + (i - 0.0) * (46 + r * 7) - r * 26                # the board in perspective: the nearer row is wider
    ys = [18, 32, 49, 68]
    for r in range(3):
        for i in range(13):
            c = HUE[(i + r * 2) % 7] if (i + r) % 2 == 0 else "#FFFFFF"
            poly(d, [(edge(r, i), ys[r]), (edge(r, i + 1), ys[r]), (edge(r + 1, i + 1), ys[r + 1]), (edge(r + 1, i), ys[r + 1])], c)
    for f, x, y, k, c in ((king, 812, 58, 1.0, DARK), (pawn, 905, 44, 0.95, DARK), (rook, 985, 60, 1.05, "#E8436E"), (pawn, 1068, 46, 1.0, "#0E9AA7"), (king, 1148, 60, 1.05, "#6C3BD1"), (pawn, 1226, 58, 1.05, DARK)):
        f(d, x, y, k, c)
    write(d, 28, 36, title, fit(d, title, "verdanab.ttf,seguisb.ttf", 24, 590), DARK)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on = k == active
        box(d, x + 3, y + 3, w, h, "#E3B9A8" if not on else "#B98BA0", 3)
        box(d, x, y, w, h, DARK if on else HUE[i % 7], 3)
        for a in range(3):
            for b in range(3):
                if (a + b) % 2 == 0:
                    box(d, x + 5 + a * 5, y + 10.5 + b * 5, 5, 5, HUE[i % 7] if on else "#FFFFFF")
    box(d, 0, 122, W, H, st["BG"])
