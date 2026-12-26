"""Round 22: the clean table of the dams. python -I prep_DamsUSA.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "DamsUSA", Path(sys.argv[2])
PURPOSE = {"Recreation": "Recreation", "Flood Risk Reduction": "Flood control", "Fire Protection, Stock, Or Small Fish Pond": "Farm and fire ponds", "Irrigation": "Irrigation", "Water Supply": "Water supply", "Fish and Wildlife Pond": "Wildlife ponds", "Hydroelectric": "Hydropower", "Tailings": "Mine waste"}
HAZ = {"High": "1 High", "Significant": "2 Significant", "Low": "3 Low", "Undetermined": "4 Undetermined"}
COND = {"Satisfactory": "1 Satisfactory", "Fair": "2 Fair", "Poor": "3 Poor", "Unsatisfactory": "4 Unsatisfactory"}
STEP = 0.62

r = pd.read_csv(RAW / "dams.csv", low_memory=False)
r = r[r.IS_ASSOCIATED_STRUCTURE != "Yes"].reset_index(drop=True)
y = r.YEAR_COMPLETED.where(r.YEAR_COMPLETED.between(1600, 2026))
h = r.NID_HEIGHT.where(r.NID_HEIGHT > 0)
t = pd.DataFrame({"State": r.STATE.str.strip(), "Purpose": r.PRIMARY_PURPOSE.map(PURPOSE).fillna(r.PRIMARY_PURPOSE.notna().map({True: "Other", False: "Not given"})), "Owner": r.PRIMARY_OWNER_TYPE.fillna("Not Listed").replace("Not Listed", "Not given").str.capitalize(),
                  "Dam_type": r.PRIMARY_DAM_TYPE.fillna("Not given"), "Hazard": r.HAZARD_POTENTIAL.map(HAZ), "Condition": r.CONDITION_ASSESSMENT.map(COND).fillna("5 Not rated"), "Height_ft": h, "Storage_acre_feet": r.NID_STORAGE, "Year_built": y.astype("Int64")})
public = ~r.PRIMARY_OWNER_TYPE.isin(["Private", "Not Listed"]) & r.PRIMARY_OWNER_TYPE.notna() | (r.NID_HEIGHT >= 100)
t["Dam_name"] = r.NAME.str.replace(r"\s+", " ", regex=True).str.strip().where(public & r.NAME.notna(), "(small private dam)")          # names of small private dams are often names of people
t["Decade"] = y.map(lambda v: "Not known" if v != v else "Before 1900" if v < 1900 else f"{int(v) // 10 * 10}s")
t["Period"] = pd.cut(y, [0, 1899, 1929, 1949, 1969, 1989, 2030], labels=["1 Before 1900", "2 1900 to 1929", "3 1930 to 1949", "4 1950 to 1969", "5 1970 to 1989", "6 Since 1990"]).astype(object).fillna("7 Not known")
t["Height_band"] = pd.cut(h, [0, 14.99, 24.99, 49.99, 99.99, 2000], labels=["1 Under 15 feet", "2 15 to 24", "3 25 to 49", "4 50 to 99", "5 100 or more"]).astype(object).fillna("6 Not known")
low48 = r.LONGITUDE.between(-125, -66) & r.LATITUDE.between(24, 50)
cx, cy = (r.LONGITUDE / STEP).round(), (r.LATITUDE / STEP / 0.8).round()
t["Cell"] = ("c" + cx.astype("Int64").astype(str) + "/" + cy.astype("Int64").astype(str)).where(low48, "(off the map)")
t["Lon"], t["Lat"] = (cx * STEP).where(low48).round(3), (cy * STEP * 0.8).where(low48).round(3)
k = t[low48 & ~t.Purpose.isin(["Not given"])].groupby(["Cell", "Purpose"]).size().reset_index(name="n").sort_values(["n", "Purpose"], ascending=[False, True]).drop_duplicates("Cell")
t["Main_purpose"] = t.Cell.map(k.set_index("Cell").Purpose).fillna("(off the map)")
t.to_csv(CLEAN / "dams.csv", index=False)
print(len(t), t.Cell.nunique(), t.isna().sum().to_dict())
print(k.Purpose.value_counts().to_dict(), t.Dam_name.eq("(small private dam)").sum())
