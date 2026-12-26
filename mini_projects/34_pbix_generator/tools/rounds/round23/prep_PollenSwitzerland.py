"""Round 23: the clean table of the Swiss pollen stations. python -I prep_PollenSwitzerland.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "PollenSwitzerland", Path(sys.argv[2])
SP = {"kacory": ("Hazel", "Corylus"), "kaalnu": ("Alder", "Alnus"), "kafrax": ("Ash", "Fraxinus"), "kabetu": ("Birch", "Betula"), "kafagu": ("Beech", "Fagus"), "kaquer": ("Oak", "Quercus"), "khpoac": ("Grasses", "Poaceae")}
s = pd.read_csv(RAW / "ogd-pollen_meta_stations.csv", sep=";", encoding="latin1").set_index("station_abbr")
NAME = {**s.station_name.to_dict(), "PDS": "Davos", "PLO": "Locarno", "PBU": "Buchs", "PGE": "Geneva", "PLZ": "Lucerne"}
ALT = s.station_height_masl.round().astype(int).to_dict()
MANUAL = "Counted by hand, until 2022"


def load(pattern, tail):
    d = pd.concat([pd.read_csv(f, sep=";") for f in sorted(RAW.glob(pattern))])
    d["t"] = pd.to_datetime(d.reference_timestamp, format="%d.%m.%Y %H:%M")
    d = d[d.station_abbr.isin(NAME)].melt(["station_abbr", "t"], [k + tail for k in SP], "p", "Grains").dropna(subset="Grains")
    d["Plant"], d["Latin"] = d.p.str[:6].map(lambda k: SP[k][0]), d.p.str[:6].map(lambda k: SP[k][1])
    d["Station"], d["Altitude_m"], d["Year_no"] = d.station_abbr.map(NAME), d.station_abbr.map(ALT), d.t.dt.year
    d["Method"] = d.Year_no.le(2022).map({True: MANUAL, False: "Counted by a machine, since 2023"})
    return d


day, year = load("*_d_*.csv", "d0"), load("*_y.csv", "y0")
twenty = day[day.Year_no.between(2003, 2022) & day.station_abbr.ne("PPY")]          # 13 stations with the whole twenty years
c = twenty.assign(Day_no=twenty.t.dt.dayofyear).groupby(["Plant", "Latin", "Day_no"]).Grains.mean()
c = c.groupby(level=[0, 1]).transform(lambda v: v.rolling(7, center=True, min_periods=4).mean()).round(2).reset_index()
c = c[c.Day_no <= 280].assign(Part="Calendar")
ten = twenty[twenty.t.dt.month.between(4, 9)]
part = ((ten.t.dt.day - 1) // 10).clip(upper=2)
MON = {4: " Apr", 5: " May", 6: " Jun", 7: " Jul", 8: " Aug", 9: " Sep"}
ten = ten.assign(Ten_days=[f"{m}{MON[m] if p == 0 else 'abc'[p]}" for m, p in zip(ten.t.dt.month, part)])
a = ten.groupby(["Plant", "Latin", "Station", "Altitude_m", "Ten_days"], as_index=False).Grains.agg(["mean", "size"]).rename(columns={"mean": "Grains"}).drop(columns="size")
a["Grains"] = a.Grains.round(3)
a["Part"] = "Ten days"
top = day.sort_values("Grains", ascending=False).groupby("Plant").head(100).assign(Part="Record")
top["Day_text"] = top.t.dt.day.astype(str) + top.t.dt.strftime(" %B %Y")
year["Part"] = "Year"
t = pd.concat([year, c, a, top])
t["Place"] = [f"{int(h):04d} m {s}" if h == h else "(all)" for h, s in zip(t.Altitude_m, t.Station)]
t["Place"] = t.Place.str.replace("^0", "\u2007", regex=True)
t = t[["Part", "Plant", "Latin", "Station", "Altitude_m", "Year_no", "Day_no", "Ten_days", "Day_text", "Method", "Grains", "Place"]]
for k in ("Station", "Ten_days", "Day_text", "Method", "Place"):
    t[k] = t[k].fillna("(all)")
for k in ("Altitude_m", "Year_no", "Day_no"):
    t[k] = t[k].astype("Int64")
t.to_csv(CLEAN / "pollen.csv", index=False)
print(len(t), t.Part.value_counts().to_dict())
print(c.loc[c.groupby("Plant").Grains.idxmax()][["Plant", "Day_no", "Grains"]])
print(year[year.Plant.eq("Beech")].groupby("Year_no").Grains.agg(["mean", "median", "size"]).tail(10))
print(year[year.Plant.eq("Birch") & year.Year_no.between(2003, 2022) & year.station_abbr.ne("PPY")].groupby("Station").Grains.agg(["mean", "size"]).sort_values("mean"))
b = year[year.Plant.eq("Beech") & year.Year_no.isin([2020, 2021])].pivot(index="Station", columns="Year_no", values="Grains")
print(b)
