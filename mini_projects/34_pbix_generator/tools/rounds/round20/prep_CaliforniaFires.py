"""Round 20: the clean table of the Californian fires. python -I prep_CaliforniaFires.py RAW_DIR CLEAN_DIR"""
import json
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "CaliforniaFires", Path(sys.argv[2])
f = pd.DataFrame(json.loads((RAW / "fires.json").read_text(encoding="utf-8")))
codes = {x["name"]: {c["code"]: c["name"] for c in x["domain"]["codedValues"]} for x in json.loads((RAW / "layer.json").read_text(encoding="utf-8"))["fields"] if (x.get("domain") or {}).get("codedValues")}
print("no year", f.YEAR_.isna().sum(), f[f.YEAR_.isna()].GIS_ACRES.sum())
f = f[f.YEAR_.notna()].copy()
CAUSE = {1: "Lightning", 2: "Equipment", 3: "Smoking", 4: "Campfire", 19: "Campfire", 5: "Burning of debris", 7: "Arson", 8: "Playing with fire", 9: "Miscellaneous", 10: "Vehicle", 11: "Power lines", 18: "Escaped planned burn", 14: "Not known"}
AGENCY = {"USF": "US Forest Service", "CDF": "CAL FIRE", "CCO": "Contract counties", "NPS": "National Park Service", "BLM": "Bureau of Land Management", "LRA": "Local departments", "DOD": "Military"}
y = f.YEAR_.astype(int)
name = f.FIRE_NAME.fillna("").str.strip().str.upper()
blank = name.isin(["", "UKNOWN", "UNKNOWN", "N/A", "NA", "NONE", "UNNAMED", "NO NAME", "UNK"])
d = pd.DataFrame({"Fire": name.str.title().str.replace("Scu ", "SCU ").str.replace("Lnu ", "LNU ").str.replace("Czu ", "CZU ").str.replace("Mcnally", "McNally").mask(blank, "(no name)")})
d["Fire_label"] = d.Fire + " " + y.astype(str)
d["Year_burned"] = y
d["Decade"] = (y // 10 * 10).astype(str) + "s"
d.loc[y < 1910, "Decade"] = "Before 1910"
d["Period"] = pd.cut(y, [0, 1949, 1979, 1999, 2019, 2100], labels=["1 Before 1950", "2 1950 to 1979", "3 1980 to 1999", "4 2000 to 2019", "5 Since 2020"]).astype(str)
d["Cause"] = f.CAUSE.map(CAUSE).fillna("Another cause")
d["Agency"] = f.AGENCY.map(AGENCY).fillna("Another or not given")
d["Unit"] = f.UNIT_ID.map(codes["UNIT_ID"]).fillna("Not given")
d["Acres"] = f.GIS_ACRES.round(1)
d["Size_band"] = pd.cut(f.GIS_ACRES, [-1, 10, 100, 1000, 10000, 100000, 1e9], right=False, labels=["1 Under 10 acres", "2 10 to 99", "3 100 to 999", "4 1,000 to 9,999", "5 10,000 to 99,999", "6 100,000 or more"]).astype(str)
a, b = pd.to_datetime(f.ALARM_DATE, unit="ms", errors="coerce"), pd.to_datetime(f.CONT_DATE, unit="ms", errors="coerce")
print("hours of the dates", a.dt.hour.value_counts().head(4).to_dict())
ok = a.dt.year.eq(y)
print("dates", a.notna().sum(), "in the year of the fire", ok.sum())
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
d["Month_started"] = a.dt.month.map(lambda m: MON[int(m) - 1] if m == m else None).where(ok, "Not known").fillna("Not known")
days = (b - a).dt.days
d["Days_burning"] = days.where(ok & days.between(0, 300)).astype("Int64")
d["Lon"], d["Lat"] = f.lon.round(3), f.lat.round(3)
q = 0.15
d["Cell"] = (f.lon // q * q).round(2).astype(str) + " " + (f.lat // q * q).round(2).astype(str)
top = d.groupby(["Cell", "Period"]).Acres.sum().reset_index().sort_values("Acres").drop_duplicates("Cell", keep="last").set_index("Cell").Period
d["Cell_period"] = d.Cell.map(top)
d.insert(0, "Fire_no", range(1, len(d) + 1))
d.to_csv(CLEAN / "fires.csv", index=False)
print(len(d), d.Cell.nunique(), d.Acres.sum(), d.isna().sum()[lambda s: s > 0].to_dict())
