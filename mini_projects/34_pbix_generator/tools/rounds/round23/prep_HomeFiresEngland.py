"""Round 23: the clean table of the home fires in England. python prep_HomeFiresEngland.py RAW_DIR CLEAN_DIR"""
import csv
import html
import random
import re
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3]))
from styles.house_plan import ROOMS

CELL = re.compile(rb"<table:(?:covered-)?table-cell([^>]*?)(?:/>|>(.*?)</table:(?:covered-)?table-cell>)", re.S)
REP, ROWS, TAG = re.compile(rb'number-columns-repeated="(\d+)"'), re.compile(rb'^[^>]*number-rows-repeated="(\d+)"'), re.compile(rb"<[^>]+>")


def ods(f):
    """The sheet called datasheet of an ODS file as CSV, read as a stream (the XML is up to a gigabyte)."""
    out = f.with_suffix(".csv")
    if out.exists():
        return out
    z, buf, on, width = zipfile.ZipFile(f).open("content.xml"), b"", False, None
    with open(out, "w", encoding="utf-8", newline="") as o:
        w = csv.writer(o)
        while True:
            c = z.read(1 << 22)
            buf += c
            if not on:
                k = buf.find(b'table:name="datasheet"')
                if k < 0:
                    if not c:
                        break
                    buf = buf[-100:]
                    continue
                buf, on = buf[k:], True
            parts = buf.split(b"</table:table-row>")
            buf = parts.pop()
            for p in parts:
                p, r = p[p.rfind(b"<table:table-row") + 16:], []
                for a, b in CELL.findall(p):
                    q = REP.search(a)
                    q = int(q[1]) if q else 1
                    if q <= 200:
                        r += [html.unescape(TAG.sub(b"", b).decode("utf-8")).strip()] * q
                if any(r):
                    width, m = width or len(r), ROWS.match(p)
                    for _ in range(int(m[1]) if m else 1):
                        w.writerow(r[:width])
            if not c:
                break
    return out


ROOM = {"Kitchen": "Kitchen", "Bedroom/ Bedsitting Room": "Bedroom", "Living Room": "Living room", "Other": "Elsewhere", "External fittings and structures": "Outside walls", "Corridor/ Hall/ Open Plan Area/ Reception Area": "Hall",
        "Dining Room/ Utility Room/ Conservatory": "Dining or utility room", "Bathroom/ Toilet": "Bathroom", "Roof/ Roof Space": "Roof space", "Stairs/ Under stairs (enclosed area)": "Stairs", "Refuse Store": "Bin store", "Garage": "Garage"}
SRC = {"Cooker incl. oven": "Cooker or oven", "Ring/hot plate (separate appliance)": "Hot plate", "Grill/Toaster": "Grill or toaster", "Microwave oven": "Microwave", "Wiring, cabling, plugs": "Wiring and plugs", "Smoking materials": "Cigarettes and other smoking", "Naked flame - Lighted paper, card or other naked flame": "Lighted paper or other flame",
       "Heater/Fire": "Heater or open fire", "Apparatus - batteries, generators": "Batteries and generators", "Cigarette lighters": "Lighters", "Unspecified": "Not known", "Spread from secondary fire": "Spread from another fire", "Fridge/Freezer": "Fridge or freezer", "Deep fat fryer": "Deep fat fryer", "Battery charger": "Battery charger"}
KEEP = ["Candles", "Tumble dryer", "Matches", "Washing machine", "Dishwasher", "Extractor fan", "Barbecue", "Fireworks", "Chimney Fires", "Electric blanket", "Spot lights"]
ALARM = {"Alarm Present and raised the alarm": "1 The alarm rang and warned", "Alarm Present but did not raise alarm": "2 It worked but warned nobody", "Alarm Present but did not operate": "3 There, but silent", "Alarm Absent": "4 No smoke alarm"}
PART = {"Morning": "1 Morning", "Afternoon": "2 Afternoon", "Evening": "3 Evening", "Night": "4 Night"}

