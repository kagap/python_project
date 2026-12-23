"""Round 20: film permits of New York -> film.csv. python -I prep_FilmSetsNYC.py RAW_DIR CLEAN_DIR"""
import re, sys
from pathlib import Path
import pandas as pd

raw, clean = Path(sys.argv[1]) / "FilmSetsNYC", Path(sys.argv[2])
BORO = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]
CD = {"Manhattan": {1: "Tribeca, Financial District", 2: "SoHo, Greenwich Village", 3: "Lower East Side, Chinatown", 4: "Chelsea, Hell's Kitchen", 5: "Midtown", 6: "Murray Hill, Gramercy", 7: "Upper West Side", 8: "Upper East Side", 9: "West Harlem", 10: "Central Harlem", 11: "East Harlem", 12: "Washington Heights", 64: "Central Park"},
      "Brooklyn": {1: "Greenpoint, Williamsburg", 2: "Downtown Brooklyn, DUMBO", 3: "Bedford-Stuyvesant", 4: "Bushwick", 5: "East New York", 6: "Red Hook, Park Slope", 7: "Sunset Park", 8: "Crown Heights North", 9: "Crown Heights South", 10: "Bay Ridge", 11: "Bensonhurst", 12: "Borough Park", 13: "Coney Island", 14: "Flatbush, Midwood", 15: "Sheepshead Bay", 16: "Brownsville", 17: "East Flatbush", 18: "Canarsie", 55: "Prospect Park"},
      "Queens": {1: "Astoria", 2: "Long Island City, Sunnyside", 3: "Jackson Heights", 4: "Elmhurst, Corona", 5: "Ridgewood, Maspeth", 6: "Forest Hills", 7: "Flushing", 8: "Fresh Meadows", 9: "Kew Gardens", 10: "Howard Beach", 11: "Bayside", 12: "Jamaica", 13: "Queens Village", 14: "Rockaways", 81: "Flushing Meadows Park"}}
d = pd.read_csv(raw / "permits.csv", dtype=str)
n0 = len(d)
d = d[d.borough.isin(BORO)]                                     # ten rows have their columns shifted
n1 = len(d)
d["Start"], d["End"] = pd.to_datetime(d.startdatetime), pd.to_datetime(d.enddatetime)
d = d[d.Start.notna()].copy()                                   # and some have no start
print("rows", n0, "borough ok", n1, "with a start", len(d), d.Start.max())
d["Hours_long"] = ((d.End - d.Start).dt.total_seconds() / 3600).round(1)
d.loc[~d.Hours_long.between(0.1, 24 * 90), "Hours_long"] = None
b = pd.DataFrame(dict(Set_name="Permit", Date=d.Start.dt.strftime("%Y-%m-%d"), Year_text=d.Start.dt.strftime("%Y"), Month_name=d.Start.dt.strftime("%m %b"), Weekday=(d.Start.dt.dayofweek + 1).astype(str) + " " + d.Start.dt.strftime("%a"), Start_hour=d.Start.dt.strftime("%Hh"),
                     Category=d.category.replace({"WEB": "Web", "Still Photography": "Still photos", "Music Video": "Music video", "Theater": "Theatre"}), Kind=d.subcategoryname.replace({"Theater": "Theatre", "Not Applicable": "Not given"}), Borough=d.borough,
                     Permit_type=d.eventtype.replace({"Theater Load in and Load Outs": "Theatre load-in or load-out", "Shooting Permit": "Shooting", "Rigging Permit": "Rigging", "DCAS Prep/Shoot/Wrap Permit": "City building"}), Hours_long=d.Hours_long))
b["Length"] = pd.cut(d.Hours_long, [0, 12, 16, 24, 72, 1e9], labels=["1 Up to 12 hours", "2 12 to 16 hours", "3 16 to 24 hours", "4 1 to 3 days", "5 Over 3 days"]).astype(object).fillna("6 Not known")
assert b.Category.isin(["Television", "Theatre", "Film", "Commercial", "Still photos", "Web", "Documentary", "Student", "Music video"]).all(), b.Category.unique()
SMALL = {"Avenue": "Av", "Street": "St"}


def streets(p):
    s = {re.sub(r"\s+", " ", x.split(" between ")[0]).strip() for x in re.split(r",\s+(?=[A-Z0-9])", str(p)) if " between " in x}
    return sorted(re.sub(r"\b(\d+)(St|Nd|Rd|Th)\b", lambda m: m[0].lower(), x.title()) for x in s if x)


b["Street"], b["District"], b["Closed_blocks"] = "", "", d.parkingheld.str.count(" between ").fillna(0).astype(int)
st, di = [], []
for (i, r), p, cb in zip(b.iterrows(), d.parkingheld, d.communityboard_s.fillna("")):
    if r.Permit_type != "Shooting":
        continue
    base = r.to_dict()
    st += [dict(base, Set_name="Permit: street", Street=f"{x}, {r.Borough}") for x in streets(p)]
    for n in sorted({int(x) for x in re.findall(r"\d+", cb)}):
        if n in CD.get(r.Borough, {}):
            di.append(dict(base, Set_name="Permit: district", District=CD[r.Borough][n]))
S = pd.DataFrame(st)
keep = S.Street.value_counts().head(250).index                    # the long tail of streets is not needed for the pages
print("streets", S.Street.nunique(), "rows", len(S), "kept", S.Street.isin(keep).sum(), "districts", len(di))
o = pd.concat([b, S[S.Street.isin(keep)], pd.DataFrame(di)], ignore_index=True)
o["Hours_long"] = o.Hours_long.where(o.Set_name.eq("Permit"))
o.to_csv(clean / "film.csv", index=False, encoding="utf-8")
print(len(o)); print(b.Category.value_counts().to_dict(), b.Permit_type.value_counts().to_dict(), b.Borough.value_counts().to_dict())
s = b[b.Permit_type == "Shooting"]; print(len(s), s.Borough.value_counts(normalize=True).round(3).to_dict(), s.Start_hour.value_counts(normalize=True).head(4).to_dict(), s.Hours_long.median())
print(S.Street.value_counts().head(20).to_dict()); print(pd.DataFrame(di).District.value_counts().head(20).to_dict()); print(b.Length.value_counts().to_dict()); print(b.Closed_blocks.describe())
