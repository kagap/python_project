"""Round 20: the clean table of the NYC Ferry. python -I prep_FerriesNYC.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "FerriesNYC", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False)
ROUTE = {"ER": "East River", "AS": "Astoria", "SB": "South Brooklyn", "RW": "Rockaway", "SV": "Soundview", "RS": "Rockaway-Soundview", "SG": "St. George", "LE": "Lower East Side", "GI": "Governors Island", "RR": "Rockaway Reserve"}
# (name, borough, longitude, latitude): the positions of the piers were put in by hand and are approximate
STOP = {"Astoria": ("Astoria", "Queens", -73.935, 40.772), "Atlantic Ave/BBP Pier 6": ("Atlantic Avenue", "Brooklyn", -74.002, 40.692), "Battery Park City/Vesey St.": ("Battery Park City", "Manhattan", -74.017, 40.715), "Bay Ridge": ("Bay Ridge", "Brooklyn", -74.035, 40.639),
        "Brooklyn Navy Yard": ("Brooklyn Navy Yard", "Brooklyn", -73.973, 40.706), "Corlears Hook": ("Corlears Hook", "Manhattan", -73.975, 40.712), "Dumbo": ("Dumbo", "Brooklyn", -73.995, 40.703), "East 34th Street": ("East 34th Street", "Manhattan", -73.971, 40.744), "East 90th St": ("East 90th Street", "Manhattan", -73.942, 40.781),
        "Ferry Point Park": ("Ferry Point Park", "Bronx", -73.835, 40.808), "Governors Island": ("Governors Island", "Manhattan", -74.013, 40.689), "Greenpoint": ("Greenpoint", "Brooklyn", -73.961, 40.731), "Hunters Point South": ("Hunters Point South", "Queens", -73.961, 40.742), "Long Island City": ("Long Island City", "Queens", -73.956, 40.750),
        "Midtown West": ("Midtown West", "Manhattan", -74.003, 40.760), "North Williamsburg": ("North Williamsburg", "Brooklyn", -73.965, 40.721), "Red Hook/Atlantic Basin": ("Red Hook", "Brooklyn", -74.013, 40.681), "Rockaway": ("Rockaway", "Queens", -73.826, 40.589), "Roosevelt Island": ("Roosevelt Island", "Manhattan", -73.946, 40.764),
        "Soundview": ("Soundview", "Bronx", -73.857, 40.805), "South Williamsburg": ("South Williamsburg", "Brooklyn", -73.971, 40.710), "St. George": ("St. George", "Staten Island", -74.071, 40.646), "Stuyvesant Cove": ("Stuyvesant Cove", "Manhattan", -73.973, 40.732), "Sunset Park/BAT": ("Sunset Park", "Brooklyn", -74.026, 40.647), "Wall St/Pier 11": ("Wall Street", "Manhattan", -74.006, 40.703)}
STOP |= {"DUMBO": STOP["Dumbo"], "Dumbo/BBP Pier 1": STOP["Dumbo"], "Dumbo/Fulton Ferry": STOP["Dumbo"], "Gov. Island/Yankee Pier": STOP["Governors Island"], "Midtown West 39th St-Pier 79": STOP["Midtown West"], "Midtown West/W 39th St-Pier 79": STOP["Midtown West"], "(blank)": ("Not given", "Not given", None, None)}
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
DAYS = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")
SEASON = {**dict.fromkeys((12, 1, 2), "Winter"), **dict.fromkeys((3, 4, 5), "Spring"), **dict.fromkeys((6, 7, 8), "Summer"), **dict.fromkeys((9, 10, 11), "Autumn")}

d = read("day")
d["date"] = pd.to_datetime(d.date)
d = d.groupby(["date", "route"], as_index=False).boardings.sum()
day = pd.DataFrame({"Part": "Day", "Date": d.date.dt.strftime("%Y-%m-%d"), "Route": d.route.map(ROUTE), "Boardings_n": d.boardings, "Year_no": d.date.dt.year, "Month_name": d.date.dt.month.map(lambda m: MON[m - 1]), "Weekday": d.date.dt.dayofweek.map(DAYS.__getitem__), "Season": d.date.dt.month.map(SEASON)})
day["Week_part"] = day.Weekday.str[0].astype(int).gt(5).map({True: "Weekend", False: "Monday to Friday"})
dates = pd.DataFrame({"d": d.date.unique()})
dates = dates[dates.d.dt.year >= 2022]
n = dates.d.dt.dayofweek.value_counts()                         # days with service since 2022, by weekday
h = read("hour")
h = h[h.y.astype(int) >= 2022]
h["Hour_no"] = h.hour.replace("", None).astype(float)
print("hour missing", h[h.Hour_no.isna()].boardings.sum())
h = h[h.Hour_no.notna() & h.boardings.gt(0)]
h["wd"] = (h.w.astype(int) + 6) % 7
rh = h.groupby(["route", "Hour_no", "wd"], as_index=False).boardings.sum()
rhythm = pd.DataFrame({"Part": "Rhythm", "Route": rh.route.map(ROUTE), "Hour_no": rh.Hour_no.astype(int), "Weekday": rh.wd.map(DAYS.__getitem__), "Boardings_avg": (rh.boardings / rh.wd.map(n)).round(4)})
rhythm["Week_part"] = rhythm.Weekday.str[0].astype(int).gt(5).map({True: "Weekend", False: "Monday to Friday"})
place = lambda s, i: s.map(lambda v: STOP[v][i])
s = read("stop").groupby(["route", "stop", "y"], as_index=False).boardings.sum()
stop = pd.DataFrame({"Part": "Landing", "Route": s.route.map(ROUTE), "Landing": place(s.stop, 0), "Borough": place(s.stop, 1), "Lon": place(s.stop, 2), "Lat": place(s.stop, 3), "Year_no": s.y, "Boardings_n": s.boardings})
stop = stop.groupby(["Part", "Route", "Landing", "Borough", "Lon", "Lat", "Year_no"], dropna=False, as_index=False).Boardings_n.sum()
x = read("stophour")
x = x[x.y.astype(int).ge(2022) & x.hour.astype(str).ne("")]
x = x[x.boardings.gt(0)]
when = pd.DataFrame({"Part": "Landing hours", "Landing": place(x.stop, 0), "Borough": place(x.stop, 1), "Hour_no": x.hour.astype(float).astype(int), "Schedule": x.typeday, "Boardings_n": x.boardings}).groupby(["Part", "Landing", "Borough", "Hour_no", "Schedule"], as_index=False).Boardings_n.sum()
t = pd.concat([day, rhythm, stop, when])
NAMED = ["Wall Street", "East 34th Street", "North Williamsburg", "Rockaway", "St. George", "Soundview", "Ferry Point Park", "Bay Ridge", "Red Hook", "Astoria", "Midtown West"]          # the names that fit on the map
t["Pier"] = t.Landing.map({n: n if n in NAMED else "\u00a0" * (i + 1) for i, n in enumerate(sorted({v[0] for v in STOP.values()}))}).fillna("(all)")
t["Hour_text"] = t.Hour_no.map(lambda v: f"{int(v):02d}" if v == v else "(all)")
for c in ("Date",):
    t[c] = t[c].fillna("")
for c in ("Route", "Landing", "Borough", "Month_name", "Weekday", "Season", "Week_part", "Schedule"):
    t[c] = t[c].fillna("(all)")
for c in ("Year_no", "Hour_no", "Boardings_n"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "ferries.csv", index=False)
print(len(t), t.groupby("Part")[["Boardings_n", "Boardings_avg"]].sum(), n.to_dict(), t.isna().sum().to_dict())
