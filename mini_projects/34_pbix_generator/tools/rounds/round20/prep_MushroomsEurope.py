"""Round 20: counts of European mushroom records from GBIF. The facets are margins, so a row belongs to one Part. python -I prep_MushroomsEurope.py RAW OUT"""
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

RAW, OUT = Path(sys.argv[1]) / "MushroomsEurope", Path(sys.argv[2])
MON = [f"{i + 1:02d} {m}" for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())]
GROUP = {"Agaricales": "Gilled mushrooms", "Russulales": "Brittlegills and milkcaps", "Polyporales": "Polypores", "Hymenochaetales": "Fire brackets and crusts", "Thelephorales": "Earthfans and tooth fungi", "Boletales": "Boletes", "Cantharellales": "Chanterelles and kin", "Auriculariales": "Jelly fungi"}
EDIBLE = {"Boletus edulis": "Penny bun", "Cantharellus cibarius": "Chanterelle", "Macrolepiota procera": "Parasol", "Imleria badia": "Bay bolete", "Lactarius deliciosus": "Saffron milkcap", "Pleurotus ostreatus": "Oyster mushroom", "Craterellus cornucopioides": "Horn of plenty", "Hydnum repandum": "Wood hedgehog"}
POISON = {"Amanita muscaria": "Fly agaric", "Amanita phalloides": "Death cap", "Amanita pantherina": "Panther cap", "Paxillus involutus": "Brown roll-rim", "Hypholoma fasciculare": "Sulphur tuft", "Amanita virosa": "Destroying angel", "Galerina marginata": "Funeral bell", "Scleroderma citrinum": "Common earthball"}
NAME = {**EDIBLE, **POISON, "Fomitopsis betulina": "Birch polypore", "Piptoporus betulinus": "Birch polypore", "Fomes fomentarius": "Tinder fungus", "Fomitopsis pinicola": "Red-belted bracket", "Trametes versicolor": "Turkeytail", "Coprinus comatus": "Shaggy inkcap", "Laccaria laccata": "Deceiver", "Laccaria amethystina": "Amethyst deceiver", "Schizophyllum commune": "Split gill",
        "Amanita rubescens": "Blusher", "Mycena galericulata": "Common bonnet", "Stereum hirsutum": "Hairy curtain crust", "Ganoderma applanatum": "Artist's bracket", "Lycoperdon perlatum": "Common puffball", "Apioperdon pyriforme": "Stump puffball", "Lycoperdon pyriforme": "Stump puffball", "Hygrophoropsis aurantiaca": "False chanterelle", "Amanita citrina": "False death cap",
        "Mycena pura": "Lilac bonnet", "Phallus impudicus": "Stinkhorn", "Bjerkandera adusta": "Smoky bracket", "Auricularia auricula-judae": "Jelly ear", "Armillaria mellea": "Honey fungus", "Lepista nuda": "Wood blewit", "Kuehneromyces mutabilis": "Sheathed woodtuft", "Trichaptum abietinum": "Purplepore bracket", "Gymnopus dryophilus": "Russet toughshank", "Mucidula mucida": "Porcelain fungus",
        "Suillus luteus": "Slippery jack", "Leccinum scabrum": "Brown birch bolete", "Phellinus igniarius": "Willow bracket", "Lactarius rufus": "Rufous milkcap", "Russula ochroleuca": "Ochre brittlegill", "Cylindrobasidium evolvens": "Tear dropper", "Tricholomopsis rutilans": "Plums and custard", "Calocera viscosa": "Yellow stagshorn", "Daedaleopsis confragosa": "Blushing bracket", "Ganoderma australe": "Southern bracket",
        "Phellinus tremulae": "Aspen bracket", "Gloeophyllum sepiarium": "Conifer mazegill", "Flammulina velutipes": "Velvet shank", "Xylodon paradoxus": "Split porecrust", "Hydnoporia tabacina": "Willow glue", "Trametes ochracea": "Ochre bracket", "Trametes hirsuta": "Hairy bracket", "Cerioporus varius": "Blackfoot polypore", "Lentinus brumalis": "Winter polypore"}
cn = json.load(open(RAW / "country_names.json", encoding="utf-8"))
cn.update({"AX": "Aland Islands", "GB": "United Kingdom", "RU": "Russia", "MD": "Moldova", "TR": "Turkey", "CZ": "Czechia", "MK": "North Macedonia", "NL": "Netherlands", "XK": "Kosovo", "SJ": "Svalbard", "BA": "Bosnia and Herzegovina", "FO": "Faroe Islands"})
EURO = set("AL AD AT BY BE BA BG HR CY CZ DK EE FO FI FR DE GI GR GG HU IS IE IM IT JE XK LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SJ SE CH TR UA GB VA AX AM AZ GE".split())
land = lambda c: cn.get(c, c) if c in EURO else "Not clear"
sp = json.load(open(RAW / "species.json", encoding="utf-8"))
rows = []
tot = {}
for c, o, f in json.load(open(RAW / "country_order.json", encoding="utf-8")):
    for kind, col in (("MONTH", "Month_name"), ("YEAR", "Year_no")):
        for k, v in f.get(kind, {}).items():
            tot.setdefault((c, kind, int(k)), {})[o] = v
