"""Round 22: the clean table of the mosquito traps of Edmonton. python -I prep_MosquitoesEdmonton.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "MosquitoesEdmonton", Path(sys.argv[2])
MON = {4: "04 Apr", 5: "05 May", 6: "06 Jun", 7: "07 Jul", 8: "08 Aug", 9: "09 Sep", 10: "10 Oct", 11: "11 Nov"}
STATIONS = ["EDMONTON STONY PLAIN CS", "EDMONTON BLATCHFORD", "EDMONTON INTERNATIONAL CS"]
AREA = {"Core": "Inside the city", "Peripheral": "Edge of the city", "Outer": "Outside the city", "Other": "Other"}
read = lambda n: pd.read_csv(RAW / n, dtype=str, keep_default_na=False)


def species(g, e):
    g = {"Ochlerotatus": "Aedes", "Coquillettidia": "Mansonia"}.get(g, g)      # the two files use an older and a newer name of the same genus
    e2 = e.lower()
    if g == "Male":
        return "Males, not named", "Males"
    if g in ("Misc", "#N/A", ""):
        return "Not identified", "Not identified"
    if e2 in ("unid", "spp.", ""):
        return f"{g}, kind not given", "Other Aedes" if g == "Aedes" else "Other species"
    if e2 in ("banded legs", "black legs", "broad-banded", "double-banded"):
        return f"{g}, {e2.replace('-', ' ')}", "Other Aedes"
    n = f"{g} {e}"
    return n, n if n in ("Aedes vexans", "Aedes flavescens", "Culiseta inornata") else "Other Aedes" if g == "Aedes" else "Other species"


def catches(name, part):
    d = read(name)
    bad = d.include.str.lower().eq("no data")                     # the city marks catches that failed; they are left out
    print(part, "rows", len(d), "left out", bad.sum(), "mosquitoes in them", pd.to_numeric(d[bad]["count"], errors="coerce").sum())
    d = d[~bad].copy()
    d["n"] = pd.to_numeric(d["count"])
    d["t"] = pd.to_datetime(d.trap_date)
    d.loc[d.t.eq("1992-04-08"), "t"] = pd.Timestamp("1992-08-04")   # day and month were swapped: 4 August is the missing Tuesday of that summer
    d["Lat"], d["Lon"] = d.latitude.astype(float), d.longitude.astype(float)
    d["trap"] = d.trap_region.str.strip().replace("Outer Community-Wst", "Outer Community-West") + "|" + d.Lat.round(2).astype(str) + "|" + d.Lon.round(2).astype(str)
    s = [species(a, b) for a, b in zip(d.genus, d.specific_epithet)]
    d["Species"], d["Kind"] = [x[0] for x in s], [x[1] for x in s]
    d["Sex"] = d.gender.map({"Male": "Male", "Female": "Female"}).fillna("Not known")
    pos = d.groupby("trap")[["Lat", "Lon"]].mean().round(4)
    base = dict(Part=part, Date=d.t.dt.strftime("%Y-%m-%d"), Year_no=d.t.dt.year, Month_name=d.t.dt.month.map(MON), Half=[f"{m:02d} {MON[m][3:]} {'1 to 15' if q <= 15 else '16 on'}" for m, q in zip(d.t.dt.month, d.t.dt.day)],
                Trap=d.trap.str.split("|").str[0], Trap_key=d.trap, Area=d.comparison_group.map(AREA).fillna("Other"))
    r = pd.DataFrame(base | dict(Species=d.Species, Kind=d.Kind, Sex=d.Sex, Mosquitoes_n=d.n))
    k = [c for c in base]
    r = r.groupby(k + ["Species", "Kind", "Sex"], as_index=False).Mosquitoes_n.sum()
    one = r.drop_duplicates(["Date", "Trap_key"])[k].assign(Part=part + " catch", Catch_n=1)
    one["Lat"], one["Lon"] = one.Trap_key.map(pos.Lat), one.Trap_key.map(pos.Lon)
    return r[r.Mosquitoes_n > 0], one


a, b = catches("traps.csv", "Light")
c, e = catches("co2.csv", "CO2")
w = read("weather.csv")
w = w[w.station_name.isin(STATIONS)].copy()
w["d"] = pd.to_datetime(w.date)
w = w[w.d.dt.month.between(5, 8) & w.d.dt.year.between(2000, 2025)]
w["r"], w["t"] = pd.to_numeric(w.total_precipitation_mm), pd.to_numeric(w.mean_temperature_c)
print("weather days with n stations", w.dropna(subset="r").groupby("d").station_name.nunique().value_counts().to_dict())
w = w.groupby(["d", "station_name"], as_index=False)[["r", "t"]].mean()
g = w.groupby("d")[["r", "t"]].mean()                              # each day: the mean of the stations that reported
g = g.groupby(g.index.year).agg(Rain_mm=("r", "sum"), days=("r", "count"), Mean_temp=("t", "mean")).round(1)
print(g)
g = g[g.index <= 2023]
g["Rain_band"] = pd.cut(g.Rain_mm, [0, 200, 280, 999], labels=["1 Dry: under 200 mm", "2 Middle", "3 Wet: 280 mm or more"]).astype(str)
rain = pd.DataFrame({"Part": "Rain", "Year_no": g.index, "Rain_mm": g.Rain_mm.values, "Mean_temp": g.Mean_temp.values})
t = pd.concat([a, b, c, e, rain])
t["Year_text"] = "Y" + t.Year_no.astype(int).astype(str)
t["Rain_band"] = t.Year_no.map(g.Rain_band).fillna("(no weather)")
NAMED = {"Rural-North East", "Rural-North West", "Rural-South East", "River Valley-West", "Residential-North", "Outer Community-North East", "Extended Rural-South West", "Outer Community-South1", "Outer Community-West"}
keys = sorted(b.Trap_key.unique())
size = b.groupby("Trap_key").size()
lab = {}
for i, q in enumerate(keys):
    n = q.split("|")[0]
    same = [x for x in keys if x.split("|")[0] == n]
    lab[q] = n if n in NAMED and size[q] == max(size[x] for x in same) else "".join("\u00a0" if i >> z & 1 else "\u2007" for z in range(7))
t["Map_label"] = t.Trap_key.map(lab).fillna("(none)")
for x in ("Month_name", "Half", "Trap", "Trap_key", "Area", "Species", "Kind", "Sex"):
    t[x] = t[x].fillna("(all)")
t["Date"] = t.Date.fillna("")
for x in ("Year_no", "Catch_n"):
    t[x] = t[x].astype("Int64")
t.to_csv(CLEAN / "mosquitoes.csv", index=False)
if __name__ == "__main__":
    pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200); pd.set_option("display.max_columns", 30)
    print(len(t), a.Mosquitoes_n.sum(), len(b), b.Trap_key.nunique(), b.Trap.nunique(), a.groupby("Sex").Mosquitoes_n.sum().to_dict(), c.Mosquitoes_n.sum(), len(e))
    f = a[a.Sex != "Male"]
    y = pd.DataFrame({"fem": f.groupby("Year_no").Mosquitoes_n.sum(), "c": b.groupby("Year_no").size()}); y["per"] = y.fem / y.c; y["rain"] = g.Rain_mm; y["temp"] = g.Mean_temp; y["band"] = g.Rain_band
    print(y.round(1), y.corr("spearman", numeric_only=True).per, y.groupby("band").per.agg(["mean", "median", "size"]))
    print(f.groupby("Kind").Mosquitoes_n.sum(), f.groupby("Species").Mosquitoes_n.sum().sort_values(ascending=False).head(22))
    print((f.groupby("Area").Mosquitoes_n.sum() / b.groupby("Area").size()), (f.groupby("Half").Mosquitoes_n.sum() / b.groupby("Half").size()), b.groupby("Half").size())
    cf = c[c.Sex != "Male"]
    print(cf.groupby("Year_no").Mosquitoes_n.sum() / e.groupby("Year_no").size(), e.groupby("Year_no").size(), cf.groupby(["Year_no", "Kind"]).Mosquitoes_n.sum().unstack(), cf.groupby(["Year_no", "Species"]).Mosquitoes_n.sum().unstack().T)
    print(b.groupby(["Trap_key"]).agg(Area=("Area", "first"), n=("Catch_n", "size"), y0=("Year_no", "min"), y1=("Year_no", "max")).assign(per=f.groupby("Trap_key").Mosquitoes_n.sum() / size).round(1))
    print(a[a.Species == "Culex pipiens"].groupby("Year_no").Mosquitoes_n.sum().to_dict())
