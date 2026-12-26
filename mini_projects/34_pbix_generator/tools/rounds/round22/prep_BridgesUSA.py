"""Round 22: the clean table of the bridges. python -I prep_BridgesUSA.py RAW_DIR CLEAN_DIR"""
import json
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "BridgesUSA", Path(sys.argv[2])
d = pd.DataFrame([r for f in sorted(RAW.glob("p*.json")) for r in json.loads(f.read_text(encoding="utf-8"))]).set_index("OBJECTID", drop=False)
assert len(d) == d.OBJECTID.nunique() == 624193
FIPS = "01 Alabama,02 Alaska,04 Arizona,05 Arkansas,06 California,08 Colorado,09 Connecticut,10 Delaware,11 District of Columbia,12 Florida,13 Georgia,15 Hawaii,16 Idaho,17 Illinois,18 Indiana,19 Iowa,20 Kansas,21 Kentucky,22 Louisiana,23 Maine,24 Maryland,25 Massachusetts,26 Michigan,27 Minnesota,28 Mississippi,29 Missouri,30 Montana,31 Nebraska,32 Nevada,33 New Hampshire,34 New Jersey,35 New Mexico,36 New York,37 North Carolina,38 North Dakota,39 Ohio,40 Oklahoma,41 Oregon,42 Pennsylvania,44 Rhode Island,45 South Carolina,46 South Dakota,47 Tennessee,48 Texas,49 Utah,50 Vermont,51 Virginia,53 Washington,54 West Virginia,55 Wisconsin,56 Wyoming,66 Guam,72 Puerto Rico,78 US Virgin Islands"
d["State"] = d.STATE_CODE_001.map({x[:2]: x[3:] for x in FIPS.split(",")})
y = d.YEAR_BUILT_027
d["Built"] = pd.cut(y, [0, 1899, 1909, 1919, 1929, 1939, 1949, 1959, 1969, 1979, 1989, 1999, 2009, 2019, 2030], labels=["1890s or before", *[f"{q}s" for q in range(1900, 2030, 10)]]).astype(str)
d["Age"] = y.le(1975).map({True: "50 years or older", False: "Under 50 years"})
d["Condition"] = d.BRIDGE_CONDITION.map({"G": "1 Good", "F": "2 Fair", "P": "3 Poor"})
d["Material"] = d.STRUCTURE_KIND_043A.map({"1": "Concrete", "2": "Concrete", "3": "Steel", "4": "Steel", "5": "Prestressed concrete", "6": "Prestressed concrete", "7": "Wood", "8": "Stone or brick"}).fillna("Aluminium, iron or other")
d["Design"] = d.STRUCTURE_TYPE_043B.map({"19": "Culvert", "01": "Slab", "02": "Beams or girders", "03": "Beams or girders", "04": "Tee beams", "05": "Box beams", "06": "Box beams", "21": "Box beams", "22": "Channel beams", "07": "Frame", "09": "Truss", "10": "Truss", "11": "Arch", "12": "Arch", "13": "Suspension or cable-stayed", "14": "Suspension or cable-stayed", "15": "Movable", "16": "Movable", "17": "Movable"}).fillna("Other")
o = d.OWNER_022.astype(int)
d["Owner"] = "Other"
for lab, c in {"State highways": [1], "County": [2], "Town": [3], "City": [4], "Toll road": [31, 32], "Railroad": [27], "Federal": list(range(60, 81))}.items():
    d.loc[o.isin(c), "Owner"] = lab
