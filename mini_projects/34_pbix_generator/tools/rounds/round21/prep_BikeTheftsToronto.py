"""Round 21: the clean table of the bicycle thefts in Toronto. python -I prep_BikeTheftsToronto.py RAW_DIR CLEAN_DIR"""
import json
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "BikeTheftsToronto", Path(sys.argv[2])
d = pd.DataFrame(json.loads((RAW / "thefts.json").read_text(encoding="utf-8")))
MON = dict(zip("January,February,March,April,May,June,July,August,September,October,November,December".split(","), "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")))
DAY = {x: f"{i + 1} {x}" for i, x in enumerate("Monday,Tuesday,Wednesday,Thursday,Friday,Saturday,Sunday".split(","))}
TYPE = {"MT": "Mountain", "RG": "Regular", "OT": "Another type", "RC": "Racer", "EL": "Electric", "TO": "Touring", "SC": "Scooter", "BM": "BMX", "FO": "Folding", "TR": "Tricycle", "TA": "Another type", "RE": "Another type", "UN": "Another type"}          # the code sheet of the police
PLACE = (("Apartment", "Apartment building"), ("Single Home", "House"), ("Private Property", "Shed, yard or garage"), ("Streets", "Street or path"), ("Parking Lots", "Parking lot"), ("Bar /", "Bar or restaurant"), ("Universities", "School or university"), ("Schools", "School or university"),
         ("Open Areas", "Park or open area"), ("Ttc", "Transit"), ("Go ", "Transit"), ("Other Passenger", "Transit"), ("Other Regional", "Transit"), ("Other Train", "Transit"), ("Pharmacy", "Shop, office or bank"), ("Convenience", "Shop, office or bank"), ("Other Commercial", "Shop, office or bank"), ("Bank", "Shop, office or bank"),
         ("Dealership", "Shop, office or bank"), ("Gas Station", "Shop, office or bank"))
HOME = ("Apartment building", "House", "Shed, yard or garage")
# the first colour of the code; colours by the code sheet of the police, similar ones joined
COL = {"BLK": "Black", "GRY": "Grey", "BLU": "Blue", "DBL": "Blue", "LBL": "Blue", "WHI": "White", "CRM": "White", "RED": "Red", "MRN": "Red", "SIL": "Silver", "ONG": "Orange", "GRN": "Green", "DGR": "Green", "LGR": "Green", "PLE": "Purple", "YEL": "Yellow", "TRQ": "Turquoise", "PNK": "Pink",
       "BRN": "Brown and gold", "BGE": "Brown and gold", "TAN": "Brown and gold", "GLD": "Brown and gold", "BRZ": "Brown and gold", "CPR": "Brown and gold"}
# codes and shortened names of the makes; the codes CA, RM, KO, FJ, MA, KH are not in the code sheet and were read from the models written next to them
MAKE = {"GI": "Giant", "GIANT": "Giant", "GIAN": "Giant", "TR": "Trek", "TREK": "Trek", "NO": "Norco", "NORCO": "Norco", "NORC": "Norco", "CC": "CCM", "CCM": "CCM", "SU": "Supercycle", "SUPERCYCLE": "Supercycle", "SUPE": "Supercycle", "CA": "Cannondale", "CANNONDALE": "Cannondale", "CANN": "Cannondale",
        "RA": "Raleigh", "RALEIGH": "Raleigh", "RALE": "Raleigh", "SPECIALIZED": "Specialized", "SPEC": "Specialized", "SE": "Specialized", "SC": "Schwinn", "SCHWINN": "Schwinn", "SCHW": "Schwinn", "GT": "GT", "KO": "Kona", "KONA": "Kona", "EMMO": "Emmo (electric)", "EM": "Emmo (electric)", "FJ": "Fuji", "FUJI": "Fuji",
        "RM": "Rocky Mountain", "ROCKY MOUNTAIN": "Rocky Mountain", "ROCK": "Rocky Mountain", "MA": "Marin", "MARIN OR MARINO": "Marin", "MARI": "Marin", "KH": "KHS", "KHS": "KHS", "DEVINCI": "Devinci", "DEVI": "Devinci"}
