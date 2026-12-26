"""Round 22: the clean table of the potholes of Chicago. python -I prep_PotholesChicago.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "PotholesChicago", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
SEASON = {**dict.fromkeys((12, 1, 2), "Winter"), **dict.fromkeys((3, 4, 5), "Spring"), **dict.fromkeys((6, 7, 8), "Summer"), **dict.fromkeys((9, 10, 11), "Autumn")}
d = pd.read_csv(RAW / "patched.csv")
d["c"], d["r"] = pd.to_datetime(d.completion_date), pd.to_datetime(d.request_date)
lon, lat = d.longitude.to_numpy(), d.latitude.to_numpy()
area, km2 = np.full(len(d), "Not given", dtype=object), {}
for f in json.loads((RAW / "areas.csv").read_text(encoding="utf-8"))["features"]:          # point in polygon
    hit = np.zeros(len(d), bool)
    for poly in f["geometry"]["coordinates"]:
        for ring in poly:
            x, y = np.array(ring).T
            box = np.flatnonzero((lat >= y.min()) & (lat <= y.max()) & (lon <= x.max()))
            la, lo, h = lat[box], lon[box], np.zeros(len(box), bool)
            for x1, y1, x2, y2 in zip(x[:-1], y[:-1], x[1:], y[1:]):
                if y1 != y2:
                    h ^= ((y1 > la) != (y2 > la)) & (lo < (x2 - x1) * (la - y1) / (y2 - y1) + x1)
            hit[box] ^= h
    name = f["properties"]["community"].title().replace("Ohare", "O'Hare").replace("Mckinley", "McKinley")
    area[hit], km2[name] = name, float(f["properties"]["shape_area"]) * 0.09290304 / 1e6
print("areas", len(km2), "km2", round(sum(km2.values())), "without area", (area == "Not given").sum())


def street(a):
    a = re.sub(r"^\d+\s+[NSEW]\s+", "", re.sub(r"\s+", " ", a.strip())).title()
    return re.sub(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m[1] + m[2].lower(), a)


wait = (d.c - d.r).dt.total_seconds() / 86400
t = pd.DataFrame({"Part": "Job", "Date": d.c.dt.strftime("%Y-%m-%d"), "Area": area, "Street": d.address.map(street), "Potholes_n": d.patched, "Wait_days": wait.round(2), "Year_no": d.c.dt.year, "Month_name": d.c.dt.month.map(lambda m: MON[m - 1]),
                  "Season": d.c.dt.month.map(SEASON)})
t["Wait_band"] = pd.cut(wait, [-1, 1 / 24, 1, 7, 30, 90, 9999], labels=["1 Within an hour", "2 Within a day", "3 1 to 7 days", "4 7 to 30 days", "5 30 to 90 days", "6 Over 90 days"]).astype(str)
t["Size_band"] = pd.cut(d.patched, [0, 1, 5, 10, 20, 50, 9999], labels=["1 One pothole", "2 2 to 5", "3 6 to 10", "4 11 to 20", "5 21 to 50", "6 Over 50"]).astype(str)
gx, gy = np.floor(lon / 0.0072), np.floor(lat / 0.0054)
t["Cell"] = np.where(np.isnan(lon), "(none)", [f"c{x:.0f}_{y:.0f}" for x, y in zip(gx, gy)])
t["Lon"], t["Lat"] = ((gx + .5) * 0.0072).round(4), ((gy + .5) * 0.0054).round(4)
n = t.groupby("Cell").Potholes_n.sum()
t["Cell_band"] = t.Cell.map(pd.cut(n, [0, 100, 500, 1500, 3000, 1e9], labels=["1 Up to 100", "2 101 to 500", "3 501 to 1,500", "4 1,501 to 3,000", "5 Over 3,000"]).astype(str))
t.loc[t.Cell.eq("(none)"), "Cell_band"] = "Not given"
cells = t[t.Cell.ne("(none)")].drop_duplicates("Cell")[["Cell", "Lon", "Lat", "Cell_band"]].assign(Part="Square")          # the map has its own rows, so that the file stays small
counts = t.drop_duplicates("Cell").Cell_band.value_counts()
t = t.drop(columns=["Cell", "Lon", "Lat", "Cell_band"])
a = pd.DataFrame({"Part": "Area", "Area": list(km2), "Sqkm": [round(v, 4) for v in km2.values()]})
w = pd.read_csv(RAW / "weather.csv")
w["d"] = pd.to_datetime(w.DATE)
w["ft"] = (w.TMAX > 0) & (w.TMIN < 0)
w["Winter_no"] = w.d.dt.year + (w.d.dt.month >= 8)
w = w[w.Winter_no.between(2019, 2026)]
assert w[["TMAX", "TMIN"]].notna().all().all()
half = t[pd.to_datetime(t.Date).dt.month <= 6].groupby("Year_no").Potholes_n.sum()
wi = w.groupby("Winter_no").agg(ft=("ft", "sum"), snow=("SNOW", "sum")).reset_index()
wi = pd.DataFrame({"Part": "Winter", "Winter": wi.Winter_no.map(lambda y: f"Winter {y - 1}/{y % 100}"), "Freeze_days": wi.ft, "Spring_potholes": wi.Winter_no.map(half)})
wm = w.groupby([w.d.dt.month]).ft.sum() / 8
wm = pd.DataFrame({"Part": "Weather month", "Month_name": [MON[m - 1] for m in wm.index], "Freeze_avg": wm.round(3).values})
t = pd.concat([t.sort_values(["Date", "Area", "Street", "Wait_days"]), cells, a, wi, wm])          # sorted and rounded: a table of more than about 7 MB does not load in Desktop
t["Span"] = np.where(t.Year_no.ge(2020), "2020 to 2026", "2019")
t["Date"] = t.Date.fillna("")
for c in ("Area", "Street", "Month_name", "Season", "Wait_band", "Size_band", "Cell", "Cell_band", "Winter"):
    t[c] = t[c].fillna("(all)")
for c in ("Year_no", "Potholes_n", "Freeze_days", "Spring_potholes"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "potholes.csv", index=False)
j = t[t.Part == "Job"]
print(len(t), len(cells), counts, wi.to_string(), wi[["Freeze_days", "Spring_potholes"]].astype(float).corr().iloc[0, 1], wm.to_string())
g = j.groupby("Area").agg(p=("Potholes_n", "sum"), w=("Wait_days", "median"), n=("Date", "size"))
g["k"] = g.p / pd.Series(km2)
print(g.sort_values("p").to_string())
print(j.groupby("Street").Potholes_n.sum().nlargest(16), j.groupby("Month_name").agg(p=("Potholes_n", "sum"), w=("Wait_days", "median")), j.groupby("Year_no").Wait_days.agg(["median", "mean"]), j.Wait_days.median(), j.groupby("Wait_band").Potholes_n.agg(["size", "sum"]))
