"""NOAA GHCN-M v4 monthly mean temperature for the big cities with a century of record: anomalies against 1961-1990 and the colours of the warming stripes."""
import numpy as np
import pandas as pd

S = "C:/Users/Kamil/AppData/Local/Temp/claude/8623ec700f36ec7e/1fbf58bd-8fad-498e-8fe0-7c8f5d1741d0/scratchpad/data/pbi15"
st = pd.read_csv(f"{S}/clean/stations_picked.csv")
st = st[st.Years >= 100].reset_index(drop=True)
inv = pd.read_fwf([p for p in __import__("glob").glob(f"{S}/raw/ghcnm/*/*.inv")][0], colspecs=[(0, 11), (12, 20), (21, 30)], names=["Station", "Lat", "Lon"])
st = st.merge(inv, on="Station", how="left")
d = pd.read_pickle(f"{S}/raw/ghcnm_picked.pkl")
d = d[d.id.isin(st.Station) & (d.year >= 1850)]
long = d.melt(id_vars=["id", "year"], value_vars=list(range(1, 13)), var_name="Month", value_name="Temp").dropna(subset=["Temp"])
long = long.rename(columns={"id": "Station", "year": "Year"})
long["Month"] = long.Month.astype(int)
long = long.merge(st[["Station", "City", "Country", "Continent", "Station_name", "Lat"]], on="Station")
base = long[long.Year.between(1961, 1990)].groupby(["City", "Month"]).Temp.agg(["mean", "count"]).reset_index().rename(columns={"mean": "Normal", "count": "n"})
base = base[base.n >= 20]
long = long.merge(base[["City", "Month", "Normal"]], on=["City", "Month"], how="inner")
long["Anomaly"] = (long.Temp - long.Normal).round(2)
long["Normal"] = long.Normal.round(2)
print("cities", long.City.nunique(), "rows", len(long))
long["Date"] = long.Year.astype(str) + "-" + long.Month.astype(str).str.zfill(2) + "-01"
long["Hemisphere"] = np.where(long.Lat >= 0, "Northern", "Southern")
al = long.Lat.abs()
long["Climate_zone"] = np.select([al < 23.5, al < 35, al < 55], ["1 Tropics", "2 Subtropics", "3 Mid-latitudes"], "4 High latitudes")
north = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring", 5: "Spring", 6: "Summer", 7: "Summer", 8: "Summer", 9: "Autumn", 10: "Autumn", 11: "Autumn"}
south = {12: "Summer", 1: "Summer", 2: "Summer", 3: "Autumn", 4: "Autumn", 5: "Autumn", 6: "Winter", 7: "Winter", 8: "Winter", 9: "Spring", 10: "Spring", 11: "Spring"}
long["Season"] = np.where(long.Lat >= 0, long.Month.map(north), long.Month.map(south))
y = long.Year
long["Period"] = np.select([y < 1901, y < 1951, y < 1981, y < 2001], ["1 Before 1901", "2 1901 to 1950", "3 1951 to 1980", "4 1981 to 2000"], "5 2001 and after")
long["Decade"] = (y // 10 * 10).astype(str) + "s"
long["Latitude"] = long.Lat.round(2)
long["Station"] = long.Station_name.str.replace("_", " ").str.title()
out = long[["Date", "City", "Country", "Continent", "Hemisphere", "Climate_zone", "Season", "Period", "Decade", "Station", "Latitude", "Temp", "Anomaly", "Normal"]].sort_values(["City", "Date"])
out.to_csv(f"{S}/clean/cities.csv", index=False)
print(out.shape, out.Date.min(), out.Date.max())
# annual anomaly of every city (years with at least 10 months), then the mean over the cities that have the year
ann = long.groupby(["City", "Year"]).agg(a=("Anomaly", "mean"), n=("Anomaly", "count")).reset_index()
ann = ann[ann.n >= 10]
mean = ann.groupby("Year").agg(a=("a", "mean"), cities=("City", "nunique"))
print(mean.loc[[1850, 1880, 1900, 1950, 1975, 2000, 2010, 2020, 2024, 2025]].round(2).to_dict("index"))
print("warmest years", mean.a.sort_values(ascending=False).head(6).round(2).to_dict())
per = lambda a, b: ann[ann.Year.between(a, b)].groupby("City").a.mean()
warm = (per(2001, 2025) - per(1951, 1980)).dropna().sort_values()
print("warming 2001-25 vs 1951-80: n", len(warm), "median", round(warm.median(), 2), "min", warm.head(3).round(2).to_dict(), "max", warm.tail(5).round(2).to_dict())
# warming-stripes colours (a diverging blue to red scale, +-2 degrees) for 1926-2025
pal = ["#08306B", "#2171B5", "#6BAED6", "#C6DBEF", "#F7F7F7", "#FCBBA1", "#FB6A4A", "#CB181D", "#67000D"]
yrs = range(1926, 2026)
cols = []
for yr in yrs:
    v = float(np.clip(mean.a.get(yr, np.nan), -2.5, 2.5))
    idx = int(round((v + 2.5) / 5 * (len(pal) - 1)))
    cols.append(pal[idx])
open(f"{S}/clean/stripes.txt", "w").write(",".join(cols))
print("stripes", len(cols), cols[:3], cols[-3:])
print(st[["City", "Station_name", "First", "Years"]].sort_values("City").to_string())
