"""A dolls' house seen from above: the first page is the whole floor plan, every other page is one room with furniture as large as the page; the pages are the rooms of a small plan in the corner."""
import random

from pbiart_scenes import H, S, W, box, fit, font, oval, tabs, write

INK, RED, WALL, FACE = "#3B2418", "#D62839", "#FFF8EC", "#B98B66"
# room: (x, y, w, h, floor, darker floor, words on the plan)
ROOMS = {
    "Kitchen": (40, 40, 380, 360, "#FCE8BF", "#F4D592", "Kitchen"), "Living room": (430, 40, 310, 180, "#F9D9C6", "#EFC0A5", "Living room"), "Bedroom": (430, 230, 310, 170, "#D9E3F2", "#BCCCE6", "Bedroom"),
    "Stairs": (40, 410, 150, 130, "#EBD6BC", "#D9BD9A", "Stairs"), "Bathroom": (40, 550, 150, 130, "#CFEBE8", "#A9D6D2", "Bathroom"), "Hall": (200, 410, 220, 130, "#F3E4D3", "#E2CBB1", "Hall"),
    "Dining or utility room": (200, 550, 220, 130, "#F7DDE0", "#EBC0C6", "Dining, utility"), "Roof space": (430, 410, 110, 130, "#E4DDD2", "#CFC4B3", "Roof space"), "Elsewhere": (550, 410, 190, 130, "#EFEADF", "#DCD3C0", "Elsewhere"),
    "Garage": (430, 550, 310, 130, "#DDDDDD", "#C6C6C8", "Garage"), "Outside walls": (770, 40, 220, 360, "#C9DFA6", "#B2CF87", "Outside of the house"), "Bin store": (770, 470, 220, 210, "#C9DFA6", "#B2CF87", "Bin store")}
NAV = [[1036, 548, 110, 50], [1148, 548, 114, 50], [1036, 600, 82, 50], [1120, 600, 64, 50], [1186, 600, 76, 50], [1036, 652, 112, 50], [1150, 652, 112, 50]]
NAV_FILL = ["#FFF8EC", "#FCE8BF", "#D9E3F2", "#EBD6BC", "#C9DFA6", "#F3E4D3", "#CFEBE8"]
STYLE = dict(tab_boxes=NAV, tab_size=11, body=[44, 110, 950, 570], font="Trebuchet MS", NAVY=INK, TEAL="#2A7F8E", ACCENT=RED, INK=INK, MUTED="#6B5040", BG="#E9C9A4", CARD="#FFF8EC", EDGE="#E2C7A4",
             nav_text=INK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True, heat=("#FFF8EC", "#F6B26B", "#D62839"), heat_text="ink", donut_bottom=True,
             series=["#EE8A1D", "#D62839", "#2A7F8E", "#F2C14E", "#7A9E3E", "#8D5A97", "#5B7DB1", "#A65E2E"])
F = "ROCKB.TTF,georgiab.ttf"


def wall(d, x, y, w, h, floor, t=9, deep=9):
    """A room with walls: the top of the wall is light, its near side shows below the far wall."""
    box(d, x - t, y - t, w + 2 * t, h + 2 * t + deep, FACE)
    box(d, x - t, y - t, w + 2 * t, h + 2 * t, WALL)
    box(d, x, y, w, h, floor)
    box(d, x, y, w, deep, FACE)