d["Crosses"] = d.SERVICE_UND_042B.map({"5": "Water", "9": "Water", "6": "Water and road or rail", "7": "Water and road or rail", "8": "Water and road or rail", "1": "Road", "2": "Railway", "4": "Road and railway", "3": "Footpath"}).fillna("Other")
d["Traffic_band"] = pd.cut(d.ADT_029, [-1, 99, 999, 9999, 49999, 99999, 1e9], labels=["1 Under 100", "2 100 to 999", "3 1,000 to 9,999", "4 10,000 to 49,999", "5 50,000 to 99,999", "6 100,000 or more"]).astype(str)
d["Status"] = d.OPEN_CLOSED_POSTED_041.str.upper().map({"A": "Open", "P": "Weight limit", "K": "Closed", "R": "Other limit"}).fillna("Open with a remark")
d["Size_band"] = pd.cut(d.STRUCTURE_LEN_MT_049, [0, 10, 25, 50, 100, 500, 1e6], labels=["1 Up to 10 m", "2 10 to 25 m", "3 25 to 50 m", "4 50 to 100 m", "5 100 to 500 m", "6 Over 500 m"]).astype(str)
out = []
for part, cols in {"Build": ["State", "Built", "Age", "Condition", "Material", "Design"], "Use": ["State", "Condition", "Owner", "Crosses", "Traffic_band", "Status", "Size_band"]}.items():
    g = d.groupby(cols, as_index=False).agg(Bridges_n=("OBJECTID", "size"), Traffic_n=("ADT_029", "sum"))
    out.append(g.assign(Part=part))
m = d[d.LATDD.between(24, 49.6) & d.LONGDD.between(-125, -66)].copy()
print("on the map", len(m))
m["a"], m["b"] = (m.LATDD / 0.5).round(), (m.LONGDD / 0.625).round()
m["p"] = m.Condition.eq("3 Poor")
m = m.groupby(["a", "b"], as_index=False).agg(Bridges_n=("p", "size"), Poor_n=("p", "sum"))
m["Lat"], m["Lon"], m["Part"], m["Cell"] = m.a * 0.5, m.b * 0.625, "Map", [f"cell {i}" for i in range(len(m))]
m["Cell_band"] = pd.cut(m.Poor_n / m.Bridges_n * 100, [-1, 2, 5, 10, 20, 100], right=False, labels=["1 Under 2% poor", "2 2 to 5%", "3 5 to 10%", "4 10 to 20%", "5 20% or more"]).astype(object).where(m.Bridges_n >= 10, "6 Fewer than 10 bridges")
print(m.Cell_band.value_counts().to_dict())
out.append(m.drop(columns=["a", "b"]))
# the names of the giants were added by hand; the numbers are those of the records (OBJECTID), the longest span and the first year when a bridge has several
SPAN = {"Verrazzano-Narrows, New York": ["907C 907CX2M13033  RTE I", "RTE I278  THE NARROWS"], "Golden Gate, California": ["GOLDEN GATE-SAN FRAN BAY"], "Mackinac, Michigan": ["STRAITS OF MACKINAC"], "George Washington, New York and New Jersey": ["9A 9A04121108/Hudson Rvr", "9A 9A04021108/Hudson Rvr"], "Tacoma Narrows, Washington": ["TACOMA NARROWS"],
        "Delaware Memorial, Delaware and New Jersey": ["DELAWARE RIVER"], "Bronx-Whitestone, New York": ["3RD AVE  HUTCHINSON RIVE"], "Walt Whitman, Pennsylvania and New Jersey": ["I-676 SB  I-95 & DEL RIV"], "Throgs Neck, New York": ["Cross Island Parkway  Cr"], "Benjamin Franklin, Pennsylvania and New Jersey": ["DEL RIV I-95 RR&ROADS"], "Bear Mountain, New York": ["CSXT RIVER LINE  HUDSON"],
        "Newport, Rhode Island": ["EAST PASSAGE NARR BAY"], "Williamsburg, New York": ["FDR DRIVE  BARUCH DRIVE"], "Chesapeake Bay, Maryland": ["CHESAPEAKE BAY"], "Carquinez, California": ["CARQUINEZ STRAITS  RR"], "Bay Bridge, California": ["SAN FRANCISCO BAY  3 STS"]}
