"""Round 21: counts of European orchid records from GBIF. The counts are margins, so a row belongs to one Part. python -I prep_OrchidsEurope.py RAW OUT"""
import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

RAW, OUT = Path(sys.argv[1]) / "OrchidsEurope", Path(sys.argv[2])
rd = lambda n: json.load(open(RAW / n, encoding="utf-8"))
MON = [f"{i + 1:02d} {m}" for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())]
GEN = {"Dactylorhiza": "Marsh orchids", "Orchis": "Orchis", "Ophrys": "Bee orchids", "Epipactis": "Helleborines", "Neottia": "Twayblades", "Anacamptis": "Pyramidal orchids", "Gymnadenia": "Fragrant orchids", "Cephalanthera": "White helleborines", "Platanthera": "Butterfly orchids", "Himantoglossum": "Lizard orchids"}
NAME = {"Ophrys scolopax": "Woodcock orchid", "Ophrys fusca": "Sombre bee orchid", "Ophrys lutea": "Yellow bee orchid", "Ophrys speculum": "Mirror orchid", "Ophrys bombyliflora": "Bumblebee orchid", "Serapias cordigera": "Heart-flowered tongue-orchid", "Himantoglossum robertianum": "Giant orchid", "Calypso bulbosa": "Calypso", "Goodyera repens": "Creeping lady's-tresses", "Gymnadenia odoratissima": "Short-spurred fragrant orchid",
        "Epipactis muelleri": "Mueller's helleborine", "Chamorchis alpina": "Alpine chamorchis", "Limodorum abortivum": "Violet limodore", "Gymnadenia conopsea": "Common fragrant orchid"}
EURO = set("AL AD AT BY BE BA BG HR CY CZ DK EE FO FI FR DE GI GR GG HU IS IE IM IT JE XK LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SJ SE CH TR UA GB VA AX AM AZ GE".split())
total = rd("total.json")
cn = {**total["countries"], "AX": "Aland Islands", "GB": "United Kingdom", "RU": "Russia", "MD": "Moldova", "TR": "Turkey", "CZ": "Czechia", "MK": "North Macedonia", "NL": "Netherlands", "XK": "Kosovo", "SJ": "Svalbard", "BA": "Bosnia and Herzegovina", "FO": "Faroe Islands"}
land = lambda c: cn.get(c, c) if c in EURO else "Not clear"
gname = lambda g: GEN.get(g, "Other genera")


def clean(cal, f):
    """The calendar without the data set that swaps day and month."""
    a, b = ({int(k): v for k, v in q.get(f, {}).items()} for q in cal)
    out = {k: a.get(k, 0) - b.get(k, 0) for k in set(a) | set(b)}
    assert min(out.values(), default=0) >= -3, (f, min(out.values()))                # the store changes a little between two questions
    return {k: v for k, v in sorted(out.items()) if v > 0}


def median(days):
    n, s = sum(days.values()), 0
    for k in sorted(days):
        s += days[k]
        if s * 2 >= n:
            return k


text = lambda k: f"{(date(2025, 1, 1) + timedelta(k - 1)).day} {(date(2025, 1, 1) + timedelta(k - 1)):%b}"
rows = []


def add(part, base, counts, col, f=lambda k: k):
    rows.extend(dict(base, Part=part, N_count=v, **{col: f(k)}) for k, v in counts.items())


month = lambda k: MON[k - 1]
rest = {k: Counter(total[k]) for k in ("COUNTRY", "YEAR")}
rest_m = Counter(clean(total["calendar"], "MONTH"))
for k, f, cal in rd("genus.json"):
    g = total["genus_names"][k]
    if g not in GEN:
        continue
    b, m = dict(Genus=gname(g)), clean(cal, "MONTH")
    for kind in rest:
        rest[kind].subtract(f[kind])
    rest_m.subtract(m)
    add("Genus, country", b, f["COUNTRY"], "Country", land)
    add("Genus, year", b, f["YEAR"], "Year_no", int)
    add("Genus, month", b, m, "Month_name", month)
assert min(min(q.values()) for q in (*rest.values(), rest_m)) >= -5, rest
b = dict(Genus="Other genera")
pos = lambda q: {k: v for k, v in q.items() if v > 0}
add("Genus, country", b, pos(rest["COUNTRY"]), "Country", land)
add("Genus, year", b, pos(rest["YEAR"]), "Year_no", int)
add("Genus, month", b, pos(rest_m), "Month_name", month)
species = rd("species.json")


def english(x):
    n = NAME.get(x["name"]) or x["english"] or (x["names"][0] if x["names"] else "")
    n = n.split(" [")[0].replace("\u2019", "'")
    return n[0].upper() + n[1:].lower() if n else x["name"]