BLANK = {"OT", "UK", "OTHER", "OTHE", "UNKNOWN MAKE", "UNKNOWN", "ZZZ", "UNKN"}
num = lambda c: pd.to_numeric(d[c], errors="coerce")
place = d.LOCATION_TYPE.fillna("").map(lambda s: next((v for k, v in PLACE if s.startswith(k)), "Another place"))
price = num("BIKE_COST").where(lambda s: s > 0)
lag = (pd.to_datetime(d.REPORT_DATE, unit="ms").dt.normalize() - pd.to_datetime(d.OCC_DATE, unit="ms").dt.normalize()).dt.days
ok = d.LAT_WGS84 > 1
LO, LA = 0.0045, 0.0032
gx, gy = (d.LONG_WGS84 / LO).round().where(ok), (d.LAT_WGS84 / LA).round().where(ok)
hour = num("OCC_HOUR").astype(int)
t = pd.DataFrame({
    "Year_no": num("REPORT_YEAR").astype(int), "Period": pd.cut(num("REPORT_YEAR"), [2013, 2019, 2021, 2026], labels=["1 2014 to 2019", "2 Pandemic, 2020 and 2021", "3 Since 2022"]).astype(object), "Month_stolen": d.OCC_MONTH.map(MON), "Weekday": d.OCC_DOW.map(DAY), "Hour_no": hour, "Hour_text": hour.map(lambda h: f"{h:02d}h"),
    "Neighbourhood": d.NEIGHBOURHOOD_158.str.replace(r" \(\d+\)$", "", regex=True).replace("NSA", "Not given"), "Place": place, "At_home": place.isin(HOME).map({True: "At home", False: "Elsewhere"}),
    "Bike_type": d.BIKE_TYPE.map(TYPE), "Motor": d.BIKE_TYPE.isin(["EL", "SC"]).map({True: "Electric bikes and scooters", False: "Other bikes"}), "Colour": d.BIKE_COLOUR.fillna("").str[:3].map(COL).fillna("Another or not given"),
    "Make": d.BIKE_MAKE.str.strip().map(lambda s: MAKE.get(s, "Not given" if s in BLANK else "Another make")), "Price": price.round(2),
    "Price_band": pd.cut(price, [0, 200, 500, 1000, 2000, 5000, 1e9], right=False, labels=["1 Under $200", "2 $200 to 499", "3 $500 to 999", "4 $1,000 to 1,999", "5 $2,000 to 4,999", "6 $5,000 or more"]).astype(object).fillna("Not given"),
    "Reported_after": pd.cut(lag, [-1, 0, 1, 2, 7, 30, 1e6], labels=["1 Same day", "2 Next day", "3 Two days", "4 3 to 7 days", "5 8 to 30 days", "6 Over a month"]).astype(object),
    "Status": d.STATUS.map({"STOLEN": "Still missing", "RECOVERED": "Recovered", "UNKNOWN": "Not known"}), "Cell_lon": (gx * LO).round(4), "Cell_lat": (gy * LA).round(4)})
t["Cell"] = (gx.fillna(0).astype(int).astype(str) + " / " + gy.fillna(0).astype(int).astype(str)).where(ok, "Not on the map")
n = t.Cell.map(t.Cell.value_counts())
t["Cell_band"] = pd.cut(n, [0, 2, 9, 29, 99, 1e6], labels=["1 One or two", "2 3 to 9", "3 10 to 29", "4 30 to 99", "5 100 or more"]).astype(object).where(ok, "Not on the map")
assert not t.drop(columns=["Price", "Cell_lon", "Cell_lat"]).isna().any().any(), t.isna().sum()
t.to_csv(CLEAN / "bikes.csv", index=False)
print(len(t), t.Cell.nunique(), t.Cell_band.value_counts().to_dict(), t.groupby("Cell_band").Cell.nunique().to_dict())
for c in ("Place", "Bike_type", "Colour", "Make", "Price_band", "Reported_after", "Status", "At_home"):
    print(c, t[c].value_counts().to_dict())
print(t.groupby("Neighbourhood").size().nlargest(16).to_dict())
print(t.groupby("Make").Price.median().sort_values().to_dict(), t.groupby("Year_no").Motor.apply(lambda s: round(s.str.startswith("E").mean(), 3)).to_dict())
print(t.groupby("Place").apply(lambda x: pd.Series({"night": x.Hour_no.lt(6).mean(), "price": x.Price.median(), "rec": x.Status.eq("Recovered").mean(), "homeyr": 0})))
print(pd.crosstab(t.Year_no, t.At_home, normalize="index"), t.groupby("Price_band").Status.apply(lambda s: s.eq("Recovered").mean()))
print(pd.crosstab(t.Year_no, t.Place, normalize="index").round(3).to_string()); print(pd.crosstab(t.Neighbourhood, t.Year_no).loc[t.Neighbourhood.value_counts().index[:15]].to_string())
