"""Round 19: the New York subway in November 2026. python -I prep_subway.py RAW OUT"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
WD = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
TRUNK = {"Red 1 2 3": "123", "Green 4 5 6": "456", "Purple 7": "7", "Blue A C E": "ACE", "Orange B D F M": "BDFM", "Lime G": "G", "Brown J Z": "JZ", "Grey L": "L", "Yellow N Q R W": "NQRW", "Shuttle S": "S"}
d = pd.read_csv(RAW / "subway/subway.csv")
assert d.time.nunique() == 720
d = d[~d.station.str.startswith("RI Tramway")]          # the cable car to Roosevelt Island is in the same file
s = d.drop_duplicates("id").set_index("id")
lines = s.station.str.extract(r"\(([^()]*)\)$")[0]


def trunk(q):
    if q == "SIR":
        return "Staten Island Railway"
    t = {next((k for k, v in TRUNK.items() if x in v), x) for x in q.split(",")}
    return t.pop() if len(t) == 1 else "Several colours"


line, name = lines.map(trunk), s.station.str.replace(",", " ")
t = pd.to_datetime(d.time)
d["Date"], d["wd"], d["Hour"] = t.dt.normalize(), t.dt.dayofweek, t.dt.hour
days = d.groupby("wd").Date.nunique()
kind = np.where(d.wd > 4, "Weekend", "Working day")
d["Day_kind"] = np.where(d.Date == pd.Timestamp("2026-11-26"), "Thanksgiving", kind)
a = d.groupby(["id", "wd", "Hour"]).riders.sum().reset_index()
a["Riders_avg"] = (a.riders / a.wd.map(days)).round(3)
a["Part"] = "Rhythm"
b = d.groupby(["id", "Date", "wd", "Day_kind"]).riders.sum().reset_index().assign(Part="Day")
f = d.groupby(["borough", "fare", "Hour"]).riders.sum().reset_index().assign(Part="Fare")
x = pd.concat([a, b, f], ignore_index=True)
x["Station"], x["Line_colour"], x["Services"] = x.id.map(name).fillna("All stations"), x.id.map(line).fillna("All lines"), x.id.map(lines).str.replace(",", " ").fillna("All")
x["Borough"] = x.id.map(s.borough).fillna(x.borough)
x["Lat"], x["Lon"] = x.id.map(s.lat).round(5), x.id.map(s.lon).round(5)
x["Weekday"] = x.wd.map(lambda i: f"{int(i) + 1} {WD[int(i)]}" if i == i else "All days")
x["Week_part"] = np.where(x.wd.isna(), "All days", np.where(x.wd > 4, "Weekend", "Monday to Friday"))
x["Day_kind"] = x.Day_kind.fillna("All days")
x["Fare"] = x.fare.fillna("All fares").str.replace("OMNY - ", "", regex=False)
x["Fare"] = np.where(x.Fare.str.startswith("Metrocard"), "MetroCard, any", x.Fare)
x["Hour_text"] = x.Hour.map(lambda h: f"{int(h):02d}:00" if h == h else "All day")
x["Day_of_month"] = x.Date.dt.day.astype("Int64")
x["Hour"] = x.Hour.astype("Int64")
x["Station_no"] = x.id
n = x[x.Part == "Day"].groupby("Station").riders.sum() / 30
x["Busy_band"] = x.Station.map(pd.cut(n, [-1, 1000, 3000, 8000, 20000, 9e9], labels=["1 Under 1,000 a day", "2 1,000 to 3,000", "3 3,000 to 8,000", "4 8,000 to 20,000", "5 Over 20,000"]).astype(str)).fillna("All stations")
x = x.rename(columns={"riders": "Riders_sum"})[["Part", "Date", "Day_of_month", "Weekday", "Week_part", "Day_kind", "Hour", "Hour_text", "Station", "Station_no", "Services", "Line_colour", "Borough", "Busy_band", "Fare", "Riders_sum", "Riders_avg", "Lat", "Lon"]]
x.to_csv(OUT / "subway.csv", index=False, encoding="utf-8", lineterminator="\n", date_format="%Y-%m-%d")
q = x[x.Part == "Day"]
print(x.shape, x.groupby("Part").Riders_sum.sum().to_dict(), q.Station.nunique(), q.groupby("Station_no").Line_colour.first().value_counts().to_dict())
print(q.groupby("Line_colour").Riders_sum.sum().to_dict(), n.nlargest(5).round().to_dict(), n.nsmallest(5).round().to_dict(), q.groupby("Borough").Riders_sum.sum().to_dict())
h = x[x.Part == "Rhythm"].groupby(["Week_part", "Hour"]).Riders_avg.sum()
print((h["Monday to Friday"] / 5).round().to_dict(), (h["Weekend"] / 2).round().to_dict())