if __name__ == "__main__":
    RAW, CLEAN = Path(sys.argv[1]) / "HomeFiresEngland", Path(sys.argv[2])
    with ProcessPoolExecutor(3) as ex:
        d = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in ex.map(ods, sorted(RAW.glob("*.ods")))], ignore_index=True)
    d = d[d.FINANCIAL_YEAR.str.fullmatch(r"\d{4}/\d\d")]                          # the foot of each sheet has a few lines of notes
    k = pd.DataFrame({"Year_text": d.FINANCIAL_YEAR, "Year_no": d.FINANCIAL_YEAR.str[:4].astype(int), "Room": d.FIRE_START_LOCATION.map(ROOM), "Source_of_fire": d.SOURCE_OF_IGNITION.map(lambda s: SRC.get(s, s.replace("Chimney Fires", "Chimney fire") if s in KEEP else "Other source")),
                      "Cause": d.CAUSE_OF_FIRE, "Alarm": d.ALARM_SYSTEM.map(ALARM), "Time_of_day": d.DAY_NIGHT.map(PART), "Hurt_n": d.FATALITY_CASUALTY.ne("None").astype(int), "Fires_n": 1})
    assert not k.isna().any().any()
    add = lambda part, by: k.groupby(by, as_index=False)[["Fires_n", "Hurt_n"]].sum().assign(Part=part)
    dots, rnd, n = [], random.Random(23), 0
    for name, (x, y, w, h, *_r) in ROOMS.items():
        g = k[k.Room == name]
        both, hurt = round(len(g) / 200), round(g.Hurt_n.sum() / 200)
        if name == "Bin store":
            x, y, w, h = x + 20, y + 26, w - 40, h - 40
        if name == "Outside walls":
            x, w = x + 6, w - 12
        x, y, w, h = x + 9, y + 43, w - 18, h - 51
        s = max(9.0, min(24.0, (w * h / both) ** .5))
        while True:
            c, r = int(w / s) + 1, int(h / s) + 1
            if c * r >= both:
                break
            s -= .05
        grid = [(x + (w - (c - 1) * s) / 2 + i * s, y + (h - (r - 1) * s) / 2 + j * s) for i in range(c) for j in range(r)]
        rnd.shuffle(grid)
        j = s * .12 if s < 11 else s * .22
        for i, (a, b) in enumerate(grid[:both]):
            n += 1
            dots.append(dict(Part="Dots", Dot=f"d{n}", Dot_x=round(a + rnd.uniform(-j, j), 1), Dot_y=round(720 - b - rnd.uniform(-j, j), 1), Room=name, Dot_kind="B Someone was hurt" if i < hurt else "A Nobody was hurt"))
    t = pd.concat([add("Fires", ["Year_text", "Year_no", "Room", "Source_of_fire"]), add("Causes", ["Year_text", "Year_no", "Cause"]), add("Alarms", ["Year_text", "Year_no", "Alarm"]), add("Hours", ["Room", "Time_of_day"]), pd.DataFrame(dots)])
    for c in ("Year_text", "Room", "Source_of_fire", "Cause", "Alarm", "Time_of_day", "Dot", "Dot_kind"):
        t[c] = t[c].fillna("(all)")
    for c in ("Year_no", "Fires_n", "Hurt_n"):
        t[c] = t[c].astype("Int64")
    t.to_csv(CLEAN / "homefires.csv", index=False)
    print(len(k), len(t), n, t.groupby("Part")[["Fires_n", "Hurt_n"]].sum())
    s = k.groupby(["Source_of_fire", "Year_no"]).Fires_n.sum().unstack()[[2010, 2025]]
    print((s.assign(ch=s[2025] / s[2010] - 1)).round(3), k[k.Room == "Bedroom"].groupby("Source_of_fire").Hurt_n.agg(["size", "mean"]).sort_values("mean"))
