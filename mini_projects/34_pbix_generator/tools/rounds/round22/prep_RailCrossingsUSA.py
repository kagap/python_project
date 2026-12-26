"""Round 22: the clean table of the accidents at level crossings. python -I prep_RailCrossingsUSA.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "RailCrossingsUSA", Path(sys.argv[2])


def read(n):
    d = pd.read_csv(RAW / f"{n}.csv", keep_default_na=False, low_memory=False)
    v = d[["n", "k1", "k2", "k3", "i1", "i2", "i3"]].apply(pd.to_numeric).fillna(0).astype(int)
    d["Accidents_n"], d["Killed_n"], d["Injured_n"] = v.n, v.k1 + v.k2 + v.k3, v.i1 + v.i2 + v.i3
    return d.drop(columns=["n", "k1", "k2", "k3", "i1", "i2", "i3"])


SUMS = ["Accidents_n", "Killed_n", "Injured_n"]
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
DAYS = "7 Sunday,1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday".split(",")
USER = {"Auto": "Car", "Truck": "Truck", "Truck-trailer": "Truck with trailer", "Pick-up truck": "Pick-up", "Van": "Van", "Motorcycle": "Motorcycle", "Bus": "Bus", "School bus": "Bus", "Pedestrian": "Pedestrian"}
TRAIN = {"Freight Train": "Freight train", "Yard/switching": "Switching in a yard", "Light loco(s)": "Engines without cars", **{k: "Passenger train" for k in ("Passenger Train - Pulling", "Passenger Train - Pushing", "Commuter Train - Pulling", "Commuter Train - Pushing", "EMU", "DMU")}}
WARN = {"Gates": "Gates", "Standard FLS": "Flashing lights", "Cantilever FLS": "Flashing lights", "Crossbucks": "Crossbuck sign", "Stop signs": "Stop sign", "None": "No warning"}
ACT = {"Did not stop": "Did not stop", "Stopped on crossing": "Stopped on the crossing", "Went around the gate": "Went around the gate", "Stopped and then proceeded": "Stopped, then went", "Went thru the gate": "Went through the gate"}
HIT = {"Rail equipment struck highway user": "Train hit the road user", "Rail equipment struck by highway user": "Road user hit the train"}
SKY = {"Clear": "Clear", "Cloudy": "Cloudy", "Rain": "Rain", "Fog": "Fog", "Snow": "Snow or sleet", "Sleet": "Snow or sleet"}
PER = lambda y: pd.cut(y, [1974, 1984, 1994, 2004, 2014, 2026], labels=["1 1975 to 1984", "2 1985 to 1994", "3 1995 to 2004", "4 2005 to 2014", "5 2015 to 2026"]).astype(str)
SPEED = ["01 Under 10", "02 10 to 19", "03 20 to 29", "04 30 to 39", "05 40 to 49", "06 50 to 59", "07 60 to 69", "08 70 or more"]
name = lambda s: s.str.title().str.replace(" Of ", " of ").replace("", "Not given")
out = []


def add(part, d, cols):
    d = d.assign(Part=part)
    if "Year_no" in d and "Period" not in d:
        d["Period"] = PER(d.Year_no)
        cols = [*cols, "Period"]
    out.append(d.groupby(["Part", *cols], as_index=False, dropna=False)[SUMS].sum())


d = read("state")
d["Year_no"], d["Month_name"], d["State"] = d.year, d.month.map(lambda m: MON[int(m) - 1]), name(d.statename)
d["Ownership"] = d.publicprivate.map({"Public": "Public road", "Private": "Private road"}).fillna("Not given")
add("Main", d, ["Year_no", "Month_name", "State", "Ownership"])
recent = d[d.Year_no.between(2021, 2025)].groupby("State").Accidents_n.sum()
d = read("road")
d["Year_no"], d["Road_user"], d["Train_kind"] = d.year, d.highwayuser.map(USER).fillna("Other or not given"), d.equipmenttype.map(TRAIN).fillna("Work train or other")
add("Users", d, ["Year_no", "Road_user", "Train_kind"])
d = read("action")
d["Year_no"], d["Action"], d["Warning"] = d.year, d.highwayuseraction.map(ACT).fillna("Other or not given"), d.crossingwarningexpanded1.map(WARN).fillna("Other")
add("Action", d, ["Year_no", "Action", "Warning"])
d = read("warning")
light = {"Day": "1 Day", "Dawn": "2 Dawn or dusk", "Dusk": "2 Dawn or dusk", "Dark": "3 Dark"}
d["Warning"], d["Who_hit"], d["Light"] = d.crossingwarningexpanded1.map(WARN).fillna("Other"), d.equipmentstruck.map(HIT).fillna("Not given"), d.visibility.map(light).fillna("Not given")
add("Light", d, ["Warning", "Who_hit", "Light"])
d = read("speed")
v = pd.to_numeric(d.trainspeed, errors="coerce")
d["Train_speed"] = pd.cut(v, [-1, 9, 19, 29, 39, 49, 59, 69, 999], labels=SPEED).astype(object).fillna("Not given")
d["Road_user"], d["Who_hit"] = d.highwayuser.map(USER).fillna("Other or not given"), d.equipmentstruck.map(HIT).fillna("Not given")
add("Speed", d, ["Train_speed", "Road_user", "Who_hit"])
d = read("clock")
h = pd.to_numeric(d.hour, errors="coerce")
ok = h.between(1, 12) & d.ampm.isin(["AM", "PM"]) & d.w.ne("")
print("no hour", d[~ok].Accidents_n.sum())
d, h = d[ok].copy(), h[ok]
d["Hour_no"] = (h % 12 + d.ampm.eq("PM") * 12).astype(int)
d["Hour_text"], d["Weekday"] = d.Hour_no.map("{:02d}h".format), d.w.astype(float).astype(int).map(DAYS.__getitem__)
d["Week_part"] = d.Weekday.str[0].isin(["6", "7"]).map({True: "Weekend", False: "Monday to Friday"})
d["Light"] = d.visibility.map(light).fillna("Not given")
add("Clock", d, ["Hour_no", "Hour_text", "Weekday", "Week_part", "Light"])
d = read("weather")
d["Year_no"], d["Weather"], d["Month_name"] = d.year, d.weathercondition.map(SKY).fillna("Not given"), d.month.map(lambda m: MON[int(m) - 1])
add("Weather", d, ["Year_no", "Weather", "Month_name"])

p = pd.read_csv(RAW / "place.csv", keep_default_na=False, low_memory=False).drop_duplicates("crossingid")
p["Lat"], p["Lon"] = pd.to_numeric(p.latitude, errors="coerce"), pd.to_numeric(p.longitude, errors="coerce")
c = read("crossing").merge(p, left_on="gradecrossingid", right_on="crossingid", how="left")
known = c.Lat.between(24, 49.6) & c.Lon.between(-125, -66)
print("on the map", c[known].Accidents_n.sum(), "of", c.Accidents_n.sum(), "crossings", known.sum())
m = c[known].copy()
m["a"], m["o"] = (m.Lat / 0.5).round(), (m.Lon / 0.625).round()
m = m.groupby(["a", "o"], as_index=False)[SUMS].sum()
m["Lat"], m["Lon"], m["Part"] = m.a * 0.5, m.o * 0.625, "Map"
m["Cell"] = [f"cell {i}" for i in range(len(m))]
m["Cell_band"] = pd.cut(m.Accidents_n, [0, 9, 49, 199, 499, 1e6], labels=["1 Under 10", "2 10 to 49", "3 50 to 199", "4 200 to 499", "5 500 or more"]).astype(str)
print(m.Cell_band.value_counts().to_dict(), m.nlargest(5, "Accidents_n"))
out.append(m.drop(columns=["a", "o"]))
t = c[c.crossingid.notna()].nlargest(14, "Accidents_n").copy()
city = lambda s: s.str.title()
t["Crossing"], t["Part"], t["State"] = city(t.cityname) + " (" + t.gradecrossingid + ")", "Hot spot", name(t.statename)
t["Today"] = t.crossingclosed.map({"Yes": "Closed", "No": "In use"})
y = pd.read_csv(RAW / "crossing_year.csv", keep_default_na=False, low_memory=False)
t["Since_2015_n"] = t.gradecrossingid.map(y[y.year >= 2015].groupby("gradecrossingid").n.sum()).fillna(0).astype(int)
out.append(t[["Part", "Crossing", "State", "Today", "Since_2015_n", *SUMS]])
o = p[p.crossingclosed.eq("No") & p.crossingposition.eq("At Grade")]
g = name(o.statename).value_counts().rename_axis("State").reset_index(name="Open_crossings")
g["Accidents_5y"], g["Part"] = g.State.map(recent).fillna(0).astype(int), "Crossings"
print("open crossings", g.Open_crossings.sum(), g[~g.State.isin(recent.index)])
out.append(g)
t = pd.concat(out)
for k in ("Month_name", "State", "Ownership", "Road_user", "Train_kind", "Action", "Warning", "Who_hit", "Light", "Train_speed", "Hour_text", "Weekday", "Week_part", "Weather", "Period", "Cell", "Cell_band", "Crossing", "Today"):
    t[k] = t[k].fillna("(all)")
for k in ("Year_no", "Hour_no", "Open_crossings", "Accidents_5y", "Since_2015_n", *SUMS):
    t[k] = t[k].astype("Int64")
t.to_csv(CLEAN / "crossings.csv", index=False)
print(len(t), t.groupby("Part")[SUMS].sum())
g["r"] = g.Accidents_5y / g.Open_crossings / 5 * 1000
print(g[g.Open_crossings >= 500].sort_values("r", ascending=False).head(16))
