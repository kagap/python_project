"""Round 23: the clean table of the cinemas of France. python -I prep_CinemasFrance.py RAW_DIR CLEAN_DIR"""
import sys
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")
RAW, CLEAN = Path(sys.argv[1]) / "CinemasFrance", Path(sys.argv[2])
REG = {"AUVERGNE / RHONE-ALPES": "Auvergne-Rhône-Alpes", "ILE-DE-FRANCE": "Paris region", "NOUVELLE AQUITAINE": "Nouvelle-Aquitaine", "OCCITANIE": "Occitanie", "PROVENCE-ALPES-COTE D'AZUR": "Provence and Riviera", "PAYS DE LA LOIRE": "Pays de la Loire",
       "GRAND EST": "Grand Est", "BRETAGNE": "Brittany", "HAUTS DE FRANCE": "Hauts-de-France", "NORMANDIE": "Normandy", "BOURGOGNE / FRANCHE-COMTE": "Burgundy and Jura", "CENTRE-VAL DE LOIRE": "Centre-Loire Valley", "CORSE": "Corsica"}
PLACE = {"01": "Paris", "02": "Inner suburbs of Paris", "03": "Outer suburbs of Paris", "04": "Urban areas over 100,000", "05": "Towns of 20,000 to 100,000", "06": "Smaller places"}
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
d = pd.read_excel(RAW / "carto2024.xlsx", sheet_name="Etab")
c = pd.DataFrame({"Part": "Cinema", "Year_no": 2025, "Cinema": d.nom.fillna("Not named").astype(str).str.strip(), "Town": d.commune, "Region": d["région administrative"].map(REG), "Place": d["situation géographique"].str[:2].map(PLACE),
                  "Screens_n": d["écrans"], "Seats_n": d.fauteuils, "Tickets_n": d["entrées 2025"], "Tickets_before": d["entrées 2024"], "Shows_n": d["séances 2025"], "Lon": d.longitude, "Lat": d.latitude})
c["Size"] = pd.cut(c.Screens_n, [0, 1, 3, 7, 11, 99], labels=["1 screen", "2 to 3 screens", "4 to 7 screens", "8 to 11 screens", "a 12 or more"]).astype(str).replace({"a 12 or more": "Over 11 screens"})
c["Multiplex"] = d.multiplexe.map({"OUI": "Multiplex", "NON": "Other cinemas"})
c["Kind"] = c.Multiplex.where(c.Multiplex.eq("Multiplex"), c.Screens_n.eq(1).map({True: "One screen", False: "Several screens"}))
c["Art_house"] = d.AE.map({"OUI": "Art house label", "NON": "No label"})
c["Dot"] = [f"{a}, {b} ({i})" for i, (a, b) in enumerate(zip(c.Cinema, c.Town), 1)]
top = c.Tickets_n.rank(ascending=False)          # readable names for the ten best sellers
c["Best"] = (c.Cinema.str.title().str.replace("Ugc", "UGC").str.replace("Cine Cite", "Ciné Cité") + ", " + c.Town.str.replace(r" \d+(er|e) Arrondissement", "", regex=True)).where(top <= 10)
x = pd.read_excel(RAW / "freq.xlsx", sheet_name=None, header=None)
f = x["freqciné"]
f = f[pd.to_numeric(f[0], errors="coerce").between(1938, 2025)]
y = pd.DataFrame({"Part": "Year", "Year_no": f[0].astype(int), "Tickets_n": f[2].astype(float), "Shows_n": pd.to_numeric(f[1], errors="coerce"), "Takings": pd.to_numeric(f[3], errors="coerce")})
s = x["mois"]
top = s.index[s[0].astype(str).str.startswith("Entrées")][0]
m = s.loc[top + 1:top + 46]
m = m.melt(id_vars=[0], value_vars=range(1, 13))
m = pd.DataFrame({"Part": "Month", "Year_no": m[0].astype(int), "Month_name": m.variable.map(lambda v: MON[v - 1]), "Tickets_n": m.value.astype(float)})
t = pd.concat([c, y, m])
for k in ("Cinema", "Town", "Region", "Place", "Size", "Multiplex", "Kind", "Art_house", "Dot", "Best", "Month_name"):
    t[k] = t[k].fillna("(all)")
for k in ("Screens_n", "Seats_n", "Tickets_n", "Tickets_before", "Shows_n"):
    t[k] = t[k].round().astype("Int64")
t["Year_text"] = "Y" + t.Year_no.astype(str)
t.to_csv(CLEAN / "cinemas.csv", index=False)
print(len(t), t.groupby("Part").Tickets_n.agg(["size", "sum"]), t.isna().sum().to_dict())