en = {x["name"]: english(x) for x in species}
twice = {k for k, v in Counter(v.lower() for v in en.values()).items() if v > 1}
en = {k: f"{v} ({k})" if v.lower() in twice else v for k, v in en.items()}
key = {x["key"]: x["name"] for x in species}
cells = rd("cells.json")
where = {}
for (a, o), f in cells:
    for k, v in f.get("SPECIES_KEY", {}).items():
        w = where.setdefault(k, [0, 0.0, 0])
        w[0] += v
        w[1] += v * (a + 0.5)
        w[2] += 1 if v >= 3 else 0
info = {}
for x in species:
    k, la = str(x["key"]), x["name"]
    m, days = clean(x["calendar"], "MONTH"), clean(x["calendar"], "DAY") if "DAY" in x["calendar"][0] else clean(x["calendar"], "START_DAY_OF_YEAR")
    md, w = median(days), where[k]
    info[la] = b = dict(Species=en[la], Latin=la, Genus=gname(x["genus"]), Median_date=text(md), Peak_month=month(max(m, key=m.get)))
    add("Species, country", b, x["facets"]["COUNTRY"], "Country", land)
    add("Species, year", b, x["facets"]["YEAR"], "Year_no", int)
    add("Species, month", b, m, "Month_name", month)
    rows.append(dict(b, Part="Species", N_count=x["facets"]["count"], Middle_day=md, Mean_lat=round(w[1] / w[0], 3), Squares_n=w[2]))
BAND = ["1 One", "2 2 to 5", "3 6 to 15", "4 16 to 25", "5 26 to 35", "6 36 or more"]
band = lambda n: BAND[sum(n > q for q in (1, 5, 15, 25, 35))]
BEE = ["1 One kind", "2 2 kinds", "3 3 to 4 kinds", "4 5 to 7 kinds", "5 8 or more"]
bees = {k for k, v in total["genus_names"].items() if v == "Ophrys"}
bee_species = {str(x["key"]) for x in species if x["genus"] == "Ophrys"}
names = total["genus_names"]
for (a, o), f in cells:
    sp = {k: v for k, v in f.get("SPECIES_KEY", {}).items() if v >= 3}                # a species counts from its third record in the square
    nb = sum(k in bee_species for k in sp)
    if sp:
        top = max(f["GENUS_KEY"], key=f["GENUS_KEY"].get)
        rows.append(dict(Part="Square", Square=f"{abs(a)} {'N' if a >= 0 else 'S'}, {abs(o)} {'E' if o >= 0 else 'W'}", Lon=o + 0.5, Lat=a + 0.5, N_count=f["count"], Species_n=len(sp), Species_band=band(len(sp)), Bee_n=nb, Bee_band=BEE[sum(nb > q for q in (1, 2, 4, 7))] if nb else "None", Genus=gname(names.get(top, ""))))
for k, a, cal in rd("bands.json"):
    d = clean(cal, "START_DAY_OF_YEAR")
    n = sum(d.values())
    if n >= 200:
        rows.append(dict(dict(Species="All orchids", Genus="All") if k == "7689" else info[key[k] if k in key else key[int(k)]], Part="Latitude", Lat_band=f"{a} to {a + 4} N", N_count=n, Middle_day=median(d)))
d = pd.DataFrame(rows)
for c in d.columns:
    if not pd.api.types.is_numeric_dtype(d[c]):
        d[c] = d[c].fillna("Not in this row")
for c in ("Year_no", "Middle_day", "Squares_n", "Species_n", "Bee_n"):
    d[c] = d[c].astype("Int64")
num = [c for c in d.columns if c != "N_count"]
d = d.groupby(num, dropna=False, as_index=False, sort=False).N_count.sum()
d.to_csv(OUT / "orchids.csv", index=False, encoding="utf-8", lineterminator="\n")
print(d.shape, d.groupby("Part").N_count.sum().to_dict(), total["count"], "twice", twice, "squares", len(cells))
part = lambda p: d[d.Part == p]
gc, gm, gy, s, q, lat = (part(p) for p in ("Genus, country", "Genus, month", "Genus, year", "Species", "Square", "Latitude"))
print((gc.groupby("Country").N_count.sum() / gc.N_count.sum()).nlargest(12).round(3).to_dict(), gc.Country.nunique())
print((gm.groupby("Month_name").N_count.sum() / gm.N_count.sum()).round(3).to_dict())
print((gc.groupby("Genus").N_count.sum() / gc.N_count.sum()).round(3).to_dict())
print(s.sort_values("Middle_day")[["Species", "Latin", "Median_date", "Mean_lat", "Squares_n", "N_count"]].to_string())
print(q.Species_band.value_counts().to_dict(), q.Bee_band.value_counts().to_dict(), q.nlargest(8, "Species_n")[["Square", "Species_n", "Bee_n"]].to_string(), q.nlargest(8, "Bee_n")[["Square", "Species_n", "Bee_n"]].to_string())
print(lat.pivot_table(index="Species", columns="Lat_band", values="Middle_day").to_string())
print(s.Mean_lat.corr(s.Middle_day.astype(float)))