for (c, kind, k), q in tot.items():
    rest = q.pop("All") - sum(q.values())
    assert rest >= 0, (c, kind, k, rest)
    for g, v in [(GROUP[o], v) for o, v in q.items()] + [("Other orders", rest)]:
        if v:
            rows.append(dict(Part="Group, month" if kind == "MONTH" else "Group, year", Group=g, Country=land(c), Month_name=MON[k - 1] if kind == "MONTH" else "", Year_no=k if kind == "YEAR" else None, N_count=v))


def english(x):
    n = x["english"] or (x["names"][0] if x["names"] else None)
    return NAME.get(x["name"]) or (n.capitalize() if n else x["name"])


en = {x["name"]: english(x) for x in sp}
twice = {k for k, v in Counter(v.lower() for v in en.values()).items() if v > 1}                      # Power BI does not tell capitals apart
for x in sp:
    la, f = x["name"], x["facets"]
    m = {int(k): v for k, v in f["MONTH"].items()}
    b = dict(Mushroom=f"{en[la]} ({la})" if en[la].lower() in twice else en[la], Latin=la, Group=GROUP.get(x["order"], "Other orders"), Kitchen="1 Loved in the kitchen" if la in EDIBLE else "2 Poisonous" if la in POISON else "3 Not in this comparison", Peak_month=MON[max(m, key=m.get) - 1])
    rows += [dict(b, Part="Species, country", Country=land(k), N_count=v) for k, v in f["COUNTRY"].items()] + [dict(b, Part="Species, month", Month_name=MON[k - 1], N_count=v) for k, v in m.items()] + [dict(b, Part="Species, year", Year_no=int(k), N_count=v) for k, v in f["YEAR"].items()]
d = pd.DataFrame(rows)
for c in ("Mushroom", "Latin", "Kitchen", "Peak_month", "Country", "Month_name"):
    d[c] = d[c].fillna("").replace("", "Not in this row")
d["Year_no"] = d.Year_no.astype("Int64")
d = d.groupby([c for c in d.columns if c != "N_count"], dropna=False, as_index=False).N_count.sum()
d.to_csv(OUT / "mushrooms.csv", index=False, encoding="utf-8", lineterminator="\n")
print(d.shape, d.groupby("Part").N_count.sum().to_dict(), json.load(open(RAW / "total.json"))["count"], json.load(open(RAW / "orders.json"))["n_species"])
y, m, s, sm, sy = (d[d.Part == q] for q in ("Group, year", "Group, month", "Species, country", "Species, month", "Species, year"))
print("country", y.groupby("Country").N_count.sum().sort_values(ascending=False).to_dict())
print("group", y.groupby("Group").N_count.sum().sort_values(ascending=False).to_dict())
print("month", (m.groupby("Month_name").N_count.sum() / m.N_count.sum()).round(3).to_dict())
print("year", y.groupby("Year_no").N_count.sum().to_dict())
print("top", sy.groupby(["Mushroom", "Latin"]).N_count.sum().nlargest(45).to_dict())
print("missing famous", (set(EDIBLE) | set(POISON)) - set(d.Latin), sy[sy.Kitchen.str[0] != "3"].groupby("Mushroom").N_count.sum().sort_values().to_dict())
print("peak", s.drop_duplicates("Latin").Peak_month.value_counts().to_dict(), "no english", sum(en[k] == k for k in en), "twice", twice)
big = y.groupby("Country").N_count.sum().nlargest(14).index
print(m[m.Country.isin(big)].pivot_table(index="Country", columns="Month_name", values="N_count", aggfunc="sum").pipe(lambda q: q.div(q.sum(axis=1), axis=0)).round(2).to_string())
a = sy.assign(p=pd.cut(sy.Year_no.astype(int), [1989, 2009, 2019, 2026], labels=["a", "b", "c"])).pivot_table(index="Mushroom", columns="p", values="N_count", aggfunc="sum", observed=False)
yy = y.assign(p=pd.cut(y.Year_no.astype(int), [1989, 2009, 2019, 2026], labels=["a", "b", "c"])).groupby("p", observed=False).N_count.sum()
r = a / yy
print("risers", (r.c / r.a)[a.a > 500].nlargest(12).round(1).to_dict(), "fallers", (r.c / r.a)[a.a > 5000].nsmallest(10).round(2).to_dict())
