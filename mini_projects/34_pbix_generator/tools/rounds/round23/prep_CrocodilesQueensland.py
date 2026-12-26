"""Round 23: the clean table of the crocodile reports. python -I prep_CrocodilesQueensland.py RAW_DIR CLEAN_DIR"""
import re
import struct
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

RAW, CLEAN = Path(sys.argv[1]) / "CrocodilesQueensland", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
# towns to name the places by: positions put in by hand, approximate
TOWN = {"Cairns": (-16.92, 145.77), "Port Douglas": (-16.48, 145.46), "Cooktown": (-15.47, 145.25), "Innisfail": (-17.52, 146.03), "Cardwell": (-18.26, 146.03), "Townsville": (-19.26, 146.82), "Bowen": (-20.01, 148.25), "Mackay": (-21.14, 149.19), "Rockhampton": (-23.38, 150.51), "Gladstone": (-23.84, 151.26),
        "Bundaberg": (-24.87, 152.35), "Hervey Bay": (-25.29, 152.84), "Brisbane": (-27.47, 153.03), "Weipa": (-12.63, 141.88), "Karumba": (-17.49, 140.84), "Thursday Island": (-10.58, 142.22)}
parts = []
for f, us in (("crocwatch-crocodile-sightings-2010-2015.csv", False), ("crocwatch-crocodile-sightings-2016.csv", False), ("crocwatch-crocodile-sightings-jan-mar-2017.csv", True)):
    raw = (RAW / f).read_bytes()
    try:
        raw.decode("utf-8-sig")
        enc = "utf-8-sig"
    except UnicodeDecodeError:
        enc = "cp1252"
    d = pd.read_csv(RAW / f, encoding=enc, keep_default_na=False, dtype=str)
    d.columns = range(d.shape[1])
    d = d.apply(lambda s: s.str.strip())
    for i, n in ((2, "seen"), (19, "told")):
        d[n] = pd.to_datetime(d[i], format="%m/%d/%Y" if us else "%d/%m/%Y", errors="coerce")
    parts.append(d)
a = pd.concat(parts, ignore_index=True)
print("rows", len(a), "no reference", a[1].eq("").sum(), "doubles", a[1].duplicated().sum())
a = a[a[1].ne("")].drop_duplicates(1)


def metres(s):
    """The size in metres; the middle of a range; nothing if the text has no number that can be a crocodile."""
    s = s.lower()
    if re.fullmatch(r"4\d{4}\.0", s):          # "3-4" that a spreadsheet had turned into the date 3 April 2015: the day and the month are the two sizes
        day = pd.Timestamp("1899-12-30") + pd.Timedelta(days=float(s))
        return (day.day + day.month) / 2
    n = [float(x) for x in re.findall(r"\d*\.?\d+", s)][:2]
    if not n or ";" in s or "confirmed" in s:
        return None
    if "/1.2m" in s:
        n = [1.2]
    elif "ft" in s:
        n = [x * 0.3048 for x in n]
    elif "cm" in s:
        n = [x / 100 for x in n]
    v = sum(n) / len(n)
    return round(v, 2) if 0.1 <= v <= 7 else None


def near(lat, lon):
    if pd.isna(lat):
        return "Not given"
    return min(TOWN, key=lambda t: (TOWN[t][0] - lat) ** 2 + ((TOWN[t][1] - lon) * 0.95) ** 2)


yes = lambda c: a[c].str.lower().eq("yes")
t = pd.DataFrame({"Reference": "R" + a[1], "Year_no": a[1].str[:4].astype(int), "Date": a.seen.where(a.seen.dt.year.between(2009, 2017)).dt.strftime("%Y-%m-%d").fillna("")})
t["Month_name"] = a.seen.dt.month.map(lambda m: MON[int(m) - 1] if m == m else "Not given")
sp = a[20].str.lower()
t["Species"] = sp.map(lambda s: "Estuarine" if "porsus" in s or "estuarine" in s else "Freshwater" if "johnst" in s or "freshwater" in s else "Not known")
t["Metres"] = a[22].map(metres)
t["Size"] = pd.cut(t.Metres, [0, 1, 2, 3, 4, 5, 9], right=False, labels=["1 Under 1 m", "2 1 to 2 m", "3 2 to 3 m", "4 3 to 4 m", "5 4 to 5 m", "6 5 m or more"]).astype(object).fillna("Not given")
t["Lat"] = pd.to_numeric(a[26], errors="coerce")
t["Lon"] = pd.to_numeric(a[27], errors="coerce")
bad = ~(t.Lat.between(-29.2, -9) & t.Lon.between(137.9, 153.7))
print("no usable position", bad.sum())
t.loc[bad, ["Lat", "Lon"]] = None
t["Near"] = [near(x, y) for x, y in zip(t.Lat, t.Lon)]
t["Lat"], t["Lon"] = t.Lat.round(2), t.Lon.round(2)               # about 1 km, so that no address can be read from it
out = a[16].str.lower()
t["Outcome"] = out.map({"removed": "Removed", "capture": "Captured", "dead": "Found dead", "released in situ": "Released there", "nil capture": "Not caught", "no further action": "No further action"}).fillna("None recorded")
t["Of_concern"] = yes(3).map({True: "Declared a crocodile of concern", False: "Not declared"})
t["Confirmed"] = yes(5).map({True: "Confirmed", False: "Not confirmed"})
t["Aggressive"] = yes(11).map({True: "Yes", False: "No or not given"})
use = a[31].str.lower()
for w, c in (("swim", "Swimming"), ("fish", "Fishing"), ("boat", "Boating"), ("camp", "Camping")):
    t[c] = use.str.contains(w).map({True: "Yes", False: "No or not given"})
