"""Round 21: the clean tables of the meteors of 2025. python -I prep_MeteorShowers.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "MeteorShowers", Path(sys.argv[2])
COL = {2: "t", 3: "no", 4: "code", 5: "sol", 7: "ra", 9: "dec", 11: "lam", 13: "bet", 15: "vg", 27: "incl", 63: "lat", 65: "lon", 67: "hb", 73: "he", 75: "dur", 76: "mag"}
GROUP = {"GEM": "Geminids", "PER": "Perseids", "SDA": "Southern delta Aquariids", "ORI": "Orionids", "ETA": "eta Aquariids", "STA": "Southern Taurids", "QUA": "Quadrantids", "CAP": "alpha Capricornids", "LEO": "Leonids", "LYR": "April Lyrids"}
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")

name = {}                                                                                     # the names in the list of the IAU Meteor Data Center
for line in (RAW / "iau_names.txt").read_bytes().decode("latin-1").splitlines():
    q = [x.strip().strip('"').strip() for x in line.split("|")]
    if line.startswith('"') and len(q) > 5 and q[1].isdigit():
        name.setdefault(int(q[1]), q[4])
d = pd.read_csv(RAW / "2025.txt.gz", sep=";", comment="#", header=None, usecols=list(COL), skipinitialspace=True, low_memory=False).rename(columns=COL)
d["t"], d["code"] = pd.to_datetime(d.t.str.strip(), format="mixed"), d.code.str.strip()
sho = d.no.gt(0)
print(len(d), "names missing", sorted(set(d[sho].no) - set(name)))
d["Shower"] = d.no.map(name).where(sho, "No known shower").fillna(d.code)
d["Shower"] = d.Shower.where(~d.code.isin(GROUP), d.code.map(GROUP))
d["Source"] = d.code.map(GROUP).fillna("Another shower").where(sho, "No known shower")
BIG = ["Geminids", "Perseids", "Southern delta Aquariids", "Orionids", "eta Aquariids", "No known shower"]
d["Big_five"] = d.Source.where(d.Source.isin(BIG), "Another shower")
d["Month_name"], d["Day_no"] = d.t.dt.month.map(lambda m: MON[m - 1]), d.t.dt.day
d["Fire"] = d.mag.le(-4).astype(int)
SUM = dict(Meteors_n=("vg", "size"), Speed_sum=("vg", "sum"), Begin_sum=("hb", "sum"), End_sum=("he", "sum"), Mag_sum=("mag", "sum"), Dur_sum=("dur", "sum"), Fireballs_n=("Fire", "sum"))
add = lambda part, by, x=d: x.groupby(by).agg(**SUM).reset_index().assign(Part=part)
day = add("By day", ["Month_name", "Day_no", "Source", "Shower"])
d["Hour_no"] = ((d.t.dt.hour + d.t.dt.minute / 60 + d.t.dt.second / 3600 + d.lon / 15) % 24).astype(int)          # mean solar time at the place of the meteor
d["Night_hour"] = d.Hour_no.where(d.Hour_no < 12, d.Hour_no - 24)                                          # -2 = from 22:00 to 23:00, 0 = the first hour after midnight
hour = add("Hour", ["Hour_no", "Night_hour", "Source", "Big_five"])
d["Speed_no"] = (d.vg // 2 * 2).astype(int)
BANDS = [(0, "1 Under 20 km/s"), (20, "2 20 to 29"), (30, "3 30 to 39"), (40, "4 40 to 49"), (50, "5 50 to 59"), (60, "6 60 or more")]
band = lambda v: pd.cut(v, [-1, 20, 30, 40, 50, 60, 99], right=False, labels=[b for _, b in BANDS]).astype(str)
d["Speed_band"] = band(d.vg)
d["Bright_band"] = pd.cut(d.mag, [-99, -4, -3, -2, -1, 0, 1, 99], labels=["1 Mag. -4 or brighter", "2 -4 to -3", "3 -3 to -2", "4 -2 to -1", "5 -1 to 0", "6 0 to 1", "7 Fainter than 1"]).astype(str)
speed = add("Speed", ["Speed_no", "Speed_band", "Bright_band", "Source", "Big_five"])
duel = []
for k in ("Geminids", "Perseids"):
    x = d[d.Source.eq(k)]
    c = x.t.dt.normalize().value_counts().sort_index()
    duel.append(pd.DataFrame({"Part": "Duel", "Source": k, "Peak_day": (c.index - c.idxmax()).days, "Meteors_n": c.values}))
    print(k, "peak", c.idxmax(), c.max())
duel = pd.concat(duel)
duel = duel[duel.Peak_day.between(-14, 7)]
bub = d[sho].groupby("Shower").agg(Meteors_n=("vg", "size"), V=("vg", "mean"), H=("hb", "mean")).reset_index()
bub = bub[bub.Meteors_n >= 1000].assign(Part="Shower averages", Source=lambda x: x.Shower.where(x.Shower.isin(GROUP.values()), "Another shower"))

D, B = 2.0, 5.0                                                                               # the sky: small squares for the showers (the colour is the strongest one), larger squares for the meteors without a shower
cell = lambda v, k: v // k * k + k / 2
g = d[sho].groupby([cell(d.ra, D), cell(d.dec, D), "Source"]).size().rename("k").reset_index()
g["n"] = g.groupby(["ra", "dec"]).k.transform("sum")
g = g.sort_values(["k", "Source"], ascending=[False, True]).drop_duplicates(["ra", "dec"])
g = g[g.n >= 30]
r = d[~sho].groupby([cell(d.ra, B), cell(d.dec, B)]).size().rename("n").reset_index()
r = r[r.n >= 100].merge(g.assign(ra=cell(g.ra, B), dec=cell(g.dec, B))[["ra", "dec"]].drop_duplicates(), on=["ra", "dec"], how="left", indicator=True)
r = r[r._merge.eq("left_only")].assign(Source="No known shower")
g = pd.concat([g, r])
sky = pd.DataFrame({"Part": "Sky", "Source": g.Source.values, "X": g.ra.values, "Y": g.dec.values, "Meteors_n": g.n.values, "Cell": [f"s{i}" for i in range(len(g))]})
E = 4.0                                                                                       # the same sky turned with the Sun: 0 is the way the Earth flies, 90 the direction away from the Sun
d["sx"] = (270 - (d.lam - d.sol) + 180) % 360 - 180
d["ex"], d["ey"] = d.sx // E * E + E / 2, d.bet // E * E + E / 2
h = d.groupby(["ex", "ey"]).vg.agg(["size", "mean"]).reset_index()
h = h[h["size"] >= 40]
sun = pd.DataFrame({"Part": "Earth view", "Speed_band": band(h["mean"]), "X": h.ex, "Y": h.ey, "Meteors_n": h["size"], "Cell": [f"e{i}" for i in range(len(h))]})
G = 2.0
w = d.groupby([d.lon // G * G + G / 2, d.lat // G * G + G / 2]).size().rename("n").reset_index()
ground = pd.DataFrame({"Part": "Ground", "X": w.lon, "Y": w.lat, "Meteors_n": w.n, "Count_band": pd.cut(w.n, [0, 9, 99, 999, 9999, 1e9], labels=["1 Under 10", "2 10 to 99", "3 100 to 999", "4 1,000 to 9,999", "5 10,000 or more"]).astype(str), "Cell": [f"g{i}" for i in range(len(w))]})

t = pd.concat([day, hour, speed, duel, bub, sky, sun, ground])
TXT = ["Source", "Big_five", "Shower", "Month_name", "Speed_band", "Bright_band", "Count_band"]
t[TXT] = t[TXT].fillna("(all)")
t["Cell"] = t.Cell.fillna("")
t["Hour_text"] = t.Hour_no.map(lambda v: f"{int(v):02d}:00" if v == v else "(all)")
t["Day_text"] = t.Day_no.map(lambda v: f"{int(v):02d}" if v == v else "(all)")
for c in ("Day_no", "Hour_no", "Night_hour", "Speed_no", "Peak_day", "Meteors_n", "Fireballs_n"):
    t[c] = t[c].astype("Int64")
t = t[["Part", *TXT, "Day_no", "Day_text", "Hour_no", "Hour_text", "Night_hour", "Speed_no", "Peak_day", "Meteors_n", "Fireballs_n", "Speed_sum", "Begin_sum", "End_sum", "Mag_sum", "Dur_sum", "V", "H", "X", "Y", "Cell"]].round(3)
t.to_csv(CLEAN / "meteors.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), sky.Source.value_counts().to_dict(), sun.Speed_band.value_counts().to_dict(), ground.Count_band.value_counts().to_dict())
print(d.Bright_band.value_counts().to_dict(), d[sho].groupby(["code", "Shower"]).size().sort_values(ascending=False).head(24), bub.shape)
print("shower names", d[sho].Shower.nunique(), "codes", d[sho].code.nunique())
print(d.groupby("Hour_no").size().to_dict())