hang = d[d.STRUCTURE_TYPE_043B.isin(["13", "14"])]
norm = lambda s: s.str.replace(r"\s+", " ", regex=True).str.strip().str.upper()
rec = []
for k, v in SPAN.items():
    h = hang[norm(hang.FEATURES_DESC_006A).isin([" ".join(x.split()).upper() for x in v])]
    h = h[h.MAX_SPAN_LEN_MT_048 > 450]                         # an old aqueduct crosses the Delaware River as well
    assert len(h), k
    rec.append(("Longest span", k, h.MAX_SPAN_LEN_MT_048.max(), h.YEAR_BUILT_027.min()))
brook = hang[hang.FACILITY_CARRIED_007.str.contains("BROOKLYN BRIDGE")]
rec.append(("Longest span", "Brooklyn Bridge, New York", brook.MAX_SPAN_LEN_MT_048.max(), brook.YEAR_BUILT_027.min()))
LONG = {"Lake Pontchartrain Causeway, Louisiana": 235281, "I-55 over the swamp, Louisiana": 234987, "I-10 over Bonnet Carre Spillway, Louisiana": 224548, "I-55 elevated road, Louisiana": 235546, "I-10 over the East Floodway, Louisiana": 234277, "I-10 over Mobile Bay, Alabama": 9672, "State Route 92 over San Francisco Bay, California": 48589, "US 1 over Moser Channel, Florida": 91645,
        "I-65 over Mobile River Delta, Alabama": 9967, "US 90 over canals, Louisiana": 224721, "I-10 over Lake Pontchartrain, Louisiana": 224068, "LA 3235 over wetlands, Louisiana": 223930}
L = d.reset_index(drop=True)                                    # the numbers are positions in the file
rec += [("Longest bridge", k, L.STRUCTURE_LEN_MT_049[i], L.YEAR_BUILT_027[i]) for k, i in LONG.items()]
old = L[L.STRUCTURE_KIND_043A.eq("8")].sort_values(["YEAR_BUILT_027", "OBJECTID"]).head(14)
tidy = lambda s: " ".join(s.replace("WATER ", "").split()).title()
FIX = {"St 1 A/S Main St": "Main Street", "Hwy Adams St": "Adams Street", "Us 206": "US 206", "Old Nj 27": "Old NJ 27", "Old Schuylkill Rd": "Old Schuylkill Road"}
rec += [("Oldest", f"{FIX.get(tidy(a), tidy(a))}, {tidy(b).replace('Br.', 'Branch ')}, {s}", x, yy) for a, b, s, x, yy in zip(old.FACILITY_CARRIED_007, old.FEATURES_DESC_006A, old.State, old.STRUCTURE_LEN_MT_049, old.YEAR_BUILT_027)]
r = pd.DataFrame(rec, columns=["Record_list", "Bridge", "Metres_n", "Year_n"]).assign(Part="Record")
print(r.to_string())
out.append(r)
t = pd.concat(out)
for k in ("State", "Built", "Age", "Condition", "Material", "Design", "Owner", "Crosses", "Traffic_band", "Status", "Size_band", "Cell", "Cell_band", "Record_list", "Bridge"):
    t[k] = t[k].fillna("(all)")
for k in ("Bridges_n", "Traffic_n", "Poor_n", "Year_n"):
    t[k] = t[k].astype("Int64")
t.to_csv(CLEAN / "bridges.csv", index=False)
print(len(t), t.groupby("Part").Bridges_n.agg(["size", "sum"]), t.State.isna().sum())
for q in ("State", "Built", "Material", "Design", "Owner", "Crosses", "Traffic_band", "Status", "Size_band"):
    x = pd.crosstab(d[q], d.Condition)
    x["all"], x["poor%"] = x.sum(axis=1), (x["3 Poor"] / x.sum(axis=1) * 100).round(1)
    print(x.sort_values("poor%", ascending=False).head(14).to_string())
print(d.Age.value_counts(normalize=True), y.median(), d.STRUCTURE_LEN_MT_049.median(), d.ADT_029.sum(), d[d.Condition == "3 Poor"].ADT_029.sum())
