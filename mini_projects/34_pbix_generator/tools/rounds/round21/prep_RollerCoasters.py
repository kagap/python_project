"""Round 21: the clean table of roller coasters and amusement parks. python -I prep_RollerCoasters.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "RollerCoasters", Path(sys.argv[2])
rd = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False)
SAME = {"People's Republic of China": "China", "British Hong Kong": "Hong Kong", "Republic of Ireland": "Ireland", "Empire of Japan": "Japan", "German Reich": "Germany", "Austria–Hungary": "Austria", "Czechoslovakia": "Czechia", "Czech Republic": "Czechia", "The Bahamas": "Bahamas", "The Gambia": "Gambia"}
REGION = {r: x.split(",") for r, x in {
    "North America": "United States,Canada", "Latin America": "Mexico,Argentina,Bolivia,Brazil,Chile,Colombia,Costa Rica,Ecuador,El Salvador,Guadeloupe,Guatemala,Guyana,Jamaica,Peru,Bahamas,Uruguay,Venezuela",
    "East Asia": "Japan,China,Hong Kong,Taiwan,South Korea,North Korea,Mongolia", "Australia and New Zealand": "Australia,New Zealand",
    "South and Southeast Asia": "Afghanistan,Bangladesh,Brunei,India,Indonesia,Malaysia,Myanmar,Nepal,Pakistan,Philippines,Singapore,Thailand,Vietnam",
    "Middle East, Africa, Central Asia": "Algeria,Armenia,Azerbaijan,Bahrain,Cameroon,Chad,Egypt,Ethiopia,Georgia,Ghana,Iran,Iraq,Israel,Kuwait,Mauritius,Morocco,Nigeria,Palestine,Qatar,Saudi Arabia,South Africa,Syria,Tajikistan,Gambia,Tunisia,Turkey,Turkmenistan,United Arab Emirates,Uzbekistan"}.items()}
REG = {c: r for r, cs in REGION.items() for c in cs}
MAKER = {"Vekoma Rides Manufacturing B.V.": "Vekoma", "Intamin Amusement Rides Int. Corp. Est.": "Intamin", "Mack Rides GmbH & Co KG": "Mack Rides", "Gerstlauer Amusement Rides GmbH": "Gerstlauer", "ZIERER Karussell- und Spezialmaschinenbau GmbH & Co. KG": "Zierer", "Antonio Zamperla S.p.A": "Zamperla",
         "Maurer Söhne": "Maurer", "Anton Schwarzkopf": "Schwarzkopf", "Philadelphia Toboggan Coasters": "Philadelphia Toboggan", "Rocky Mountain Construction": "Rocky Mountain", "Great Coasters International": "Great Coasters", "Custom Coasters International": "Custom Coasters", "TOGO": "Togo"}
NOT_BUILT = {"proposed building or structure", "conceptual artwork", "roller coaster model", "proposed railway line", "planned event", "abandoned project", "concept", "Ponzi scheme", "proposed tower"}


def load(what):
    n, l, d, p = (rd(f"{what}_{k}") for k in ("names", "linked", "dates", "places"))
    l["p"] = l.p.str.rsplit("/").str[-1]
    l = l[~l.v.str.contains("genid")]
    off = set(l[l.p.eq("P31") & l.vLabel.isin(NOT_BUILT)].i) - {"http://www.wikidata.org/entity/Q283168"}
    t = n.drop_duplicates("i")
    t = t[~t.i.isin(off)].set_index("i")
    print(what, len(n), "not built, plans, models:", [n.set_index("i").iLabel[i] for i in off])
    c = l[l.p.eq("P17")].assign(c=lambda x: x.vLabel.replace(SAME))
    c = c.assign(k=c.c.map(c.c.value_counts())).sort_values(["i", "k", "c"], ascending=[True, False, True]).drop_duplicates("i")      # several countries: the one with the most items
    t["Country"] = c.set_index("i").c
    d = d[(d.prec >= 9) & d.v.str.match(r"\d{4}")].copy()
    d["y"] = d.v.str[:4].astype(int)
    first = lambda ps: d[d.p.isin(ps)].groupby("i").y.min()
    t["Year_opened"] = first(["P1619"]).reindex(t.index).combine_first(first(["P580", "P729"])).combine_first(first(["P571"])).reindex(t.index)          # the opening, else the start, else the founding
    t["Year_closed"] = first(["P3999", "P582", "P576", "P730"])
    p = p.drop_duplicates("i").set_index("i").v.str.extract(r"Point\((\S+) (\S+)\)").astype(float)
    t["Lon"], t["Lat"] = p[0], p[1]
    return t, l


c, cl = load("coasters")
k, kl = load("parks")

# ---- one coaster with two items in Wikidata (the same number in the Roller Coaster Database) counts once
r = rd("coasters_rcdb").drop_duplicates("i").set_index("i").v
c["rcdb"] = r
c = c.sort_values("links", ascending=False)
twin = c[c.rcdb.notna() & c.duplicated("rcdb")]
keep = c.drop_duplicates("rcdb").reset_index().set_index("rcdb")["i"]
alias = {i: keep[x] for i, x in twin.rcdb.items()}
print("twins", len(twin), list(twin.iLabel))

# ---- measures in metres and km/h
a = rd("coasters_amounts")
a["i"] = a.i.replace(alias)
a["x"] = a.a * a.uLabel.map({"foot": .3048, "mile per hour": 1.609344, "minute": 60}).fillna(1)
a["o"] = a["rank"].str.contains("Preferred")
a = a.sort_values(["o", "x"], ascending=False).drop_duplicates(["i", "p"])
w = a.pivot(index="i", columns="p", values="x")
for q, col in (("P2048", "Height_m"), ("P2043", "Length_m"), ("P2052", "Speed_kmh")):
    c[col] = w[q].reindex(c.index).round(1)
c = c[~c.index.isin(twin.index)].copy()
swap = c.Height_m.gt(200)                                        # higher than any coaster on Earth: height and length are in each other's place
print("swapped", c[swap][["iLabel", "Height_m", "Length_m"]].values.tolist())
c.loc[swap, ["Height_m", "Length_m"]] = c.loc[swap, ["Length_m", "Height_m"]].values
c["Ratio"] = c.Speed_kmh / (np.sqrt(2 * 9.81 * c.Height_m) * 3.6)
bad = c.Ratio.lt(0.35)                                           # speed and height do not fit together: the height is left out
print("height dropped", c[bad][["iLabel", "Height_m", "Speed_kmh"]].values.tolist())
c.loc[bad, ["Height_m", "Ratio"]] = np.nan

cl = cl[cl.i.isin(c.index) | cl.i.isin(alias)].assign(i=lambda x: x.i.replace(alias))
kind = cl[cl.p.eq("P31")].groupby("i").vLabel.agg(set).reindex(c.index).map(lambda v: v if isinstance(v, set) else set())
mat = cl[cl.p.eq("P186")].groupby("i").vLabel.agg(set).reindex(c.index).map(lambda v: v if isinstance(v, set) else set())
ALL = [x | y for x, y in zip(kind, mat)]
c["Build"] = ["Wood and steel" if "hybrid roller coaster" in s or {"wood", "steel"} <= s or {"wooden roller coaster", "steel roller coaster"} <= s else "Wood" if s & {"wooden roller coaster", "wood"} else "Steel" if s & {"steel roller coaster", "steel"} else "Not stated" for s in ALL]
m = cl[cl.p.eq("P176")].assign(m=lambda x: x.vLabel.replace(MAKER))
m = m.assign(k=m.m.map(m.m.value_counts())).sort_values(["i", "k", "m"], ascending=[True, False, True]).drop_duplicates("i").set_index("i").m
c["Maker"] = m
s = cl[cl.p.isin(["P276", "P361"])]
s = s.assign(known=s.v.isin(k.index)).sort_values(["i", "known", "p"], ascending=[True, False, False])
in_park = s[s.known].drop_duplicates("i").set_index("i").v
c["park_id"] = in_park
c["Park"] = in_park.map(k.iLabel)
c["Country"] = c.Country.fillna(c.park_id.map(k.Country))
for q in ("Lon", "Lat"):
    c["own_" + q] = c[q]
    c[q] = c[q].fillna(c.park_id.map(k[q]))

ty = kl[kl.p.eq("P31")].groupby("i").vLabel.agg(set).reindex(k.index)
RULE = [("Water park", ("water park",)), ("Animal park", ("zoo", "dolphinarium", "animal theme park", "oceanarium", "marine mammal park", "public aquarium", "safari park")), ("Travelling fair", ("travelling carnival", "kermesse", "fair", "Kirchweih", "folk festival")), ("Theme park", ("theme park", "Legoland", "dinosaur park"))]
k["Park_type"] = [next((n for n, xs in RULE if any(x == y or (n in ("Water park", "Theme park") and y.endswith(x)) for x in xs for y in v)), "Amusement park" if "amusement park" in v else "Another kind") for v in ty]
k["Coasters_in"] = c.park_id.value_counts()

v = rd("parks_visitors")
v = v[~v.a.astype(str).str.contains("genid") & v.when.str.match(r"\d{4}")]
v = v.assign(a=v.a.astype(float), y=v.when.str[:4].astype(int), i=v.i)
v = v[v.i.isin(k.index)].groupby(["i", "y"], as_index=False).a.max()

era = lambda y: np.select([y.lt(1950), y.lt(1980), y.lt(2000), y.lt(2010), y.lt(2020), y.ge(2020)], ["1 Before 1950", "2 1950 to 1979", "3 1980 to 1999", "4 2000s", "5 2010s", "6 Since 2020"], "Not known")
out = []
c["Kind"], k["Kind"] = "Roller coaster", "Park"
x = pd.concat([c, k])
x["Region"] = x.Country.map(lambda q: "Not known" if q != q else REG.get(q, "Europe"))
x["Era"] = era(x.Year_opened)
x["Decade"] = x.Year_opened.map(lambda y: "Not known" if y != y else f"{int(y) // 10 * 10}s")
x["Link"] = x.index.str.replace("http:", "https:").str.replace("/entity/", "/wiki/")
x["cell"] = np.floor(x.Lon).astype("Int64").astype(str) + " / " + np.floor(x.Lat).astype("Int64").astype(str)
n = x[x.Kind.eq("Roller coaster") & x.Lon.notna()].cell.value_counts()
q = x.cell.map(n).fillna(0)
x["Cell_band"] = np.select([x.Lon.isna(), q.eq(0), q.eq(1), q.le(4), q.ge(5)], ["Not placed", "1 Parks, no coaster listed", "2 One roller coaster", "3 Two to four", "4 Five or more"], "")
x["Push"] = np.select([x.Ratio.isna(), x.Ratio.gt(1)], ["Not known", "Faster than a fall from its height"], "Slower than a fall from its height")
main = x.rename(columns={"iLabel": "Name", "cell": "Cell", "links": "Wiki_links"})
vis = pd.DataFrame({"Kind": "Visitors", "Name": v.i.map(k.iLabel), "Country": v.i.map(k.Country), "Year_no": v.y, "Visitors_n": v.a.astype(int)})
vis.loc[vis.Name.eq("Disneyland Park") & vis.Country.eq("France"), "Name"] = "Disneyland Park (Paris)"
span = v[v.y.between(2019, 2024)].groupby("i").y.nunique().eq(6)
vis["Panel"] = np.where(v.i.map(span).fillna(False).astype(bool), "Every year 2019 to 2024", "Some years")
vis["Region"] = vis.Country.map(lambda q: REG.get(q, "Europe"))
N = len(c)
FACTS = [("Country", c.Country), ("Place on the map", c.Lon), ("Maker", c.Maker), ("Steel or wood", c.Build.replace("Not stated", np.nan)), ("Park", c.Park), ("Opening year", c.Year_opened), ("Length", c.Length_m), ("Height", c.Height_m), ("Speed", c.Speed_kmh)]
known = pd.DataFrame([{"Kind": "Values known", "Fact": f, "Known_n": int(g.notna().sum()), "Asked_n": N} for f, g in FACTS])
t = pd.concat([main, vis, known], ignore_index=True)
for q in ("Name", "Country", "Region", "Maker", "Park", "Build", "Era", "Decade", "Park_type", "Cell_band", "Push", "Panel", "Fact"):
    t[q] = t[q].fillna("Not known" if q in ("Country", "Maker", "Park") else "(none)")
for q in ("Maker", "Park", "Build", "Decade"):
    t.loc[~t.Kind.eq("Roller coaster") & ~((q == "Decade") & t.Kind.eq("Park")), q] = "(none)"
t.loc[t.Kind.eq("Values known"), "Country"] = "(none)"
t.loc[t.Kind.eq("Values known"), "Name"] = "Known: " + t.Fact
for q in ("Year_opened", "Year_closed", "Year_no", "Visitors_n", "Known_n", "Asked_n", "Coasters_in", "Wiki_links"):
    t[q] = t[q].astype("Int64")
t = t[["Kind", "Name", "Country", "Region", "Park", "Maker", "Build", "Park_type", "Year_opened", "Year_closed", "Decade", "Era", "Height_m", "Speed_kmh", "Length_m", "Push", "Coasters_in", "Lon", "Lat", "Cell", "Cell_band", "Year_no", "Visitors_n", "Panel", "Fact", "Known_n", "Asked_n", "Link"]]
t["Cell"] = t.Cell.fillna("")
t["Link"] = t.Link.fillna("")
t.to_csv(CLEAN / "coasters.csv", index=False)
C = t[t.Kind.eq("Roller coaster")]
K = t[t.Kind.eq("Park")]
print(len(t), t.Kind.value_counts().to_dict(), known[["Fact", "Known_n"]].values.tolist())
for g in ("Region", "Build", "Decade", "Cell_band", "Push"):
    print(g, C[g].value_counts().to_dict())
print(C.Maker.value_counts().head(22).to_dict(), "\n", C.Country.value_counts().head(20).to_dict(), C.Country.nunique(), "\n", K.Country.value_counts().head(20).to_dict(), K.Country.nunique(), "\n", K.Park_type.value_counts().to_dict(), K.Region.value_counts().to_dict(), K.Decade.value_counts().sort_index().to_dict())
print(C.Park.value_counts().head(20).to_dict(), t.Cell[t.Cell_band.ne("(none)")].nunique())
print(sorted(set(t[t.Region.eq("Europe")].Country)))
print(vis.sort_values("Visitors_n", ascending=False).drop_duplicates("Name").head(20)[["Name", "Year_no", "Visitors_n"]].values.tolist())
print(vis[vis.Year_no.eq(2024)].nlargest(16, "Visitors_n")[["Name", "Visitors_n"]].values.tolist())
pv = vis[vis.Panel.str.startswith("Every") & vis.Year_no.between(2019, 2024)]
print("panel", pv.Name.nunique(), pv.groupby("Year_no").Visitors_n.sum().to_dict(), sorted(pv.Name.unique()))
for q in ("Speed_kmh", "Height_m", "Length_m"):
    print(C.nlargest(14, q)[["Name", "Park", q]].values.tolist())
print(C[C.Push.str.startswith("Fast")].sort_values("Height_m")[["Name", "Height_m", "Speed_kmh"]].values.tolist())
print(C.groupby("Build")[["Height_m", "Speed_kmh", "Length_m"]].agg(["median", "count"]), C[C.Maker.ne("Not known")].groupby("Maker")[["Height_m", "Speed_kmh"]].agg(["median", "count"]).nlargest(14, ("Height_m", "count")))
print(C.Year_opened.value_counts().head(5).to_dict(), C.nsmallest(12, "Year_opened")[["Name", "Year_opened", "Year_closed", "Country"]].values.tolist(), K.nsmallest(12, "Year_opened")[["Name", "Year_opened"]].values.tolist())
print(pd.crosstab(C.Region, C.Build, normalize="index").round(2))
