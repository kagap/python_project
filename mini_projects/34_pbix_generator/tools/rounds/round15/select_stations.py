"""NOAA GHCN-M v4: for each big city, pick the nearby station with the longest monthly record and write a tidy monthly file (city, year, month, temperature)."""
import glob
import numpy as np
import pandas as pd

S = "C:/Users/Kamil/AppData/Local/Temp/claude/8623ec700f36ec7e/1fbf58bd-8fad-498e-8fe0-7c8f5d1741d0/scratchpad/data/pbi15"
CITIES = [
    ("Warsaw", "Poland", "Europe", 52.23, 21.01), ("London", "United Kingdom", "Europe", 51.51, -0.13), ("Paris", "France", "Europe", 48.86, 2.35), ("Berlin", "Germany", "Europe", 52.52, 13.40),
    ("Madrid", "Spain", "Europe", 40.42, -3.70), ("Rome", "Italy", "Europe", 41.90, 12.50), ("Vienna", "Austria", "Europe", 48.21, 16.37), ("Prague", "Czechia", "Europe", 50.08, 14.43),
    ("Stockholm", "Sweden", "Europe", 59.33, 18.07), ("Copenhagen", "Denmark", "Europe", 55.68, 12.57), ("Oslo", "Norway", "Europe", 59.91, 10.75), ("Helsinki", "Finland", "Europe", 60.17, 24.94),
    ("Moscow", "Russia", "Europe", 55.76, 37.62), ("Saint Petersburg", "Russia", "Europe", 59.93, 30.34), ("Istanbul", "Turkiye", "Europe", 41.01, 28.98), ("Athens", "Greece", "Europe", 37.98, 23.73),
    ("Lisbon", "Portugal", "Europe", 38.72, -9.14), ("Dublin", "Ireland", "Europe", 53.35, -6.26), ("Amsterdam", "Netherlands", "Europe", 52.37, 4.90), ("Budapest", "Hungary", "Europe", 47.50, 19.04),
    ("Kyiv", "Ukraine", "Europe", 50.45, 30.52), ("Reykjavik", "Iceland", "Europe", 64.15, -21.94), ("Geneva", "Switzerland", "Europe", 46.20, 6.14), ("Milan", "Italy", "Europe", 45.46, 9.19),
    ("Tokyo", "Japan", "Asia", 35.68, 139.69), ("Osaka", "Japan", "Asia", 34.69, 135.50), ("Beijing", "China", "Asia", 39.90, 116.41), ("Shanghai", "China", "Asia", 31.23, 121.47),
    ("Hong Kong", "China", "Asia", 22.32, 114.17), ("Seoul", "South Korea", "Asia", 37.57, 126.98), ("Delhi", "India", "Asia", 28.61, 77.21), ("Mumbai", "India", "Asia", 19.08, 72.88),
    ("Kolkata", "India", "Asia", 22.57, 88.36), ("Chennai", "India", "Asia", 13.08, 80.27), ("Bangkok", "Thailand", "Asia", 13.76, 100.50), ("Singapore", "Singapore", "Asia", 1.35, 103.82),
    ("Jakarta", "Indonesia", "Asia", -6.21, 106.85), ("Manila", "Philippines", "Asia", 14.60, 120.98), ("Tehran", "Iran", "Asia", 35.69, 51.39), ("Baghdad", "Iraq", "Asia", 33.31, 44.36),
    ("Dubai", "United Arab Emirates", "Asia", 25.20, 55.27), ("Tashkent", "Uzbekistan", "Asia", 41.30, 69.24), ("Novosibirsk", "Russia", "Asia", 55.03, 82.92), ("Irkutsk", "Russia", "Asia", 52.29, 104.30),
    ("Ulaanbaatar", "Mongolia", "Asia", 47.92, 106.92), ("Cairo", "Egypt", "Africa", 30.04, 31.24), ("Lagos", "Nigeria", "Africa", 6.52, 3.38), ("Nairobi", "Kenya", "Africa", -1.29, 36.82),
    ("Johannesburg", "South Africa", "Africa", -26.20, 28.05), ("Cape Town", "South Africa", "Africa", -33.92, 18.42), ("Algiers", "Algeria", "Africa", 36.75, 3.06), ("Casablanca", "Morocco", "Africa", 33.57, -7.59),
    ("Addis Ababa", "Ethiopia", "Africa", 9.03, 38.74), ("Dakar", "Senegal", "Africa", 14.72, -17.47), ("Antananarivo", "Madagascar", "Africa", -18.88, 47.51),
    ("Sydney", "Australia", "Oceania", -33.87, 151.21), ("Melbourne", "Australia", "Oceania", -37.81, 144.96), ("Perth", "Australia", "Oceania", -31.95, 115.86), ("Brisbane", "Australia", "Oceania", -27.47, 153.03),
    ("Auckland", "New Zealand", "Oceania", -36.85, 174.76), ("Adelaide", "Australia", "Oceania", -34.93, 138.60), ("Honolulu", "United States", "Oceania", 21.31, -157.86),
    ("New York", "United States", "North America", 40.71, -74.01), ("Los Angeles", "United States", "North America", 34.05, -118.24), ("Chicago", "United States", "North America", 41.88, -87.63),
    ("Toronto", "Canada", "North America", 43.65, -79.38), ("Vancouver", "Canada", "North America", 49.28, -123.12), ("Mexico City", "Mexico", "North America", 19.43, -99.13),
    ("Anchorage", "United States", "North America", 61.22, -149.90), ("Denver", "United States", "North America", 39.74, -104.99), ("Miami", "United States", "North America", 25.76, -80.19),
    ("Havana", "Cuba", "North America", 23.11, -82.37), ("Winnipeg", "Canada", "North America", 49.90, -97.14),
    ("Sao Paulo", "Brazil", "South America", -23.55, -46.63), ("Rio de Janeiro", "Brazil", "South America", -22.91, -43.17), ("Buenos Aires", "Argentina", "South America", -34.60, -58.38),
    ("Santiago", "Chile", "South America", -33.45, -70.67), ("Lima", "Peru", "South America", -12.05, -77.04), ("Bogota", "Colombia", "South America", 4.71, -74.07),
    ("Caracas", "Venezuela", "South America", 10.48, -66.90), ("Quito", "Ecuador", "South America", -0.18, -78.47),
]
inv_file = glob.glob(f"{S}/raw/ghcnm/*/*.inv")[0]
dat_file = glob.glob(f"{S}/raw/ghcnm/*/*.dat")[0]
inv = pd.read_fwf(inv_file, colspecs=[(0, 11), (12, 20), (21, 30), (31, 37), (38, 68)], names=["id", "lat", "lon", "elev", "name"])
# the monthly values: ID 1-11, YEAR 12-15, ELEMENT 16-19, then 12 groups of VALUE (5, hundredths of a degree Celsius, -9999 missing) and three flags
cols = [(0, 11), (11, 15)] + [(19 + 8 * i, 24 + 8 * i) for i in range(12)]
d = pd.read_fwf(dat_file, colspecs=cols, names=["id", "year"] + list(range(1, 13)), dtype={"id": str})
d = d[d.id.isin(inv.id)]
for m in range(1, 13):
    d[m] = d[m].where(d[m] > -9000) / 100.0
