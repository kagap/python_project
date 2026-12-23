"""Round 21: the clean table of the castles of Europe. python -I prep_Castles.py RAW_DIR CLEAN_DIR"""
import math
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "Castles", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False)
name = dict(read("names").values)
SHORT = {"Kingdom of Denmark": "Denmark", "Kingdom of the Netherlands": "Netherlands", "Republic of Ireland": "Ireland", "Bosnia and Herzegovina": "Bosnia"}
# every country of Europe, without the parts that lie in Asia; a place stays when one of its countries is here
EU = set("""Albania Andorra Austria Belarus Belgium Bulgaria Croatia Denmark Estonia Finland France Germany Greece Hungary Iceland Ireland Italy Kosovo Latvia Liechtenstein Lithuania Luxembourg Malta Moldova Monaco Montenegro
Netherlands Norway Poland Portugal Romania Russia Serbia Slovakia Slovenia Spain Sweden Switzerland Turkey Ukraine""".split()) | {"Bosnia", "Czech Republic", "North Macedonia", "San Marino", "United Kingdom", "Vatican City"}
c = read("country")
c["Country"] = c.country.map(name).replace(SHORT)
c = c[c.Country.isin(EU)].drop_duplicates("g").set_index("g").Country            # 1 country a place, the first one
xy = read("coord").query("point.str.startswith('Point')", engine="python").drop_duplicates("g").set_index("g").point.str.extract(r"Point\((\S+) (\S+)\)").astype(float)
cls = read("class")
cls = cls[~cls["class"].isin(["Q1321241", "Q4383575", "Q130641764"])]                                   # border outposts, machine gun nests and signal posts are not castles
tree = read("classes")
root = {r: set(tree[tree.root == r]["class"]) for r in tree.root.unique()}
sets = cls.groupby("g")["class"].agg(set)
SITE, MOTTE, TOWER = {"Q17715832", "Q1015644", "Q58271381", "Q98543464"}, {"Q92062", "Q7335033"}, {"Q91312", "Q1535658", "Q3898745"}


def kind(s):
    for k, v in (("Castle ruin or site", SITE), ("Motte or ringwork", MOTTE), ("Tower house", TOWER), ("Fort or fortress", root["Q1785071"]), ("Castle", root["Q23413"]), ("Palace", root["Q16560"])):
        if s & v:
            return k
    return "Chateau or Schloss"


t = pd.DataFrame({"Country": c[c.index.isin(sets.index)]}).join(xy.rename(columns={0: "Lon", 1: "Lat"}))
n0 = len(t)
out = t.Lon.notna() & ~(t.Lon.between(-32, 60) & t.Lat.between(34, 72) & ~((t.Country == "Turkey") & ((t.Lon > 29.1) | (t.Lat < 40))))
t = t[~out]
print("country in Europe", n0, "outside the area", int(out.sum()))
t["Kind"] = sets.reindex(t.index).map(kind)
st = read("state")
st["s"] = st.state.map(name)
GONE = {"demolished or destroyed": "Gone", "unlocated, probably destroyed": "Gone", "backfilled (conservation status)": "Gone", "flooded": "Gone", "ruinous": "Ruin", "ruin, foundations only": "Ruin", "partially destroyed": "Ruin", "dilapidated": "Ruin", "abandoned": "Ruin", "廃城": "Ruin",
        "preserved": "Standing", "restored": "Standing", "renewed": "Standing", "in danger": "Standing", "damaged": "Standing", "structure under restoration": "Standing", "structure under reconstruction": "Standing", "in situ": "Standing"}
