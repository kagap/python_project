"""Op art in black and white: a chessboard that swells, falls into a hole, waves and turns into rings, with acid green for the answer; the pages are the squares a knight visits on a narrow board at the left."""
import numpy as np
from PIL import Image

from pbiart_scenes import H, S, W, box, fit, font, oval, poly, tabs, write

INK, ACID, PAPER = "#0A0A0A", "#B4FF00", "#FFFFFF"
Q = H / 13                                                # one square of the knight's board: 13 rows, two columns
HEAVY, PLAIN = "GILSANUB.TTF,ariblk.ttf", "arialbd.ttf"
STYLE = dict(tab_boxes=[[(i % 2) * Q, 2 * i * Q, Q, Q] for i in range(7)], tab_size=9.5, donut_bottom=True, body=[150, 118, 960, 570], font="Arial", NAVY=INK, TEAL=INK, ACCENT="#5E8C00", INK=INK, MUTED="#3A3A3A", BG=PAPER, CARD=PAPER, EDGE=PAPER,
             nav_text=PAPER, nav_texts=[PAPER, INK], nav_active_text=INK, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFFFFF", "#D9FF80", "#B4FF00"), heat_text="ink", series=[ACID, INK, "#7A7A7A", "#BDBDBD", "#4A4A4A", "#E0E0E0", "#5E8C00", "#2A2A2A"])


def field(im, x, y, w, h, rule, a=INK, b=PAPER):
    """Paint a box by a rule that says for every point of the page whether it is dark."""
    xs, ys = np.meshgrid((np.arange(round(w * S)) + 0.5) / S + x, (np.arange(round(h * S)) + 0.5) / S + y)
    rgb = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.uint8) for c in (a, b)]
    im.paste(Image.fromarray(np.where(rule(xs, ys)[..., None], *rgb)), (round(x * S), round(y * S)))


def odd(u, v):
    return (np.floor(u) + np.floor(v)) % 2 == 1


def ball(cx, cy, r, cell, zoom):
    """A chessboard with a ball under it: the middle square is swollen."""
    def rule(x, y):
        dx, dy = x - cx, y - cy
        t = np.clip(np.hypot(dx, dy) / r, 1e-6, 1)
        k = np.where(t < 1, (np.arcsin(t) / (np.pi / 2)) ** zoom / t, 1)
        return odd(dx * k / cell + 0.5, dy * k / cell + 0.5)
    return rule


