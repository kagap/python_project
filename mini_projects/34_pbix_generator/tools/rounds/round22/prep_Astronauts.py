"""Round 22: the clean table of the space travellers. python -I prep_Astronauts.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "Astronauts", Path(sys.argv[2])
AS_OF = pd.Timestamp("2026-12-08 17:33")


def read(n):
    rows = (RAW / f"{n}.tsv").read_text(encoding="utf-8").splitlines()
    return pd.DataFrame([[c.strip() for c in r.split("\t")] for r in rows[1:] if not r.startswith("#")], columns=rows[0].lstrip("#").split("\t"))


def days(s):
    p = [float(x or 0) for x in s.strip(" *?").split(":")] + [0, 0, 0]
    return p[0] + p[1] / 24 + p[2] / 1440 + p[3] / 86400


def hours(s):
    a, b = s.strip(" ?").split(":")
    return int(a) + int(b) / 60


when = lambda s: pd.to_datetime(re.sub(r"\s+", " ", s.strip(" ?"))[:11].strip(), format="%Y %b %d")
clock = lambda s: when(s) + pd.Timedelta(hours=int((re.findall(r" (\d\d)\d\d", s) or [0])[0]), minutes=int((re.findall(r" \d\d(\d\d)", s) or [0])[0]))


def nice(s):
    """Family, First *Used Second (Birth) 'Nick', Jr -> Used Family"""
    s = re.sub(r"\s*\([^)]*\)|\s*'[^' ]+'", "", s)
    if "," not in s:
        return s
    fam, rest = [x.strip() for x in s.split(",")[:2]]
    used = re.findall(r"\*(\S+)", rest)
    return f"{used[0] if used else rest.split()[0]} {fam}"


LAND = {"US": "United States", "RU": "Russia / USSR", "CN": "China", "CA": "Canada", "J": "Japan", "D": "Germany", "UK": "United Kingdom", "F": "France", "I": "Italy", "UA": "Ukraine", "KZ": "Kazakhstan", "AU": "Australia", "TR": "Turkey", "SA": "Saudi Arabia", "NL": "Netherlands", "IN": "India",
        "E": "Spain", "UAE": "United Arab Emirates", "S": "Sweden", "PL": "Poland", "PK": "Pakistan", "MX": "Mexico", "IL": "Israel", "HU": "Hungary", "CH": "Switzerland", "BY": "Belarus", "BR": "Brazil", "BG": "Bulgaria", "B": "Belgium", "AT": "Austria", "AG": "Antigua and Barbuda", "ZA": "South Africa", "VN": "Vietnam",
        "SY": "Syria", "SK": "Slovakia", "RO": "Romania", "PT": "Portugal", "PAR": "Panama", "NZ": "New Zealand", "NG": "Nigeria", "N": "Norway", "MY": "Malaysia", "MT": "Malta", "MN": "Mongolia", "KR": "South Korea", "KN": "Saint Kitts and Nevis", "EG": "Egypt", "DK": "Denmark", "DD": "East Germany", "CY": "Cyprus", "CU": "Cuba",
        "CSSR": "Czechoslovakia", "AF": "Afghanistan", "US?": "Not certain"}
a, m, r, e = map(read, ("astro", "missions", "rides", "evas"))
a = a[a.No.str.startswith("AS")].set_index("No")
m = m[m.HSFID.str.match("H0")].set_index("HSFID")
r = r[r.HSFID.str.match("H0")].reset_index(drop=True)
print("people", len(a), "missions", len(m), "seats", len(r), "codes not named", set(a.Citizen) - set(LAND))
SHIP = {"Vostok": "1 Vostok, Voskhod", "Voskhod": "1 Vostok, Voskhod", "Mercury": "2 Mercury, Gemini", "Gemini": "2 Mercury, Gemini", "X-15": "3 X-15", "Apollo": "4 Apollo, Artemis", "Artemis": "4 Apollo, Artemis", "Soyuz": "5 Soyuz", "Soyuz/MirCorp": "5 Soyuz", "STS": "6 Shuttle",
        "SZ": "7 Shenzhou", "Dragon": "8 Dragon, Starliner", "Starliner": "8 Dragon, Starliner", "SS1": "9 Short hops", "VG": "9 Short hops", "NS": "9 Short hops"}
r["Ship"] = r.HSFID.map(m.Project).map(SHIP)
print("ship missing", m.loc[r[r.Ship.isna()].HSFID.unique()].Project.unique(), m.OrbID.str[:2].value_counts().to_dict())
r["start"] = r.LDate.map(clock)
r["d"] = r.Duration.map(days)
r["Year_no"] = r.start.dt.year
dec = lambda y: f"{int(y) // 10 * 10}s"
r["Decade"] = r.Year_no.map(dec)
WORK = {"M": "Military", "C": "Government civilian", "PG": "Private guest or worker", "PB": "Private guest or worker", "PS": "Crew of a company", "PT": "Tourist"}
r["Job"] = r.Categ.map(WORK)
# names stay only for people who work in space or reached an orbit; passengers of short hops are not named
orbit = set(r[r.HSFID.map(m.OrbID).str.startswith("ORB")].ID)
work = orbit | set(r[r.Program.isin(["X15", "NASA", "SS1"])].ID)
a["Person"] = [nice(x) if i in work else "Suborbital passenger or crew" for i, x in zip(a.index, a.Name)]
print("named", len(work), "same name twice", a[a.index.isin(work)].Person[a[a.index.isin(work)].Person.duplicated(keep=False)].to_dict())
two = a.index.isin(work) & a.Person.duplicated(keep=False)
a.loc[two, "Person"] = [f"{nice(x).split()[0]} {x.split(',')[1].split()[1][0]}. {x.split(',')[0]}" for x in a.Name[two]]          # the two Gregory Johnsons
a["Country"] = a.Citizen.map(LAND)
a["d"] = a.Duration.map(days)
first = r.groupby("ID").Year_no.min()
REACH = {"L": "4 Walked on the Moon", "DS": "3 Flew to the Moon", "SO": "1 Short hop only"}
own = r.groupby("ID").agg(d=("d", "sum"), n=("d", "size"))
print("days, list and rides", a.d.sum(), own.d.sum(), "flights differ", {i: (own.n[i], a.NFL[i]) for i in a.index if own.n[i] != int(a.NFL[i])})
walk = e.assign(h=e["Dur(DP)"].map(hours), Year_no=e.Depress_Time.str[:4].astype(int)).groupby(["ID"]).h.agg(["sum", "size"])
person = pd.DataFrame({"Part": "Person", "Person": a.Person, "Country": a.Country, "Days": own.d.reindex(a.index).round(3), "Flights_n": own.n.reindex(a.index), "First_year": first.reindex(a.index), "Reach": a.FLAG.map(REACH).fillna("2 Earth orbit"),
                       "Woman": a.G.eq("F").astype(int), "N": 1})
person["Decade"] = person.First_year.map(dec)
person["Flights_band"] = person.Flights_n.map(lambda n: f"{n} flight{'s' if n > 1 else ''}" if n < 5 else "5 or more")
q = r.sort_values(["Year_no", "Ship", "start"]).reset_index(drop=True)
q["Seat_no"] = q.groupby("Year_no").cumcount() + 1
seat = pd.DataFrame({"Part": "Seat", "Person": q.ID.map(a.Person), "Country": q.ID.map(a.Country), "Mission": q.HSFID.map(m.Ship), "Flight_id": q.HSFID, "Ship": q.Ship, "Job": q.Job, "Decade": q.Decade, "Year_no": q.Year_no, "Seat_no": q.Seat_no, "Days": q.d.round(3), "Woman": q.ID.map(a.G).eq("F").astype(int), "N": 1})
seat["Dot"] = [f"Seat {i + 1}: {p}" for i, p in enumerate(seat.Person)]
LEN = [(0.02, "1 Minutes"), (1, "2 Under a day"), (7, "3 Up to a week"), (30, "4 Up to a month"), (150, "5 Up to 5 months"), (250, "6 5 to 8 months"), (9999, "7 Longer")]
seat["Length_band"] = seat.Days.map(lambda d: next(n for x, n in LEN if d < x))
# people in space on an average day of each year
BLOC = lambda c: c if c in ("United States", "Russia / USSR", "China") else "All others"
r["end"] = (r.start + pd.to_timedelta(r.d, unit="D")).clip(upper=AS_OF)
r["Bloc"] = r.ID.map(a.Country).map(BLOC)
rows = []
for y in range(1961, 2027):
    s, t = pd.Timestamp(y, 1, 1), min(pd.Timestamp(y + 1, 1, 1), AS_OF)
    o = (r.end.clip(upper=t) - r.start.clip(lower=s)).dt.total_seconds().clip(lower=0) / 86400
    rows += [dict(Part="Year", Year_no=y, Bloc=b, In_space=round(v / ((t - s).total_seconds() / 86400), 4)) for b, v in o.groupby(r.Bloc).sum().items()]
year = pd.DataFrame(rows)


def place(s):
    if "ISS" in s:
        return "3 Space Station ISS"
    if "HST" in s:
        return "6 Hubble telescope"
    if "Mir" in s:
        return "2 Mir"
    if "Tiangong" in s:
        return "4 Tiangong"
    if re.fullmatch(r"LM (5|6|8|10|11|12)", s):
        return "5 The Moon"
    if "Salyut" in s or "Skylab" in s:
        return "1 Salyut and Skylab"
    return "7 Other ships"


w = pd.DataFrame({"Part": "Walk", "Person": e.ID.map(a.Person), "Country": e.ID.map(a.Country), "Year_no": e.Depress_Time.str[:4].astype(int), "Place": e.Ship.map(place), "Walk": e.EVA_Name, "Walk_hours": e["Dur(DP)"].map(hours).round(3), "N": 1})
w["Decade"] = w.Year_no.map(dec)
print("other ships", sorted(set(e.Ship[e.Ship.map(place).eq("7 Other ships")])), "no person", w.Person.isna().sum())
b = r.ID.map(a.Born).str.strip(" ?")
born = lambda x: when(x) if re.fullmatch(r"\d{4} \w{3} +\d+", x) else when(x[:8] + " 15") if re.match(r"\d{4} \w{3}", x) else pd.Timestamp(int(x[:4]), 7, 1) if x[:4].isdigit() else pd.NaT          # the middle of the month or year if the day is not given
r["age"] = [(s - born(x)).days / 365.2425 if x[:4].isdigit() else None for s, x in zip(r.start, b)]
print("age", r.age.describe().to_dict(), "missing", r.age.isna().sum(), r.nlargest(4, "age")[["Mission", "age"]].values.tolist())
r["Age_band"] = pd.cut(r.age, [0, 30, 35, 40, 45, 50, 55, 60, 70, 120], right=False, labels=["1 Under 30", "2 30 to 34", "3 35 to 39", "4 40 to 44", "5 45 to 49", "6 50 to 54", "7 55 to 59", "8 60 to 69", "9 70 or older"]).astype(object)
age = r.groupby(["Decade", "Age_band", "Job"], as_index=False).agg(N=("age", "size"), Age_sum=("age", "sum")).round(1)
age.insert(0, "Part", "Age")
t = pd.concat([person, seat, year, w, age], ignore_index=True)
for c in ("Person", "Country", "Decade", "Reach", "Flights_band", "Ship", "Mission", "Flight_id", "Job", "Dot", "Length_band", "Bloc", "Place", "Walk", "Age_band"):
    t[c] = t[c].fillna("(all)")
for c in ("Flights_n", "First_year", "Woman", "N", "Year_no", "Seat_no"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "astronauts.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), "women", person.Woman.sum(), "countries", person.Country.nunique(), seat.groupby("Year_no").size().nlargest(4).to_dict())
print(year.groupby("Year_no").In_space.sum().tail(12).to_dict(), person.groupby("Reach").size().to_dict())
s = seat.groupby("Decade").agg(n=("N", "sum"), w=("Woman", "sum"))
print((s.w / s.n).round(3).to_dict(), age.groupby("Decade").apply(lambda x: x.Age_sum.sum() / x.N.sum(), include_groups=False).round(1).to_dict())
print(w.groupby("Place").Walk_hours.agg(["size", "sum"]), w.Walk_hours.sum(), w.Walk.nunique(), w.Person.nunique(), w.groupby("Person").Walk_hours.sum().nlargest(5), w.nlargest(3, "Walk_hours")[["Walk", "Person", "Walk_hours"]])
print(person.groupby("Country").agg(n=("N", "sum"), d=("Days", "sum")).nlargest(14, "n"), seat.groupby("Ship").N.sum(), seat.Job.value_counts(), person.Flights_band.value_counts(), seat.Length_band.value_counts())