def tiles(d, x, y, w, h, n, colour):
    for i in range(int(w // n) + 1):
        for j in range(int(h // n) + 1):
            if (i + j) % 2:
                box(d, x + i * n, y + j * n, min(n, w - i * n), min(n, h - j * n), colour) if w - i * n > 1 and h - j * n > 1 else None


def planks(d, x, y, w, h, n, colour, seed=1):
    r = random.Random(seed)
    for j in range(int(h // n) + 1):
        box(d, x, y + j * n, w, 1.4, colour)
        for _ in range(int(w // 260) + 1):
            box(d, x + r.uniform(0, w - 2), y + j * n, 1.4, min(n, h - j * n), colour) if h - j * n > 1 else None


def bush(d, x, y, r, c="#6F9A3C"):
    oval(d, x + 5, y + 7, r, "#8FAF5E")
    oval(d, x, y, r, c)
    for a, b in ((-.35, -.3), (.35, -.1), (0, .4)):
        oval(d, x + a * r, y + b * r, r * .38, "#86B04C")


def nav(d, st, keys, active):
    box(d, 1028, 540, 242, 170, FACE)
    box(d, 1028, 540, 242, 164 + 2, WALL)
    for k, (x, y, w, h), c in zip(keys, tabs(st, len(keys)), NAV_FILL):
        box(d, x, y, w, h, RED if k == active else c)


def house(d):
    box(d, 0, 0, W, H, "#C9DFA6")
    for i in range(0, W, 80):
        box(d, i, 0, 40, H, "#C1D99B")
    box(d, 1012, 0, 268, H, "#8C3B2A")
    for name, (x, y, w, h, a, b, _) in ROOMS.items():
        if name in ("Outside walls", "Bin store"):
            continue
        wall(d, x, y, w, h, a)
    q = lambda n: ROOMS[n]
    x, y, w, h, a, b, _ = q("Kitchen")
    tiles(d, x, y + 9, w, h - 9, 38, "#FAE0AC")
    box(d, x + 8, y + 300, 250, 52, b, 4)
    for i in range(4):
        oval(d, x + 40 + i * 46, y + 326, 17, "#E5BF74")
    box(d, x + 120, y + 130, 170, 100, b, 10)
    x, y, w, h, a, b, _ = q("Living room")
    box(d, x + 20, y + 110, 150, 56, b, 12); box(d, x + 200, y + 70, 90, 90, b, 45)
    x, y, w, h, a, b, _ = q("Bedroom")
    box(d, x + 90, y + 50, 130, 112, b, 8); box(d, x + 100, y + 56, 50, 26, "#E9F0FA", 6); box(d, x + 160, y + 56, 50, 26, "#E9F0FA", 6)
    x, y, w, h, a, b, _ = q("Stairs")
    for i in range(7):
        box(d, x + 8 + i * 20, y + 40, 12, 84, b)
    x, y, w, h, a, b, _ = q("Bathroom")
    box(d, x + 10, y + 74, 100, 46, b, 20); box(d, x + 18, y + 81, 84, 32, "#E4F5F3", 16)
    x, y, w, h, a, b, _ = q("Hall")
    box(d, x + 20, y + 56, 180, 48, b, 4)
    x, y, w, h, a, b, _ = q("Dining or utility room")
    box(d, x + 130, y + 44, 76, 76, b, 8); oval(d, x + 168, y + 82, 26, "#F7DDE0")
    x, y, w, h, a, b, _ = q("Roof space")
    box(d, x + 53, y + 34, 4, 90, b)
    x, y, w, h, a, b, _ = q("Garage")
    box(d, x + 110, y + 40, 170, 80, b, 22); box(d, x + 160, y + 48, 70, 64, "#DDDDDD", 10)
    bush(d, 975, 30, 26); bush(d, 1000, 440, 22); bush(d, 772, 440, 20)
    box(d, 800, 520, 160, 140, "#B2CF87", 6)
    share = {"Kitchen": "53%", "Bedroom": "10%", "Living room": "9%"}
    for name, (x, y, w, h, a, b, words) in ROOMS.items():
        f = fit(d, words, F, 19 if name in share else 13, w - 60 if name in share else w - 10)
        write(d, x + 10, y + 24, words, f, INK)
        if name in share:
            write(d, x + w - 10, y + 25, share[name], font(F, 24), RED, "rm")
    for i, (t, s, c) in enumerate((("Where", 50, "#FFFFFF"), ("homes", 50, "#FFFFFF"), ("burn", 74, "#F9C74F"))):
        write(d, 1030, 62 + i * 54 + (8 if i == 2 else 0), t, font(F, s), c)
    oval(d, 1039, 459, 5, "#F9A03F"); write(d, 1052, 459, "200 fires, nobody hurt", font("trebucbd.ttf", 13), "#FFFFFF")
    oval(d, 1039, 483, 5, "#FF5C6C"); write(d, 1052, 483, "200 fires, someone hurt", font("trebucbd.ttf", 13), "#FFFFFF")


def kitchen(d):
    box(d, 0, 0, W, H, "#FBE3B1")
    tiles(d, 0, 0, W, H, 80, "#F6D48D")
    for x in (400, 640, 860):                                             # chairs
        box(d, x, 86, 110, 60, "#A65E2E", 20); box(d, x, 640, 110, 90, "#A65E2E", 20)
    box(d, 326, 132, 680, 530, "#8A4B22", 26)
    box(d, 326, 120, 680, 530, "#D9975A", 26)
    box(d, 350, 144, 632, 482, "#FFF3DC", 8)                                # the cloth
    for i in range(16):
        box(d, 350 + i * 40, 144, 20, 9, RED) if i < 16 and 350 + i * 40 < 970 else None
        box(d, 350 + i * 40, 617, 20, 9, RED) if 350 + i * 40 < 970 else None
    box(d, 0, 0, 300, H, "#5A5F66"); box(d, 300, 0, 10, H, "#3C4046")                  # the hob
    for x, y, r in ((70, 60, 62), (235, 70, 52), (70, 660, 60), (238, 640, 54)):
        for k, c in ((1, "#2E3238"), (.78, "#E4572E"), (.56, "#2E3238"), (.34, "#E4572E")):
            oval(d, x, y, r * k, c)
    box(d, 128, 440, 42, 260, "#17191C", 18)
    oval(d, 150, 352, 142, "#17191C"); oval(d, 150, 352, 126, "#2B2F34")
    write(d, 336, 42, "The cooker starts the most", fit(d, "The cooker starts the most", F, 46, 660), "#7A2E12")
    box(d, 1030, 30, 236, 480, "#8A4B22", 14); box(d, 1030, 24, 236, 480, "#C98A4B", 14); oval(d, 1148, 44, 9, "#FBE3B1")     # the cutting board
    box(d, 1040, 64, 216, 430, "#FFF3DC", 6)


def bedroom(d):
    box(d, 0, 0, W, H, "#2D2A4A")
    planks(d, 0, 0, W, H, 60, "#37335A")
    for k, c in ((250, "#3D3861"), (190, "#5A4B6B"), (130, "#8A6A70")):
        oval(d, 60, 60, k, c)
    box(d, 20, 130, 1000, 560, "#1E1B36", 20)
    box(d, 20, 118, 1000, 560, "#8C5A3C", 20)
    box(d, 44, 138, 956, 520, "#F6F1FA", 14)
    box(d, 62, 160, 262, 226, "#DAD3EA", 34); box(d, 62, 154, 262, 226, "#FFFFFF", 34)
    box(d, 62, 416, 262, 226, "#DAD3EA", 34); box(d, 62, 410, 262, 226, "#FFFFFF", 34)
    box(d, 350, 138, 650, 520, "#5E7FC0", 10); box(d, 350, 138, 44, 520, "#8FAAE0"); box(d, 408, 156, 576, 484, "#EEF2FB", 8)
    oval(d, 60, 60, 46, "#FFE08A"); oval(d, 60, 60, 20, "#FFF6D6")
    write(d, 130, 62, "In bed, fire hurts more often", fit(d, "In bed, fire hurts more often", F, 50, 860), "#FFE9B8")
    box(d, 1030, 30, 236, 480, "#C65D4A", 6); box(d, 1040, 40, 216, 460, "#FBEBDD", 2)
    for i in range(12):
        box(d, 1034 + i * 19.6, 510, 6, 12, "#C65D4A"); box(d, 1034 + i * 19.6, 18, 6, 12, "#C65D4A")


def stairs(d):
    box(d, 0, 0, W, H, "#E9C9A4")
    a, b = (150, 92, 54), (244, 214, 172)
    for i in range(16):
        t = i / 15
        c = "#%02X%02X%02X" % tuple(round(p + (q - p) * t) for p, q in zip(a, b))
        e = "#%02X%02X%02X" % tuple(round((p + (q - p) * t) * .82) for p, q in zip(a, b))
        box(d, i * 63, 0, 63, H, c); box(d, i * 63 + 57, 0, 6, H, e)
    box(d, 0, 0, 1008, 16, "#7A4526"); box(d, 0, 16, 1008, 5, "#4E2A16"); box(d, 0, 700, 1008, 20, "#7A4526")
    box(d, 0, 128, 1008, 540, "#A63A32"); box(d, 0, 140, 1008, 516, "#FFF6E6")
    write(d, 34, 76, "One step at a time: alarms that ring", fit(d, "One step at a time: alarms that ring", F, 44, 940), "#FFFFFF")
    d.text((34 * S, 76 * S), "One step at a time: alarms that ring", font=fit(d, "One step at a time: alarms that ring", F, 44, 940), fill="#FFFFFF", anchor="lm", stroke_width=round(2.2 * S), stroke_fill="#6B3418")
    box(d, 1008, 0, 272, H, "#F3E4D3"); box(d, 1008, 0, 8, H, FACE)
    oval(d, 1146, 150, 112, "#DCC5A8"); oval(d, 1146, 145, 112, "#FFFFFF"); oval(d, 1146, 145, 88, "#F1EDE6"); oval(d, 1146, 145, 78, "#FFFFFF"); oval(d, 1200, 75, 6, RED)


def garden(d):
    box(d, 0, 0, W, H, "#9CC25A")
    for i in range(0, W, 128):
        box(d, i, 0, 64, H, "#92BA50")
    for x in range(-10, W, 34):
        box(d, x, 0, 28, 22, "#FFF8EC"); 
    box(d, 0, 8, W, 5, "#E4D3B8")
    box(d, 60, 112, 640, 580, "#7FA544", 6); box(d, 54, 104, 640, 580, "#E8DCC8", 6)                    # the terrace
    for i in range(1, 5):
        box(d, 54 + i * 128, 104, 3, 580, "#DCCDB4")
    for j in range(1, 5):
        box(d, 54, 104 + j * 116, 640, 3, "#DCCDB4")
    box(d, 66, 116, 616, 556, "#FBF5EA", 4)
    write(d, 54, 66, "Batteries up, matches down", fit(d, "Batteries up, matches down", F, 44, 660), "#FFFFFF")
    d.text((54 * S, 66 * S), "Batteries up, matches down", font=fit(d, "Batteries up, matches down", F, 44, 660), fill="#FFFFFF", anchor="lm", stroke_width=round(2.2 * S), stroke_fill="#3F6212")
    oval(d, 862, 186, 142, "#7FA544"); oval(d, 856, 178, 142, "#3E434A"); oval(d, 856, 178, 126, "#6B2B17")                      # the barbecue
    for k in range(-5, 6):
        L = (118 ** 2 - (k * 21) ** 2) ** .5
        box(d, 856 + k * 21 - 1.5, 178 - L, 3, 2 * L, "#8A4B2F")
    for x, y, r in ((1200, 70, 56), (1262, 190, 44), (1075, 60, 34), (1240, 330, 40), (1246, 470, 46)):
        bush(d, x, y, r)
    box(d, 730, 356, 284, 330, "#7FA544", 4); box(d, 724, 350, 284, 330, "#C65D4A", 4)                                # the picnic rug
    for i in range(6):
        box(d, 724 + i * 48, 350, 24, 330, "#D9806F")
    box(d, 736, 362, 260, 306, "#FFF6E6")


def plain(d, title, active):
    box(d, 0, 0, W, H, "#F3E4D3" if active == "details" else "#CFEBE8")
    (planks(d, 0, 0, W, H, 60, "#EAD6BF") if active == "details" else tiles(d, 0, 0, W, H, 64, "#C3E3E0"))
    box(d, 24, 96, 992, 606, FACE, 4); box(d, 24, 90, 992, 606, "#FFFBF4", 4)
    t = "The papers in the drawer" if active == "details" else "Read me before you cook"
    write(d, 28, 48, t, fit(d, t, F, 42, 960), "#7A2E12")
    box(d, 1064, 40, 170, 440, "#A65E2E", 14) if active == "details" else None
    if active == "details":
        for j in range(3):
            box(d, 1076, 54 + j * 140, 146, 126, "#C98A4B", 8); oval(d, 1149, 117 + j * 140, 11, "#FFE08A")
    else:
        box(d, 1060, 50, 180, 430, "#FFFFFF", 80); box(d, 1078, 68, 144, 394, "#BFE3F2", 64); oval(d, 1150, 420, 9, "#8FA3A8")


def scene(im, d, st, keys, active, title, data):
    {"house": house, "kitchen": kitchen, "bedroom": bedroom, "stairs": stairs, "garden": garden}.get(active, lambda q: plain(q, title, active))(d)
    nav(d, st, keys, active)
