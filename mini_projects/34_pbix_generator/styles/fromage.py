"""A cheese board on a checked cloth: wedges, a mouse, grapes, and the pages are round paper labels (cheese)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

BROWN = "#5B2E12"
COL = ["#C0392B", "#1F6FB2", "#2E8B57", "#7D3C98", "#D2691E", "#0F8B8D", "#B03A6B"]
STYLE = dict(tabs=dict(x=24, y=68, w=164, h=40, dx=177, dy=0), top=130, font="Georgia", NAVY=BROWN, TEAL="#1F6FB2", ACCENT="#C0392B", INK="#3B2415", MUTED="#7A6250", BG="#FFF8E7", CARD="#FFFFFF",
             EDGE="#EBD8AE", nav_text="#3B2415", nav_active_text="#FFFFFF", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFFFF", "#FFE08A", "#F4A259"), heat_text="ink", donut_bottom=True, series=["#F2A900", "#1F6FB2", "#C0392B", "#2E8B57", "#7D3C98", "#D2691E", "#0F8B8D", "#B03A6B", "#8A9A5B", "#8D7B6C"])


def ell(d, cx, cy, a, b, c):
    d.ellipse(((cx - a) * S, (cy - b) * S, (cx + a) * S, (cy + b) * S), fill=c)


def wedge(d, x, y, w, h, top, face, rind, holes=()):
    poly(d, ((x, y - h * 0.62), (x + w, y - h), (x + w, y - h * 0.36), (x, y)), face)
    poly(d, ((x, y - h * 0.62), (x + w * 0.62, y - h * 1.42), (x + w, y - h)), top)
    poly(d, ((x + w * 0.62, y - h * 1.42), (x + w, y - h), (x + w, y - h * 0.36), (x + w * 1.04, y - h * 0.4), (x + w * 1.04, y - h * 1.04), (x + w * 0.64, y - h * 1.48)), rind)
    for a, b, r in holes:
        ell(d, x + w * a, y - h * b, r, r * 0.85, rind)


def wheel(d, x, y, a, b, h, top, side, cut):
    ell(d, x, y, a, b, side)
    box(d, x - a, y - h, 2 * a, h, side)
    ell(d, x, y - h, a, b, top)
    poly(d, ((x, y - h), (x + a * 0.25, y - h + b * 0.97), (x + a * 0.92, y - h + b * 0.4)), cut)
    poly(d, ((x, y - h), (x + a * 0.25, y - h + b * 0.97), (x + a * 0.25, y + b * 0.9), (x, y - 1)), "#FFF3CF")


def mouse(d, x, y):
    d.arc(((x + 12) * S, (y - 16) * S, (x + 46) * S, (y + 4) * S), 20, 175, fill="#C98B9B", width=2 * S)
    ell(d, x + 6, y - 9, 16, 10, "#8E8E99")
    ell(d, x - 10, y - 12, 10, 8, "#9C9CA8")
    poly(d, ((x - 14, y - 18), (x - 25, y - 9), (x - 12, y - 5)), "#9C9CA8")
    oval(d, x - 25, y - 9, 2.2, "#E8637F")
    oval(d, x - 5, y - 21, 6.5, "#8E8E99")
    oval(d, x - 5, y - 21, 4, "#F0B6C2")
    oval(d, x - 14, y - 13, 1.6, "#2B1B10")
    for q in (-3, 1):
        d.line((((x - 22) * S, (y - 8) * S), ((x - 32) * S, (y - 8 + q * 2) * S)), fill="#5F5F6B", width=S)
    ell(d, x + 10, y, 6, 2, "#C98B9B")
    ell(d, x - 8, y - 1, 4, 2, "#C98B9B")


def grapes(d, x, y, c, light):
    d.line(((x * S, (y - 24) * S), ((x + 5) * S, (y - 33) * S)), fill="#6B4A23", width=2 * S)
    ell(d, x + 13, y - 29, 10, 5, "#5DA130")
    for r, n in enumerate((4, 4, 3, 2, 1)):
        for k in range(n):
            px, py = x + (k - (n - 1) / 2) * 9, y - 24 + r * 7
            oval(d, px, py, 5, c)
            oval(d, px - 1.5, py - 1.6, 1.4, light)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, 120, "#FFFFFF")          # the checked cloth
    for q in range(0, W, 24):
        box(d, q, 0, 12, 120, "#F9D5D0")
    for q in range(0, 120, 24):
        box(d, 0, q, W, 12, "#F6C4BD")
    for q in range(0, W, 24):
        for r in range(0, 120, 24):
            box(d, q, r, 12, 12, "#E98B80")
    box(d, 12, 9, 640, 45, "#8A5A2B", 10)
    box(d, 12, 7, 640, 43, "#FFF3D6", 10, "#C58A3F", 2)
    write(d, 30, 29, title, fit(d, title, "georgiab.ttf,georgia.ttf", 25, 604), BROWN)
    box(d, 690, 34, 575, 26, "#8A5A2B", 9)          # the board
    box(d, 690, 31, 575, 24, "#C98F4E", 9)
    for q, r in ((36, 520), (42, 470), (48, 540)):
        box(d, 705, q, r, 1, "#B27A3C")
    oval(d, 1247, 43, 5, "#FFFFFF")
    wedge(d, 712, 47, 66, 27, "#FFE27A", "#FFCE3A", "#E8A317", ((0.3, 0.45, 4), (0.62, 0.72, 5), (0.82, 0.5, 3)))
    wheel(d, 832, 40, 32, 11, 16, "#FFFDF4", "#EDE3CB", "#FBE7A2")
    wedge(d, 884, 48, 58, 24, "#F3F1E2", "#EFEBD2", "#C9C2A0", ())
    for a, b in ((0.25, 0.45), (0.45, 0.6), (0.6, 0.4), (0.78, 0.78), (0.35, 0.95), (0.85, 0.5), (0.6, 1.1)):          # the blue one
        ell(d, 884 + 58 * a, 48 - 24 * b, 3, 1.7, "#3E6FA3")
    wheel(d, 985, 41, 27, 9, 20, "#D7402F", "#B22A1C", "#FFD86B")
    grapes(d, 1046, 43, "#6C3483", "#B98AD0")
    grapes(d, 1090, 44, "#8DB600", "#D7EC8A")
    wedge(d, 1112, 49, 44, 20, "#F7A14A", "#F08A24", "#B85C0E")
    mouse(d, 1192, 46)
    poly(d, ((1155, 49), (1167, 41), (1169, 49)), "#FFCE3A")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i % 7]
        ell(d, x + w / 2 + 1, y + h / 2 + 2.5, w / 2, h / 2, "#B5695F")
        ell(d, x + w / 2, y + h / 2, w / 2, h / 2, c)
        ell(d, x + w / 2, y + h / 2, w / 2 - 3, h / 2 - 3, "#FFE9A8" if on else "#FFFFFF")
        ell(d, x + w / 2, y + h / 2, w / 2 - 4.5, h / 2 - 4.5, c if on else "#FFF6DC")
        for e in (x + 15, x + w - 15):
            for t in range(5):
                a = math.radians(t * 72 - 90)
                oval(d, e + 3 * math.cos(a), y + h / 2 + 3 * math.sin(a), 1.7, "#FFE9A8" if on else c)
    box(d, 0, 118, W, H, st["BG"])
