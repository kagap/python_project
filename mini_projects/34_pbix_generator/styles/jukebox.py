"""A 1950s jukebox in a diner: arcs of coloured neon tubes, a spinning record and a chequered floor; the pages are the coloured selection buttons (radio stations)."""
import math

from pbiart_scenes import H, S, W, box, fit, gradient, oval, tabs, write

COL = ["#FF4F79", "#FF9F1C", "#FFD93D", "#4ADE80", "#38BDF8", "#A78BFA", "#F9A8D4"]
STYLE = dict(tabs=dict(x=22, y=70, w=160, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#4A0E2E", TEAL="#0E9AA7", ACCENT="#E11D62", INK="#3B1530", MUTED="#7A5A70", BG="#FFF4E6", CARD="#FFFFFF",
             EDGE="#F3D3C0", nav_text="#2B0B1F", nav_active_text="#2B0B1F", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFF7ED", "#FFC46B", "#FF6F91"), heat_text="ink", donut_bottom=True,
             series=["#E11D62", "#0E9AA7", "#FF9F1C", "#7C5CE0", "#2FA84F", "#2F80ED", "#D9A400", "#C04CC8"])


def ring(d, cx, cy, r, c, w):
    d.arc(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), 180, 360, fill=c, width=round(w * S))


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 116, "#6B1140", "#2D0B2E")
    for i, c in enumerate(("#FF4F79", "#FF9F1C", "#FFE066", "#4ADE80", "#38BDF8", "#A78BFA")):        # the neon arch
        ring(d, 1010, 66, 118 - i * 9, c, 5.5)
    oval(d, 1010, 62, 40, "#14060F")                                                                    # the record
    for r in (35, 30, 25, 20):
        d.ellipse(((1010 - r) * S, (62 - r) * S, (1010 + r) * S, (62 + r) * S), outline="#4B2A40", width=S)
    oval(d, 1010, 62, 13, "#FFD93D")
    oval(d, 1010, 62, 2.6, "#14060F")
    for x0, c in ((800, "#FFD93D"), (1192, "#4ADE80")):                                                # notes
        for k in range(2):
            x, y = x0 + k * 34, 40 - k * 10
            oval(d, x, y, 6, COL[(k * 3 + (x0 > 1000)) % 7])
            d.line(((x + 5) * S, y * S, (x + 5) * S, (y - 24) * S), fill=COL[(k * 3 + (x0 > 1000)) % 7], width=round(2.6 * S))
            d.line(((x + 5) * S, (y - 24) * S, (x + 15) * S, (y - 17) * S), fill=COL[(k * 3 + (x0 > 1000)) % 7], width=round(3.4 * S))
    box(d, 0, 62, W, 52, "#C9CED8")                                                                     # the chrome panel
    box(d, 0, 62, W, 3, "#FFFFFF")
    box(d, 0, 109, W, 4, "#8D93A3")
    write(d, 24, 31, title, fit(d, title, "trebucbd.ttf,arialbd.ttf", 27, 740), "#FFF4E6")
    for (x, y, w, h), k, c in zip(tabs(st, len(keys)), keys, COL):
        on = k == active
        box(d, x + 1, y + 4, w, h, "#6C7384", 9)
        box(d, x, y + (2 if on else 0), w, h, c, 9, "#FFFFFF" if not on else "#2B0B1F", 3)
        if on:
            oval(d, x + 15, y + h / 2 + 2, 4.5, "#2B0B1F")
    for i in range(math.ceil(W / 16)):                                                                 # the chequered edge of the floor
        for j in range(1):
            box(d, i * 16, 113 + j * 6, 16, 7, "#2B0B1F" if (i + j) % 2 else "#FFFFFF")
    box(d, 0, 120, W, H, st["BG"])
