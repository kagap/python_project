"""One row for each solar farm. python prep_SolarFarmsUSA.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from us_albers import xy

d = pd.read_csv(Path(sys.argv[1]) / "SolarFarmsUSA" / "farms.csv", low_memory=False, keep_default_na=False, na_values=[""])
NAMES = dict(p.split(":") for p in "AL:Alabama,AK:Alaska,AZ:Arizona,AR:Arkansas,CA:California,CO:Colorado,CT:Connecticut,DE:Delaware,FL:Florida,GA:Georgia,HI:Hawaii,ID:Idaho,IL:Illinois,IN:Indiana,IA:Iowa,KS:Kansas,KY:Kentucky,LA:Louisiana,ME:Maine,MD:Maryland,MA:Massachusetts,MI:Michigan,MN:Minnesota,MS:Mississippi,MO:Missouri,MT:Montana,NE:Nebraska,NV:Nevada,NH:New Hampshire,NJ:New Jersey,NM:New Mexico,NY:New York,NC:North Carolina,ND:North Dakota,OH:Ohio,OK:Oklahoma,OR:Oregon,PA:Pennsylvania,RI:Rhode Island,SC:South Carolina,SD:South Dakota,TN:Tennessee,TX:Texas,UT:Utah,VT:Vermont,VA:Virginia,WA:Washington,WV:West Virginia,WI:Wisconsin,WY:Wyoming,DC:District of Columbia".split(","))
o = pd.DataFrame(dict(Farm=d.p_name, State=d.p_state.map(NAMES), County=d.p_county, Year_no=d.p_year))
o["Size"] = np.select([d.p_cap_ac <= 5, d.p_cap_ac <= 20, d.p_cap_ac < 100], ["1 Up to 5 MW", "2 Over 5 to 20 MW", "3 Over 20 to 100 MW"], "4 100 MW and more")
ax = d.p_axis.fillna("")
o["Panels"] = np.select([ax.isin(["single-axis", "dual-axis"]), ax.eq("fixed-tilt"), ax.ne("")], ["Follow the sun", "Fixed", "Both kinds"], "Not known")
o["Grazing"] = np.where(d.p_agrivolt.str.contains("grazing"), "Animals graze", "No grazing noted")
o["Ground"] = np.where(d.p_type.eq("greenfield"), "Other land", "Landfill or polluted site")
low = d.xlong.between(-126, -66) & d.ylat.between(24, 50)
p = [xy(a, b) for a, b in zip(d.xlong, d.ylat)]
cx, cy = (np.floor(np.array([q[i] for q in p]) / 30) for i in (0, 1))
o["Cell"] = np.where(low, ["E" + str(int(a)) + " N" + str(int(b)) for a, b in zip(cx, cy)], "Outside the map")
o["X_km"], o["Y_km"] = np.where(low, (cx + .5) * 30, np.nan), np.where(low, (cy + .5) * 30, np.nan)
o["Biggest_here"] = o.groupby("Cell").Size.transform("max").where(low, "Outside the map")
o["MW_n"], o["Km2_n"] = d.p_cap_ac, (d.p_area / 1e6).round(6)
o.to_csv(Path(sys.argv[2]) / "SolarFarmsUSA.csv", index=False)
print(len(o), o.MW_n.sum(), o.Km2_n.sum(), o.Cell.nunique(), o.State.isna().sum())
print(o.groupby("Size").MW_n.agg(["size", "sum"]), o.groupby("Panels").agg({"MW_n": "sum", "Km2_n": "sum"}), o.Grazing.value_counts(), o.Ground.value_counts(), o[low].groupby("Biggest_here").Cell.nunique())
print((d.p_cap_ac.eq(100)).sum(), o.groupby(["Farm", "State"]).size().max(), o[["X_km", "Y_km"]].describe().loc[["min", "max"]])
print(o.nlargest(12, "MW_n")[["Farm", "State", "Year_no", "MW_n"]].to_string())
q = o[o.Panels.isin(["Follow the sun", "Fixed"])].pivot_table(index="Year_no", columns="Panels", values="MW_n", aggfunc="sum"); print((q["Follow the sun"] / q.sum(axis=1)).round(3).to_dict())