t["People_there"] = a[32].str.lower().map({"low": "1 Few people", "moderate": "2 Some people", "high": "3 Many people"}).fillna("Not given")
t["Movement"] = a[44].str.lower().map({"slowly": "Slowly", "stationary": "Not moving", "quickly": "Quickly", "submerged": "Under water"}).fillna("Not given")
t.insert(0, "Part", "Report")


def shape(path, want):
    """The rings of the records of a shapefile whose fields fit want(field dict)."""
    b = (path.with_suffix(".dbf")).read_bytes()
    n, head, size = struct.unpack("<IHH", b[4:12])
    fields, i, at = [], 32, 1
    while b[i] != 13:
        fields.append((b[i:i + 11].split(b"\0")[0].decode(), at, b[i + 16]))
        at += b[i + 16]
        i += 32
    s, pos = path.with_suffix(".shp").read_bytes(), 100
    for k in range(n):
        ln = struct.unpack(">i", s[pos + 4:pos + 8])[0] * 2
        rec = {f: b[head + k * size + a:head + k * size + a + w].decode("utf-8", "replace").strip("\0 ") for f, a, w in fields[:20]}
        if want(rec):
            c = s[pos + 8:pos + 8 + ln]
            p, q = struct.unpack("<ii", c[36:44])
            starts = [*struct.unpack(f"<{p}i", c[44:44 + 4 * p]), q]
            xy = np.frombuffer(c, "<f8", 2 * q, 44 + 4 * p).reshape(-1, 2)
            yield rec, [xy[u:v] for u, v in zip(starts, starts[1:])]
        pos += 8 + ln


mask, step = Image.new("1", (1700, 2050)), 100                     # Queensland drawn at 0.01 degrees, from 137 E and 9 S
for _, rings in shape(RAW / "adm1.shp", lambda r: r["iso_3166_2"] == "AU-QLD"):
    for r in rings:
        ImageDraw.Draw(mask).polygon([((x - 137) * step, (-9 - y) * step) for x, y in r], fill=1)
grid = [(x, y) for y in np.arange(-28.95, -9.5, 0.4) for x in np.arange(137.8, 153.8, 0.42) if mask.getpixel((round((x - 137) * step), round((-9 - y) * step)))]
land = pd.DataFrame({"Part": "Map", "Cell": [f"L{i}" for i in range(len(grid))], "Dot_lon": [round(x, 2) for x, _ in grid], "Dot_lat": [round(y, 2) for _, y in grid], "Reports_here": "0 Land"})
c = t[t.Lat.notna()].assign(Dot_lon=lambda d: (d.Lon / 0.25).round() * 0.25, Dot_lat=lambda d: (d.Lat / 0.25).round() * 0.25).groupby(["Dot_lon", "Dot_lat"], as_index=False).size()
c["Reports_here"] = pd.cut(c["size"], [0, 4, 19, 99, 999], labels=["1 One to 4", "2 Five to 19", "3 20 to 99", "4 100 or more"]).astype(str)
c = c.assign(Part="Map", Cell=[f"C{i}" for i in range(len(c))])
print("land", len(land), "cells", len(c), c.nlargest(5, "size").to_string())
t = pd.concat([t, land, c.drop(columns="size")], ignore_index=True)
for k in t.columns:
    if k not in ("Metres", "Lat", "Lon", "Dot_lon", "Dot_lat", "Year_no", "Date"):
        t[k] = t[k].fillna("(map)")
t["Date"] = t.Date.fillna("")
t["Year_no"] = t.Year_no.astype("Int64")
t.to_csv(CLEAN / "CrocodilesQueensland.csv", index=False)
print(len(t), t.Metres.describe().to_dict())
