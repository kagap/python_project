"""Round 23: the clean table of the charging points. python -I prep_ChargersFrance.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "ChargersFrance", Path(sys.argv[2])
d = pd.read_csv(RAW / "irve.csv", dtype=str, keep_default_na=False)
print("rows", len(d))
no_id = d.id_pdc_itinerance.str.lower().str.startswith("non")
d = pd.concat([d[~no_id].sort_values("last_modified", kind="stable").drop_duplicates("id_pdc_itinerance", keep="last"), d[no_id]])          # one row for each point: the file changed last wins
print("points", len(d), "without a number", no_id.sum())
kw = pd.to_numeric(d.puissance_nominale, errors="coerce")
bad = ~kw.between(1, 600)
print("power 0 or over 600", bad.sum(), (kw > 600).sum())
kw = kw.where(~bad)
CLASS = ["1 Up to 7.4 kW", "2 Up to 22 kW", "3 Up to 49 kW", "4 50 to 149 kW", "5 150 kW or more"]
d["Power_class"] = pd.cut(kw, [0, 7.5, 22.1, 49.99, 149.99, 600], labels=CLASS).astype(object).fillna("6 Not given")
on = lambda c: d[c].str.lower().isin(["true", "1"]).astype(int)
year = pd.to_numeric(d.date_mise_en_service.str[:4], errors="coerce")
d["Opened"] = year.where(year.between(2010, 2026))
op = d.nom_operateur.str.split("|").str[0].str.strip()
NAME = {"TESLA France SARL": "Tesla", "GreenFlux Assets B.V.": "Greenflux", "Izivia": "IZIVIA", "ELECTRA": "Electra", "DRIVECO Partner Network": "Driveco", "DRIVECO": "Driveco", "LIDL France": "Lidl", "ALDI SARL": "Aldi", "GROUPE INDIGO": "Indigo", "EASYCHARGE": "Easycharge", "Power Dot France": "Power Dot", "TotalEnergies Charging Services": "TotalEnergies", "Bouygues Energies & Services": "Bouygues Energies", "bp France": "bp"}
op = op.replace(NAME).replace("", "Not given")
key = op.str.lower()
d["Operator"] = key.map(op.groupby(key).agg(lambda v: v.value_counts().index[0]))          # one spelling
small = d.Operator.map(d.Operator.value_counts()) < 100                                    # some of the small ones carry the name of a person
d["Operator"] = d.Operator.where(~small, "Operators with under 100 points")
lon, lat = pd.to_numeric(d.consolidated_longitude, errors="coerce"), pd.to_numeric(d.consolidated_latitude, errors="coerce")
met = lon.between(-5.3, 9.7) & lat.between(41.2, 51.2)
print("in metropolitan France or close", met.sum())
G = 0.14
cx, cy = (lon / (G * 1.4)).round().where(met), (lat / G).round().where(met)
d["Cell"] = ("C" + cx.astype("Int64").astype(str) + "_" + cy.astype("Int64").astype(str)).where(met, "(none)")
d["Lon"], d["Lat"] = (cx * G * 1.4).round(3), (cy * G).round(3)
best = pd.to_numeric(d.Power_class.str[0]).where(lambda s: s < 6).groupby(d.Cell).max()
d["Cell_best"] = d.Cell.map(best).map(lambda v: "C 150 kW or more" if v == 5 else "B 50 to 149 kW" if v == 4 else "A Under 50 kW").where(met, "(none)")
d["Points_n"], d["Kw"] = 1, kw.fillna(0)
d["Ccs"], d["Chademo"], d["Domestic"], d["Type2"], d["Card"] = on("prise_type_combo_ccs"), on("prise_type_chademo"), on("prise_type_ef"), on("prise_type_2"), on("paiement_cb")
key = ["Cell", "Lon", "Lat", "Cell_best", "Power_class", "Operator", "Opened"]
t = d.groupby(key, dropna=False, as_index=False)[["Points_n", "Kw", "Ccs", "Chademo", "Domestic", "Type2", "Card"]].sum()
t.insert(0, "Part", "Points")
big = d[d.Power_class == CLASS[4]].Operator.value_counts()
t["Opened"] = t.Opened.astype("Int64")
t["Kw"] = t.Kw.round(1)
t.rename(columns={"Opened": "Opened_year"}).to_csv(CLEAN / "chargers.csv", index=False)
print(len(t), "cells", t.Cell.nunique(), t.drop_duplicates("Cell").Cell_best.value_counts().to_dict())
g = d.groupby("Power_class")[["Points_n", "Kw", "Card", "Ccs", "Chademo", "Domestic", "Type2"]].sum()
print(g, g[["Points_n", "Kw"]] / g[["Points_n", "Kw"]].sum(), g.sum())
f = d[d.Power_class.str[0].isin(["4", "5"])].groupby("Opened")[["Points_n", "Chademo", "Ccs"]].sum()
a = d.groupby("Opened")[["Points_n", "Domestic", "Kw"]].sum()
print(f.assign(ch=f.Chademo / f.Points_n, cc=f.Ccs / f.Points_n), a.assign(dom=a.Domestic / a.Points_n), "\n", big.head(16), big.sum(), big.size)
print(d.groupby("Operator")[["Points_n", "Kw"]].sum().nlargest(14, "Kw"))
