"""One row for each project, model, height and square of the map. python prep_WindTurbinesUSA.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from us_albers import xy

d = pd.read_csv(Path(sys.argv[1]) / "WindTurbinesUSA" / "turbines.csv", low_memory=False, keep_default_na=False, na_values=[""])
NAMES = dict(p.split(":") for p in "AL:Alabama,AK:Alaska,AZ:Arizona,AR:Arkansas,CA:California,CO:Colorado,CT:Connecticut,DE:Delaware,FL:Florida,GA:Georgia,HI:Hawaii,ID:Idaho,IL:Illinois,IN:Indiana,IA:Iowa,KS:Kansas,KY:Kentucky,LA:Louisiana,ME:Maine,MD:Maryland,MA:Massachusetts,MI:Michigan,MN:Minnesota,MS:Mississippi,MO:Missouri,MT:Montana,NE:Nebraska,NV:Nevada,NH:New Hampshire,NJ:New Jersey,NM:New Mexico,NY:New York,NC:North Carolina,ND:North Dakota,OH:Ohio,OK:Oklahoma,OR:Oregon,PA:Pennsylvania,RI:Rhode Island,SC:South Carolina,SD:South Dakota,TN:Tennessee,TX:Texas,UT:Utah,VT:Vermont,VA:Virginia,WA:Washington,WV:West Virginia,WI:Wisconsin,WY:Wyoming,PR:Puerto Rico,GU:Guam,DC:District of Columbia".split(","))
d["State"] = d.t_state.map(NAMES).fillna("At sea, no state")
d["County"] = d.t_county.fillna("At sea")
d["Site"] = np.where(d.t_offshore == 1, "At sea", "On land")
d["Project"] = d.p_name.str.replace(r"^unknown.*", "Name not known", regex=True)
MAKERS = {"GE Wind": "GE", "GE Vernova": "GE", "Vestas": "Vestas", "Siemens": "Siemens Gamesa", "Siemens Gamesa Renewable Energy": "Siemens Gamesa", "Gamesa": "Siemens Gamesa", "Mitsubishi": "Mitsubishi", "Nordex": "Nordex", "Suzlon": "Suzlon"}
d["Maker"] = d.t_manu.map(MAKERS).fillna("Other makers").where(d.t_manu.notna(), "Not known")
d["Model"] = d.t_model.fillna("Not known")
d["Rebuilt"] = np.where(d.t_retrofit == 1, "Rebuilt with new parts", "As first built")
low = d.xlong.between(-126, -66) & d.ylat.between(24, 50)
p = [xy(a, b) for a, b in zip(d.xlong, d.ylat)]
STEP = 30          # km
cx, cy = (np.floor(np.array([q[i] for q in p]) / STEP) for i in (0, 1))
d["Cell"] = np.where(low, ["E" + str(int(a)) + " N" + str(int(b)) for a, b in zip(cx, cy)], "Outside the map")
d["X_km"], d["Y_km"] = np.where(low, (cx + .5) * STEP, np.nan), np.where(low, (cy + .5) * STEP, np.nan)
n = d.groupby("Cell").case_id.transform("size")
d["Turbines_nearby"] = np.where(low, np.select([n < 10, n < 50, n < 150], ["1 Under 10", "2 10 to 49", "3 50 to 149"], "4 150 and more"), "Outside the map")
d["Year_no"] = d.p_year
d["Height_m"] = d.t_ttlh
ft = d.t_ttlh / .3048
d["Feet_to"] = np.ceil((ft - .05) / 10) * 10          # 152.4 m = 500 ft belongs to 490 to 500
d["Height_group"] = np.select([ft.isna(), ft <= 500.05], ["Not known", "500 feet or less"], "Over 500 feet")
key = ["Project", "State", "County", "Site", "Year_no", "Maker", "Model", "Rebuilt", "Cell", "X_km", "Y_km", "Turbines_nearby", "Height_m", "Feet_to", "Height_group"]
g = d.groupby(key, dropna=False).agg(Turbines_n=("case_id", "size"), KW=("t_cap", "sum"), Height_sum=("t_ttlh", "sum"), Height_n=("t_ttlh", "count")).reset_index()
g["MW_n"] = (g.KW / 1000).round(4)
g["Height_sum"] = g.Height_sum.round(2)
for c in ("Year_no", "Feet_to"):
    g[c] = g[c].astype("Int64")
g[["Project", "State", "County", "Site", "Year_no", "Maker", "Model", "Rebuilt", "Height_m", "Turbines_n", "MW_n", "Height_group", "Feet_to", "Turbines_nearby", "Cell", "X_km", "Y_km", "Height_sum", "Height_n"]].to_csv(Path(sys.argv[2]) / "WindTurbinesUSA.csv", index=False)
print(len(g), g.Turbines_n.sum(), g.MW_n.sum(), g.Cell.nunique(), (g[g.Feet_to == 500].Turbines_n.sum()), g[g.Height_group == "Over 500 feet"].Turbines_n.sum())
print(d[low][["X_km", "Y_km"]].describe().loc[["min", "max"]])
print(g.groupby("Maker").Turbines_n.sum())
