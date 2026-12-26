"""Round 22: the clean table of the mountains. python -I prep_WorldMountains.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "WorldMountains", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False)
BANDS = [("1 under 500", 500), ("2 from 500", 1000), ("3 from 1,000", 2000), ("4 from 2,000", 3000), ("5 from 3,000", 4000), ("6 from 4,000", 5000), ("7 from 5,000", 6000), ("8 from 6,000", 7000), ("9 from 7,000", 9999)]
band = lambda s: pd.cut(s, [-1] + [b for _, b in BANDS], right=False, labels=[a for a, _ in BANDS]).astype(str)
SHORT = {"People's Republic of China": "China", "Kingdom of the Netherlands": "Netherlands", "Kingdom of Denmark": "Denmark (Greenland)", "Republic of Ireland": "Ireland", "Democratic Republic of the Congo": "DR Congo", "Republic of the Congo": "Congo", "Federated States of Micronesia": "Micronesia"}

h = read("height")
h["v"] = h.v.astype(float)
massif = set(h[h.t.str.endswith("/Q1061151")].m)
h = h.groupby("m").v.max()
xy = read("place").drop_duplicates("m").set_index("m").xy
q = xy[~xy.str.startswith("<")].str.extract(r"^POINT\((-?[\d.]+) (-?[\d.]+)\)")          # a place on another planet starts with its name
g = read("range")
d = pd.DataFrame({"h": h}).join(q.rename(columns={0: "Lon", 1: "Lat"}).astype(float), how="left")
n0 = len(d)
d = d[d.Lat.notna()]
n1 = len(d)
d = d[(d.h > 0) & (d.h < 8850) & (~d.index.isin(massif) | d.index.isin(read("prominence").m))]          # Kilimanjaro is called a massif, but has a prominence
n2 = len(d)
used = set(g.r)                                                                          # an entry that other mountains name as their range is a range
gone = d[d.index.isin(used)]
lab = read("label").drop_duplicates("m").set_index("m").l
d["Mountain"] = lab.reindex(d.index).str.replace(",", " ", regex=False)
d["links"] = read("links").drop_duplicates("m").set_index("m").n
d["prom"] = read("prominence").groupby("m").v.max()
keep = d.index.isin(used) & d.prom.notna()                                               # but a mountain with a prominence is a mountain
print("ranges out:", (~keep & d.index.isin(used)).sum(), d[~keep & d.index.isin(used)].nlargest(25, "h").Mountain.tolist())
d = d[~d.index.isin(used) | keep]
n3 = len(d)
d["r"] = d.h.round(0)                                                                    # the same height within about 5 km: the same mountain twice
d = d.sort_values(["r", "links"], ascending=[False, False])
drop = []
for _, x in d.groupby("r"):
    a = x[["Lat", "Lon"]].values
    c = np.cos(np.radians(a[:, 0]))
    for i in range(1, len(a)):
        if ((abs(a[:i, 0] - a[i, 0]) < 0.05) & (abs(a[:i, 1] - a[i, 1]) * c[i] < 0.05)).any():
            drop.append(x.index[i])
d = d.drop(drop)
print("rows", n0, "with a place on Earth", n1, "no massifs", n2, "no ranges", n3, "no doubles", len(d))
bad = d.prom > d.h + 1
print("prominence over the height:", bad.sum())
d.loc[bad | (d.prom <= 0), "prom"] = np.nan
names = read("countries").drop_duplicates("c").set_index("c").cl.replace(SHORT)
names = names[names != "Soviet Union"]
c = read("country")
c["n"] = c.c.map(names)
c = c[c.n.notna() & c.m.isin(d.index)].drop_duplicates(["m", "n"])
f = read("roofs")
top = f.assign(v=f.v.astype(float), n=f.cl.replace(SHORT)).groupby("n").v.max()
over = c.assign(h=c.m.map(d.h), top=c.n.map(top))
over = over[(over.h > 4000) & (over.h > over.top + 30)]                                  # heights in feet written as metres
over = over[~over.m.isin(c[c.m.isin(over.m)].assign(h=lambda x: x.m.map(d.h), top=lambda x: x.n.map(top)).query("h <= top + 30").m)]
print("above the highest point of the country:", d.loc[over.m, ["Mountain", "h"]].values.tolist())
d, c = d.drop(over.m.unique()), c[~c.m.isin(over.m)]
d["Country"] = c.sort_values("n").groupby("m").n.agg(" / ".join)
r = g[~g.rl.eq("")].drop_duplicates("m").set_index("m").rl.str.replace(",", " ", regex=False)
d["Range"] = r
a = read("ascent")
a["y"] = a.d.str.extract(r"^(-?\d+)-")[0].astype(int)
a = a[(a.pr.astype(int) >= 9) & (a.y >= 1300)].groupby("m").y.min()
d["asc"] = a
d["Mountain"] = d.Mountain.fillna("(no English name)")
d["Country"] = d.Country.fillna("Not given")
w = d[~d.Country.str.contains("/") & d.Country.ne("Not given")]
far = []
for n, x in w.groupby("Country"):                                                        # a place far from every other mountain of its country is a slip
    if len(x) < 20:
        continue
    y, z = np.radians(x.Lat.values), np.radians(x.Lon.values)
    for i in np.flatnonzero(x.h.values >= 2000):
        c0 = np.sin(y) * np.sin(y[i]) + np.cos(y) * np.cos(y[i]) * np.cos(z - z[i])
        c0[i] = -1
        km = 6371 * np.arccos(np.clip(c0.max(), -1, 1))
        if km > 800:
            far.append((x.index[i], n, x.Mountain.iloc[i], x.h.iloc[i], x.Lat.iloc[i], x.Lon.iloc[i], round(km)))
slip = [q[0] for q in far if q[-1] > 2000]                                                # these keep their height, but lose the place
print("far away:", *far, sep="\n  ")
d["Range"] = d.Range.fillna("Not given")
d.loc[d.Country.eq("Not given") & d.Lat.lt(-60), "Country"] = "Antarctica"


def base(x, part):
    x = x.assign(Lat=x.Lat.mask(x.index.isin(slip)), Lon=x.Lon.mask(x.index.isin(slip)))
    lat = (np.floor(x.Lat / 5) * 5).astype("Int64")
    return pd.DataFrame({"Part": part, "Mountain": x.Mountain, "Country": x.Country, "Range": x.Range, "Height_m": x.h.round(1), "Height_band": band(x.h), "Prominence_m": x.prom.round(1), "First_ascent": x.asc.astype("Int64"), "Lon": x.Lon.round(3), "Lat": x.Lat.round(3), "Lat_band": lat, "Wiki_pages": x.links})


t = base(d, "Mountain")
t["Known"] = ((t.Prominence_m >= 300) | (t.Wiki_pages >= 10)).astype(int)          # big enough or well known: leaves out side peaks
t["Top"] = t.index.isin(t[t.Known == 1].dropna(subset=["Lat_band"]).sort_values("Height_m", ascending=False).drop_duplicates("Lat_band").index).astype(int)
t["Eight"] = ((t.Height_m >= 8000) & (t.Prominence_m >= 500)).astype(int)
t["Ultra"] = (t.Prominence_m >= 1500).astype(int)
t["Decade"] = (t.First_ascent // 10 * 10).astype("Int64")
big = (d.prom >= 300) | (d.links >= 10)
cell = d.assign(big=big)[~d.index.isin(slip)].assign(x=lambda q: np.floor(q.Lon / 2) * 2 + 1, y=lambda q: np.floor(q.Lat / 2) * 2 + 1).sort_values(["big", "h"], ascending=False).drop_duplicates(["x", "y"])
m = base(cell, "Map")
m["Cell"] = m.Mountain.where(m.Mountain.ne("(no English name)"), "No English name") + " (" + [f"{b:.0f}, {a:.0f}" for a, b in zip(cell.x, cell.y)] + ")"
m["Cell_lon"], m["Cell_lat"] = cell.x.values, cell.y.values
e = d.drop(columns="Country").join(c.set_index("m").n.rename("Country"), how="inner")
e = base(e, "Country")
e["Ultra"] = (e.Prominence_m >= 1500).astype(int)
f = f[~f.l.eq("")]
f["cl"] = f.cl.replace(SHORT)
f["v"] = f.v.astype(float)
f = f.sort_values("v", ascending=False).drop_duplicates("cl")
roof = pd.DataFrame({"Part": "Roof", "Mountain": f.l.str.replace(",", " ", regex=False), "Country": f.cl, "Height_m": f.v.round(1), "Height_band": band(f.v)})
out = pd.concat([t, m, e, roof], ignore_index=True)
t, e = t.reset_index(drop=True), e.reset_index(drop=True)
for k in ("Range", "Cell"):
    out[k] = out[k].fillna("(all)")
for k in ("Top", "Known", "Eight", "Ultra", "Lat_band", "First_ascent", "Decade", "Wiki_pages"):
    out[k] = out[k].astype("Int64")
out.to_csv(CLEAN / "mountains.csv", index=False)
if __name__ == "__main__":
    pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_rows", 300)
    print(out.groupby("Part").size(), "\n", t[t.Eight == 1][["Mountain", "Country", "Height_m", "Prominence_m", "First_ascent"]].to_string())
    k = t[t.Known == 1]
    print(k.sort_values("Height_m", ascending=False).drop_duplicates("Lat_band").sort_values("Lat_band")[["Lat_band", "Mountain", "Height_m"]].to_string())
    print("ultras", t.Ultra.sum(), t.Prominence_m.notna().sum(), e[e.Ultra == 1].Country.value_counts().head(25).to_dict())
    print("ascents", t.First_ascent.notna().sum(), t.groupby("Decade").Height_m.agg(["size", "max", "mean"]).round(0).T.to_string())
    print(pd.crosstab(e.Country, e.Height_band).sort_values("9 from 7,000", ascending=False).head(25).to_string())
    print(t[t.Height_m >= 6000].Range.value_counts().head(20), t.Range.value_counts().head(25), t.Mountain.value_counts().head(25))
    print(e[e.First_ascent.notna()].Country.value_counts().head(12), len(m))
    x = t.merge(roof, on="Country", suffixes=("", "_r"))
    x = e.merge(roof[["Country", "Height_m"]], on="Country", suffixes=("", "_r"))
    print("higher than the roof:", x[x.Height_m > x.Height_m_r + 30].sort_values("Height_m", ascending=False)[["Country", "Mountain", "Height_m", "Height_m_r", "Wiki_pages"]].head(60).to_string())
