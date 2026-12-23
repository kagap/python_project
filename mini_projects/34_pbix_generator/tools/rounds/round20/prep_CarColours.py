"""Round 20: the clean table of the traffic violations by car colour. python -I prep_CarColours.py RAW_DIR CLEAN_DIR. Cars and light trucks only."""
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "CarColours", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False)
COLOUR = {"BLACK": "Black", "SILVER": "Silver", "WHITE": "White", "GRAY": "Gray", "RED": "Red", "MAROON": "Red", "BLUE": "Blue", "BLUE, DARK": "Blue", "BLUE, LIGHT": "Blue", "GREEN": "Green", "GREEN, DK": "Green", "GREEN, LGT": "Green",
          "GOLD": "Gold", "BRONZE": "Gold", "COPPER": "Gold", "TAN": "Beige", "BEIGE": "Beige", "CREAM": "Beige", "BROWN": "Brown", "ORANGE": "Orange", "YELLOW": "Yellow", "PURPLE": "Purple", "PINK": "Pink"}
# the officers type the make by hand: the start of the word decides
MAKE = [("Toyota", "TOY|TOT|TYO|TOU"), ("Honda", "HON|HND|HOD|HOM|HIN[DA]"), ("Ford", "FOR|FRD"), ("Nissan", "NIS|NSS|DATS"), ("Chevrolet", "CHE|CHV"), ("Mercedes-Benz", "MERZ|MERCED|MERC B|MERCB|MBZ|MB$|BENZ|MERS|MECED|MERCD|MERE|MERC$|MER$"), ("BMW", "BMW|BWM"), ("Jeep", "JEE|JEP"),
        ("Dodge and Ram", "DOD|DOG|RAM"), ("Hyundai", "HY|HUN|HUY"), ("Acura", "ACU|ACC|ACR|AUC"), ("Kia", "KIA"), ("Lexus", "LEX|LEZ"), ("Mazda", "MAZ|MAD"), ("GMC", "GMC|GENERAL"), ("Audi", "AUD"), ("Subaru", "SUB"), ("Volkswagen", "VOLK|VOLS|VW|VOKS|VLK|VOLD"), ("Chrysler", "CHR|CRY|CHY"),
        ("Volvo", "VOLV"), ("Mitsubishi", "MIT"), ("Infiniti", "INF"), ("Buick", "BUI"), ("Cadillac", "CAD"), ("Lincoln", "LIN"), ("Tesla", "TES|TSMR"), ("Pontiac", "PON"), ("Saturn", "SAT|STRN"), ("Mercury", "MERCU"), ("Mini", "MIN|MNN"), ("Land Rover", "LAND|LNDR|RANG|ROV"), ("Porsche", "POR"), ("Jaguar", "JAG")]
MAKE = [(n, re.compile(f"^(?:{p})")) for n, p in MAKE]
RULES = [("Speed", r"^21-80[1-4]"), ("Traffic lights and signs", r"^21-(20\d|70\d)"), ("Tinted windows", r"^22-406\(i"), ("Seat belts and child seats", r"^22-412"), ("Phone in hand", r"^21-1124"), ("Alcohol and drugs", r"^21-902"),
         ("Registration and plates", r"^13-"), ("Licence and insurance", r"^1[67]-"), ("Lights and equipment", r"^(\d+\*|22-|23-104|11-393)"), ("Other mistakes in driving", r"^21-")]
DAYS = ["7 Sunday", "1 Monday", "2 Tuesday", "3 Wednesday", "4 Thursday", "5 Friday", "6 Saturday"]


def make(t):
    t = t.strip().upper()
    if t.startswith("MERCU"):
        return "Mercury"
    return next((n for n, p in MAKE if p.match(t)), "Another or not given")


def add(part, d, keys, **num):
    d["Colour"] = d.color.map(COLOUR).fillna("Not given")
    g = d.groupby(["Colour"] + keys, as_index=False).agg(**{k: (v, "sum") for k, v in num.items()})
    g["Part"] = part
    return g


m = read("make")
m["Make"], m["Year_of_stop"] = m.make.map(make), m.y
print("make not recognised", round(m[m.Make.str.startswith("Another")].stops.sum() / m.stops.sum(), 4), m[m.Make.str.startswith("Another")].groupby("make").stops.sum().nlargest(25).to_dict())
t = read("time")
t["Hour"], t["Weekday"] = t.h.astype(int), t.w.astype(int).map(DAYS.__getitem__)
k = read("type")
k["Kind"], k["Year_of_stop"] = k.violation_type.map({"Citation": "Citation", "Warning": "Warning", "ESERO": "Repair order", "SERO": "Repair order"}), k.y
a = read("age")
a["Model_year"] = pd.to_numeric(a.year, errors="coerce")
print("model year outside 1990 to 2026", 1 - a[a.Model_year.between(1990, 2026)].stops.sum() / a.stops.sum())
a = a[a.Model_year.between(1990, 2026)]
c = read("charge")
c["Reason"] = c.charge.map(lambda s: next((n for n, p in RULES if re.match(p, s)), "Something else"))
d = pd.concat([add("Make", m, ["Make", "Year_of_stop"], Stops_n="stops", Violations_n="violations"), add("Time", t, ["Hour", "Weekday"], Stops_n="stops", Violations_n="violations"), add("Kind", k, ["Kind", "Year_of_stop"], Violations_n="violations"),
               add("Age", a, ["Model_year"], Stops_n="stops"), add("Reason", c, ["Reason"], Violations_n="violations")])
for x in ("Make", "Weekday", "Kind", "Reason"):
    d[x] = d[x].fillna("(all)")
for x in ("Year_of_stop", "Hour", "Model_year"):
    d[x] = d[x].astype("Int64")
for x in ("Stops_n", "Violations_n"):
    d[x] = d[x].fillna(0).astype(int)
d.to_csv(CLEAN / "carcolours.csv", index=False)
print(len(d), d.groupby("Part")[["Stops_n", "Violations_n"]].sum())