def hole(d, cx, cy, cell, depth, soft, sub=6):
    """A white and black board seen at an angle that sinks into a funnel, painted from the back to the front."""
    q = cell / sub
    at = lambda u, v: (cx + u, cy + v * 0.5 + depth / (np.hypot(u, v) + soft))
    for j in range(-9 * sub, 9 * sub):
        for i in range(-13 * sub, 13 * sub):
            u, v = i * q, j * q
            deep = np.hypot(u + q / 2, v + q / 2)
            on = odd(np.float64(i // sub), np.float64(j // sub)) and deep > 15
            poly(d, [at(u, v), at(u + q, v), at(u + q, v + q), at(u, v + q)], PAPER if on else INK)


def wave(cell, amp):
    return lambda x, y: np.floor((x + amp * np.sin(y / 74 + 0.9 * np.sin(y / 170)) * (0.6 + 0.4 * np.sin(x / 90))) / cell) % 2 == 1


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, PAPER)
    x0 = 2 * Q
    if active == "overview":
        field(im, x0, 0, 540, H, ball(376, 268, 262, 46, 1.75))
        # the swollen middle square, painted over in green
        f = ball(376, 268, 262, 46, 1.75)
        xs, ys = np.meshgrid((np.arange(400 * S) + 0.5) / S + 176, (np.arange(400 * S) + 0.5) / S + 68)
        t = np.clip(np.hypot(xs - 376, ys - 268) / 262, 1e-6, 1)
        k = (np.arcsin(t) / (np.pi / 2)) ** 1.75 / t
        mask = (np.abs((xs - 376) * k) < 23) & (np.abs((ys - 268) * k) < 23)
        im.paste(Image.new("RGB", (400 * S, 400 * S), ACID), (176 * S, 68 * S), Image.fromarray((mask * 255).astype(np.uint8)))
        write(d, 376, 262, "f7", font(HEAVY, 122), INK, "mm")
        box(d, x0, 540, 540, 180, INK)
        write(d, 134, 574, "THE HOT SQUARE", fit(d, "THE HOT SQUARE", HEAVY, 42, 500), PAPER)
        box(d, 650, 0, 630, H, PAPER)
        for i in range(8):                                # the calm board under the dots
            for j in range(8):
                if (i + j) % 2 == 1:
                    box(d, 684 + i * 70, 44 + j * 70, 70, 70, "#DDDDDD")
            write(d, 684 + i * 70 + 35, 622, "abcdefgh"[i], font(PLAIN, 15), INK, "mm")
            write(d, 670, 44 + i * 70 + 35, str(8 - i), font(PLAIN, 15), INK, "mm")
        box(d, 682, 42, 564, 564, None, outline=INK, line=2)
    elif active == "rating":
        box(d, x0, 0, W, H, INK)
        hole(d, 960, 96, 46, 5600, 26)
        poly(d, [(x0, 0), (740, 0), (620, 330), (x0, 330)], INK)
        box(d, x0, 330, W, H, INK)
        for i, (a, c) in enumerate((("MATES ARE", ACID), ("EASY.", ACID), ("SMALL GAINS", PAPER), ("ARE HARD.", PAPER))):
            write(d, 136, 52 + i * 54, a, font(HEAVY, 41), c)
    elif active == "motifs":
        field(im, 700, 0, 580, H, wave(21, 34))
        poly(d, [(782, 300), (1280, 262), (1280, 720), (782, 720)], INK)
        write(d, 136, 48, "CASTLING", font(HEAVY, 54), INK)
        write(d, 136, 98, "is the hardest trick to see", font(HEAVY, 23), INK)
    elif active == "mates":
        cx, cy = 455, 360
        field(im, x0, 0, 760, H, lambda x, y: (np.floor(np.hypot(x - cx, y - cy) / 17) + (np.floor(np.arctan2(y - cy, x - cx) / (np.pi / 12)))) % 2 == 1)
        oval(d, cx, cy, 292, PAPER)
        queen(d, cx, cy - 84, 1.05)
        box(d, 178, 606, 214, 36, PAPER, 0, INK, 2)
        box(d, 838, 0, W, H, PAPER)
        write(d, 862, 56, "61%", font(HEAVY, 76), INK)
        box(d, 862, 100, 388, 8, ACID)
    elif active == "openings":
        box(d, x0, 0, W, H, ACID)
        field(im, 868, 0, 412, 334, lambda x, y: odd((x + 60 * np.sin(y / 115)) / 40, (y + 22 * np.sin(x / 60)) / 40), INK, ACID)
        write(d, 136, 44, "WHO HAS THE", font(HEAVY, 36), INK)
        write(d, 136, 90, "WINNING MOVE?", font(HEAVY, 36), INK)
        box(d, 868, 334, 412, 386, INK)
    else:
        field(im, 1140, 0, 140, H, lambda x, y: odd((x + 26 * np.sin(y / 80)) / 35, (y + 18 * np.sin(x / 40)) / 40))
        write(d, 150, 62, title.upper(), fit(d, title.upper(), HEAVY, 38, 940), INK)
        box(d, 150, 96, 960, 5, INK)
    for j in range(13):                                   # the knight's board
        for i in range(2):
            box(d, i * Q, j * Q, Q + 0.4, Q + 0.4, INK if (i + j) % 2 == 0 else PAPER)
    for k, (x, y, w, h) in zip(keys, tabs(st, len(keys))):
        if k == active:
            box(d, x, y, w + 0.4, h + 0.4, ACID)
    box(d, x0, 0, 2, H, INK)


def queen(d, cx, cy, s):
    p = lambda *q: [(cx + x * s, cy + y * s) for x, y in q]
    poly(d, p((-34, 26), (-46, -22), (-24, 2), (-18, -36), (0, -4), (18, -36), (24, 2), (46, -22), (34, 26)), INK)
    for x, y in ((-46, -27), (-18, -42), (18, -42), (46, -27)):
        oval(d, cx + x * s, cy + y * s, 5.5 * s, INK)
    box(d, cx - 34 * s, cy + 30 * s, 68 * s, 7 * s, ACID)
    box(d, cx - 40 * s, cy + 41 * s, 80 * s, 11 * s, INK, 3)
