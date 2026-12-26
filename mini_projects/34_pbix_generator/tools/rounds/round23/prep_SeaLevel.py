"""Round 23: the clean table of the sea level. python -I prep_SeaLevel.py RAW_DIR CLEAN_DIR"""
import io
import re
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

RAW, CLEAN = Path(sys.argv[1]) / "SeaLevel", Path(sys.argv[2])
z = zipfile.ZipFile(RAW / "rlr_annual.zip")
f = pd.read_csv(io.BytesIO(z.read("rlr_annual/filelist.txt")), sep=";", header=None, encoding="latin1", names=["id", "lat", "lon", "name", "coast", "st", "flag"])
page = (RAW / "list.html").read_text(encoding="latin1")
land = {int(a): b for a, b in re.findall(r'stations/(\d+)\.php.*?<abbr title="([^"]+)">[A-Z]{3}</abbr>', page)}
SHORT = {"UNITED STATES": "USA", "NETHERLANDS, KINGDOM OF THE": "Netherlands", "KOREA, REPUBLIC OF": "South Korea", "RUSSIAN FEDERATION": "Russia", "SVALBARD AND JAN MAYEN": "Svalbard"}
title = lambda t: re.sub(r"'S\b", "'s", t.title()).replace(" Of ", " of ").replace(" And ", " and ").replace(" The ", " the ")
f["Country"] = f.id.map(land).map(lambda c: SHORT.get(c, title(c)))
NAME = {444: "Fort Phrachula Chomklao", 145: "Manila", 567: "Kodiak Island", 12: "New York", 57: "Vaasa", 161: "Galveston", 1060: "Miyake Island"}


def place(i, n):
    n = title(n.strip())
    return NAME.get(i) or re.sub(r" (Ii|Iii|2|B)$", "", n.split(" / ")[0].split("  ")[0]).strip()


f["Place"] = [place(i, n) + ", " + c for i, n, c in zip(f.id, f.name, f.Country)]
r = [(i, *[x.strip() for x in line.split(";")]) for i in f.id for line in z.read(f"rlr_annual/data/{i}.rlrdata").decode().splitlines()]
d = pd.DataFrame(r, columns=["id", "y", "mm", "miss", "mark"]).astype({"y": int, "mm": int})
d = d[(d.mm > -9999) & d.mark.isin(["000", "010"])]                    # 001 and 011 = flagged for attention by the PSMSL; 010 = tide level already corrected to sea level
w = d[d.y.between(1970, 2025)]
n = w.groupby("id").size()
slope = {i: np.polyfit(g.y, g.mm, 1)[0] for i, g in w.groupby("id") if len(g) >= 40}
f = f[f.id.isin(slope)].copy()
f["Trend_mm"] = f.id.map(slope).round(2)
f["Years_n"] = f.id.map(n)
f["Place"] = f.Place.where(~f.Place.duplicated(keep=False), f.Place + " (" + f.id.astype(str) + ")")
f["Trend_band"] = pd.cut(f.Trend_mm, [-99, -5, 0, 2.5, 5, 99], labels=["1 Falls over 5 mm", "2 Falls", "3 Rises to 2.5 mm", "4 Rises 2.5 to 5 mm", "5 Rises over 5 mm"]).astype(str)
g = pd.DataFrame({"Part": "Gauge", "Place": f.Place, "Country": f.Country, "Trend_mm": f.Trend_mm, "Trend_band": f.Trend_band, "Years_n": f.Years_n, "Cell": "G" + f.id.astype(str), "Lon": f.lon.round(2), "Lat": f.lat.round(2)})

y = d[d.id.isin(f.id)].merge(f[["id", "Place", "Country"]], on="id")
base = y[y.y.between(1905, 1924)].groupby("id").mm.agg(["mean", "size"])
y["Level_cm"] = ((y.mm - y.id.map(base["mean"].where(base["size"] >= 15))) / 10).round(2)      # against the average of 1905 to 1924, if the gauge has it
y = pd.DataFrame({"Part": "Yearly", "Place": y.Place, "Country": y.Country, "Year_no": y.y, "Level_cm": y.Level_cm, "Gauge_mm": y.mm})

