"""Round 20: monthly visits to the 64 US national parks. python -I prep_NationalParks.py RAW OUT"""
import json
import sys
from pathlib import Path

import pandas as pd

RAW, OUT = Path(sys.argv[1]) / "NationalParks", Path(sys.argv[2])
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PART = {"Alaska": "AK", "Pacific coast": "WA OR CA", "Canyons and deserts": "AZ NM NV UT TX", "Rocky Mountains": "CO WY MT ID", "Plains and lakes": "ND SD MN MI OH IN MO AR", "East and South": "ME VA WV KY TN SC FL", "Islands": "HI VI SAMOA"}
PART = {s: k for k, v in PART.items() for s in v.split()}
FIRST = {"YELL": "WY", "DEVA": "CA", "GRSM": "TN", "JEFF": "MO"}                                # the main state of a park that lies in several
d = pd.DataFrame(json.load(open(RAW / "visits.json", encoding="utf-8")))
d = d[d.UnitName.str.contains(r"\bNP\b|National Park of American Samoa") & ~d.UnitName.str.contains("Performing")].copy()
c = {f["attributes"]["UNIT_CODE"]: (f["attributes"]["STATE"], f["centroid"]["x"], f["centroid"]["y"]) for f in json.load(open(RAW / "centres.json", encoding="utf-8")) if f["attributes"]["UNIT_CODE"] in set(d.UnitCode)}
assert set(c) == set(d.UnitCode), set(d.UnitCode) - set(c)
d["Park"] = d.UnitName.str.replace(" NP & PRES", "").str.replace(" NP", "").str.replace("National Park of ", "")
d["State"] = d.UnitCode.map(lambda k: FIRST.get(k, c[k][0].split()[0])).replace("SAMOA", "AS")
d["Region"] = d.State.replace("AS", "SAMOA").map(PART)
d["Lon"], d["Lat"] = d.UnitCode.map(lambda k: round(c[k][1], 3)), d.UnitCode.map(lambda k: round(c[k][2], 3))
d["Month_name"] = d.Month.map(lambda m: f"{m:02d} {MON[m - 1]}")
year = d.groupby(["Park", "Year"]).RecreationVisitors.sum()
rec = year.groupby("Park").idxmax().map(lambda t: t[1])
last = d[d.Year >= 2016].groupby(["Park", "Month_name"]).RecreationVisitors.sum().unstack()
d["Record_year"] = d.Park.map(rec)
d["Record_period"] = pd.cut(d.Record_year, [1978, 1989, 1999, 2009, 2015, 2019, 2030], labels=["1 1979 to 1989", "2 1990s", "3 2000s", "4 2010 to 2015", "5 2016 to 2019", "6 Since 2020"]).astype(str)
d["Busiest_month"] = d.Park.map(last.idxmax(axis=1))
d = d.rename(columns={"Year": "Year_no", "RecreationVisitors": "Visits_n"})[["Park", "State", "Region", "Year_no", "Month_name", "Visits_n", "Record_year", "Record_period", "Busiest_month", "Lon", "Lat"]]
d.to_csv(OUT / "parks.csv", index=False, encoding="utf-8", lineterminator="\n")
print(d.shape, d.Park.nunique(), d.isna().sum().sum(), d.drop_duplicates("Park").groupby("Region").State.agg(["size", "unique"]))
y = d.groupby("Year_no").Visits_n.sum()
print((y / 1e6).round(1).to_dict())
t = d[d.Year_no == 2025].groupby("Park").Visits_n.sum().sort_values(ascending=False)
print("top10", t[:10].sum() / t.sum(), t[:3].to_dict(), t[-5:].to_dict(), "half in", (t.cumsum() < t.sum() / 2).sum() + 1)
print("record", rec.value_counts().to_dict(), d.drop_duplicates("Park").Record_period.value_counts().to_dict())
print("busiest", d.drop_duplicates("Park").Busiest_month.value_counts().to_dict())
sh = last.div(last.sum(axis=1), axis=0)
print("season", sh.max(axis=1).sort_values().iloc[[0, 1, 2, -3, -2, -1]], sh.loc[["Yellowstone", "Everglades", "Death Valley", "Dry Tortugas", "Saguaro"]].round(3))
p = year.unstack()
print("vs 2019", (p[2025] / p[2019] - 1).sort_values().round(2).to_dict())
print("vs 1979 zion", p.loc[["Zion", "Yellowstone", "Great Smoky Mountains", "Hot Springs", "Arches", "Yosemite"], [1979, 1990, 2000, 2010, 2019, 2020, 2021, 2025]])
s = d[d.Year_no == 2025].groupby("Month_name").Visits_n.sum()
print((s / s.sum()).round(3).to_dict())
