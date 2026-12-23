"""Round 16: twelve monthly BTS on-time files (read into pickles by fl0) -> one row for each day, block of departure hours, airline and airport. python prep_flights.py PKL_DIR OUT_CSV"""
import gzip
import sys

import pandas as pd

AIR = {"WN": "Southwest", "DL": "Delta", "AA": "American", "OO": "SkyWest", "UA": "United", "YX": "Republic", "MQ": "Envoy Air", "OH": "PSA Airlines", "AS": "Alaska", "B6": "JetBlue", "F9": "Frontier", "NK": "Spirit",
       "G4": "Allegiant", "HA": "Hawaiian"}
use = ["Month", "DayOfWeek", "FlightDate", "Reporting_Airline", "Origin", "CRSDepTime", "DepDelay", "ArrDelayMinutes", "ArrDel15", "Cancelled", "CancellationCode", "Diverted",
       "CarrierDelay", "WeatherDelay", "NASDelay", "SecurityDelay", "LateAircraftDelay", "OriginCityName"]
d = pd.concat([pd.read_pickle(f"{sys.argv[1]}/{m}.pkl")[use] for m in range(1, 13)], ignore_index=True)
n = len(d)
top = d.Origin.value_counts().index[:30]
city = d.drop_duplicates("Origin").set_index("Origin").OriginCityName
name = {a: f"{city[a].split(',')[0].split('/')[0]} ({a})" for a in top}
d["Airport"] = d.Origin.map(name).fillna("Other 322 airports")
d["Airline"] = d.Reporting_Airline.map(AIR)
h = d.CRSDepTime // 100 % 24
d["Hour_block"] = pd.cut(h.where(h >= 5, h + 24), [5, 8, 11, 14, 17, 20, 29], right=False, labels=["1 05 to 07", "2 08 to 10", "3 11 to 13", "4 14 to 16", "5 17 to 19", "6 20 to 04"]).astype(str)
d["Weekday"] = d.DayOfWeek.map(dict(enumerate(["1 Monday", "2 Tuesday", "3 Wednesday", "4 Thursday", "5 Friday", "6 Saturday", "7 Sunday"], 1)))
d["Late2h"] = (d.ArrDelayMinutes >= 120).astype(int)
d["Weather_cancel"] = (d.CancellationCode == "B").astype(int)
d["Arrived"] = d.ArrDel15.notna().astype(int)
a = d.groupby(["Airport", "Airline", "FlightDate", "Hour_block", "Weekday"], observed=True).agg(
    Flights_count=("Origin", "size"), Arrived_count=("Arrived", "sum"), Late_count=("ArrDel15", "sum"), Late2h_count=("Late2h", "sum"), Cancelled_count=("Cancelled", "sum"), Weather_cancelled=("Weather_cancel", "sum"),
    Delay_min=("ArrDelayMinutes", "sum"), Airline_min=("CarrierDelay", "sum"), Weather_min=("WeatherDelay", "sum"), Airspace_min=("NASDelay", "sum"), Security_min=("SecurityDelay", "sum"),
    Late_aircraft_min=("LateAircraftDelay", "sum")).reset_index().rename(columns={"FlightDate": "Date"})
num = a.columns[5:]
a[num] = a[num].round().astype(int)
assert a.Flights_count.sum() == n and a.Late_count.sum() == (d.ArrDel15 == 1).sum()
a.to_csv(sys.argv[2], index=False)
print(n, a.shape, a.Hour_block.unique(), "gzip MB", round(len(gzip.compress(open(sys.argv[2], "rb").read(), 6)) / 1e6, 1))
print(a.head(3).to_string())
for k in ("Hour_block", "Airline", "Weekday"):
    g = a.groupby(k)[["Flights_count", "Arrived_count", "Late_count", "Cancelled_count"]].sum()
    print((100 * g.Late_count / g.Arrived_count).round(1).to_dict(), (100 * g.Cancelled_count / g.Flights_count).round(2).to_dict())
