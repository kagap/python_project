"""Round 22: the clean table of the museums of France. python -I prep_Museums.py RAW_DIR CLEAN_DIR
Part = Year: a museum in a year with visitors; Part = Theme: a museum under each of its themes, with its visitors of 2024; Part = Change: a museum with visitors in 2019 and in 2024."""
import sys
from pathlib import Path

import pandas as pd

raw, clean = Path(sys.argv[1]) / "Museums", Path(sys.argv[2])
THEME = {"Histoire": "History", "Archéologie": "Archaeology", "Ethnologie": "Everyday life and peoples", "Beaux-arts": "Fine art", "Arts décoratifs": "Decorative arts", "Technique et industrie": "Technology and industry", "Art moderne et contemporain": "Modern art",
         "Sciences de la nature": "Nature", "Photographie": "Photography", "Afrique": "Africa, Asia, Oceania, Americas", "Asie": "Africa, Asia, Oceania, Americas", "Océanie": "Africa, Asia, Oceania, Americas", "Amérique": "Africa, Asia, Oceania, Americas", "Amériques": "Africa, Asia, Oceania, Americas",
         "Inde": "Africa, Asia, Oceania, Americas", "Littérature": "Literature", "Arts de l'Islam": "Islamic art", "Sciences fondamentales": "Science", "Sciences": "Science", "Militaria": "Military", "Sciences et techniques": "Technology and industry", "Scieinces et techniques": "Technology and industry",
         "Techniques": "Technology and industry", "Techniques et industrie": "Technology and industry", "Sciences naturelles": "Nature", "Ethnonolgie": "Everyday life and peoples", "Egyptien": "Archaeology", "Grec": "Archaeology", "Gallo-romain": "Archaeology", "Protohistoire": "Archaeology",
         "Archéologie du bâti": "Archaeology", "Peinture": "Fine art", "Sculpture": "Fine art", "Arts graphiques": "Fine art", "Mode et textile": "Fashion and textiles", "Mode": "Fashion and textiles", "Textile": "Fashion and textiles", "Couturier": "Fashion and textiles",
         "Design": "Decorative arts", "Céramique": "Decorative arts", "Imprimé": "Decorative arts", "Mémoire de l'esclavage": "History", "Esclavage": "History", "Colonisation": "History", "Histoire de la réunion": "History", "Numismatique": "History"}
REG = {"Grand-Est": "Grand Est", "Pays-de-la-Loire": "Pays de la Loire", "Auvergne-Rhône-Alpes": "Auvergne-Rhône-Alpes", **dict.fromkeys(("Martinique", "La Réunion", "Guadeloupe", "Guyane", "Saint-Pierre-et-Miquelon", "Mayotte"), "Overseas")}
BAND = [(0, "1 Under 5,000"), (5e3, "2 5,000 to 20,000"), (2e4, "3 20,000 to 100,000"), (1e5, "4 100,000 to 1 million"), (1e6, "5 Over 1 million")]
band = lambda v: [b for lo, b in BAND if v >= lo][-1]

d = pd.read_csv(raw / "ENTREES_ET_CATEGORIES_DE_PUBLIC.csv", sep=";", dtype=str, keep_default_na=False)
num = ["payant", "gratuit", "total", "individuel", "scolaires", "groupes_hors_scolaires", "moins_18_ans_hors_scolaires", "_18_25_ans"]
for c in num:
    d[c] = pd.to_numeric(d[c]).fillna(0)
