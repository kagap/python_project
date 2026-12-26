"""Round 22: the clean table of the comets. python -I prep_Comets.py RAW_DIR CLEAN_DIR"""
import json
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "Comets", Path(sys.argv[2])
j = json.loads((RAW / "comets.json").read_text(encoding="utf-8"))
d = pd.DataFrame(j["data"], columns=j["fields"])
for c in "e a q i om w per_y diameter moid".split():
    d[c] = pd.to_numeric(d[c])
d["base"] = d.pdes.str.replace(r"-[A-Z]{1,2}\d*$", "", regex=True)
d["piece"] = d.base.ne(d.pdes)
d["whole"] = d.full_name.str.strip()
pieces = d[d.piece].groupby("base").size()
c = d.sort_values("piece", kind="stable").drop_duplicates("base").copy()             # a comet known only by its pieces is described by the first of them
c["Pieces_n"] = c.base.map(pieces)
c.loc[c.piece, "whole"] = [w.replace(p, b) for w, p, b in zip(c.whole[c.piece], c.pdes[c.piece], c.base[c.piece])]
c["whole"] = c.whole.where(~c.piece, c.whole.str.replace(r"-[A-Z]{1,2}$", "", regex=True))
c["y"] = pd.to_numeric(c.pdes.str.extract(r"^(-?\d+) ")[0])


def group(r):
    if r.q < .02 and 125 <= r.i <= 155:
        return "1 Kreutz sungrazers"
    if .03 <= r.q <= .045 and 65 <= r.i <= 80:
        return "2 Meyer group"
    if r.q <= .06 and r.i <= 40:
        return "3 Marsden and Kracht"
    return {"JFc": "4 Jupiter family", "JFC": "4 Jupiter family", "HTC": "5 Halley type", "ETc": "7 Other short orbits", "CTc": "7 Other short orbits"}.get(r["class"], "6 Long journeys")


c["Family"] = c.apply(group, axis=1)
f = c.name.str.replace(r"\s+\d+$", "", regex=True)
f = f.where(~f.fillna("").str.contains("comet", case=False)).str.replace("CATALINA", "Catalina").str.replace("PONS", "Pons").fillna("Not named")
SPACE = {"SOHO", "SOLWIND", "SMM", "STEREO", "SWAN", "NEOWISE", "WISE", "IRAS", "TESS"}
SURVEY = {"PANSTARRS", "LINEAR", "ATLAS", "Lemmon", "Catalina", "NEAT", "Spacewatch", "LONEOS", "Siding Spring", "La Sagra", "Palomar", "Tsuchinshan", "ZTF", "MASTER", "Tenagra", "MAPS", "MOSS", "SONEAR", "TOTAS", "COIAS", "ASASSN", "CINEOS", "ODAS", "ASAS", "ASH", "ISON", "GOTO"}


def kind(n):
    p = set(n.split("-"))
    return "4 Not named" if n == "Not named" else "3 Spacecraft" if p & SPACE else "2 Sky survey or observatory" if p & SURVEY else "1 People"


c["Finder"], c["Finder_kind"] = f, f.map(kind)
cut = lambda s, b, l: pd.cut(s, b, labels=l, right=False).astype(object)
c["Period_band"] = cut(c.per_y, [0, 5, 6, 7, 8, 10, 20, 200, 1000, 1e4, 1e12], ["01 Under 5", "02 5 to 6", "03 6 to 7", "04 7 to 8", "05 8 to 10", "06 10 to 20", "07 20 to 200", "08 200 to 1,000", "09 1,000 to 10,000", "10 Over 10,000"])
c["Tilt_band"] = c.i.map(lambda v: f"{int(v // 15) * 15:03d} to {int(v // 15) * 15 + 15:03d}")
c["Sun_band"] = cut(c.q, [0, .02, .1, .5, 1, 1.5, 2, 3, 5, 99], ["1 Under 0.02", "2 0.02 to 0.1", "3 0.1 to 0.5", "4 0.5 to 1", "5 1 to 1.5", "6 1.5 to 2", "7 2 to 3", "8 3 to 5", "9 5 or more"])
c["Way"] = c.i.lt(90).map({True: "With the planets", False: "Against the planets"})
ERA = lambda y: "(no year in the name)" if y != y else "1 Before 1600" if y < 1600 else f"{2 + int(y - 1600) // 100} {int(y) // 100 * 100}s" if y < 1900 else "5 1900 to 1949" if y < 1950 else "6 1950 to 1989" if y < 1990 else "7 1990s" if y < 2000 else "8 2000s" if y < 2010 else "9 Since 2010"
c["Era"] = c.y.map(ERA)
gx, gy = (c.om // 3 * 3 + 1.5), (c.i // 2 * 2 + 1)
t = pd.DataFrame({"Part": "Comet", "Comet": c.whole, "Family": c.Family, "Finder": c.Finder, "Finder_kind": c.Finder_kind, "Year_no": c.y, "Era": c.Era, "Period_years": c.per_y, "Period_band": c.Period_band, "Sun_au": c.q, "Sun_band": c.Sun_band, "Tilt_deg": c.i, "Tilt_band": c.Tilt_band, "Way": c.Way, "Eccentricity": c.e,
                  "Near_earth_au": c.moid, "Diameter_km": c.diameter, "Pieces_n": c.Pieces_n, "Node_x": gx, "Tilt_y": gy, "Dot": gx.astype(str) + "/" + gy.astype(str) + "/" + c.Family.str[0]})
for k in ("Period_band", "Finder", "Era"):
    t[k] = t[k].fillna("(not known)")
t["Year_no"], t["Pieces_n"] = t.Year_no.astype("Int64"), t.Pieces_n.astype("Int64")
t.to_csv(CLEAN / "comets.csv", index=False)
print(len(d), len(t), t.Dot.nunique(), t.Comet.nunique(), int(pieces.sum()), len(pieces), t.isna().sum().to_dict())
for k in ("Family", "Finder_kind", "Period_band", "Sun_band", "Tilt_band", "Way", "Era"):
    print(t[k].value_counts().sort_index().to_dict())
print(pd.crosstab(t.Era, t.Finder_kind), pd.crosstab(t.Family, t.Way), pd.crosstab(t.Family, t.Finder.eq("SOHO")), t[t.Finder_kind.eq("1 People")].Finder.value_counts().head(25).to_dict(), t.groupby("Family").Node_x.describe(), sep="\n")
print(t[t.Year_no.ge(1990)].groupby(["Year_no", "Finder_kind"]).size().unstack().to_string())
