"""Round 23: the clean table of the classified places to stay in France, without names, addresses and web sites. python -I prep_HotelsFrance.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "HotelsFrance", Path(sys.argv[2])
load = lambda n: json.loads((RAW / n).read_text(encoding="utf8"))
TYPE = {"HÔTEL DE TOURISME": "Hotel", "CAMPING": "Campsite", "RÉSIDENCE DE TOURISME": "Holiday apartments", "VILLAGE DE VACANCES": "Holiday village", "PARC RÉSIDENTIEL DE LOISIRS": "Leisure park", "AUBERGE COLLECTIVE": "Hostel"}
REG = {"Auvergne-Rhône-Alpes": "Auvergne-Rhône-Alpes", "Provence-Alpes-Côte d'Azur": "Provence and Riviera", "Île-de-France": "Paris region", "Corse": "Corsica", "Bretagne": "Brittany", "Normandie": "Normandy"}
d = pd.read_csv(RAW / "hebergements_classes.csv", sep=";", dtype=str, keep_default_na=False)
d.columns = ["date", "type", "stars", "cat", "mention", "name", "addr", "cp", "town", "web", "stay", "cap", "rooms", "pitches", "units", "lodg", "ext"]
key = lambda s: re.sub(r"[^A-Z]", "", re.sub(r"\bST\b", "SAINT", re.sub(r"\bSTE\b", "SAINTE", re.sub(r" \d+E?R? ARRONDISSEMENT", "", unicodedata.normalize("NFD", s.upper().replace("Œ", "OE")).encode("ascii", "ignore").decode().replace("-", " ")))))
com = [(p, key(x["nom"]), x["codeDepartement"], *x["centre"]["coordinates"]) for x in load("communes.json") for p in x["codesPostaux"] if x.get("centre")]
c = pd.DataFrame(com, columns=["cp", "k", "dep", "lon", "lat"])
d["k"] = d.town.map(key)
d = d.merge(c.drop_duplicates(["cp", "k"]), on=["cp", "k"], how="left")
print("by name and code", d.lon.notna().sum())
m = c.groupby("cp").agg(dep=("dep", lambda s: s.mode()[0]), lon=("lon", "mean"), lat=("lat", "mean"))
for q in ("dep", "lon", "lat"):
    d[q] = d[q].where(d[q].notna(), d.cp.map(m[q]))
print("no position", d[d.lon.isna()][["cp", "town"]].values.tolist())
FIX = {"31526": "31", "98890": "988", "3210": "32", "95912": "95"}                # postcodes that are not in the list of communes
d["dep"] = d.dep.fillna(d.cp.map(FIX))
dep = {x["code"]: x for x in load("deps.json")}
ISLE = {"988": "New Caledonia", "975": "Saint-Pierre-et-Miquelon", "977": "Saint-Barthélemy", "978": "Saint-Martin", "987": "French Polynesia", "986": "Wallis and Futuna"}
over = lambda k: ISLE.get(k) or dep[k]["region"]["nom"]
d["Region"] = d.dep.map(over).map(lambda s: REG.get(s, s))
d["Department"] = d.dep.map(lambda k: ISLE.get(k) or dep[k]["nom"])
print(d.Region.value_counts().to_dict())
star = d.stars.str.extract(r"^(\d)")[0]
t = pd.DataFrame({"Part": "Place", "Kind": d.type.map(TYPE), "Stars": star.map(lambda s: "Without stars" if s != s else s + (" star" if s == "1" else " stars")), "Region": d.Region, "Department": d.Department, "Guest_n": d.cap.astype(int), "Rooms": pd.to_numeric(d.rooms, errors="coerce").where(d.type.str.startswith("H")).astype("Int64"), "Class_year": d.date.str[-4:].astype(int)})
t["Group_kind"] = np.where(t.Kind.isin(["Hotel", "Campsite"]), t.Kind, "Other places")
L = np.cos(np.radians(46.6)); KM = 111.2
d["x"], d["y"] = (d.lon - 2.4) * KM * L, (d.lat - 46.5) * KM
q = pd.DataFrame({"gx": np.floor(d.x / 20 + .5), "gy": np.floor(d.y / 20 + .5), "g": t.Group_kind, "n": t.Guest_n})[d.lat.between(41, 52) & d.lon.between(-6, 10)].dropna()
q = q.pivot_table(index=["gx", "gy"], columns="g", values="n", aggfunc="sum", fill_value=0)
n = q.sum(axis=1); lead = q.idxmax(axis=1)
q = q.reset_index()
cell = pd.DataFrame({"Part": "Square", "Square": [f"Square {int(a)}, {int(b)}" for a, b in zip(q.gx, q.gy)], "East": q.gx * 20, "North": q.gy * 20, "Guests_square": n.values, "Leader": lead.map({"Hotel": "Hotels lead", "Campsite": "Campsites lead", "Other places": "Others lead"}).values})
out = pd.concat([t, cell])
for k in ("Kind", "Stars", "Region", "Department", "Group_kind", "Square", "Leader"):
    out[k] = out[k].fillna("(all)")
for k in ("Guest_n", "Class_year", "Guests_square"):
    out[k] = out[k].astype("Int64")
out.to_csv(CLEAN / "HotelsFrance.csv", index=False)
print(len(t), len(cell), cell.Leader.value_counts().to_dict(), cell.groupby("Leader").Guests_square.sum())
p = t.pivot_table(index="Region", columns="Group_kind", values="Guest_n", aggfunc="sum", fill_value=0); p["all"] = p.sum(axis=1); print(p.sort_values("all").to_string())
p = t.pivot_table(index="Department", columns="Group_kind", values="Guest_n", aggfunc="sum", fill_value=0); p["all"] = p.sum(axis=1); print(p.sort_values("all").tail(12).to_string())
print(t[t.Kind.eq("Hotel")].groupby("Department").agg(n=("Kind", "size"), five=("Stars", lambda s: (s == "5 stars").sum()), rooms=("Rooms", "sum")).nlargest(8, "five"))
