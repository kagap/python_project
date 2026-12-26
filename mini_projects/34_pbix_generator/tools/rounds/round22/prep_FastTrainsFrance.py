"""Round 22: the clean table of the TGV. python -I prep_FastTrainsFrance.py RAW_DIR CLEAN_DIR"""
import math
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]), Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / "FastTrainsFrance" / f"{n}.csv", sep=";", encoding="utf-8-sig")
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
AXIS = {"Nord": "North", "Europe": "Europe", "Atlantique": "Atlantic", "Est": "East", "Sud-Est": "South-East", "OUIGO": "Ouigo (low cost)"}
# name in the source: (short name, name in the list of stations of SNCF, or the position put in by hand for the seven places abroad)
CITY = {"AIX EN PROVENCE TGV": ("Aix TGV", "Aix-en-Provence TGV"), "ANGERS SAINT LAUD": ("Angers", "Angers Saint-Laud"), "ANGOULEME": ("Angoulême", "Angoulême"), "ANNECY": ("Annecy", "Annecy"), "ARRAS": ("Arras", "Arras"), "AVIGNON TGV": ("Avignon TGV", "Avignon TGV"),
        "BARCELONA": ("Barcelona", (2.14, 41.38)), "BELLEGARDE (AIN)": ("Bellegarde", "Bellegarde-sur-Valserine"), "BESANCON FRANCHE COMTE TGV": ("Besançon TGV", "Besançon Franche-Comté TGV"), "BORDEAUX ST JEAN": ("Bordeaux", "Bordeaux Saint-Jean"), "BREST": ("Brest", "Brest"),
        "CHAMBERY CHALLES LES EAUX": ("Chambéry", "Chambéry - Challes-les-Eaux"), "DIJON VILLE": ("Dijon", "Dijon"), "DOUAI": ("Douai", "Douai"), "DUNKERQUE": ("Dunkirk", "Dunkerque"), "FRANCFORT": ("Frankfurt", (8.66, 50.11)), "GENEVE": ("Geneva", (6.14, 46.21)), "GRENOBLE": ("Grenoble", "Grenoble"),
        "ITALIE": ("Italy", (9.20, 45.49)), "LA ROCHELLE VILLE": ("La Rochelle", "La Rochelle"), "LAUSANNE": ("Lausanne", (6.63, 46.52)), "LAVAL": ("Laval", "Laval"), "LE CREUSOT MONTCEAU MONTCHANIN": ("Le Creusot", "Le Creusot - Montceau-les-Mines - Montchanin TGV"), "LE MANS": ("Le Mans", "Le Mans"), "LILLE": ("Lille", "Lille Flandres"),
        "LYON PART DIEU": ("Lyon", "Lyon Part Dieu"), "MACON LOCHE": ("Mâcon", "Mâcon Loché TGV"), "MADRID": ("Madrid", None), "MARNE LA VALLEE": ("Marne-la-Vallée", "Marne-la-Vallée Chessy"), "MARSEILLE ST CHARLES": ("Marseille", "Marseille Saint-Charles"), "METZ": ("Metz", "Metz"),
        "MONTPELLIER": ("Montpellier", "Montpellier Saint-Roch"), "MULHOUSE VILLE": ("Mulhouse", "Mulhouse"), "NANCY": ("Nancy", "Nancy"), "NANTES": ("Nantes", "Nantes"), "NICE VILLE": ("Nice", "Nice"), "NIMES": ("Nîmes", "Nîmes"), "PARIS EST": ("Paris", "Paris Est"), "PARIS LYON": ("Paris", "Paris Gare de Lyon"),
        "PARIS MONTPARNASSE": ("Paris", "Paris Montparnasse"), "PARIS NORD": ("Paris", "Paris Gare du Nord"), "PARIS VAUGIRARD": ("Paris Vaugirard", None), "PERPIGNAN": ("Perpignan", "Perpignan"), "POITIERS": ("Poitiers", "Poitiers"), "QUIMPER": ("Quimper", "Quimper"), "REIMS": ("Reims", "Reims"), "RENNES": ("Rennes", "Rennes"),
        "SAINT ETIENNE CHATEAUCREUX": ("Saint-Étienne", "Saint-Étienne Châteaucreux"), "ST MALO": ("Saint-Malo", "Saint-Malo"), "ST PIERRE DES CORPS": ("Saint-Pierre-des-Corps", "Saint-Pierre-des-Corps"), "STRASBOURG": ("Strasbourg", "Strasbourg"), "STUTTGART": ("Stuttgart", (9.18, 48.78)), "TOULON": ("Toulon", "Toulon"),
        "TOULOUSE MATABIAU": ("Toulouse", "Toulouse Matabiau"), "TOURCOING": ("Tourcoing", "Tourcoing"), "TOURS": ("Tours", "Tours"), "VALENCE ALIXAN TGV": ("Valence TGV", "Valence TGV Rhône-Alpes Sud"), "VANNES": ("Vannes", "Vannes"), "ZURICH": ("Zurich", (8.54, 47.38))}
