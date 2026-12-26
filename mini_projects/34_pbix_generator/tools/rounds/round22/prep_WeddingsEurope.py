"""Round 22: the clean table of marriages and divorces. python -I prep_WeddingsEurope.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "WeddingsEurope", Path(sys.argv[2])
N, S, W, C, E = "North", "South", "West", "Centre", "East and Balkans"
# EU, EFTA and candidate countries only: Eurostat limits the reuse of data of other countries
LAND = {"AT": ("Austria", W), "BE": ("Belgium", W), "BG": ("Bulgaria", E), "CH": ("Switzerland", W), "CY": ("Cyprus", S), "CZ": ("Czechia", C), "DE": ("Germany", W), "DK": ("Denmark", N), "EE": ("Estonia", N), "EL": ("Greece", S), "ES": ("Spain", S), "FI": ("Finland", N), "FR": ("France", W),
        "HR": ("Croatia", E), "HU": ("Hungary", C), "IE": ("Ireland", W), "IS": ("Iceland", N), "IT": ("Italy", S), "LI": ("Liechtenstein", W), "LT": ("Lithuania", N), "LU": ("Luxembourg", W), "LV": ("Latvia", N), "MT": ("Malta", S), "NL": ("Netherlands", W), "NO": ("Norway", N), "PL": ("Poland", C),
        "PT": ("Portugal", S), "RO": ("Romania", E), "SE": ("Sweden", N), "SI": ("Slovenia", C), "SK": ("Slovakia", C), "AL": ("Albania", E), "BA": ("Bosnia and Herzegovina", E), "GE": ("Georgia", E), "MD": ("Moldova", E), "ME": ("Montenegro", E), "MK": ("North Macedonia", E), "RS": ("Serbia", E),
        "TR": ("Türkiye", E), "UA": ("Ukraine", E)}


def read(n):
    d = pd.read_csv(RAW / f"{n}.tsv", sep="\t", dtype=str, keep_default_na=False)
    k = d.columns[0]
    names = k.split("\\")[0].split(",")
    d[names] = d[k].str.split(",", expand=True).values
    d = d.drop(columns=k).melt(names, var_name="year", value_name="v")
    d["year"] = d.year.str.strip().astype(int)
    d["v"] = pd.to_numeric(d.v.str.extract(r"^\s*(-?[\d.]+)")[0])
    return d.dropna(subset="v").drop(columns=["freq"] + (["unit"] if "unit" in names else []))


def join(d, key):
    """Germany with the former GDR before 1991, metropolitan France until the whole country is given."""
    for old, new in (("DE_TOT", "DE"), ("FX", "FR")):
        a, b = d[d.geo.eq(old)].assign(geo=new), d[d.geo.eq(new)]
        both = pd.concat([a, b] if new == "DE" else [b, a]).drop_duplicates(key + ["year"])
        d = pd.concat([d[~d.geo.isin([old, new])], both])
    return d


def wide(n, m):
    return join(read(n), ["geo", "indic_de"]).pipe(lambda d: d[d.indic_de.isin(m)]).assign(m=lambda d: d.indic_de.map(m))


M = {"GNUPRT": "Marriage_rate", "MARRIAGE": "Marriages_n", "FAGEMAR1": "Bride_age", "MAGEMAR1": "Groom_age"}
a = pd.concat([wide("demo_nind", M), wide("demo_ndivind", {"DIV": "Divorces_n", "GDIVRT": "Divorce_rate", "DIVMARPCT": "Per_100"}), wide("demo_find", {"NMARPCT": "Outside_pct"})])
eu = a[a.geo.eq("EU27_2020")]
r = a[a.geo.isin(LAND)].pivot_table(index=["geo", "year"], columns="m", values="v").reset_index()
r.insert(0, "Part", "Country and year")
e = eu.pivot_table(index=["geo", "year"], columns="m", values="v").reset_index()
e.insert(0, "Part", "European Union")
# the latest year of each country, not before 2019
RATES = ["Marriage_rate", "Divorce_rate", "Outside_pct", "Bride_age", "Groom_age", "Per_100"]
l = a[a.geo.isin(LAND) & a.year.ge(2019) & a.m.isin(RATES)].sort_values("year").drop_duplicates(["geo", "m"], keep="last")
last = l.pivot(index="geo", columns="m", values="v").reset_index()
last.insert(0, "Part", "Latest")
last["Latest_year"] = last.geo.map(l[l.m.eq("Marriage_rate")].set_index("geo").year)
b = last.Marriage_rate
last["Rate_band"] = [("1 Under 3.5" if x < 3.5 else "2 3.5 to 3.9" if x < 4 else "3 4.0 to 4.9" if x < 5 else "4 5.0 to 5.9" if x < 6 else "5 6.0 and more") if x == x else "(none)" for x in b]
GRID = dict(IS=(0, 8), NO=(3, 8), SE=(4, 8), FI=(5, 8), DK=(3, 7), EE=(6, 7), IE=(0, 6), NL=(2, 6), DE=(3, 6), LV=(6, 6), BE=(1, 5), LU=(2, 5), CZ=(4, 5), PL=(5, 5), LT=(6, 5), FR=(1, 4), CH=(2, 4), AT=(3, 4), SK=(4, 4), HU=(5, 4), UA=(6, 4), MD=(7, 4),
            PT=(0, 3), ES=(1, 3), IT=(2, 3), SI=(3, 3), HR=(4, 3), RS=(5, 3), RO=(6, 3), ME=(4, 2), MK=(5, 2), BG=(6, 2), GE=(8, 2), AL=(4, 1), EL=(5, 1), TR=(7, 1), MT=(3, 0), CY=(7, 0))          # a simple map of tiles, made by hand
GRID = {k: (2 * x + y % 2, y) for k, (x, y) in GRID.items()}          # every second row is moved by half a tile, so the circles do not touch
last["Grid_x"], last["Grid_y"] = (last.geo.map(lambda g: GRID.get(g, (None, None))[i]).astype("Int64") for i in (0, 1))
# first marriages by age
g = join(read("demo_nsinagec"), ["geo", "sex", "age"])
AGE = {"Y10-14": "1 Under 20", "Y15-19": "1 Under 20", "Y20-24": "2 20 to 24", "Y25-29": "3 25 to 29", "Y30-34": "4 30 to 34", "Y35-39": "5 35 to 39"}
older = [x for x in g.age.unique() if re.fullmatch(r"Y(4|5)\d-\d\d|Y60-64|Y_GE\d+|Y65-69", x)]
print("age codes", sorted(x for x in g.age.unique() if not re.fullmatch(r"Y\d+", x)))
tot, unk = (g[g.age.eq(x) & g.geo.isin(LAND)].set_index(["geo", "sex", "year"]).v for x in ("TOTAL", "UNK"))
y = g[g.age.isin(AGE) & g.geo.isin(LAND)].assign(Age_group=lambda d: d.age.map(AGE)).groupby(["geo", "sex", "year", "Age_group"]).v.sum().reset_index()
have = g[g.age.eq("Y25-29") & g.v.gt(0)].set_index(["geo", "sex", "year"]).index
y = y[pd.MultiIndex.from_frame(y[["geo", "sex", "year"]]).isin(have) & pd.MultiIndex.from_frame(y[["geo", "sex", "year"]]).isin(tot.index)]
rest = tot.sub(unk.reindex(tot.index).fillna(0)).sub(y.groupby(["geo", "sex", "year"]).v.sum()).dropna().rename("v").reset_index().assign(Age_group="6 40 and older")
print("negative rest", (rest.v < 0).sum())
y = pd.concat([y, rest])
y = y.assign(Part="First marriages by age", Who=y.sex.map({"F": "Women", "M": "Men", "T": "All"}), First_n=y.v.round())[["Part", "geo", "year", "Who", "Age_group", "First_n"]]
# divorces by duration
h = join(read("demo_ndivdur"), ["geo", "duration"])
print("durations", sorted(x for x in h.duration.unique() if not re.fullmatch(r"Y\d+", x)))
DUR = {**{f"Y{i}": "1 Under 5 years" for i in range(1, 5)}, "Y_LT1": "1 Under 5 years", "Y5-9": "2 5 to 9", "Y10-14": "3 10 to 14", "Y15-19": "4 15 to 19", "Y_GE20": "5 20 and more"}
h = h[h.geo.isin(LAND)]
u = h[h.duration.isin(DUR)].assign(Duration=lambda d: d.duration.map(DUR)).groupby(["geo", "year", "Duration"]).v.sum().reset_index()
t2 = h[h.duration.eq("TOTAL")].set_index(["geo", "year"]).v
s2 = u.groupby(["geo", "year"]).v.sum()
ok = (s2 / t2).dropna()
print("duration sums / total, latest", ok[ok.index.get_level_values(1) >= 2019].sort_values().round(3).head(8).to_dict(), ok.describe())
u = u[pd.MultiIndex.from_frame(u[["geo", "year"]]).isin(ok[ok.between(0.97, 1.001)].index)]
u = u.assign(Part="Divorces by duration", Divorced_n=u.v)[["Part", "geo", "year", "Duration", "Divorced_n"]]
one = h[h.duration.str.fullmatch(r"Y\d+") & h.year.ge(2010)]
one = one.assign(Part="Divorces by single year", Years_married=one.duration.str[1:].astype(int), Divorced_n=one.v)
one = one[one.Years_married.le(40)][["Part", "geo", "year", "Years_married", "Divorced_n"]]
o = pd.concat([r, e, last, y, u, one]).rename(columns={"year": "Year_no"})
o["Country"] = o.geo.map(lambda g: LAND[g][0] if g in LAND else "European Union")
o["Region"] = o.geo.map(lambda g: LAND[g][1] if g in LAND else "European Union")
o["Year_label"] = o.Year_no.map(lambda v: f"Y{int(v)}" if v == v else "(latest)")
for c in ("Who", "Age_group", "Duration", "Rate_band"):
    o[c] = o[c].fillna("(all)")
for c in ("Year_no", "Latest_year", "Years_married", "Marriages_n", "Divorces_n", "First_n", "Divorced_n"):
    o[c] = o[c].round().astype("Int64")
first = ["Part", "Country", "Region", "Year_no", "Who", "Age_group", "Duration"]
o = o[first + [c for c in o if c not in first + ["Grid_x", "Grid_y"]] + ["Grid_x", "Grid_y"]]
o.drop(columns="geo").to_csv(CLEAN / "weddings.csv", index=False)
print(len(o), o.Part.value_counts().to_dict())
print(last.sort_values("Marriage_rate").to_string())