st["State"] = st.s.map(GONE)
st = st.dropna(subset=["State"])
st["o"] = st.State.map({"Gone": 0, "Ruin": 1, "Standing": 2})
s1 = st.sort_values("o").drop_duplicates("g").set_index("g").State
t["State"] = s1.reindex(t.index)
isruin = sets.reindex(t.index).map(lambda s: bool(s & {"Q17715832", "Q98543464"}))
issite = sets.reindex(t.index).map(lambda s: bool(s & {"Q1015644", "Q58271381"}))
t.loc[t.State.isna() & isruin, "State"] = "Ruin"
t.loc[t.State.isna() & issite, "State"] = "Gone"
t["State"] = t.State.fillna("Not recorded")
b = read("built")
b = b[(b.precision >= 7) & ~b["rank"].str.contains("Deprecated")]
b["y"] = b.date.str.extract(r"^(-?\d+)")[0].astype(int)
print("years that must be centuries", int(b.y.between(1, 21).sum()))
b = b[b.y.between(-3000, 0) | b.y.between(22, 2026)]                        # "year 14" stands for the 14th century typed into the wrong field: left out
b["pref"] = b["rank"].str.contains("Preferred")
b = b.sort_values(["pref", "y"], ascending=[False, True]).drop_duplicates("g").set_index("g")
cen = [(y // 100 + 1 if p == 8 else math.ceil(y / 100)) for y, p in zip(b.y, b.precision)]            # Wikidata writes the 13th century as 1300 or 1250, the decade of the 1200s as 1200
b["c"] = cen
t["Century_no"] = b.c.reindex(t.index).astype("Int64")
t["Built"] = b.y[b.precision >= 9].reindex(t.index).astype("Int64")
lab = lambda v: "Not known" if pd.isna(v) else "10th or before" if v <= 10 else f"{int(v)}{ {21: 'st'}.get(int(v), 'th') }"
t["Century"] = t.Century_no.map(lab)
ERA = lambda v: "Not known" if pd.isna(v) else "1 Before 1200" if v <= 12 else "2 1200s and 1300s" if v <= 14 else "3 1400s and 1500s" if v <= 16 else "4 1600s and 1700s" if v <= 18 else "5 Since 1800"
t["Era"] = t.Century_no.map(ERA)
h = read("height")
h = h[h.metres.astype(float).gt(0)].sort_values("metres").drop_duplicates("g").set_index("g").metres.astype(float)
t["Altitude_m"] = h.reindex(t.index).round()
t["Altitude_band"] = pd.cut(t.Altitude_m, [0, 100, 250, 500, 750, 1000, 9999], labels=["1 Up to 100 m", "2 100 to 250 m", "3 250 to 500 m", "4 500 to 750 m", "5 750 to 1000 m", "6 Over 1000 m"]).astype(object).fillna("Not known")
STYLE = (("Neo-Gothic", ("Gothic Revival", "neo-gothic")), ("Neo-Renaissance", ("Renaissance Revival",)), ("Romanesque", ("Romanesque",)), ("Gothic", ("Gothic",)), ("Renaissance", ("Renaissance", "Manneris")), ("Baroque", ("baroque", "Baroque", "Rococo")), ("Neoclassical", ("Neoclass", "neoclass", "Classicism", "classical", "Empire", "Palladian")), ("Art Nouveau", ("Art Nouveau", "Art nouveau", "Jugendstil")), ("Eclectic", ("eclectic", "historic")))


def style(v):
    if "evival" in v and "Gothic" not in v and "Renaissance" not in v:
        return "Eclectic"
    return next((k for k, w in STYLE if any(x in v for x in w)), "Another style")


y = read("style")
y["S"] = y["style"].map(name).map(style)
y["o"] = y.S.eq("Another style")
t["Style"] = y.sort_values("o", kind="stable").drop_duplicates("g").set_index("g").S.reindex(t.index).fillna("Not recorded")
nm = read("name").drop_duplicates("g").set_index("g")
nm2 = dict(read("names2").values)
t["Place"] = [e or m or nm2.get(g, "") for g, e, m in zip(t.index, nm.en.reindex(t.index).fillna(""), nm["mul"].reindex(t.index).fillna(""))]
t["Place"] = [f"(no name, {g})" if p in ("", g) else p for g, p in zip(t.index, t.Place)]
t["Wiki_pages"] = read("links").drop_duplicates("g").set_index("g").links.reindex(t.index).fillna(0).astype(int)
G = 0.46
gx, gy = (t.Lon / G / 1.35).round(), (t.Lat / G).round()                                               # squares that look square at 50 degrees north
t["Cell"] = [f"S {int(a)} {int(b)}" if a == a else "(none)" for a, b in zip(gx, gy)]
top = t[t.Lon.notna()].groupby(["Cell", "Kind"]).size().rename("k").reset_index().sort_values(["k", "Kind"], ascending=[False, True]).drop_duplicates("Cell").set_index("Cell").Kind
t["Cell_kind"] = t.Cell.map(top).fillna("(none)")
top = t[t.Lon.notna() & t.State.isin(["Gone", "Ruin"])].groupby(["Cell", "State"]).size().rename("k").reset_index().sort_values(["k", "State"], ascending=[False, True]).drop_duplicates("Cell").set_index("Cell").State
t["Cell_state"] = t.Cell.map(top).fillna("(none)")
big = t.Country.value_counts()
t["Country_group"] = t.Country.where(t.Country.map(big) >= 400, "Other countries")
t["Wikidata_id"] = t.index
t = t.sort_values("Wiki_pages", ascending=False)
for col in ("Lon", "Lat"):
    t[col] = t[col].round(3)
t["Altitude_m"] = t.Altitude_m.astype("Int64")
t.to_csv(CLEAN / "castles.csv", index=False)
print(len(t), "cells", t.Cell.nunique())
print(t.Cell_state.value_counts().to_dict(), t.groupby("Cell_state").Cell.nunique().to_dict())
d = t[t.Era != "Not known"]
print((pd.crosstab(d.Country_group, d.Century, normalize="index") * 100).round(0).astype(int).to_string())
print(pd.crosstab(d.Kind, d.Century).to_string())
k = pd.DataFrame({"n": t.groupby("Country_group").size(), **{c: t.groupby("Country_group")[c].agg(lambda s, bad=bad: 100 * (~s.isin(bad)).mean()) for c, bad in (("Era", ["Not known"]), ("State", ["Not recorded"]), ("Style", ["Not recorded"]), ("Altitude_band", ["Not known"]))}, "xy": t.groupby("Country_group").Lon.agg(lambda s: 100 * s.notna().mean())})
print(k.round(1).to_string())
print(pd.crosstab(t.Country_group, t.Kind).to_string())
print(pd.crosstab(t.Style, t.Kind).to_string())
print(t.groupby("Country_group").Altitude_m.agg(["count", "median"]).to_string(), t.groupby("Kind").Altitude_m.agg(["count", "median"]).to_string(), t.groupby("State").Altitude_m.agg(["count", "median"]).to_string())
print(d.Built.value_counts().head(10).to_dict(), (t.Wiki_pages == 0).sum(), t.Wiki_pages.median())
print("shares", {k: round(100 * v, 1) for k, v in dict(xy=t.Lon.notna().mean(), era=(t.Era != "Not known").mean(), state=(t.State != "Not recorded").mean(), style=(t.Style != "Not recorded").mean(), alt=t.Altitude_m.notna().mean()).items()}, t.Country.nunique(), len(t))
