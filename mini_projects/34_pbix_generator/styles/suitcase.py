"""The left luggage office of an old station: trunks, bags, umbrellas and a guitar on a wooden shelf, a round clock; the pages are the luggage tags that hang from it (stations)."""
from pbiart_scenes import H, S, W, box, fit, gradient, oval, poly, tabs, write

BROWN = "#4A2616"
COL = ["#D0214B", "#2F7FD6", "#F2A900", "#12A594", "#EE6123", "#8E5BD0", "#3E8E41"]
STYLE = dict(tabs=dict(x=28, y=78, w=156, h=34, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY=BROWN, TEAL="#12A594", ACCENT="#D0214B", INK="#3B2318", MUTED="#7A6254", BG="#FBF1DF", CARD="#FFFFFF", EDGE="#E5CFA9",
             nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#3B2318", "#FFFFFF", "#3B2318", "#FFFFFF", "#FFFFFF"], nav_active_text="#3B2318", radius=6, border=1, dark=False, title_card=False, top_slicers=False, callout="ACCENT",
             heat=("#FFFFFF", "#FFE1A0", "#F59A73"), heat_text="ink", donut_bottom=True, series=["#D0214B", "#F2A900", "#8E5BD0", "#12A594", "#2F7FD6", "#EE6123", "#7CB518", "#E0569B"])


def case(d, x, w, h, c, dark, stick=()):
    y = 58 - h
    box(d, x + w / 2 - 9, y - 6, 18, 10, None, 3, dark, 2.4)
    box(d, x, y, w, h, c, 4)
    for q in (x + w * 0.2, x + w * 0.8 - 4):
        box(d, q, y, 4, h, dark)
        box(d, q - 1, y + h * 0.4, 6, 5, "#FFD76A", 1)
    for sx, sy, r, k in stick:
        oval(d, x + sx, y + sy, r, k)


def scene(im, d, st, keys, active, title, data):
    gradient(im, 0, 0, W, 60, "#BFE6DF", "#E3F5EF")
    for q in range(0, W, 28):                                                    # wallpaper
        box(d, q, 0, 10, 60, "#CDEDE6")
    oval(d, 648, 28, 21, BROWN)                                                  # the clock
    oval(d, 648, 28, 17.5, "#FFFDF5")
    d.line((648 * S, 28 * S, 648 * S, 15 * S), fill=BROWN, width=2 * S)
    d.line((648 * S, 28 * S, 657 * S, 33 * S), fill="#D0214B", width=3 * S)
    case(d, 690, 74, 36, "#D0214B", "#7E1230", ((37, 12, 6, "#FFD76A"), (37, 25, 5, "#BFE6DF")))
    case(d, 772, 56, 25, "#2F7FD6", "#17457B", ((28, 13, 5, "#FFFFFF"),))
    for x, c, e in ((846, "#EE6123", "#A83A0B"), (864, "#8E5BD0", "#56318A")):     # closed umbrellas
        poly(d, ((x - 5, 16), (x + 5, 16), (x + 1, 56), (x - 1, 56)), c)
        d.line((x * S, 16 * S, x * S, 8 * S), fill=e, width=2 * S)
        d.arc(((x - 8) * S, 3 * S, x * S, 12 * S), 180, 360, fill=e, width=3 * S)
    oval(d, 906, 44, 14, "#C97B2B")                                              # the guitar
    oval(d, 906, 27, 10, "#C97B2B")
    oval(d, 906, 36, 4.5, BROWN)
    box(d, 904, 2, 4, 32, "#6B3A1E")
    box(d, 901.5, 0, 9, 7, "#3B2318", 1.5)
    box(d, 899, 48, 14, 3, "#3B2318")
    case(d, 936, 92, 30, "#12A594", "#0A5F55", ((30, 14, 6, "#F2A900"), (60, 16, 5, "#FFFFFF")))
    box(d, 950, 13, 58, 15, "#F2A900", 4)                                        # a small bag on the trunk
    box(d, 976, 7, 12, 8, None, 3, "#9A6700", 2)
    box(d, 1050, 26, 40, 32, "#8E5BD0", 11)                                      # a rucksack
    box(d, 1056, 40, 28, 14, "#B79AE6", 4)
    box(d, 1064, 20, 12, 9, None, 4, "#56318A", 2)
    box(d, 1112, 38, 52, 20, "#E0569B", 3)                                       # a hat box and a hat
    box(d, 1109, 34, 58, 7, "#A62D69", 3)
    box(d, 1112, 29, 52, 4, "#3B2318", 2)
    box(d, 1124, 17, 28, 13, "#3B2318", 4)
    box(d, 1124, 25, 28, 3.5, "#D0214B")
    case(d, 1186, 70, 38, "#7CB518", "#40660A", ((35, 13, 6, "#D0214B"), (34, 27, 5, "#FFFFFF")))
    write(d, 24, 30, title, fit(d, title, "trebucbd.ttf,tahomabd.ttf", 26, 590), BROWN)
    box(d, 0, 58, W, 9, "#B97A45")                                               # the shelf
    box(d, 0, 58, W, 2, "#DDA66E")
    box(d, 0, 67, W, 55, "#F3DDB8")
    for i, ((x, y, w, h), k) in enumerate(zip(tabs(st, len(keys)), keys)):
        on, c = k == active, COL[i % 7]
        a = lambda o: ((x + 14 + o, y + o), (x + w + o, y + o), (x + w + o, y + h + o), (x + 14 + o, y + h + o), (x + o, y + h - 11 + o), (x + o, y + 11 + o))
        poly(d, a(2), "#D9B98A")
        poly(d, a(0), c)
        if on:
            poly(d, ((x + 15.5, y + 3), (x + w - 3, y + 3), (x + w - 3, y + h - 3), (x + 15.5, y + h - 3), (x + 3, y + h - 12), (x + 3, y + 12)), "#FFFDF5")
        d.line(((x + 11) * S, (y + h / 2) * S, (x + 4) * S, 64 * S), fill="#7A4B2A", width=2 * S)
        oval(d, x + 11, y + h / 2, 4.5, "#FFFFFF" if not on else c)
        oval(d, x + 11, y + h / 2, 2.2, BROWN)
    box(d, 0, 120, W, H, st["BG"])
