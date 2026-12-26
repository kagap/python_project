"""Round 22: the clean table of the lakes. python -I prep_WorldLakes.py RAW_DIR CLEAN_DIR"""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "WorldLakes", Path(sys.argv[2])
COLS = [("id", 9), ("Lake", 40), ("Country", 35), ("Continent", 15), ("src", 10), ("Type", 4), ("grand", 4), ("Area", 13), ("Shore", 13), ("Dev", 7), ("Vol", 13), ("VolRes", 13), ("VolSrc", 4), ("Depth", 7), ("Dis", 13), ("Res", 13), ("Elev", 4), ("Slope", 7), ("Wshd", 13), ("Lon", 13), ("Lat", 13)]
z = zipfile.ZipFile(RAW / "pts.zip")
f = z.open(next(n for n in z.namelist() if n.endswith(".dbf")))
f.read(705)                                                                             # the head of the table
a = np.frombuffer(f.read(), dtype=[("x", "S1")] + [(n, f"S{k}") for n, k in COLS], count=1427688)
use = ["Lake", "Country", "Continent", "Type", "Area", "Shore", "Dev", "Vol", "VolSrc", "Depth", "Elev", "Lon", "Lat"]
d = pd.DataFrame({n: np.char.decode(np.char.strip(a[n]), "latin-1") if n in use[:3] else np.char.strip(a[n]).astype(float) for n in use})
SHORT = {"United States of America": "United States", "Democratic Republic of the Congo": "DR Congo", "United Republic of Tanzania": "Tanzania"}
d["Country"] = d.Country.replace(SHORT)
d.loc[d.Lake.eq("Caspian Sea"), "Country"] = "Caspian Sea (shared)"
SIZE = ["1 Under 0.2 km\u00b2", "2 0.2 to 0.5 km\u00b2", "3 0.5 to 1 km\u00b2", "4 1 to 10 km\u00b2", "5 10 to 100 km\u00b2", "6 100 to 1,000 km\u00b2", "7 Over 1,000 km\u00b2"]
ELEV = ["1 Below 0 m", "2 0 to 200 m", "3 200 to 500 m", "4 500 to 1,000 m", "5 1,000 to 2,000 m", "6 2,000 to 4,000 m", "7 Over 4,000 m"]
d["Size"] = pd.cut(d.Area, [0, .2, .5, 1, 10, 100, 1000, 1e9], right=False, labels=SIZE).astype(str)
d["Height_band"] = pd.cut(d.Elev, [-999, 0, 200, 500, 1000, 2000, 4000, 9999], right=False, labels=ELEV).astype(str)
d["Lat_band"] = (np.floor(d.Lat / 5) * 5).astype(int)
d["Kind"] = d.Type.map({1: "Natural lake", 2: "Reservoir", 3: "Lake with a dam"})
top = list(d.Country.value_counts().index[:40]) + ["Caspian Sea (shared)"]
g = d.assign(Country=d.Country.where(d.Country.isin(top), "Other countries")).groupby(["Country", "Continent", "Size", "Height_band", "Lat_band", "Kind"])
one = g.agg(Lakes_n=("Area", "size"), Area_km2=("Area", "sum"), Water_km3=("Vol", lambda v: v.sum() / 1000), Shore_km=("Shore", "sum")).reset_index().assign(Part="All lakes")
STEP = 3
c = d.assign(Cell_lon=np.floor(d.Lon / STEP) * STEP + STEP / 2, Cell_lat=np.floor(d.Lat / STEP) * STEP + STEP / 2)
c = c.groupby(["Cell_lon", "Cell_lat"]).agg(Lakes_n=("Area", "size"), Area_km2=("Area", "sum")).reset_index().assign(Part="Map")
c["Cell"] = [f"Square around {abs(y):.1f}\u00b0 {'N' if y > 0 else 'S'}, {abs(x):.1f}\u00b0 {'E' if x > 0 else 'W'}" for x, y in zip(c.Cell_lon, c.Cell_lat)]
c["Cell_band"] = pd.cut(c.Lakes_n, [0, 10, 50, 200, 1000, 5000, 1e9], right=False, labels=["1 1 to 9 lakes", "2 10 to 49", "3 50 to 199", "4 200 to 999", "5 1,000 to 4,999", "6 5,000 or more"]).astype(str)
sh = []
for what, col in (("1 Number of lakes", None), ("2 Shoreline", "Shore"), ("3 Surface", "Area"), ("4 Water", "Vol")):
    v = d.groupby("Size")[col].sum() if col else d.Size.value_counts()
    sh += [dict(Part="Share", What=what, Size=k, Share_of_all=round(x / v.sum(), 6)) for k, x in v.items()]
b = d[d.Area >= 50].sort_values("Area", ascending=False)
b["Lake"] = b.Lake.str.replace(",", " ", regex=False)
name = b.Lake.where(b.Lake.ne(""), [f"No name ({abs(y):.1f}\u00b0 {'N' if y > 0 else 'S'}, {abs(x):.1f}\u00b0 {'E' if x > 0 else 'W'})" for x, y in zip(b.Lon, b.Lat)])
twice = name.duplicated(keep="first")
name = name.where(~twice, name + " (" + b.Country + ", " + b.Area.round(0).astype(int).astype(str) + ")")
big = pd.DataFrame({"Part": "Large lake", "Lake": name, "Country": b.Country, "Continent": b.Continent, "Kind": b.Kind, "Size": b.Size, "Height_band": b.Height_band, "Lat_band": b.Lat_band, "Lakes_n": 1, "Area_km2": b.Area, "Water_km3": b.Vol / 1000, "Shore_km": b.Shore,
                    "Winding": b.Dev, "Depth_m": b.Depth, "Depth_from": b.VolSrc.map({1: "Reported", 2: "Reported", 3: "Estimated by a model"}), "Elevation_m": b.Elev.astype(int), "Lon": b.Lon.round(3), "Lat": b.Lat.round(3)})
t = pd.concat([one, c, pd.DataFrame(sh), big], ignore_index=True)
for k in ("Lake", "Country", "Continent", "Kind", "Size", "Height_band", "Cell", "Cell_band", "What", "Depth_from"):
    t[k] = t[k].fillna("(all)")
for k in ("Lakes_n", "Lat_band", "Elevation_m"):
    t[k] = t[k].astype("Int64")
for k, r in (("Area_km2", 2), ("Water_km3", 4), ("Shore_km", 1)):
    t[k] = t[k].astype(float).round(r)
t.to_csv(CLEAN / "lakes.csv", index=False)
print(t.groupby("Part")[["Lakes_n", "Area_km2", "Water_km3"]].agg(["size", "sum"]).to_string(), len(c), c.Cell_band.value_counts().to_dict(), name.duplicated().sum())
print(pd.DataFrame(sh).pivot(index="Size", columns="What", values="Share_of_all"))
