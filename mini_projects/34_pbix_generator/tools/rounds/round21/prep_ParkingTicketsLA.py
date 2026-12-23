"""Round 21: the clean table of the parking tickets of Los Angeles. python -I prep_ParkingTicketsLA.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "ParkingTicketsLA", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False)
DAYS = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
# the first pattern that fits gives the reason; the texts are those of the city
RULE = [("Street cleaning", r"STREET CLEAN|ST CLN"), ("Disabled places", r"DISABLED|HANDICAP|DP-|DP ID|SIDEWALK RAMP|CROSS HATCH|DP/RO"), ("Bus lanes and stops", r"\bBUS(ES)?\b"), ("Meters", r"METER|MTR"),
        ("Plates and registration", r"TABS|PLATE|\bREG\b|REGISTRATION|TAGS"), ("Permit parking", r"PREF|OVNIGHT|W/OUT PE"), ("Red zones and hydrants", r"RED ZONE|RED CURB|FIRE|SAFETY ZONE"),
        ("Loading and short stops", r"WHITE|YELLOW|GREEN|TAXI|PASSENGER ZONE|LOADING"), ("No stopping", r"NO STOP|STOP/STAND|GRIDLOCK"), ("Too long in one place", r"TIME LIMIT|72 ?HRS"),
        ("Blocking the way", r"DRIVEWAY|ALLEY|DOUBLE|SIDEWALK|CROSSWALK|PARKWAY|INTERSECTION|BIKE|18 IN|WRG SD|WRONG SIDE"), ("No parking", r"NO PARK|PROH")]
NAMES = {"NO PARK/STREET CLEAN": "Street cleaning", "METER EXP.": "Expired meter", "RED ZONE": "Red zone", "PREFERENTIAL PARKING": "No permit for the street", "DISPLAY OF TABS": "No registration sticker shown", "DISPLAY OF PLATES": "Licence plates not shown", "NO PARKING": "No parking sign", "PARKED OVER TIME LIMIT": "Over the time limit",
         "NO STOP/STANDING": "No stopping", "NO STOP/STAND": "No stopping", "STOP/STAND PROHIBIT": "No stopping", "WHITE ZONE": "White zone", "STANDNG IN ALLEY": "Standing in an alley", "BLOCKING DRIVEWAY": "Blocking a driveway", "DOUBLE PARKING": "Double parking", "NO STOPPING/ANTI-GRIDLOCK ZONE": "Rush hour lane", "FIRE HYDRANT": "Fire hydrant",
         "18 IN. CURB/2 WAY": "Too far from the kerb", "YELLOW ZONE": "Yellow zone", "EXCLUSIVE FOR BUSES": "Bus lane", "EXCEED 72HRS-ST": "Over 72 hours in the street", "PARKED ON SIDEWALK": "On the pavement", "OFF STR/OVERTIME/MTR": "Meter in a car park", "NO EVIDENCE OF REG": "No proof of registration", "OUTSIDE LINES/METER": "Outside the lines",
         "EXPIRED REGISTRATION": "Expired registration", "DISABLED PARKING/NO DP ID": "Disabled place without a permit", "COMM VEH OVER TIME LIMIT": "Truck over the time limit", "PARKED IN BUS ZONE": "Bus stop", "PK IN BUS ZONE": "Bus stop", "ELECTRIC CHARGING STATION SPACES": "Charging place for electric cars"}
# short codes of the makes, read by hand
MAKE = {"TOYT": "Toyota", "TOYO": "Toyota", "HOND": "Honda", "FORD": "Ford", "NISS": "Nissan", "CHEV": "Chevrolet", "BMW": "BMW", "MERZ": "Mercedes-Benz", "TSMR": "Tesla", "TESL": "Tesla", "KIA": "Kia", "HYUN": "Hyundai", "LEXS": "Lexus", "LEXU": "Lexus", "DODG": "Dodge", "JEEP": "Jeep", "VOLK": "Volkswagen", "MAZD": "Mazda", "AUDI": "Audi", "SUBA": "Subaru"}
PAINT = {"WT": "White", "WH": "White", "BK": "Black", "GY": "Grey", "GR": "Not clear", "SL": "Silver", "SI": "Silver", "BL": "Blue", "RD": "Red", "RE": "Red", "GN": "Green", "BN": "Brown", "BR": "Brown", "MR": "Maroon", "GO": "Gold", "BG": "Beige", "TN": "Tan", "TA": "Tan", "OR": "Orange", "YE": "Yellow", "PR": "Purple"}


def reason(v):
    if not v or v == "NO VIOLATION CODE":
        return "Not stated"
    return next((k for k, p in RULE if re.search(p, v)), "Another reason")


rmap = {}
R = lambda s: s.map(lambda v: rmap.setdefault(v, reason(v)))
d = read("day")
d["issue_date"], d["fines"] = pd.to_datetime(d.issue_date), pd.to_numeric(d.fines).fillna(0)
d["Reason"] = R(d.violation_description)
g = d.groupby(["issue_date", "Reason"], as_index=False)[["n", "fines"]].sum()
day = pd.DataFrame({"Part": "Day", "Date": g.issue_date.dt.strftime("%Y-%m-%d"), "Year_no": g.issue_date.dt.year, "Month_name": g.issue_date.dt.month.map(lambda m: MON[m - 1]), "Weekday": g.issue_date.dt.dayofweek.map(DAYS.__getitem__), "Reason": g.Reason, "Tickets_n": g.n, "Fines_usd": g.fines.round(0).astype(int)})
t = read("time")
t["Reason"], t["wd"], t["issue_time"] = R(t.violation_description), (t.w.astype(int) + 6) % 7, pd.to_numeric(t.issue_time)
t["h"] = t.issue_time // 100
cnt = pd.Series(pd.date_range("2022-01-01", "2026-11-30").dayofweek).value_counts()
g = t.groupby(["wd", "h", "Reason"], as_index=False).n.sum()
clock = pd.DataFrame({"Part": "Clock", "Weekday": g.wd.map(DAYS.__getitem__), "Hour_no": g.h, "Reason": g.Reason, "Tickets_n": g.n, "Tickets_avg": (g.n / g.wd.map(cnt)).round(4)})
q = t[(t.Reason == "Street cleaning") & t.issue_time.between(730, 1429)]
g = q.groupby(q.issue_time // 10 * 10).n.sum()
slot = pd.DataFrame({"Part": "Ten minutes", "Slot": [f"{int(i) // 100:02d}:{int(i) % 100:02d}" for i in g.index], "Reason": "Street cleaning", "Tickets_n": g.values})
f = read("fine")
f["fine_amount"], f["Reason"] = pd.to_numeric(f.fine_amount, errors="coerce").fillna(0), R(f.violation_description)
f["Offence"] = f.violation_description.map(NAMES)
g = f[f.Offence.notna()]
w = g[(g.y >= 2025) & g.fine_amount.gt(0)].groupby(["Offence", "fine_amount"]).n.sum().reset_index().sort_values("n").groupby("Offence").tail(1).set_index("Offence").fine_amount
g = g.assign(z=g.fine_amount * g.n).groupby(["Offence", "Reason", "y"], as_index=False)[["n", "z"]].sum()
price = pd.DataFrame({"Part": "Offence", "Offence": g.Offence, "Reason": g.Reason, "Year_no": g.y, "Tickets_n": g.n, "Fines_usd": g.z.round(0).astype(int), "Price_usd": g.Offence.map(w)})
m = read("make")
m["Make"], m["Colour"] = m.make.map(MAKE).fillna("Another make or not stated"), m.color.map(PAINT).fillna("Not clear")
car = m.groupby(["Make", "y"], as_index=False).n.sum()
car = pd.DataFrame({"Part": "Make", "Make": car.Make, "Year_no": car.y, "Tickets_n": car.n})
paint = m.groupby("Colour", as_index=False).n.sum()
paint = pd.DataFrame({"Part": "Paint", "Colour": paint.Colour, "Tickets_n": paint.n})
mr = read("makereason")
mr["Make"], mr["Reason"] = mr.make.map(MAKE).fillna("Another make or not stated"), R(mr.violation_description)
mr = mr.groupby(["Make", "Reason"], as_index=False).n.sum().rename(columns={"n": "Tickets_n"}).assign(Part="Make and reason")
p = read("place")
p["Reason"] = R(p.violation_description)
C = .007
p["i"], p["j"] = (p.lat / C).round().astype(int), (p.lon / (C * 1.2)).round().astype(int)
g = p.groupby(["i", "j", "Reason"], as_index=False).n.sum()
tot = g.groupby(["i", "j"]).n.sum()
best = g[~g.Reason.isin(["Not stated", "Another reason"])].sort_values("n").groupby(["i", "j"]).tail(1).set_index(["i", "j"])
best["all"] = tot
best = best[best["all"] >= 30].reset_index()
MAPR = {"Street cleaning": "Cleaning", "Meters": "Meters", "Red zones and hydrants": "Red zones", "Permit parking": "Permits", "Plates and registration": "Plates", "No parking": "No parking or stopping", "No stopping": "No parking or stopping", "Blocking the way": "Blocking", "Bus lanes and stops": "Buses"}
place = pd.DataFrame({"Part": "Place", "Lat": (best.i * C).round(4), "Lon": (best.j * C * 1.2).round(4), "Top_reason": best.Reason.map(MAPR).fillna("Other"), "Tickets_n": best["all"], "Cell": [f"cell {i}" for i in range(len(best))]})
o = pd.concat([day, clock, slot, price, car, paint, mr, place], ignore_index=True)
o["Date"] = o.Date.fillna("")
for c in ("Year_no", "Hour_no", "Tickets_n", "Fines_usd", "Price_usd"):
    o[c] = o[c].astype("Int64")
o["Hour_text"] = o.Hour_no.map(lambda v: f"{int(v):02d}h" if pd.notna(v) else "(all)")
for c in ("Month_name", "Weekday", "Reason", "Slot", "Offence", "Make", "Colour", "Top_reason", "Cell"):
    o[c] = o[c].fillna("(all)")
o.to_csv(CLEAN / "tickets.csv", index=False)
pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 200)
print(len(o), o.Part.value_counts().to_dict())
print(day.groupby("Reason")[["Tickets_n", "Fines_usd"]].sum().sort_values("Tickets_n", ascending=False), day.Tickets_n.sum(), day.Fines_usd.sum())
print(d[d.Reason == "Another reason"].groupby("violation_description").n.sum().nlargest(25).to_dict())
print({k: [v for v, r in rmap.items() if r == k][:9] for k in ("No parking", "Blocking the way", "Bus lanes and stops", "Loading and short stops", "Disabled places")})
print(day.pivot_table(index="Reason", columns="Year_no", values="Tickets_n", aggfunc="sum"))
print(place.Top_reason.value_counts(), len(place), place.Tickets_n.sum(), place.nlargest(5, "Tickets_n"))
print(slot[["Slot", "Tickets_n"]].T.to_string())
print(price.groupby(["Offence", "Reason"]).agg(n=("Tickets_n", "sum"), z=("Fines_usd", "sum"), p=("Price_usd", "max")).sort_values("z", ascending=False))
print(price[price.Offence.isin(["Bus lane", "No proof of registration", "Expired registration", "No registration sticker shown", "Rush hour lane", "Charging place for electric cars"])].pivot(index="Offence", columns="Year_no", values="Tickets_n"))
print(car.pivot(index="Make", columns="Year_no", values="Tickets_n"))
print(paint.sort_values("Tickets_n"))
x = mr.pivot(index="Make", columns="Reason", values="Tickets_n"); print((x.div(x.sum(axis=1), axis=0) * 100).round(1).to_string())
s = day[day.Date == "2020-10-15"]; print(s[["Reason", "Tickets_n"]])
