"""Round 21: one row for each star, colours and distances added. python -I prep_StarColours.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "StarColours", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False)
CLASS = {"O": "1 O violet-blue", "B": "2 B blue", "A": "3 A blue-white", "F": "4 F white", "G": "5 G yellow", "K": "6 K orange", "M": "7 M red"}
LUM = {"I": "1 Supergiant", "II": "2 Bright giant", "III": "3 Giant", "IV": "4 Subgiant", "V": "5 Dwarf"}
p = read("props")
p["p"] = p.p.str.rsplit("/", n=1).str[-1]
full = p.drop_duplicates(["n", "s", "p"]).groupby(["n", "s"]).size().reset_index(name="k").sort_values(["n", "k", "s"], ascending=[True, False, True]).drop_duplicates("n")
one = p[p.p != "P31"].sort_values(["s", "p", "v"]).drop_duplicates(["n", "s", "p"]).pivot(index=["n", "s"], columns="p", values="v").reset_index()
d = full.merge(one, on=["n", "s"]).drop_duplicates("s")                     # one item for a number, one number for an item
m = read("magnitudes")
m["r"] = m["rank"].map(lambda r: 0 if "Preferred" in r else 1 if "Normal" in r else 9)
m = m[m.r < 9].sort_values(["s", "band", "r", "m"]).drop_duplicates(["s", "band"])
d["V"], d["B"] = (d.s.map(m[m.band == b].set_index("s").m) for b in ("Q4892529", "Q6746395"))
x = read("parallax")
x["r"] = x["rank"].map(lambda r: 0 if "Preferred" in r else 1 if "Normal" in r else 9)
x["err"] = pd.to_numeric(x.up) - x.plx
x = x[x.r < 9].sort_values(["s", "r", "err", "plx"]).drop_duplicates("s").set_index("s")
d["plx"], d["err"] = d.s.map(x.plx), d.s.map(x.err)
print("numbers", len(d), "no V", d.V.isna().sum(), "no parallax", d.plx.isna().sum(), "no error", (d.plx.notna() & d.err.isna()).sum())
con = read("constellations").drop_duplicates("c").set_index("c").name
d["Constellation"] = d.P59.str.rsplit("/", n=1).str[-1].map(con).fillna("Not given")
sp = d.P215.fillna("")
letter = lambda t: "Other" if re.match(r"^(C|S|W|D|N|R)", t) else (re.search(r"[OBAFGKM]", t) or [""])[0]
d["Letter"] = sp.map(letter)
print("odd types", d[~d.Letter.isin(list(CLASS))][["n", "P215", "V"]].to_string())
d["Colour_class"] = d.Letter.map(CLASS).fillna("8 Another or none")
lum = sp.map(lambda t: (re.search(r"III|II|IV|V|I", t) or [""])[0])
d["Size_class"] = lum.map(LUM).fillna("6 Not given")
print("not bright", d[d.V > 8][["n", "P215", "V"]].to_string(), d[d.V < -1.5][["n", "P215", "V"]])
d = d[d.V.between(-1.5, 8) & d.P215.notna() & d.P6258.astype(float).between(-90, 90) & ~d.P215.str.startswith("SN") & d.n.ne("HR 5958")].copy()          # no supernovae; T CrB (HR 5958) has the brightness of an outburst in Wikidata
nm = read("names")
nm["q"] = nm.name.str.match(r"^(HD|HR|HIP|SAO|BD|CD|TYC|Gaia)\b").astype(int)
nm = nm.sort_values(["s", "q"]).drop_duplicates("s").set_index("s").name
d["Star"] = d.s.map(nm).fillna(d.n)
dup = d.Star.str.lower().duplicated(keep=False)
d.loc[dup, "Star"] = d.Star + " (" + d.n + ")"
ra, dec = np.radians(d.P6257.astype(float)), np.radians(d.P6258.astype(float))
v = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
M = np.array([[-0.0548755604, -0.8734370902, -0.4838350155], [0.4941094279, -0.4448296300, 0.7469822445], [-0.8676661490, -0.1980763734, 0.4559837762]])          # J2000 to galactic (Hipparcos, vol. 1)
g = M @ v
lon, lat = np.arctan2(g[1], g[0]), np.arcsin(g[2])
z = np.sqrt(1 + np.cos(lat) * np.cos(lon / 2))
d["Sky_x"], d["Sky_y"] = (-100 * np.cos(lat) * np.sin(lon / 2) / z).round(2), (50 * np.sin(lat) / z).round(2)          # Hammer oval, the Milky Way lies on the long axis, longitude grows to the left
d["Milky_band"] = pd.cut(np.degrees(np.abs(lat)), [-1, 10, 20, 30, 45, 60, 90], labels=["1 Under 10 degrees", "2 10 to 20", "3 20 to 30", "4 30 to 45", "5 45 to 60", "6 Over 60 degrees"]).astype(str)
good = d.plx.gt(0) & d.err.gt(0) & (d.err / d.plx).le(0.2)
d["Distance_ly"] = (3261.5638 / d.plx).where(good).round(1)
d["Abs_mag"] = (d.V + 5 * np.log10(d.plx.where(good) / 100)).round(2)
d["Suns"] = (10 ** ((4.83 - d.Abs_mag) / 2.5)).round(3)
d["BV"] = (d.B - d.V).round(3)
d["BV"] = d.BV.where(d.BV.between(-0.45, 2.2) | (d.BV.between(2.2, 6) & d.Colour_class.str[0].isin(["7", "8"])))          # one F star with 3.98 is a wrong entry
d["Distance_band"] = pd.cut(d.Distance_ly, [0, 50, 100, 200, 400, 800, 1600, 1e6], labels=["1 Under 50", "2 50 to 100", "3 100 to 200", "4 200 to 400", "5 400 to 800", "6 800 to 1,600", "7 Over 1,600"]).astype(object).fillna("8 Not certain")
yr = 2026 - d.Distance_ly
d["Light_left"] = pd.cut(yr, [-1e7, 0, 500, 1000, 1500, 1800, 1900, 1950, 2027], labels=["1 Before year 0", "2 Years 0 to 500", "3 500 to 1000", "4 1000 to 1500", "5 1500 to 1800", "6 1800 to 1900", "7 1900 to 1950", "8 Since 1950"]).astype(object).fillna("9 Not certain")
d["Bright_band"] = pd.cut(d.V, [-9, 2, 3, 4, 5, 6, 9], labels=["1 Up to 2", "2 2 to 3", "3 3 to 4", "4 4 to 5", "5 5 to 6", "6 Over 6"]).astype(str)
d["Naked_eye_map"] = d.V.le(5.4).map({True: "On the map", False: "Too faint for the map"})
d["HR_x"], d["HR_y"] = (d.BV / 0.035).round() * 0.035, (np.log10(d.Suns.where(d.Suns > 0)) / 0.12).round() * 0.12
c = d[d.HR_x.notna() & d.HR_y.notna() & d.HR_x.le(2.2)]
d["HR_cell"] = pd.Series("c" + c.HR_x.round(3).astype(str) + "/" + c.HR_y.round(2).astype(str), index=c.index)
top = d[d.HR_cell.notna()].groupby(["HR_cell", "Colour_class"]).size().reset_index(name="k").sort_values(["k", "Colour_class"], ascending=[False, True]).drop_duplicates("HR_cell").set_index("HR_cell").Colour_class
d["Cell_class"] = d.HR_cell.map(top).fillna("8 Another or none")
top = d[d.HR_cell.notna() & d.Size_class.ne("6 Not given")].groupby(["HR_cell", "Size_class"]).size().reset_index(name="k").sort_values(["k", "Size_class"], ascending=[False, True]).drop_duplicates("HR_cell").set_index("HR_cell").Size_class
d["Cell_size"] = d.HR_cell.map(top).fillna("6 Not given")
d["HR_cell"] = d.HR_cell.fillna("none")
o = d.assign(Number=d.n, Spectral_type=d.P215, Magnitude=d.V)[["Star", "Number", "Constellation", "Colour_class", "Size_class", "Spectral_type", "Magnitude", "Bright_band", "BV", "Distance_ly", "Distance_band", "Light_left", "Abs_mag", "Suns", "Milky_band", "Naked_eye_map", "Sky_x", "Sky_y", "HR_cell", "HR_x", "HR_y", "Cell_class", "Cell_size"]]
o = o.sort_values("Magnitude")
o.to_csv(CLEAN / "stars.csv", index=False, encoding="utf-8")
if __name__ == "__main__":
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40)
    print(len(o), "cells", o.HR_cell.nunique(), "V under 5:", o.Magnitude.le(5).sum(), o.Magnitude.le(5.3).sum(), "dup names", dup.sum(), o.isna().sum().to_dict())
    for k in ("Colour_class", "Size_class", "Distance_band", "Light_left", "Bright_band", "Milky_band"):
        print(o[k].value_counts().sort_index().to_dict())
    print(o.head(25)[["Star", "Constellation", "Spectral_type", "Magnitude", "BV", "Distance_ly", "Suns"]])
    print(o.nlargest(15, "Suns")[["Star", "Spectral_type", "Magnitude", "BV", "Distance_ly", "Suns"]]); print(o.nsmallest(20, "Distance_ly")[["Star", "Spectral_type", "Magnitude", "BV", "Distance_ly", "Suns"]])
    print("brighter than sun", (o.Suns > 1).sum(), o.Suns.notna().sum(), o.Suns.median())
    print(o.groupby("Colour_class").agg(n=("Star", "size"), ly=("Distance_ly", "median"), suns=("Suns", "median"), bv=("BV", "median"), dwarf=("Size_class", lambda s: (s == "5 Dwarf").mean()), giant=("Size_class", lambda s: s.str[0].isin(list("123")).mean())))
    q = o.groupby("Constellation").agg(n=("Star", "size"), blue=("Colour_class", lambda s: s.str[0].isin(list("12")).mean()), red=("Colour_class", lambda s: s.str[0].isin(list("67")).mean()), ly=("Distance_ly", "median")); print(len(q)); print(q.sort_values("blue").to_string())
    print(o.groupby("Milky_band").Colour_class.value_counts(normalize=True).unstack().round(3))
    print(o.nlargest(8, "BV")[["Star", "Spectral_type", "BV"]], o.nsmallest(8, "BV")[["Star", "Spectral_type", "BV"]])
    print(pd.crosstab(o.Bright_band, o.Colour_class))