d["n"] = d[list(range(1, 13))].notna().sum(axis=1)
good = d[d.n >= 9]
rec = good.groupby("id").year.agg(["min", "max", "count"])
inv = inv.set_index("id").join(rec, how="inner")
rows, picked = [], []
for name, country, cont, lat, lon in CITIES:
    dist = np.hypot((inv.lat - lat), (inv.lon - lon) * np.cos(np.radians(lat)))
    mask = ((dist < 0.45) & (inv["max"] >= 2020)).to_numpy()
    near = inv[mask].copy()
    near["dist"] = dist.to_numpy()[mask]
    if near.empty:
        print("no station", name)
        continue
    best = near.sort_values(["count", "dist"], ascending=[False, True]).iloc[0]
    picked.append((name, country, cont, best.name, str(best["name"]).strip(), int(best["min"]), int(best["max"]), int(best["count"]), round(float(best.dist), 2)))
p = pd.DataFrame(picked, columns=["City", "Country", "Continent", "Station", "Station_name", "First", "Last", "Years", "Dist_deg"])
p.to_csv(f"{S}/clean/stations_picked.csv", index=False)
pd.set_option("display.width", 250)
print(p.sort_values("Years", ascending=False).to_string())
good[good.id.isin(p.Station)].to_pickle(f"{S}/raw/ghcnm_picked.pkl")
