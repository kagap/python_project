"""A 1970s sun: fat concentric stripes in orange, brown, mustard and cream that sweep in from another corner on each page, Cooper Black lettering inside the sun, charts on the calm cream; the pages are short stripes at the right edge."""
import json
from pathlib import Path

from pbiart_scenes import S, H, W, box, fit, font, oval, tabs, write

CREAM, ORANGE, RUST, BROWN, MUSTARD, SAND = "#FBF0D9", "#EC6A1E", "#B8401A", "#54270F", "#E9AE34", "#F6DCA6"
FAT = "COOPBL.TTF"
MAP = [20, 146, 860, 542]
PLOT = [30.9, 159.7, 839.4, 514.9]
KM = [[-2400, 2300], [-1400, 1562]]
SIZE = {"1 Up to 5 MW": "#E9AE34", "2 Over 5 to 20 MW": "#EC6A1E", "3 Over 20 to 100 MW": "#B8401A", "4 100 MW and more": "#54270F"}
NAV = [BROWN, RUST, "#8A3414", BROWN, RUST, "#8A3414"]
STYLE = dict(tab_boxes=[[1140, 204 + i * 32, 134, 28] for i in range(6)], tab_size=12, body=[60, 126, 1040, 540], font="Trebuchet MS", NAVY=BROWN, TEAL=RUST, ACCENT=ORANGE, INK=BROWN, MUTED="#7A4A2B", BG=CREAM, CARD=CREAM, EDGE=CREAM,
             nav_text=CREAM, nav_active_text=BROWN, radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=(CREAM, MUSTARD, RUST), heat_text="ink", donut_bottom=True, series=[ORANGE, BROWN, MUSTARD, RUST, "#D98C5F", "#7A4A2B", "#C98B1F", "#8A3414"])


def sun(d, cx, cy, r, bands, core):
    """Stripes from the outside to the disc: bands = [(width, colour), ...] counted from the disc outwards."""
    out = r + sum(b[0] for b in bands)
    for w, c in reversed(bands):
        oval(d, cx, cy, out, c); out -= w
    oval(d, cx, cy, r, core)


def scene(im, d, st, keys, active, title, data):
    box(d, 0, 0, W, H, CREAM)
    if active == "boom":
        sun(d, 0, 0, 318, [(30, MUSTARD), (34, BROWN), (30, CREAM), (34, RUST), (26, MUSTARD)], ORANGE)
        write(d, 22, 84, "29.6", font(FAT, 118), CREAM)
        write(d, 26, 166, "gigawatts", font(FAT, 44), BROWN)
        write(d, 26, 214, "added in 2024", font(FAT, 25), CREAM)
    elif active == "giants":
        sun(d, 0, 720, 400, [(28, CREAM), (32, BROWN), (28, MUSTARD), (32, RUST), (28, MUSTARD)], ORANGE)
        write(d, 24, 450, "6%", font(FAT, 168), CREAM)
        write(d, 30, 552, "of the farms make", font(FAT, 32), BROWN)
        write(d, 30, 616, "57%", font(FAT, 84), CREAM)
        write(d, 30, 676, "of the power", font(FAT, 32), BROWN)
    elif active == "states":
        sun(d, W, H, 150, [(28, MUSTARD), (32, BROWN), (26, CREAM), (34, RUST), (26, MUSTARD), (30, ORANGE)], ORANGE)
        write(d, 30, 56, "Texas 23.0, California 22.9", fit(d, "Texas 23.0, California 22.9", FAT, 58, 840), RUST)
        write(d, 32, 104, "gigawatts: a photo finish", font(FAT, 28), BROWN)
        sx, sy = PLOT[2] / (KM[0][1] - KM[0][0]), PLOT[3] / (KM[1][1] - KM[1][0])
        for rings in json.loads(Path(__file__).with_name("us_states_albers.json").read_text(encoding="utf-8")).values():
            for r in rings:
                p = [((PLOT[0] + (a - KM[0][0]) * sx) * S, (PLOT[1] + (KM[1][1] - b) * sy) * S) for a, b in r]
                d.polygon(p, fill=SAND); d.line(p + p[:1], fill=CREAM, width=4)
        y = 610
        write(d, 30, y - 22, "Largest farm in a 30 km square", font("trebucbd.ttf", 11.5), BROWN)
        for name, c in SIZE.items():
            oval(d, 36, y, 5.5, c); write(d, 48, y, name[2:], font("trebuc.ttf", 11.5), BROWN); y += 21
    elif active == "tracking":
        sun(d, W, 0, 372, [(28, CREAM), (32, RUST), (28, MUSTARD), (34, BROWN)], ORANGE)
        write(d, 1262, 66, "97%", font(FAT, 118), CREAM, "rm")
        write(d, 1262, 140, "of the new power", font(FAT, 27), BROWN, "rm")
        write(d, 1262, 172, "in 2024", font(FAT, 27), BROWN, "rm")
        write(d, 36, 60, "They turn", font(FAT, 66), RUST)
        write(d, 36, 122, "with the sun", font(FAT, 50), BROWN)
    else:
        sun(d, W, H, 40, [(22, MUSTARD), (22, BROWN), (22, CREAM), (22, RUST), (22, MUSTARD)], ORANGE)
        sun(d, W, 0, 40, [(22, MUSTARD), (22, BROWN), (22, CREAM), (22, RUST), (22, MUSTARD)], ORANGE)
        write(d, 56, 66, "Farm by farm" if active == "details" else "How we counted", font(FAT, 54), RUST)
    for i, (x, y, w, h) in enumerate(tabs(st, len(keys))):
        on = i == keys.index(active)
        x0 = x - (28 if on else 6)
        y -= 4
        box(d, x0 - 3, y - 3, W - x0 + 40, h + 6, CREAM, r=17)
        box(d, x0, y, W - x0 + 40, h, MUSTARD if on else NAV[i], r=14)
