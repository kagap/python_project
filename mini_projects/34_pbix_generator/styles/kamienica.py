"""A Polish market square: the pages are the fronts of colourful town houses with different gables, a trumpeter plays from the church tower (monuments of Poland)."""
from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

BRICK, INK = "#A8442F", "#3A2418"
COL = ["#C8452F", "#E8A317", "#2E8B7A", "#3F6FB5", "#B5477D", "#7A9A2E", "#7B5AA6"]
STYLE = dict(tabs=dict(x=21, y=84, w=177, h=34, dx=177, dy=0), top=130, font="Georgia", NAVY=INK, TEAL="#2E8B7A", ACCENT="#B83A26", INK=INK, MUTED="#75604F", BG="#FBF3E4", CARD="#FFFFFF",
             EDGE="#E4D2B4", nav_text="#FFFFFF", nav_texts=["#FFFFFF", INK, "#FFFFFF", "#FFFFFF", "#FFFFFF", INK, "#FFFFFF"], nav_active_text=INK, radius=6, border=1, dark=False, title_card=False, top_slicers=False,
             callout="ACCENT", heat=("#FFFDF8", "#F9D27A", "#EE8A5A"), heat_text="ink", donut_bottom=True, series=["#C8452F", "#E8A317", "#2E8B7A", "#3F6FB5", "#B5477D", "#7A9A2E", "#7B5AA6", "#1FA3C4", "#8C5A2B", "#6B7480"])


def gable(d, i, x, w, y, c):
    """Seven roofs: stepped, triangular, bell-shaped, attic with merlons, round, two steps, mansard. y = the foot of the gable."""
    m, k = x + w / 2, i % 7
    if k == 0:
        for j in range(5):
            box(d, x + 14 + j * 15, y - 7 * (j + 1), w - 28 - j * 30, 8, c)
    elif k == 1:
        poly(d, ((x + 4, y), (m, y - 35), (x + w - 4, y)), "#8E3B28")
        poly(d, ((x + 20, y), (m, y - 28), (x + w - 20, y)), c)
    elif k == 2:
        box(d, x + 18, y - 14, w - 36, 15, c, 6)
        box(d, x + 42, y - 27, w - 84, 20, c, 7)
        oval(d, m, y - 29, 9, c)
    elif k == 3:
        box(d, x + 5, y - 17, w - 10, 18, c)
        for j in range(9):
            box(d, x + 8 + j * 18.4, y - 26, 10, 11, c, 3)
    elif k == 4:
        d.pieslice(((x + 26) * S, (y - 32) * S, (x + w - 26) * S, (y + 34) * S), 180, 360, fill=c)
    elif k == 5:
        box(d, x + 12, y - 16, w - 24, 17, c)
        poly(d, ((x + 45, y - 15), (m, y - 36), (x + w - 45, y - 15)), c)
        for e in (x + 20, x + w - 20):
            oval(d, e, y - 19, 4.5, c)
    else:
        poly(d, ((x + 5, y), (x + 24, y - 26), (x + w - 24, y - 26), (x + w - 5, y)), "#5B4A66")
        box(d, m - 20, y - 21, 40, 22, c, 4)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 118, "#9FD0EA", "#FFF1D6")
    for x, y, r in ((610, 22, 9), (622, 17, 12), (637, 22, 10), (780, 12, 7), (790, 9, 9), (801, 13, 7)):          # clouds
        oval(d, x, y, r, "#FFFFFF")
    for x, w, h, c in ((880, 34, 44, "#D9C2A0"), (918, 26, 36, "#E5CFAE"), (1168, 40, 40, "#D9C2A0"), (1212, 30, 50, "#E5CFAE")):      # roofs far away
        box(d, x, 74 - h + 14, w, h, c)
        poly(d, ((x - 3, 88 - h), (x + w / 2, 76 - h), (x + w + 3, 88 - h)), "#C58A66")
    x = 1010                                                                                 # the church with two unequal towers
    t = 9                                                                                     # everything of the church stands this much lower
    box(d, x + 34, 34 + t, 62, 60, "#B9553D")
    poly(d, ((x + 30, 36 + t), (x + 65, 14 + t), (x + 100, 36 + t)), "#7C4A3A")
    box(d, x, 20 + t, 36, 70, BRICK)
    poly(d, ((x + 1, 21 + t), (x + 18, 1 + t), (x + 35, 21 + t)), "#4C7A6D")
    box(d, x + 96, 30 + t, 32, 60, BRICK)
    d.pieslice(((x + 97) * S, (18 + t) * S, (x + 127) * S, (44 + t) * S), 180, 360, fill="#4C7A6D")
    box(d, x + 110, 9 + t, 3, 11, "#D9A520")
    for q in (x + 6, x + 22, x + 102, x + 115):
        box(d, q, 40 + t, 7, 14, "#5E2418", 3)
    box(d, x + 11, 23 + t, 14, 13, "#3C1810", 2)                                                  # the window of the trumpeter
    oval(d, x + 16, 27 + t, 3, "#F2C9A1")
    box(d, x + 12, 30 + t, 8, 6, "#1F3F7A")
    poly(d, ((x + 19, 27 + t), (x - 14, 23 + t), (x - 20, 18 + t), (x - 20, 31 + t), (x - 14, 27 + t)), "#F2B91D")
    for q, r in ((x - 34, 22), (x - 48, 32), (x - 63, 20), (x - 80, 28)):                    # the notes of the bugle call
        oval(d, q, r, 3.2, INK)
        box(d, q + 2, r - 12, 1.6, 12, INK)
        box(d, q + 2, r - 12, 6, 2.4, INK)
    for q, r in ((690, 33), (712, 26), (735, 34), (845, 30), (1180, 14), (1225, 22)):        # pigeons
        d.arc(((q - 7) * S, (r - 3) * S, q * S, (r + 5) * S), 190, 350, fill="#5D6B7A", width=2 * S)
        d.arc((q * S, (r - 3) * S, (q + 7) * S, (r + 5) * S), 190, 350, fill="#5D6B7A", width=2 * S)
    write(d, 24, 24, title, fit(d, title, "georgiab.ttf,timesbd.ttf", 27, 560), INK)
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i % 7]
        f = "#FFFFFF" if on else c
        gable(d, i, x, w, y, c)
        for q in (-13, 5):
            box(d, x + w / 2 + q, y - 13, 8, 10, "#FFF3C4" if on else "#FFF9EC", 2)
        box(d, x, y - 1, w, h + 2, f)
        box(d, x, y - 1, w, 3, "#FFFFFF" if not on else c)
        box(d, x, y, 7, h, c)
        box(d, x + w - 7, y, 7, h, c)
        for q in (x + 11, x + w - 17):                                                       # narrow windows beside the name
            box(d, q, y + 7, 6, 9, "#FFF3C4" if on else "#FFF9EC", 1, "#7A5A3A", 0.6)
            box(d, q, y + 20, 6, 9, "#FFF3C4" if on else "#FFF9EC", 1, "#7A5A3A", 0.6)
        if on:
            box(d, x + 1, y + h - 4, w - 2, 4, c)
    box(d, 0, 118, W, H, st["BG"])
    box(d, 0, 118, W, 5, "#CDB48E")                                                           # cobbles
    for q in range(0, W, 14):
        box(d, q, 118.6, 11, 3.6, "#E1CDA9", 1.5)
