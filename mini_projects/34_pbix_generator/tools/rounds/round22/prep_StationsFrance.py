"""Round 22: the clean table of the French stations. python -I prep_StationsFrance.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "StationsFrance", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", sep=";", encoding="utf-8-sig", low_memory=False)
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
KIND = {"Hub": "Big hub", "LGV": "High speed station", "Ville": "City station", "Gare de proximité": "Local station", "Proximité": "Local station", "Halte": "Small halt", "IDF": "Paris region"}
# the first two digits of the postcode: the department, and with it the region
REGION = {r: d.split() for r, d in {"Auvergne-Rhône-Alpes": "01 03 07 15 26 38 42 43 63 69 73 74", "Bourgogne-Franche-Comté": "21 25 39 58 70 71 89 90", "Brittany": "22 29 35 56", "Centre-Val de Loire": "18 28 36 37 41 45", "Grand Est": "08 10 51 52 54 55 57 67 68 88", "Hauts-de-France": "02 59 60 62 80",
          "Paris region": "75 77 78 91 92 93 94 95", "Normandy": "14 27 50 61 76", "Nouvelle-Aquitaine": "16 17 19 23 24 33 40 47 64 79 86 87", "Occitanie": "09 11 12 30 31 32 34 46 48 65 66 81 82", "Pays de la Loire": "44 49 53 72 85", "Provence and Riviera": "04 05 06 13 83 84 98"}.items()}
DEP = {d: r for r, v in REGION.items() for d in v}
reg = lambda s: s.astype(str).str.zfill(5).str[:2].map(DEP)
BANDS = ["1 None", "2 Under 10 a day", "3 10 to 100 a day", "4 100 to 1,000", "5 1,000 to 10,000", "6 10,000 to 100,000", "7 100,000 or more"]
CUTS = [-1, 0, 3650, 36500, 365000, 3650000, 36500000, 1e12]

b = read("frequentation-gares")
g = read("gares-de-voyageurs")
g["u"] = g.codes_uic.astype(str).str.split(r"[;,/ ]+")
g = g.explode("u")
where = dict(zip(pd.to_numeric(g.u), g.position_geographique))
o = read("liste-des-gares").dropna(subset=["y_wgs84"]).drop_duplicates("code_uic")
old = {u: f"{y}, {x}" for u, x, y in zip(o.code_uic, o.x_wgs84, o.y_wgs84)}
old[87756403] = "43.738, 7.419"                                  # Monaco, put in by hand
xy = b.code_uic_complet.map(lambda u: where.get(u) or old.get(u))
print("stations", len(b), "in the new list", b.code_uic_complet.isin(where).sum(), "no position", xy.isna().sum(), b[xy.isna()].nlargest(5, "total_voyageurs_2025")[["nom_gare", "total_voyageurs_2025"]].values.tolist())
st = pd.DataFrame({"Part": "Station", "Code": b.code_uic_complet, "Station": b.nom_gare, "Region": reg(b.code_postal), "Kind": b.segmentation_marketing.map(KIND).fillna("Not given"), "Size_band": pd.cut(b.total_voyageurs_2025, CUTS, labels=BANDS).astype(str), "Passengers_n": b.total_voyageurs_2025,
                   "Lat": xy.str.split(",").str[0].astype(float).round(4), "Lon": xy.str.split(",").str[1].astype(float).round(4), "Year_no": 2025})
rank = st.Passengers_n.rank(ascending=False, method="first")
st["Top"] = rank.le(10).map({True: "Ten busiest", False: "The rest"})
print("no region", st[st.Region.isna()].Station.tolist(), "bounds", st[["Lon", "Lat"]].describe().loc[["min", "max"]].values.tolist())
info = st.set_index("Code")
a = read("frequentation-gares-archive").rename(columns={"totalvoyageurs2017": "total_voyageurs_2017"})
years = pd.concat([pd.DataFrame({"Part": "Year", "Station": a.nom_gare, "Region": reg(a.code_postal), "Kind": a.segmentation_marketing.map(KIND).fillna("Not given"), "Year_no": y, "Passengers_n": a[f"total_voyageurs_{y}"], "k": (a.total_voyageurs_2019 >= 1e6) & reg(a.code_postal).ne("Paris region")}) for y in range(2015, 2025)])
years["Top"] = years.k.map({True: "Over a million in 2019, outside the Paris region", False: "The rest"})
years = years.drop(columns="k")
p = read("proprete-en-gare")
p["y"], p["m"] = p.mois.str[:4].astype(int), p.mois.str[5:].astype(int)
p["Station"] = p.uic.map(info.Station).fillna(p.nom_gare)
p["Region"], p["Kind"] = p.uic.map(info.Region).fillna("Not given"), p.uic.map(info.Kind).fillna("Not given")
big = p.uic.map(info.Passengers_n).gt(3e6)
p["Top"] = big.map({True: "Over 3 million passengers", False: "The rest"})
clean = p.groupby(["Station", "Region", "Kind", "Top", "y", "m"], as_index=False)[["nombre_observations", "nombre_non_conformites"]].sum()
clean = pd.DataFrame({"Part": "Cleaning", "Station": clean.Station, "Region": clean.Region, "Kind": clean.Kind, "Top": clean.Top, "Year_no": clean.y, "Month_name": clean.m.map(lambda m: MON[m - 1]), "Checks_n": clean.nombre_observations, "Failed_n": clean.nombre_non_conformites})
z = pd.concat([st.drop(columns="Code"), years, clean])
for k in ("Size_band", "Month_name", "Region"):
    z[k] = z[k].fillna("(all)")
for k in ("Passengers_n", "Checks_n", "Failed_n", "Year_no"):
    z[k] = z[k].astype("Int64")
z.to_csv(CLEAN / "stations.csv", index=False)
print(len(z), z.Part.value_counts().to_dict(), z.isna().sum().to_dict())
x = st.groupby("Region").agg(n=("Station", "size"), v=("Passengers_n", "sum"), q=("Passengers_n", lambda s: (s < 3650).mean()))
print(x.assign(per=x.v / x.n).to_string())
c = clean[clean.Year_no >= 2025].groupby("Region")[["Checks_n", "Failed_n"]].sum(); print((c.Failed_n / c.Checks_n).sort_values())
y = years[years.Top != "The rest"].pivot(index="Station", columns="Year_no", values="Passengers_n"); print(len(y), (y[2024] / y[2019] - 1).sort_values().iloc[[0, 1, 2, -5, -4, -3, -2, -1]])