a = pd.read_csv(RAW / "altimetry.csv", comment="#").set_index("year").stack().dropna().rename("mm").reset_index()
a["yr"] = a.year.astype(int)
a = a[a.yr.between(1993, 2024)]
a["q"] = ((a.year - a.yr) * 4).astype(int)
a["mm"] -= a[a.yr == 1993].mm.mean()                                                             # zero = the average of 1993
q = a.groupby(["yr", "q"]).mm.mean().reset_index()
o = pd.DataFrame({"Part": "Satellite", "Place": "World ocean", "Country": "World ocean", "Year_no": q.yr, "Time_no": q.yr + q.q * 0.25 + 0.125, "Level_cm": (q.mm / 10).round(3)})
oy = a.groupby("yr").mm.mean().reset_index()
oy = pd.DataFrame({"Part": "Satellite year", "Place": "World ocean", "Country": "World ocean", "Year_no": oy.yr, "Level_cm": (oy.mm / 10).round(3)})

b = zipfile.ZipFile(RAW / "land.zip").read("ne_110m_land.shp")
K = 10
im = Image.new("1", (360 * K, 180 * K))
dr, p = ImageDraw.Draw(im), 100
while p < len(b):
    size = struct.unpack(">i", b[p + 4:p + 8])[0] * 2
    c = b[p + 8:p + 8 + size]
    np_, nt = struct.unpack("<2i", c[36:44])
    parts = [*struct.unpack(f"<{np_}i", c[44:44 + 4 * np_]), nt]
    pts = np.frombuffer(c[44 + 4 * np_:44 + 4 * np_ + 16 * nt], "<f8").reshape(-1, 2)
    for k in range(np_):
        dr.polygon([((x + 180) * K, (90 - v) * K) for x, v in pts[parts[k]:parts[k + 1]]], fill=1 if k == 0 else 0)
    p += 8 + size
m = np.array(im)
D = 2.6
cells = [(lo, la) for la in np.arange(-56, 82, D) for lo in np.arange(-179, 180, D) if m[min(int((90 - la) * K), 1799), int((lo + 180) * K)]]
s = pd.DataFrame(cells, columns=["Lon", "Lat"]).round(2)
s = pd.DataFrame({"Part": "Land", "Place": "(land)", "Country": "(land)", "Trend_band": "0 Land", "Cell": [f"L{i}" for i in range(len(s))], "Lon": s.Lon, "Lat": s.Lat})

t = pd.concat([o, oy, g, s, y], ignore_index=True)
for col in ("Trend_band",):
    t[col] = t[col].fillna("(none)")
t["Cell"] = t.Cell.fillna("(none)")
t["Year_no"] = t.Year_no.astype("Int64")
t["Years_n"] = t.Years_n.astype("Int64")
t["Gauge_mm"] = t.Gauge_mm.astype("Int64")
t["Bar_label"] = t.Place.where(t.Part == "Gauge", "(none)")
CLEAN.mkdir(exist_ok=True, parents=True)
t.to_csv(CLEAN / "SeaLevel.csv", index=False)
print(t.Part.value_counts().to_dict(), "gauges", len(g), "rise", (g.Trend_mm > 0).sum(), "fall", (g.Trend_mm < 0).sum(), "median", g.Trend_mm.median(), "ocean", oy.Level_cm.iloc[-1], g.Trend_band.value_counts().to_dict())
print(g.sort_values("Trend_mm")[["Place", "Trend_mm", "Years_n"]].iloc[[*range(14), *range(-16, 0)]].to_string())
for p in ("New York, USA", "Stockholm, Sweden", "Honolulu, USA", "Brest, France", "Cuxhaven, Germany", "Mumbai / Bombay (Apollo Bandar), India", "San Francisco, USA"):
    v = y[(y.Place == p) & y.Level_cm.notna()]
    print(p, len(v), v.Year_no.min(), v.Year_no.max(), v[v.Year_no >= 2015].Level_cm.mean(), v[v.Year_no >= 1900].Year_no.nunique())
