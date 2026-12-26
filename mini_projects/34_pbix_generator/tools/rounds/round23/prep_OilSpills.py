"""Round 23: one row per incident, with the material, the size band, the state and a dot for the map. python prep_OilSpills.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import pandas as pd

raw, clean = Path(sys.argv[1]) / "OilSpills", Path(sys.argv[2])
d = pd.read_csv(raw / "incidents.csv", keep_default_na=False, dtype=str)
STATE = {"AL": "Alabama", "AK": "Alaska", "CA": "California", "CT": "Connecticut", "DE": "Delaware", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "IL": "Illinois", "IN": "Indiana", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "NH": "New Hampshire", "NJ": "New Jersey", "NY": "New York", "NC": "North Carolina", "OH": "Ohio", "OR": "Oregon", "PA": "Pennsylvania", "PR": "Puerto Rico", "RI": "Rhode Island", "SC": "South Carolina", "TX": "Texas", "VA": "Virginia", "WA": "Washington", "WI": "Wisconsin", "TN": "Tennessee", "KY": "Kentucky"}
FULL = {v: v for v in STATE.values()}


def state(s):
    """The last state in the text: a full name or the two letters after a comma."""
    s = re.sub(r"Mississippi (River|Delta|Canyon|Sound)|Delaware (River|Bay)|(Washington|Louisiana|Hawaii|Alaska|Texas|Florida|New York) (Ave|St|Blvd|Street|Avenue)", " ", s)
    hit = [(m.start(), STATE[m.group(1)]) for m in re.finditer(r"[,;] ?(" + "|".join(STATE) + r")(?=$|[ ,;.)/])", s)] + [(m.start(), m.group(1)) for m in re.finditer("(" + "|".join(sorted(FULL, key=len, reverse=True)) + ")", s)]
    return max(hit)[1] if hit else ""


GROUP = [("Crude oil", r"crude"), ("Diesel", r"diesel|deisel|#2 fuel|no\. ?2 |#2 oil|number 2"), ("Heavy fuel oil", r"#6|no\. ?6|number 6|bunker|ifo|hfo|heavy fuel|ibf|#5|#4|no\. ?5|residual|lsfo|fuel oil"), ("Gasoline and jet fuel", r"gasol|jet|avgas|jp-|kerosene|aviation|naphtha|naptha|unleaded"),
         ("Other or unnamed oil", r"\boils?\b|oily|petroleum|lube|condensate|sheen|tar ?ball|\btar\b|asphalt|hydraulic|fuel|mystery"), ("Chemicals and other things", r"[a-z]")]


def material(t):
    t = t.lower().strip()
    if t in ("", "unknown", "unk", "n/a", "none", "not applicable", "various", "multiple"):
        return "Not given"
    return next((g for g, p in GROUP if re.search(p, t)), "Not given")


d["Year_no"] = d.open_date.str[:4].astype(int)
d["Date"] = d.open_date
d["Gallons"] = pd.to_numeric(d.max_ptl_release_gallons, errors="coerce")
d["Material"] = d.commodity.map(material)
d["State"] = [state(l) or state(n) or "Not clear" for l, n in zip(d.location, d.name)]
band = ["1 Up to 10", "2 10 to 100", "3 100 to 1,000", "4 1,000 to 10,000", "5 10,000 to 100,000", "6 100,000 to 1 million", "7 1 to 10 million", "8 Over 10 million"]
d["Size_band"] = pd.cut(d.Gallons, [0, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e10], labels=band).astype(object).fillna("9 Unknown or none")
txt = (d.name + " | " + d.commodity).str.lower().str.replace(r"whale (island|passage?|pass)\b", "", regex=True)
d["Whale"] = ["Whale" if re.search(r"whale|beluga|humpback", t) and "sea quayle" not in t and "ice incident" not in t else "No" for t in txt]
d["Species"] = [(re.search(r"gray|humpback|\bfin\b|right|blue|sperm|beluga", t) or [""])[0] if w == "Whale" else "" for t, w in zip(txt, d.Whale)]
d["Species"] = d.Species.map({"": "Not named", "gray": "Gray whale", "humpback": "Humpback whale", "fin": "Fin whale", "right": "Right whale", "blue": "Blue whale", "sperm": "Sperm whale", "beluga": "Beluga"}).where(d.Whale.eq("Whale"), "No whale")
d["Threat"] = d.threat.replace("", "Not given")
lo, la = d.lon.astype(float), d.lat.astype(float)
lo = lo.where(lo <= 180, lo - 360).where(lambda x: x >= -180, lambda x: x + 360)
d["In_frame"] = ["Yes" if -180 <= x <= -60 and 16 <= y <= 72 else "No" for x, y in zip(lo, la)]
d["Lon"], d["Lat"] = ((lo / 0.4).round() * 0.4).round(2), ((la / 0.3).round() * 0.3).round(2)
d["Cell"] = [f"{y} N, {x} E" for x, y in zip(d.Lon, d.Lat)]
big = d.groupby("Cell").Gallons.transform("max").fillna(0)
d["Cell_band"] = ["1 Smaller or unknown" if b < 1e5 else "2 100,000 gallons or more" if b < 1e7 else "3 10 million or more" for b in big]
# no street addresses: keep the name of the incident without house numbers and post codes
nm = d.name.str.replace("1030 Broadway, ", "").str.replace(r"[^;,]*\b\d+[A-Za-z]? [A-Z][\w .']* (Ave|Avenue|St|Street|Rd|Road|Hwy|Highway|Blvd|Dr|Drive|Ln|Lane|Way|Pkwy|Parkway|Ct|Court|Pl)\b[^,;]*", "", regex=True).str.replace(r"\b([A-Z]{2}) \d{5}\b", r"\1", regex=True).str.replace(r"\s*[;,](\s*[;,])+", ";", regex=True).str.replace(r"\s+", " ", regex=True).str.strip(" ;,")
d["Incident"] = nm.where(nm.ne(""), "Incident").map(lambda s: s if len(s) <= 52 else s[:50].rstrip(" ;,") + "...") + " (" + d.Year_no.astype(str) + ")"
top = d[d.Material.isin(["Diesel", "Crude oil", "Heavy fuel oil", "Gasoline and jet fuel", "Other or unnamed oil"]) & ~d.id.isin(["6694"])].nlargest(10, "Gallons").index
d["Biggest"] = "No"
d.loc[top, "Biggest"] = (d.name + " (" + d.Year_no.astype(str) + ")").loc[top].str.replace(r";.*(?= \()", "", regex=True).str.replace(r"^(T/V|TV|MT|M/T) ", "", regex=True).map(lambda s: s.title() if s.split(" (")[0].isupper() else s)
d[["Date", "Year_no", "Incident", "State", "Material", "Threat", "Gallons", "Size_band", "Biggest", "Whale", "Species", "In_frame", "Cell", "Cell_band", "Lat", "Lon"]].to_csv(clean / "OilSpills.csv", index=False)
if __name__ == "__main__":
    print(len(d), d.Material.value_counts().to_dict(), d.State.value_counts().head(12).to_dict(), d.Whale.value_counts().to_dict(), d.Species.value_counts().to_dict())
    print(d[d.In_frame == "Yes"].groupby("Cell_band").Cell.nunique(), d.In_frame.value_counts().to_dict(), (d.Gallons > 0).sum(), d[d.Gallons > 0].Gallons.median())
    print(d.loc[top, ["Biggest", "Gallons", "Material"]])
    k = d[d.Material != "Not given"]
    pd.set_option("display.width", 220)
    print(pd.crosstab(k.Year_no // 5 * 5, k.Material, normalize="index").mul(100).round(0))
    print(d[d.name.str.contains(r"\d{5}|\d+ \w+ (?:Rd|St|Ave)")][["name", "Incident"]].head(14).to_string(max_colwidth=90))
    print(d[d.Whale == "Whale"][["Year_no", "Incident"]].to_string(max_colwidth=90))
    print(d[d.commodity.str.contains("olasses|fish egg")][["Incident", "commodity"]].to_string(), d[d.State.eq("Not clear")].location.sample(15, random_state=2).to_list())
    print(d[d.Year_no >= 1985].groupby("Whale").Year_no.value_counts().loc["Whale"].sort_index().to_dict())