d = d.drop_duplicates(["IDPatrimostat", "annee"], keep="last")
x = pd.read_excel(raw / "frequentation-totale-mdf-2001-a-2016-data-def9.xlsx", sheet_name=0, dtype=str)
x.columns = [str(c) for c in x.columns]
x = x.rename(columns={"REF DU MUSEE": "IDPatrimostat", "NOM DU MUSEE": "nom_du_musee", "VILLE": "ville", "NEW REGIONS": "region"})
old = x.melt(id_vars=["IDPatrimostat", "nom_du_musee", "ville", "region"], value_vars=[str(y) for y in range(2001, 2014)], var_name="annee", value_name="total")
old["total"] = pd.to_numeric(old.total, errors="coerce").fillna(0)
info = d.sort_values("annee").drop_duplicates("IDPatrimostat", keep="last").set_index("IDPatrimostat")[["nom_du_musee", "ville", "region", "departement", "IDMuseofile", "codeInseeCommune"]]
more = x[~x.IDPatrimostat.isin(info.index)].set_index("IDPatrimostat")[["nom_du_musee", "ville", "region"]]
up = {r.upper(): r for r in d.region.unique()} | {"GRAND EST": "Grand-Est", "PAYS DE LA LOIRE": "Pays-de-la-Loire"}
print("regions only in the old file", sorted(set(more.region) - set(up)))
more["region"] = more.region.map(lambda r: up.get(r, "Overseas"))
info = pd.concat([info, more]).fillna("")
print(info[info.nom_du_musee.str.strip().isin(["", "musée"])])
blank = info.nom_du_musee.str.strip().eq("")
info.loc[blank, "nom_du_musee"] = pd.Series(info.index[blank], info.index[blank]).map(x.set_index("IDPatrimostat").nom_du_musee).fillna("museum without a name in the source")
town = lambda s: " ".join(w.lower() if w.lower() in ("de", "la", "le", "les", "du", "des", "sur", "en", "sous", "et", "aux", "d", "l", "lès", "les") and i else w.capitalize() for i, w in enumerate(s.replace("-", " ").split()))
info["Town"] = info.ville.map(town)
info["Museum"] = info.nom_du_musee.str.strip().map(lambda s: s[:1].upper() + s[1:])
short = info.Museum.str.replace(r"\s*[-,(/].*$", "", regex=True).where(info.Museum.str.len() > 46, info.Museum)
info["Museum"] = short.where(short.str.len() > 5, info.Museum)
info["Museum"] = [m if v in m else f"{m}, {v}" for m, v in zip(info.Museum, info.Town)]
seen = pd.concat([old, d]).groupby("IDPatrimostat").total.sum()                             # branches with the same name: the one with the most visitors keeps it
n = info.assign(v=seen).sort_values("v", ascending=False).groupby("Museum").cumcount()
info["Museum"] = [m if not k else f"{m}, {int(i[3:5])}th district" if i.startswith("751") else f"{m} ({k + 1})" for m, k, i in zip(info.Museum, n.reindex(info.index), info.index)]
k = info.groupby("Museum").cumcount()
info["Museum"] += k.map(lambda i: f" ({i + 1})" if i else "")
assert info.Museum.is_unique
info["Region"] = info.region.replace(REG)
m = pd.read_csv(raw / "museofile.csv", sep="|", dtype=str, keep_default_na=False).set_index("Identifiant")
xy = m.Coordonnees.str.extract(r"^\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*$").astype(float)
info["Lat"], info["Lon"] = info.IDMuseofile.map(xy[0]), info.IDMuseofile.map(xy[1])
many = info[info.IDMuseofile.ne("")].groupby("IDMuseofile").Town.nunique()                 # one record for branches in several towns: only the first one keeps its dot
info.loc[info.IDMuseofile.map(many).gt(1) & info.duplicated("IDMuseofile"), ["Lat", "Lon"]] = None

t = pd.concat([old[["IDPatrimostat", "annee", "total"]], d[["IDPatrimostat", "annee"] + num]])
t = t[t.total > 0].join(info[["Museum", "Town", "Region", "Lon", "Lat"]], on="IDPatrimostat")
y = pd.DataFrame({"Part": "Year", "Museum": t.Museum, "Town": t.Town, "Region": t.Region, "Year_no": t.annee.astype(int), "Visitors_n": t.total, "Free_n": t.gratuit, "Paid_n": t.payant, "Schools_n": t.scolaires, "Groups_n": t.groupes_hors_scolaires, "Single_n": t.individuel, "Young_n": t._18_25_ans,
                  "Young_base": t.total.where(t._18_25_ans > 0), "Size_band": t.total.map(band), "Lon": t.Lon.round(4), "Lat": t.Lat.round(4)})