PARIS = {"PARIS EST": "Paris Est", "PARIS LYON": "Paris Lyon", "PARIS MONTPARNASSE": "Paris Montparnasse", "PARIS NORD": "Paris Nord", "PARIS VAUGIRARD": "Paris Montparnasse"}
CAUSE = {"prct_cause_externe": "Outside causes", "prct_cause_infra": "Tracks and signals", "prct_cause_gestion_trafic": "Traffic control", "prct_cause_materiel_roulant": "The train itself", "prct_cause_gestion_gare": "Station work", "prct_cause_prise_en_charge_voyageurs": "Passengers"}
LAST = ("2025-10", "2026-09")                                    # the last twelve months
when = lambda s: dict(Year_no=s.str[:4].astype(int), Month_name=s.str[5:].astype(int).map(lambda m: MON[m - 1]), Date=s + "-01")

n = read("reglarite-mensuelle-tgv-nationale")
country = pd.DataFrame({"Part": "Country", **when(n.date), "On_time": n.regularite_composite / 100, "Left_on_time": n.ponctualite_origine / 100})
a = read("regularite-mensuelle-tgv-axes")
a = a[a.regularite_composite.notna()]
axis = pd.DataFrame({"Part": "Axis", **when(a.date), "Axis": a.axe.map(AXIS), "On_time": a.regularite_composite / 100, "Left_on_time": a.ponctualite_origine / 100})
t = read("regularite-mensuelle-tgv-aqst")
t["run"] = t.nb_train_prevu - t.nb_annulation
bad = (t.run <= 0) | (t.nb_train_retard_arrivee > t.run)
print("line rows", len(t), "left out", bad.sum())
t = t[~bad].copy()
s1, s2 = t.gare_depart.map(lambda v: CITY[v][0]), t.gare_arrivee.map(lambda v: CITY[v][0])
t["Line"] = s1 + " to " + s2
t["Paris_station"] = t.gare_depart.map(PARIS).fillna(t.gare_arrivee.map(PARIS)).fillna("Other")
t["Direction"] = [("From Paris" if x in PARIS else "To Paris" if y in PARIS else "Not through Paris") for x, y in zip(t.gare_depart, t.gare_arrivee)]
t["Period"] = t.date.between(*LAST).map({True: "Last 12 months", False: "Before"})
line = pd.DataFrame({"Part": "Line", **when(t.date), "Line": t.Line, "Paris_station": t.Paris_station, "Direction": t.Direction, "Period": t.Period, "Minutes_n": t.duree_moyenne * t.run, "Planned_n": t.nb_train_prevu, "Cancelled_n": t.nb_annulation, "Run_n": t.run, "Late_n": t.nb_train_retard_arrivee})
c = t[t.date <= "2026-04"]                                       # the shares jump in May 2026 (see About)
cause = pd.concat([pd.DataFrame({"Part": "Cause", **when(c.date), "Line": c.Line, "Paris_station": c.Paris_station, "Direction": c.Direction, "Cause": v, "Cause_n": (c[k] / 100 * c.nb_train_retard_arrivee).round(3)}) for k, v in CAUSE.items()])
cause = cause[cause.Cause_n > 0]

g = pd.read_csv(RAW / "StationsFrance" / "gares-de-voyageurs.csv", sep=";", encoding="utf-8-sig").drop_duplicates("nom").set_index("nom").position_geographique
def pos(v):
    p = CITY[v][1]
    if isinstance(p, str):
        lat, lon = map(float, g[p].split(","))
        return lon, lat
    return p
miss = [v[1] for v in CITY.values() if isinstance(v[1], str) and v[1] not in g.index]
print("no position:", miss)
l = t[t.Period == "Last 12 months"].copy()
l["pair"] = [tuple(sorted(x)) for x in zip(l.gare_depart, l.gare_arrivee)]
p = l.groupby("pair")[["run", "nb_train_retard_arrivee"]].sum()
p["share"] = p.nb_train_retard_arrivee / p.run
BAND = [(0.14, "1 Under 14%"), (0.17, "2 14 to 17%"), (0.20, "3 17 to 20%"), (0.25, "4 20 to 25%"), (9, "5 25% or more")]
dots = []
for (x, y), r in p.iterrows():
    if miss:
        break
    (x1, y1), (x2, y2) = pos(x), pos(y)
    k = max(4, round(math.hypot((x2 - x1) * 0.69, y2 - y1) / 0.105))
    b = next(v for q, v in BAND if r.share < q)
    names = sorted((CITY[x][0], CITY[y][0]), key=lambda v: (v != "Paris", v))
    dots += [dict(Part="Dot", Cell=f"{names[0]} - {names[1]} ({i})", Late_band=b, Lon=round(x1 + (x2 - x1) * i / k, 4), Lat=round(y1 + (y2 - y1) * i / k, 4)) for i in range(k + 1)]
dots = pd.DataFrame(dots)
print("pairs", len(p), "dots", len(dots), dots.groupby("Late_band").size().to_dict() if len(dots) else "")
z = pd.concat([country, axis, line, cause, dots])
for k in ("Axis", "Line", "Paris_station", "Direction", "Period", "Cause", "Cell", "Late_band", "Month_name"):
    z[k] = z[k].fillna("(all)")
for k in ("Year_no", "Planned_n", "Cancelled_n", "Run_n", "Late_n", "Minutes_n"):
    z[k] = z[k].astype("Int64")
z["Date"] = z.Date.fillna("")
z.to_csv(CLEAN / "tgv.csv", index=False)
print(len(z), z.Part.value_counts().to_dict())
