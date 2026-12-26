"""Round 22: the clean table of the stocked fish. python -I prep_FishStockingNY.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "FishStockingNY", Path(sys.argv[2])
MON = dict(zip("January,February,March,April,May,June,July,August,September,October,November,December".split(","), "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")))
FAMILY = {**dict.fromkeys(["Brown Trout", "Brook Trout", "Rainbow Trout", "Lake Trout", "Steelhead", "Splake"], "Trout"), **dict.fromkeys(["Chinook", "Coho", "Landlocked Salmon"], "Salmon"), "Walleye": "Walleye", "Muskellunge": "Muskellunge", "Tiger Muskellunge": "Muskellunge"}
NAME = {"Chinook": "Chinook Salmon", "Coho": "Coho Salmon", "Lake Herring (Cisco)": "Cisco"}
r = pd.read_csv(RAW / "fish.csv", keep_default_na=False)
g = pd.read_csv(RAW / "gaz.txt", sep="\t")
g.columns = g.columns.str.strip()
g = g.assign(c=g.NAME.str.replace(" County", "").str.replace("St.", "St", regex=False)).set_index("c")
county = r.county.str.strip().str.title()
print("counties without a place", set(county) - set(g.index))
water = r.waterbody.str.replace(r"\s+", " ", regex=True).str.strip()
best = pd.DataFrame({"k": water.str.lower(), "w": water}).groupby("k").w.agg(lambda s: s.value_counts().index[0])          # one spelling for each name
water = water.str.lower().map(best)
size = r.size_inches.astype(float)
size = size.where(size.gt(0) & size.le(36) & ~(r.species.eq("Gilt Darter") & size.gt(5)))
t = pd.DataFrame({"Year_no": r.year, "Month_name": r.month.map(MON), "County": county, "Water": water, "Water_label": water + ", " + county, "Species": r.species.replace(NAME), "Family": r.species.map(FAMILY).fillna("Other fish"),
                  "Fish_n": pd.to_numeric(r.number.str.replace(",", "")).astype("Int64"), "Size_in": size, "Lon": county.map(g.INTPTLONG).round(3), "Lat": county.map(g.INTPTLAT).round(3)})
t["Size_band"] = pd.cut(size, [0, 1.999, 3.999, 5.999, 7.999, 9.999, 11.999, 40], labels=["1 Under 2 inches", "2 2 to 3", "3 4 to 5", "4 6 to 7", "5 8 to 9", "6 10 to 11", "7 12 or more"]).astype(object).fillna("8 Not given")
big = t[t.Species != "Walleye"].groupby("County").Fish_n.sum().nlargest(14).index
t["County_dot"] = t.County.map({c: c if c in big else "\u00a0" * (i + 1) for i, c in enumerate(sorted(t.County.unique()))})
m = t[t.Species != "Walleye"].groupby(["County", "Species"]).Fish_n.sum().reset_index().sort_values("Fish_n", ascending=False).drop_duplicates("County").set_index("County").Species
t["County_top_fish"] = t.County.map(m)
t.to_csv(CLEAN / "fish.csv", index=False)
print(len(t), t.isna().sum().to_dict(), m.value_counts().to_dict(), "size removed", int((r.size_inches.astype(float) > 0).sum() - size.notna().sum()))