y["Reported_split"] = (t.payant + t.gratuit > 0).astype(int).values
now = t[t.annee == "2024"].set_index("IDPatrimostat")
th = m.Domaine_thematique.str.split("[;,]").explode().str.strip()
th = th[th.ne("")].map(lambda s: THEME.get(s[:1].upper() + s[1:].lower(), THEME.get(s, s)))
th = th.map(lambda s: THEME.get({"Arts de l'islam": "Arts de l'Islam", "Océanie": "Océanie"}.get(s, s), s))
print(th.value_counts().to_dict())
th = th.reset_index().drop_duplicates()
th.columns = ["IDMuseofile", "Theme"]
w = info[info.index.isin(now.index)].reset_index().merge(th, on="IDMuseofile")
w["Visitors_n"] = w.IDPatrimostat.map(now.total)
keep = w.Theme.value_counts()
w = w[w.Theme.map(keep) >= 10]
theme = pd.DataFrame({"Part": "Theme", "Museum": w.Museum, "Town": w.Town, "Region": w.Region, "Theme": w.Theme, "Visitors_n": w.Visitors_n, "Year_no": 2024, "Size_band": w.Visitors_n.map(band)})
b = t[t.annee == "2019"].set_index("IDPatrimostat")
both = now.index.intersection(b.index)
c = pd.DataFrame({"Part": "Change", "Museum": info.Museum[both], "Town": info.Town[both], "Region": info.Region[both], "V_2019": b.total[both], "V_2024": now.total[both], "Size_band": b.total[both].map(band)})
big = c[(c.V_2019 > 100000) | (c.V_2024 > 100000)]
c["Big"] = c.Museum.isin(big.Museum).astype(int)
out = pd.concat([y, theme, c])
out["On_map"] = (out.Part.eq("Year") & out.Year_no.eq(2024) & out.Lon.between(-5.5, 9.8) & out.Lat.between(41, 51.5)).astype(int)
for k in ("Theme",):
    out[k] = out[k].fillna("(all)")
for k in out.columns[out.columns.str.endswith("_n") | out.columns.isin(["V_2019", "V_2024", "Young_base", "Year_no", "Reported_split"])]:
    out[k] = out[k].astype("Float64").astype("Int64")
out.to_csv(clean / "museums.csv", index=False)
print(len(out), out.Part.value_counts().to_dict(), "on the map", out.On_map.sum(), "2024 rows", (y.Year_no == 2024).sum())
print("no coordinates", now[now.Lon.isna()].nlargest(8, "total")[["Museum", "total"]])
print(y[y.Year_no == 2024].nlargest(24, "Visitors_n")[["Museum", "Visitors_n", "Region"]].to_string())
g = y[y.Year_no == 2024].groupby("Size_band").Visitors_n.agg(["count", "sum"]); print(g, g / g.sum())
print(y.groupby("Year_no")[["Visitors_n", "Free_n", "Paid_n", "Young_n", "Young_base", "Schools_n"]].sum().assign(n=y.groupby("Year_no").size(), med=y.groupby("Year_no").Visitors_n.median()))
print(y[y.Year_no == 2024].groupby("Region").Visitors_n.agg(["count", "sum", "median"]))
print(theme.groupby("Theme").Visitors_n.agg(["count", "sum", "median"]))
r = c.groupby("Region")[["V_2019", "V_2024"]].sum(); print((r.V_2024 / r.V_2019).sort_values(), c[["V_2019", "V_2024"]].sum(), len(c))
big = big.assign(r=big.V_2024 / big.V_2019).sort_values("r"); print(big[["Museum", "V_2019", "V_2024", "r"]].iloc[list(range(10)) + list(range(-14, 0))].to_string())
