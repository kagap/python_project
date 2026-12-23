"""Round 19: counts of European butterfly records from GBIF. The facets are margins, so a row belongs to one Part: a species in a country, in a month or in a year, or a family in a country and month. python -I prep_butterflies.py RAW OUT"""
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
FAM = {"Nymphalidae": "Brush-footed", "Lycaenidae": "Blues and coppers", "Pieridae": "Whites and yellows", "Hesperiidae": "Skippers", "Papilionidae": "Swallowtails", "Riodinidae": "Metalmarks"}
# English names that GBIF lacks or gives for another region
NAME = {"Loweia tityrus": "Sooty Copper", "Clossiana euphrosyne": "Pearl-bordered Fritillary", "Ladoga camilla": "White Admiral", "Plebejus amanda": "Amanda's Blue", "Elkalyce argiades": "Short-tailed Blue", "Palaeochrysophanus hippothoe": "Purple-edged Copper",
        "Colias croceus": "Clouded Yellow", "Nordmannia ilicis": "Ilex Hairstreak", "Fixsenia pruni": "Black Hairstreak", "Ochlodes venata": "Large Skipper", "Celastrina argiolus": "Holly Blue", "Papilio machaon": "Swallowtail"}
UNCLEAR = {"US", "BR", "AF", "KZ", "ZZ"}


def main():
    cn = {c["iso2"]: c["title"] for c in json.load(open(RAW / "countries/countries.json", encoding="utf-8"))}
    cn.update({"GB": "United Kingdom", "RU": "Russia", "MD": "Moldova", "TR": "Turkey", "CZ": "Czechia", "MK": "North Macedonia", "NL": "Netherlands", "XK": "Kosovo", "SJ": "Svalbard"})
    land = lambda c: "Not clear" if c in UNCLEAR else cn.get(c, c)
    d = json.load(open(RAW / "butterflies/species.json", encoding="utf-8"))
    en = {x["name"]: NAME.get(x["name"]) or x["english"] or x["name"] for x in d}
    twice = {k for k, v in Counter(q.lower() for q in en.values()).items() if v > 1}          # Power BI does not tell capitals apart
    rows, mon = [], {}
    for x in d:
        la, f = x["name"], FAM[x["family"]]
        e = f"{en[la]} ({la})" if en[la].lower() in twice else en[la]
        m = {int(k): v for k, v in x["facets"].get("MONTH", {}).items()}
        pm = f"{max(m, key=m.get):02d} {MON[max(m, key=m.get) - 1]}" if m else "Not known"
        base = (e, la, f, pm)
        rows += [("Country", *base, land(k), "", None, v) for k, v in x["facets"].get("COUNTRY", {}).items()]
        rows += [("Month", *base, "", f"{k:02d} {MON[k - 1]}", None, v) for k, v in m.items()]
        rows += [("Year", *base, "", "", int(k), v) for k, v in x["facets"].get("YEAR", {}).items()]
    for c, f, k, v in json.load(open(RAW / "butterflies/country_month.json", encoding="utf-8")):
        rows.append(("Country and month", "", "", FAM[f], "", land(c), f"{int(k):02d} {MON[int(k) - 1]}", None, v))
    x = pd.DataFrame(rows, columns=["Part", "Butterfly", "Latin_name", "Family", "Peak_month", "Country", "Month_name", "Year_no", "Records_count"])
    x = x.groupby(list(x.columns[:-1]), dropna=False, as_index=False).Records_count.sum()
    x["Year_no"] = x.Year_no.astype("Int64")
    c = x[x.Part == "Country"]
    print(x.groupby("Part").Records_count.agg(["sum", "size"]), c.Latin_name.nunique(), c.Country.nunique(), sorted(c.Country.unique()))
    print("dup names", twice, c.groupby("Family").Records_count.sum().to_dict(), c.groupby("Family").Latin_name.nunique().to_dict())
    print(c.groupby(["Butterfly"]).Records_count.sum().nlargest(8).to_dict(), c[c.Records_count >= 10].groupby("Country").size().nlargest(12).to_dict())
    y = x[x.Part == "Year"]
    t = y.groupby("Year_no").Records_count.sum()
    print("painted lady", (y[y.Latin_name == "Vanessa cardui"].set_index("Year_no").Records_count / t).round(4).to_dict())
    print(x[x.Part == "Month"].groupby("Month_name").Records_count.sum().to_dict())
    x.to_csv(OUT / "butterflies.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(x.shape)


main()
