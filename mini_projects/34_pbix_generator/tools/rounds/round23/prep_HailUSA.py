"""Round 23: the clean table of the hail reports. python -I prep_HailUSA.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "HailUSA", Path(sys.argv[2])
C = "om,yr,mo,dy,date,time,tz,st,stf,stn,mag,inj,fat,loss,closs,slat,slon".split(",")
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
STATE = dict(x.split("=") for x in "AL=Alabama,AK=Alaska,AZ=Arizona,AR=Arkansas,CA=California,CO=Colorado,CT=Connecticut,DE=Delaware,DC=District of Columbia,FL=Florida,GA=Georgia,HI=Hawaii,ID=Idaho,IL=Illinois,IN=Indiana,IA=Iowa,KS=Kansas,KY=Kentucky,LA=Louisiana,ME=Maine,MD=Maryland,MA=Massachusetts,MI=Michigan,MN=Minnesota,MS=Mississippi,MO=Missouri,MT=Montana,NE=Nebraska,NV=Nevada,NH=New Hampshire,NJ=New Jersey,NM=New Mexico,NY=New York,NC=North Carolina,ND=North Dakota,OH=Ohio,OK=Oklahoma,OR=Oregon,PA=Pennsylvania,PR=Puerto Rico,RI=Rhode Island,SC=South Carolina,SD=South Dakota,TN=Tennessee,TX=Texas,UT=Utah,VT=Vermont,VI=Virgin Islands,VA=Virginia,WA=Washington,WV=West Virginia,WI=Wisconsin,WY=Wyoming".split(","))
# the objects of the National Weather Service (weather.gov/boi/hailsize); a stone between two sizes goes to the smaller one
EDGE = [0, 0.75, 0.88, 1, 1.25, 1.5, 1.75, 2, 2.5, 2.75, 3, 4, 4.5, 99]
NAME = ["0.25 in Smaller", "0.75 in Penny", "0.88 in Nickel", "1.00 in Quarter", "1.25 in Half dollar", "1.50 in Ping pong ball", "1.75 in Golf ball", "2.00 in Hen egg", "2.50 in Tennis ball", "2.75 in Baseball", "3.00 in Large apple", "4.00 in Softball", "4.50 in Grapefruit"]

d = pd.concat([pd.read_csv(f, header=None, skiprows=int(f.open().readline().startswith("om")), usecols=range(17), names=C, dtype=str, keep_default_na=False) for f in sorted(RAW.glob("*.csv"))])
for c in "yr mo mag slat slon".split():
    d[c] = pd.to_numeric(d[c])
d["State"] = d.st.map(STATE)
d["Month_name"] = d.mo.map(lambda m: MON[m - 1])
d["Hour_text"] = d.time.str[:2] + " h"
d["Size_class"] = pd.cut(d.mag, EDGE, right=False, labels=NAME).astype(str)
d["Size_group"] = np.select([d.mag < 1, d.mag < 2], ["1 Under 1 inch", "2 From 1 to 2 inches"], "3 Of 2 inches or more")
d["Reported_as"] = np.where(d.mag.round(2).isin([0.75, 0.88, 1, 1.75]), "Penny, nickel, quarter or golf ball", "Another size")
r = d.groupby(["State", "yr", "Month_name", "Hour_text", "Size_class", "Size_group", "Reported_as"], as_index=False).size().rename(columns={"yr": "Year_no", "size": "Reports_n"})
r.insert(0, "Part", "Reports")
g = 0.6
m = d[d.slon.between(-125, -66) & d.slat.between(24, 50)]
m = m.assign(Lon=((m.slon / g).round() * g).round(2), Lat=((m.slat / g).round() * g).round(2))
m = m.groupby(["Lon", "Lat"]).agg(Reports_n=("mag", "size"), Big_n=("mag", lambda s: (s >= 2).sum())).reset_index()
m["Cell"] = m.Lat.map("{:.1f} N ".format) + (-m.Lon).map("{:.1f} W".format)
m["Cell_band"] = pd.cut(m.Big_n, [-1, 0, 9, 29, 9999], labels=["1 None", "2 One to 9", "3 Ten to 29", "4 Thirty or more"]).astype(str)
m.insert(0, "Part", "Squares")
S = d[~d.st.isin(["PR", "VI", "AK", "HI", "DC"])]
top = S.State.value_counts().index[:24]
mean = S[S.State.isin(top)].groupby("State").mo.mean().sort_values()
step = {s: f"{i + 1:02d} {s}" for i, s in enumerate(mean.index)}
r["State_in_order"] = r.State.map(step)
t = pd.concat([r, m])[["Part", "State", "Year_no", "Month_name", "Hour_text", "Size_class", "Size_group", "Reported_as", "Reports_n", "State_in_order", "Cell", "Cell_band", "Big_n", "Lon", "Lat"]]
for c in ("State", "Month_name", "Hour_text", "Size_class", "Size_group", "Reported_as", "State_in_order", "Cell", "Cell_band"):
    t[c] = t[c].fillna("(all)")
for c in ("Year_no", "Big_n"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "hail.csv", index=False)
print(len(t), len(m), m.Cell_band.value_counts().to_dict(), r.Reports_n.sum(), list(step.values()))
