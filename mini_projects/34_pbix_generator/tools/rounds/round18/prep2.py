"""Round 18, part 2: lighthouses, tsunamis and eruptions, fireballs, film locations, Melbourne pedestrians, Seattle library, Austin animals, food hygiene. python prep2.py RAW OUT name"""
import glob
import json
import re
import unicodedata
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT, what = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
WD = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def save(x, name):
    x.to_csv(OUT / name, index=False, encoding="utf-8", lineterminator="\n", date_format="%Y-%m-%d")
    print(name, x.shape, list(x.columns))


def cut(s, b, l, none="Not known"):
    return pd.cut(s, b, labels=l).astype(object).fillna(none)


def bindings(f):
    return pd.DataFrame([{k: v["value"] for k, v in x.items()} for x in json.load(open(f, encoding="utf-8"))["results"]["bindings"]])


def metres(folder, kind, prop):
    """The value of a quantity in metres (the plain value may be in feet or nautical miles)."""
    f = RAW / folder / f"{prop}.json"
    if not f.exists():
        q = f"SELECT ?x ?v WHERE {{ ?x wdt:P31 wd:{kind}; p:{prop}/psn:{prop}/wikibase:quantityAmount ?v }}"
        f.write_bytes(urllib.request.urlopen(urllib.request.Request("https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q), headers={"User-Agent": "Mozilla/5.0 (data portfolio script)"}), timeout=90).read())
    d = bindings(f)
    return pd.to_numeric(d.v).groupby(d.x).median()


COUNTRY = {"People's Republic of China": "China", "Republic of Ireland": "Ireland", "Kingdom of the Netherlands": "Netherlands", "United States of America": "United States", "Kingdom of Denmark": "Denmark"}


def lights():
    d = bindings(RAW / "lights/lights.json")
    built = pd.to_numeric(d.built.str.extract(r"^(-?\d+)-")[0], errors="coerce").groupby(d.x).min()
    u = d.drop_duplicates("x").set_index("x")
    xy = u.c.str.extract(r"Point\(([-\d.eE]+) ([-\d.eE]+)\)").astype(float)
    x = pd.DataFrame({"Lighthouse": u.xLabel.str.strip(), "Country": u.countryLabel.replace(COUNTRY).fillna("Not stated"), "Built_year": built.reindex(u.index)})
    x["Lon"], x["Lat"] = xy[0].round(2), xy[1].round(2)
    for c, p, lo, hi in (("Tower_m", "P2048", 1, 150), ("Focal_m", "P2923", 1, 600), ("Range_km", "P2929", 0.5, 90)):
        v = metres("lights", "Q39715", p).reindex(u.index)
        v = v / 1000 if c == "Range_km" else v
        x[c] = v.where(v.between(lo, hi)).round(1)
    x.loc[~x.Built_year.between(100, 2026), "Built_year"] = np.nan
    x.loc[x.Tower_m > x.Focal_m + 8, "Tower_m"] = np.nan                    # a tower cannot be much taller than its light
    x["Era"] = cut(x.Built_year, [0, 1799, 1849, 1899, 1949, 1999, 2030], ["1 Before 1800", "2 1800 to 1849", "3 1850 to 1899", "4 1900 to 1949", "5 1950 to 1999", "6 Since 2000"])
    x["Decade"] = (x.Built_year // 10 * 10).where(x.Built_year >= 1700)
    x["Light_band"] = cut(x.Range_km, [0, 10, 20, 30, 40, 99], ["1 Up to 10 km", "2 10 to 20 km", "3 20 to 30 km", "4 30 to 40 km", "5 Over 40 km"])
    ci = lambda v, s: (v // s * s + s / 2)
    x["Cell"] = ci(x.Lon, 1.5).astype(str) + " / " + ci(x.Lat, 1.5).astype(str)
    x["Name_key"] = x.Lighthouse
    dup = x.Lighthouse.duplicated(keep=False) | x.Lighthouse.str.match(r"^Q\d+$")
    x.loc[dup, "Name_key"] = x.Lighthouse + " (" + x.Country + ")"
    x["Lighthouse"] = x.pop("Name_key")
    n = x.groupby("Cell").Cell.transform("size")
    x["Cell_band"] = pd.cut(n, [0, 1, 4, 14, 9999], labels=["1 One light", "2 2 to 4", "3 5 to 14", "4 15 or more"]).astype(str)
    x["Decade"] = x.Decade.astype("Int64")
    x["Built_year"] = x.Built_year.astype("Int64")
    print("cells", x.Cell.nunique(), x.notna().sum().to_dict())
    save(x.sort_values(["Country", "Lighthouse"]), "lights.csv")


USE = {"office": "Offices", "office building": "Offices", "dwelling": "Homes", "residential building": "Homes", "apartment": "Homes", "condominium": "Homes", "apartment building": "Homes", "multifamily residential": "Homes", "house": "Homes", "hotel": "Hotel"}


# towers within about 11 km of these points are counted with the city (Wikidata often gives a district or a state instead)
CITIES = {"New York": (40.75, -73.98), "Chicago": (41.88, -87.63), "Los Angeles": (34.05, -118.25), "San Francisco": (37.79, -122.40), "Houston": (29.76, -95.37), "Dallas": (32.78, -96.80), "Miami": (25.77, -80.19), "Boston": (42.36, -71.06), "Seattle": (47.61, -122.33), "Philadelphia": (39.95, -75.16),
          "Atlanta": (33.76, -84.39), "Denver": (39.74, -104.99), "Minneapolis": (44.98, -93.27), "Detroit": (42.33, -83.05), "Pittsburgh": (40.44, -80.00), "Cleveland": (41.50, -81.69), "San Diego": (32.72, -117.16), "Las Vegas": (36.12, -115.17), "New Orleans": (29.95, -90.07), "Austin": (30.27, -97.74), "Nashville": (36.16, -86.78),
          "Oklahoma City": (35.47, -97.52), "Tulsa": (36.15, -95.99), "Charlotte": (35.23, -80.84), "Baltimore": (39.29, -76.61), "Des Moines": (41.59, -93.62), "Honolulu": (21.30, -157.86), "Columbus": (39.96, -83.00), "Cincinnati": (39.10, -84.51), "Midland": (32.00, -102.08), "Memphis": (35.15, -90.05), "Baton Rouge": (30.45, -91.19),
          "Toronto": (43.65, -79.38), "Montreal": (45.50, -73.57), "Vancouver": (49.28, -123.12), "Calgary": (51.05, -114.07), "Edmonton": (53.54, -113.49), "Mexico City": (19.41, -99.17), "Panama City": (8.98, -79.52), "S\u00e3o Paulo": (-23.56, -46.65), "Buenos Aires": (-34.60, -58.37), "Bogot\u00e1": (4.61, -74.07),
          "London": (51.51, -0.08), "Manchester": (53.48, -2.24), "Glasgow": (55.86, -4.25), "Warsaw": (52.23, 21.00), "Katowice": (50.26, 19.02), "Frankfurt": (50.11, 8.67), "Madrid": (40.45, -3.69), "Milan": (45.47, 9.19), "Moscow": (55.75, 37.55), "Istanbul": (41.07, 29.01), "Izmir": (38.45, 27.17), "Rotterdam": (51.92, 4.48), "Vienna": (48.21, 16.38), "Bucharest": (44.44, 26.10), "Brussels": (50.85, 4.35),
          "Tokyo": (35.68, 139.75), "Osaka": (34.68, 135.50), "Nagoya": (35.17, 136.90), "Yokohama": (35.455, 139.632), "Hong Kong": (22.29, 114.17), "Shanghai": (31.23, 121.48), "Shenzhen": (22.54, 114.06), "Beijing": (39.91, 116.44), "Guangzhou": (23.12, 113.31), "Tianjin": (39.10, 117.22), "Wuhan": (30.59, 114.30), "Changsha": (28.20, 112.98), "Chongqing": (29.56, 106.57), "Nanjing": (32.06, 118.78), "Seoul": (37.54, 127.00), "Busan": (35.16, 129.13), "Pyongyang": (39.02, 125.75), "Taipei": (25.04, 121.55),
          "Singapore": (1.28, 103.85), "Kuala Lumpur": (3.15, 101.71), "Jakarta": (-6.21, 106.82), "Bangkok": (13.73, 100.53), "Manila (metropolitan area)": (14.56, 121.03), "Mumbai": (18.99, 72.83), "Dhaka": (23.76, 90.40), "Hanoi": (21.03, 105.82), "Ho Chi Minh City": (10.78, 106.71), "Dubai": (25.16, 55.24), "Abu Dhabi": (24.48, 54.36), "Doha": (25.31, 51.52), "Kuwait City": (29.37, 47.98), "Riyadh": (24.71, 46.67), "Tehran": (35.74, 51.41),
          "Sydney": (-33.87, 151.21), "Melbourne": (-37.82, 144.96), "Brisbane": (-27.47, 153.03), "Gold Coast": (-28.00, 153.43), "Perth": (-31.95, 115.86), "Auckland": (-36.85, 174.76), "Johannesburg": (-26.19, 28.05), "Nairobi": (-1.29, 36.82)}
KEEP = "Jersey City|New Jersey|Hoboken|Fort Lee|Guttenberg|North Bergen|Oakland|Miami Beach|Cambridge|Johor|Paris"
REGION = "Texas|Nevada|Ohio|Illinois|Florida|California|Georgia|Pennsylvania|Minnesota|Michigan|Queensland|Alberta|Colorado|Ontario|Louisiana|Iowa|Tennessee|Western Australia|Quebec|Oklahoma$|Maryland|New Jersey|New South Wales|North Carolina|Victoria|Emirate of|Virginia|Kentucky|Indiana|Missouri|Wisconsin|Washington$|Alabama|Arkansas|Kansas$|Nebraska|Connecticut|Massachusetts|British Columbia|Manitoba|Hawaii|Oregon|Arizona|Utah|South Carolina|Mississippi|New Mexico|Delaware|Rhode Island"
NOT_BUILT = ["Dubai Towers Doha", "Diamond Tower", "Pertamina Energy Tower", "San Francisco Transbay development", "Goldin Finance 117", "Baoneng Shenyang Global Financial Center", "Makkah Clock Royal Tower Hotel"]      # planned, stopped or unfinished; the last one is a part of Abraj Al Bait


def towers():
    d = bindings(RAW / "towers/towers.json")
    d["yr"] = pd.to_numeric(d.opened.fillna(d.built).str.extract(r"^(\d+)-")[0], errors="coerce")
    yr = d.groupby("x").yr.min()
    fl = pd.to_numeric(d.floors, errors="coerce").groupby(d.x).max()
    use = d.useLabel.map(USE).groupby(d.x).first()
    city = d[~d.cityLabel.fillna("").str.match("Texas|Nevada|Ohio|Illinois|New York$|Emirate of|Florida|California|Georgia|Pennsylvania|Minnesota|Michigan")].groupby("x").cityLabel.first()
    u = d.drop_duplicates("x").set_index("x")
    xy = u.c.str.extract(r"Point\(([-\d.eE]+) ([-\d.eE]+)\)").astype(float)
    h = metres("towers", "Q11303", "P2048").reindex(u.index)
    x = pd.DataFrame({"Tower": u.xLabel.str.strip(), "City": city.reindex(u.index).fillna("Not stated").replace({"Manhattan": "New York", "New York City": "New York", "Brooklyn": "New York", "Queens": "New York", "Kita-ku": "Osaka", "Ch\u016b\u014d-ku": "Not stated", "Minato-ku": "Tokyo", "Nishi-Shinjuku": "Tokyo", "Futian Subdistrict": "Shenzhen", "Jianwai Subdistrict": "Beijing", "Pudong New Area": "Shanghai", "Songpa District": "Seoul", "Yau Tsim Mong District": "Hong Kong", "Minato": "Tokyo", "Shinjuku": "Tokyo", "Chiyoda-ku": "Tokyo", "Chiyoda": "Tokyo", "Puteaux": "Paris (La D\u00e9fense)", "Courbevoie": "Paris (La D\u00e9fense)"}),
                      "Country": u.countryLabel.replace(COUNTRY).fillna("Not stated"), "Architect": u.archLabel.fillna("Not stated"), "Used_for": use.reindex(u.index).fillna("Not stated"), "Opened_year": yr.reindex(u.index), "Height_m": h.where(h.between(40, 830)).round(1), "Floors_count": fl.reindex(u.index).where(lambda q: q.between(8, 170))})
    x["Lon"], x["Lat"] = xy[0].round(2), xy[1].round(2)
    x = x[x.Opened_year.between(1880, 2026) & ~x.Tower.str.match(r"^Q\d+$") & ~x.Tower.isin(NOT_BUILT)].copy()
    x.loc[x.Tower.str.startswith("Torre BBVA"), "Floors_count"] = np.nan                                       # 157 floors in the source cannot be right
    lat, lon = (np.array([c[i] for c in CITIES.values()]) for i in (0, 1))
    a, b = x.Lat.to_numpy()[:, None], x.Lon.to_numpy()[:, None]
    km = np.hypot((a - lat) * 111.2, (b - lon) * 111.2 * np.cos(np.radians(a)))
    near = np.where(km.min(1) <= 11, np.array(list(CITIES))[km.argmin(1)], "")
    move = (near != "") & ~x.City.str.contains(KEEP)
    x["City"] = np.where(move, near, x.City.where(~x.City.str.match(REGION), "Not stated"))
    x.loc[(x.Height_m / x.Floors_count > 14) | (x.Height_m / x.Floors_count < 2.2), ["Height_m", "Floors_count"]] = np.nan
    x["Gone"] = np.where(u.gone.reindex(x.index).notna(), "Demolished or destroyed", "Standing, or not stated")
    x["Decade"] = (x.Opened_year // 10 * 10).astype(int)
    x["Opened_year"] = x.Opened_year.astype(int)
    x["Height_band"] = cut(x.Height_m, [0, 100, 150, 200, 300, 900], ["1 Up to 100 m", "2 100 to 150 m", "3 150 to 200 m", "4 200 to 300 m", "5 Over 300 m"])
    x["Cell"] = (x.Lon // 1 + 0.5).astype(str) + " / " + (x.Lat // 1 + 0.5).astype(str)
    n = x.groupby("Cell").Cell.transform("size")
    x["Cell_band"] = pd.cut(n, [0, 1, 5, 20, 9999], labels=["1 One tower", "2 2 to 5", "3 6 to 20", "4 Over 20"]).astype(str)
    dup = x.Tower.duplicated(keep=False)
    x.loc[dup, "Tower"] = x.Tower + " (" + x.City + ")"
    x["Floors_count"] = x.Floors_count.astype("Int64")
    print(x.notna().sum().to_dict(), x.Cell.nunique(), x.nlargest(14, "Height_m")[["Tower", "City", "Height_m", "Floors_count", "Opened_year"]].to_string(), x.City.value_counts().head(20).to_dict(), x.Country.value_counts().head(12).to_dict(), x.groupby("Decade").size().to_dict(), x.Gone.value_counts().to_dict())
    save(x.sort_values(["Country", "Tower"]), "towers.csv")


CAUSE = {0: "Not known", 1: "Earthquake", 2: "Earthquake, uncertain", 3: "Earthquake and landslide", 4: "Volcano", 5: "Volcano", 6: "Volcano", 7: "Volcano", 8: "Landslide", 9: "Weather", 10: "Explosion", 11: "Tide"}
SEA = {"Usa": "United States", "Usa Territory": "US territories", "Uk": "United Kingdom", "Uk Territory": "UK territories", "Solomon Is.": "Solomon Islands", "Holland": "Netherlands", "Congo, Drc": "DR Congo", "Naoero": "Nauru", "Korea": "South Korea"}


def waves():
    t = pd.DataFrame(json.load(open(RAW / "waves/tsunamis.json", encoding="utf-8")))
    v = pd.DataFrame(json.load(open(RAW / "waves/volcanoes.json", encoding="utf-8")))
    t = t[t.eventValidity >= 1]
    name = lambda s: s.fillna("Not stated").str.title().str.replace(r"\s*\(French Territory\)|, Rep\. Of|, Fed\. States Of", "", regex=True).str.replace(" And The ", " and the ").str.replace(" And ", " and ").replace(SEA)
    val = {1: "1 Very doubtful", 2: "2 Questionable", 3: "3 Probable", 4: "4 Definite"}
    a = pd.DataFrame({"Kind": "Tsunami", "Year": t.year, "Country": name(t.country), "Place": t.locationName.fillna("").str.title(), "Cause": t.causeCode.map(CAUSE).fillna("Not known"), "Certainty": t.eventValidity.map(val),
                      "Wave_m": t.maxWaterHeight, "Quake_magnitude": t.eqMagnitude, "Vei": np.nan, "Volcano_kind": "(tsunami)", "Deaths_count": t.deaths, "Lat": t.latitude, "Lon": t.longitude})
    b = pd.DataFrame({"Kind": "Volcanic eruption", "Year": v.year, "Country": name(v.country), "Place": v["name"], "Cause": "Volcano", "Certainty": "(eruption)", "Wave_m": np.nan, "Quake_magnitude": np.nan, "Vei": v.vei, "Volcano_kind": v.morphology,
                      "Deaths_count": v.deaths, "Lat": v.latitude, "Lon": v.longitude})
    x = pd.concat([a, b])
    x["Event"] = x.Place.str.slice(0, 60) + ", " + x.Year.abs().astype(str) + np.where(x.Year < 0, " BC", "")
    x["Period"] = cut(x.Year, [-9999, 0, 999, 1499, 1699, 1799, 1899, 1949, 1999, 2030], ["1 BC", "2 1 to 999", "3 1000 to 1499", "4 1500s and 1600s", "5 1700s", "6 1800s", "7 1900 to 1949", "8 1950 to 1999", "9 Since 2000"])
    x["Decade"] = (x.Year // 10 * 10).where(x.Year >= 1800).astype("Int64")
    x["Wave_band"] = cut(x.Wave_m, [-1, 0.5, 2, 5, 10, 30, 999], ["1 Up to 0.5 m", "2 0.5 to 2 m", "3 2 to 5 m", "4 5 to 10 m", "5 10 to 30 m", "6 Over 30 m"])
    x["Vei_text"] = x.Vei.map(lambda q: f"VEI {int(q)}" if q == q else "Not known")
    x["Cell"] = (x.Lon // 2 * 2 + 1).astype(str) + " / " + (x.Lat // 2 * 2 + 1).astype(str)
    x = x.dropna(subset=["Year"])
    print(x.groupby("Kind").Deaths_count.agg(["sum", "count"]), x.nlargest(12, "Deaths_count")[["Kind", "Event", "Country", "Deaths_count"]].to_string(), x.nlargest(6, "Wave_m")[["Event", "Wave_m"]].to_string(), x.Cell.nunique(), sorted(x.Country.unique())[:200])
    save(x, "waves.csv")


def fireballs():
    j = json.load(open(RAW / "fireballs/fireballs.json"))
    d = pd.DataFrame(j["data"], columns=j["fields"])
    for c in ("energy", "impact-e", "lat", "lon", "alt", "vel"):
        d[c] = pd.to_numeric(d[c])
    when = pd.to_datetime(d.date)
    x = pd.DataFrame({"Date": when.dt.normalize(), "Hour_utc": when.dt.hour, "Impact_kt": d["impact-e"], "Radiated_gj": d.energy * 10, "Altitude_km": d.alt, "Speed_km_s": d.vel, "Lat": d.lat * np.where(d["lat-dir"] == "S", -1, 1), "Lon": d.lon * np.where(d["lon-dir"] == "W", -1, 1)})
    x["Energy_band"] = pd.cut(x.Impact_kt, [0, 0.1, 0.3, 1, 5, 1e6], labels=["1 Up to 0.1 kt", "2 0.1 to 0.3 kt", "3 0.3 to 1 kt", "4 1 to 5 kt", "5 Over 5 kt"]).astype(str)
    x["Height_band"] = cut(x.Altitude_km, [0, 25, 30, 35, 40, 50, 999], ["1 Up to 25 km", "2 25 to 30 km", "3 30 to 35 km", "4 35 to 40 km", "5 40 to 50 km", "6 Over 50 km"])
    x["Speed_band"] = cut(x.Speed_km_s, [0, 13, 16, 20, 30, 99], ["1 Up to 13 km/s", "2 13 to 16 km/s", "3 16 to 20 km/s", "4 20 to 30 km/s", "5 Over 30 km/s"])
    x["Half"] = np.where(x.Lat.isna(), "Not known", np.where(x.Lat >= 0, "Northern hemisphere", "Southern hemisphere"))
    x["Located"] = np.where(x.Lat.isna(), "No position", "With a position")
    x["Month_name"] = when.dt.strftime("%m %b")
    x["Fireball"] = when.dt.strftime("%Y-%m-%d %H:%M") + " UTC"
    known = {"2013-02-15": "Chelyabinsk, Russia", "2018-12-18": "Bering Sea", "1994-02-01": "Marshall Islands", "2009-10-08": "South Sulawesi, Indonesia", "2016-02-06": "South Atlantic"}
    x["Place"] = when.dt.strftime("%Y-%m-%d").map(known).fillna("")
    x.loc[(x.Place != "") & (x.Impact_kt < 8), "Place"] = ""
    x["Fireball"] = np.where(x.Place != "", x.Fireball + ", " + x.Place, x.Fireball)
    print(x.nlargest(10, "Impact_kt")[["Fireball", "Impact_kt", "Lat", "Lon", "Speed_km_s", "Altitude_km"]].to_string(), x.groupby(x.Date.dt.year).size().to_dict(), x.Impact_kt.sum())
    save(x.drop(columns="Place"), "fireballs.csv")


FILM = {"Long métrage": "Feature film", "Série TV": "TV series", "Téléfilm": "TV film", "Série Web": "Web series"}


def films():
    d = pd.DataFrame(json.load(open(RAW / "films/films.json", encoding="utf-8")))
    a, b = pd.to_datetime(d.date_debut), pd.to_datetime(d.date_fin)
    nice = lambda s: s.fillna("Not stated").str.replace(r"\s+", " ", regex=True).str.strip().str.title().str.replace(r"(?<=['’])S\b", "s", regex=True)
    addr = d.adresse_lieu.fillna("not stated").str.lower().str.replace(r"\s+", " ", regex=True).str.split("/(?=\\D)", regex=True).str[0].str.replace(r",?\s*\b(75|9[1-5]|7[78])\d{3}\b.*$", "", regex=True).str.strip(" ,")
    street = addr.str.replace(r"^\d+\s*(bis|ter|quater|[a-dtpqv])?\s*([-/]\s*\d+\s*(bis|ter|[a-dt])?)*[,\s]+", "", regex=True)
    key = street.map(lambda q: re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", q).encode("ascii", "ignore").decode()).strip())
    street = street.groupby(key).transform(lambda q: q.value_counts().index[0])                                  # one spelling with or without accents
    z = d.ardt_lieu.fillna("")
    ar = pd.to_numeric(z.str.extract(r"^75[01](\d\d)$")[0], errors="coerce")
    x = pd.DataFrame({"Date": a.dt.normalize(), "Kind": d.type_tournage.map(FILM), "Title": nice(d.nom_tournage), "Director": nice(d.nom_realisateur), "Producer": nice(d.nom_producteur), "Place": street.str.title().str.slice(0, 60),
                      "District": np.where(ar.notna(), ar.fillna(0).astype(int).astype(str).str.zfill(2) + " arrondissement", "Outside Paris"), "Days_count": ((b - a).dt.days + 1).clip(1, 60)})
    if isinstance(d.geo_point_2d.dropna().iloc[0], dict):
        x["Lon"], x["Lat"] = d.geo_point_2d.map(lambda g: g["lon"] if isinstance(g, dict) else np.nan), d.geo_point_2d.map(lambda g: g["lat"] if isinstance(g, dict) else np.nan)
    x["Title"] = x.Title.str.replace(r"\s*[-/(]?\s*(Saison|Season|S)\s*0?\d+\)?.*$", "", regex=True, flags=re.I).str.strip(" -/(").replace("", "Not stated")
    x["Title"] = x.Title.replace({"10%": "Dix Pour Cent"})
    x["Place"] = x.Place.str.replace(r"\b(Iii|Ii|Iv|Xiii)\b", lambda q: q.group(0).upper(), regex=True).replace("Not Stated", "Not stated")
    for c in ("Title", "Director", "Producer"):
        x[c] = x[c].replace("Not Stated", "Not stated")
    x["Weekday"] = a.dt.dayofweek.map(lambda i: f"{int(i) + 1} {WD[int(i)]}" if i == i else "Not known")
    x["Month_name"] = a.dt.strftime("%m %b")
    s = 0.004
    x["Cell"] = ((x.Lon // (s * 1.5)) * s * 1.5).round(4).astype(str) + " / " + ((x.Lat // s) * s).round(4).astype(str)
    n = x.groupby("Cell").Cell.transform("size")
    x["Cell_band"] = pd.cut(n, [0, 4, 14, 39, 9999], labels=["1 1 to 4 shoots", "2 5 to 14", "3 15 to 39", "4 40 or more"]).astype(str)
    x[["Lon", "Lat"]] = x[["Lon", "Lat"]].round(4)
    x = x[x.Date.notna()]
    print(x.Date.min(), x.Date.max(), x.Cell.nunique(), x[["Title", "Director", "Producer", "Place"]].nunique().to_dict(), x.Lat.describe().to_dict(), x.Lon.describe().to_dict())
    for c in ("Title", "Director", "Place", "District", "Kind"):
        print(c, x[c].value_counts().head(14).to_dict())
    save(x, "films.csv")


def melbourne():
    d = pd.read_csv(RAW / "melbourne/counts.csv", usecols=["location_id", "sensing_date", "hourday", "pedestriancount"])
    s = pd.read_csv(RAW / "melbourne/sensors.csv").drop_duplicates("location_id").set_index("location_id")
    d = d.groupby(["location_id", "sensing_date", "hourday"]).pedestriancount.sum().reset_index()
    t = pd.to_datetime(d.sensing_date)
    day = d.groupby("sensing_date").pedestriancount.sum()
    print("days", len(day), day.nlargest(5).to_dict(), day.nsmallest(5).to_dict())
    d["Date"], d["Weekday"], d["Hour"] = t.dt.to_period("M").dt.to_timestamp(), t.dt.dayofweek.map(lambda i: f"{i + 1} {WD[i]}"), d.hourday
    g = d.groupby(["location_id", "Date", "Weekday", "Hour"]).pedestriancount.agg(["sum", "size"]).reset_index()
    x = pd.DataFrame({"Date": g.Date, "Sensor": g.location_id.map(s.sensor_description).fillna("Sensor " + g.location_id.astype(str)).str.replace(r"\s+", " ", regex=True).str.strip(), "Weekday": g.Weekday, "Hour": g.Hour,
                      "Part_of_day": pd.cut(g.Hour, [-1, 5, 9, 15, 19, 24], labels=["1 Night (0 to 5)", "2 Morning (6 to 9)", "3 Midday (10 to 15)", "4 Evening (16 to 19)", "5 Late (20 to 23)"]).astype(str),
                      "Day_kind": np.where(g.Weekday.str[0].astype(int) > 5, "Weekend", "Working day"), "People_count": g["sum"], "Hours_count": g["size"], "Lat": g.location_id.map(s.latitude).round(5), "Lon": g.location_id.map(s.longitude).round(5)})
    m = x.groupby("Sensor").People_count.sum() / x.groupby("Sensor").Hours_count.sum()
    b = pd.cut(m, [-1, 150, 400, 900, 1e9], labels=["1 Under 150 an hour", "2 150 to 400", "3 400 to 900", "4 Over 900"]).astype(str)
    x["Busy_band"] = x.Sensor.map(b)
    print(m.nlargest(10).round().to_dict(), x.Sensor.nunique(), x.People_count.sum())
    save(x, "melbourne.csv")


MAT = {"EBOOK": "E-book", "AUDIOBOOK": "Audiobook", "BOOK": "Printed book", "VIDEODISC": "DVD and Blu-ray", "SOUNDDISC": "CD", "SOUNDREC": "CD", "LARGEPRINT": "Printed book", "VIDEOCASS": "Video cassette", "SOUNDCASS": "Audio cassette", "MUSIC": "Music and films online", "MOVIE": "Music and films online",
       "SONG": "Music and films online", "TELEVISION": "Music and films online", "VIDEO": "Music and films online", "MAGAZINE": "Magazine online"}


def seattle():
    ms, ts = [], []
    for f in sorted(glob.glob(str(RAW / "seattle/*.json"))):
        j = json.load(open(f, encoding="utf-8"))
        ms.append(pd.DataFrame(j["months"]))
        ts.append(pd.DataFrame(j["titles"]).assign(y=int(Path(f).stem)))
    m, t = pd.concat(ms), pd.concat(ts)
    print("materials", m.assign(n=m.n.astype(int)).groupby("materialtype").n.sum().nlargest(30).to_dict())
    for q in (m, t):
        q["materialtype"] = q.materialtype.str.upper()
    k = lambda s, u: np.where(s.isin(list(MAT)), s.map(MAT), np.where(u == "Digital", "Other online", "Other things"))
    a = pd.DataFrame({"Date": pd.to_datetime(dict(year=m.checkoutyear.astype(int), month=m.checkoutmonth.astype(int), day=1)), "Way": m.usageclass.map({"Digital": "Online", "Physical": "From the shelf"}), "Kind": k(m.materialtype, m.usageclass), "Title": "(all titles)", "Author": "(all authors)", "Loans_count": m.n.astype(int), "Title_loans": 0})
    a = a.groupby(["Date", "Way", "Kind", "Title", "Author"]).sum().reset_index()
    c = t.title.fillna("").str.replace(r"\s*/.*$", "", regex=True).str.replace(r"\s*\((un)?abridged\)\s*", "", regex=True).str.replace(r"\s*[:;]\s*(a|the) (novel|memoir|thriller).*$", "", regex=True, flags=re.I).str.replace(r"\s*\[.*?\]\s*", " ", regex=True).str.strip(" .:")
    au = t.creator.fillna("").str.replace(r",?\s*(\d{4}|b\. \d{4})\b.*$", "", regex=True).str.strip(" ,.")
    au = au.map(lambda s: " ".join(reversed([q.strip() for q in s.split(",", 1)])) if s.count(",") == 1 else s)
    b = pd.DataFrame({"Date": pd.to_datetime(dict(year=t.y, month=1, day=1)), "Way": t.usageclass.map({"Digital": "Online", "Physical": "From the shelf"}), "Kind": k(t.materialtype, t.usageclass), "key": c.str.lower().str.replace(r"[^a-z0-9 ]", "", regex=True).str.strip(), "Title": c, "Author": au, "Loans_count": 0, "Title_loans": t.n.astype(int)})
    best = b.sort_values("Title_loans", ascending=False)
    b["Title"] = b.key.map(best.drop_duplicates("key").set_index("key").Title)
    b["Author"] = b.key.map(best[best.Author != ""].drop_duplicates("key").set_index("key").Author).fillna("(not stated)")
    b = b[~b.key.isin(["", "unknown title", "headphones", "spl hotspot  connecting seattle", "spl hotspot connecting seattle", "uncataloged folder or bag", "uncataloged folder or bag dwn", "uncataloged folder or bag bal"]) & ~b.key.str.contains("^flextech|laptop|hotspot|uncataloged|headphone|in building device")].groupby(["Date", "Way", "Kind", "Title", "Author"])[["Loans_count", "Title_loans"]].sum().reset_index()
    print(b.groupby(["Title", "Author"]).Title_loans.sum().nlargest(15), b.groupby("Author").Title_loans.sum().nlargest(12))
    save(pd.concat([a, b]), "seattle.csv")


def austin():
    i, o = (pd.read_csv(RAW / f"austin/{n}.csv", low_memory=False, keep_default_na=False) for n in ("intakes", "outcomes"))
    i["t"], o["t"] = pd.to_datetime(i.datetime.str[:19]), pd.to_datetime(o.datetime.str[:19])
    i, o = (q.drop_duplicates(["animal_id", "t"]).sort_values("t").reset_index(drop=True) for q in (i, o))
    o["t_out"] = o.t
    x = pd.merge_asof(i, o[["animal_id", "t", "t_out", "outcome_type", "outcome_subtype"]], on="t", by="animal_id", direction="forward")
    nxt = i.sort_values(["animal_id", "t"]).groupby("animal_id").t.shift(-1).reindex(x.index)
    late = nxt.notna() & (x.t_out > nxt)                                   # the outcome belongs to a later stay
    x.loc[late, ["t_out", "outcome_type", "outcome_subtype"]] = [pd.NaT, "", ""]
    num = pd.to_numeric(x.age_upon_intake.str.extract(r"(-?\d+)")[0], errors="coerce")
    unit = x.age_upon_intake.str.extract(r"(day|week|month|year)")[0].map({"day": 1 / 365, "week": 7 / 365, "month": 1 / 12, "year": 1})
    age = (num * unit).where(num >= 0)
    x["breed1"] = x.breed.str.replace(" Mix", "").str.split("/").str[0].str.strip().replace({"Pit Bull": "Pit Bull (as noted)", "Chihuahua Shorthair": "Chihuahua", "Chihuahua Longhair": "Chihuahua"})
    dog = x.animal_type == "Dog"
    top = set(x[dog].breed1.value_counts().index[:30])
    name = x.name.str.strip(" *").str.title()
    tn = {a: set(name[(x.animal_type == a) & (name != "")].value_counts().index[:25]) for a in ("Dog", "Cat")}
    col = x.color.str.split("/").str[0].str.replace(r" (Tabby|Tick|Merle|Brindle|Point|Smoke|Tiger)$", r" \1", regex=True)
    out = {"Adoption": "Adopted", "Rto-Adopt": "Back to the owner", "Return to Owner": "Back to the owner", "Transfer": "Moved to a partner", "Euthanasia": "Put down", "Died": "Died", "": "No outcome recorded"}
    stay = (x.t_out - x.t).dt.total_seconds() / 86400
    y = pd.DataFrame({"Date": x.t.dt.to_period("M").dt.to_timestamp(), "Animal": x.animal_type.replace({"Other": "Other animals", "Livestock": "Other animals"}), "Came_as": x.intake_type.replace({"Public Assist": "Public assistance", "Owner Surrender": "Given up by the owner", "Euthanasia Request": "Brought to be put down"}),
                      "Condition": x.intake_condition.where(x.intake_condition.isin(["Normal", "Injured", "Sick", "Nursing", "Neonatal", "Aged"]), "Other"), "Age_band": cut(age, [-1, 0.164, 0.5, 1, 3, 7, 40], ["1 Under 2 months", "2 2 to 6 months", "3 6 to 12 months", "4 1 to 3 years", "5 4 to 7 years", "6 8 years and over"]),
                      "Breed": np.where(dog, x.breed1.where(x.breed1.isin(top), "Other breeds"), "(not a dog)"), "Colour": col.where(col.isin(col.value_counts().index[:15]), "Other colours"),
                      "Name": [n if n in tn.get(a, ()) else "(other or no name)" for n, a in zip(name, x.animal_type)], "Outcome": x.outcome_type.map(out).fillna("Other").where(x.outcome_type.notna(), "No outcome recorded"), "Hour_in": x.t.dt.hour,
                      "Animals_count": 1, "Known_count": x.outcome_type.fillna("").ne("").astype(int), "Adopted_count": (x.outcome_type == "Adoption").astype(int), "Stay_sum": stay.where(stay.between(0, 1500)).fillna(0).round(1), "Stay_n": stay.between(0, 1500).astype(int), "Return_count": x.animal_id.duplicated().astype(int)})
    kk = [c for c in y.columns if not c.endswith(("_count", "_sum", "_n"))]
    print(x.t.min(), x.t.max(), len(x), y.Outcome.value_counts(normalize=True).round(3).to_dict(), y.groupby("Animal")[["Animals_count", "Adopted_count", "Stay_sum", "Stay_n"]].sum())
    save(y.groupby(kk).sum().reset_index(), "austin.csv")


CHAINS = {"McDonald's": r"mc ?donald", "KFC": r"\bkfc\b|kentucky fried", "Greggs": r"\bgreggs\b", "Subway": r"\bsubway\b", "Costa": r"\bcosta\b(?! del)", "Starbucks": r"starbucks", "Domino's": r"domino'?s? pizza|domino'?s\b", "Pizza Hut": r"pizza hut", "Papa Johns": r"papa john", "Nando's": r"nando'?s", "Burger King": r"burger king",
          "Pret A Manger": r"pret a manger", "Wetherspoon": r"wetherspoon", "Five Guys": r"five guys", "Tesco": r"\btesco\b", "Sainsbury's": r"sainsbury", "Aldi": r"\baldi\b", "Lidl": r"\blidl\b", "Asda": r"\basda\b", "Morrisons": r"\bmorrisons\b", "Co-op": r"\bco-?op\b|co-operative food", "Premier Inn": r"premier inn", "Wagamama": r"wagamama", "PizzaExpress": r"pizza ?express"}


def hygiene():
    rows = []
    for f in sorted(glob.glob(str(RAW / "hygiene/*.xml"))):
        for e in ET.parse(f).getroot().iter("EstablishmentDetail"):
            g = lambda t: (e.findtext(t) or "").strip()
            rows.append((g("BusinessName"), g("BusinessType"), g("RatingValue"), g("RatingDate")[:10], g("LocalAuthorityName"), g("PostCode"), e.findtext("Scores/Hygiene"), e.findtext("Scores/Structural"), e.findtext("Scores/ConfidenceInManagement")))
    d = pd.DataFrame(rows, columns=["name", "Business_type", "rating", "date", "Authority", "pc", "h", "s", "c"])
    print(len(d), d.rating.value_counts().to_dict(), d.Business_type.value_counts().to_dict(), d.Authority.nunique(), d.date.min(), d.date.max())
    low = d.name.str.lower()
    d["Chain"] = "(not a listed chain)"
    for n, p in CHAINS.items():
        d.loc[low.str.contains(p, regex=True), "Chain"] = n
    area = d.pc.str.extract(r"^([A-Z]{1,2})\d")[0].fillna("?")
    wales = set("CF LD LL NP SA".split())
    lon = set("E EC N NW SE SW W WC BR CR DA EN HA IG KT RM SM TW UB".split())
    d["Part"] = np.where(area == "BT", "Northern Ireland", np.where(area.isin(wales), "Wales", np.where(area.isin(lon), "London and around", np.where(area == "?", "Address not public", "Rest of England"))))
    r = pd.to_numeric(d.rating, errors="coerce")
    scot = d.groupby("Authority").rating.transform(lambda q: q.str.startswith(("Pass", "Improvement")).any())
    d.loc[scot, "Part"] = "Scotland"
    d["Rating"] = np.where(r.notna(), r.fillna(0).astype(int).astype(str), np.where(d.rating.str.startswith("Pass"), "Pass (Scotland)", np.where(d.rating.str.startswith("Improvement"), "Improvement required (Scotland)", "Not rated")))
    y = pd.to_numeric(d.date.str[:4], errors="coerce")
    d["Year"] = np.where(r.notna(), y.clip(lower=2015).fillna(0), 0).astype(int)
    for a, b in (("Hygiene_sum", "h"), ("Building_sum", "s"), ("Management_sum", "c")):
        d[a] = pd.to_numeric(d[b], errors="coerce").where(r.notna()).fillna(0).astype(int)
    d["Scored_count"] = (pd.to_numeric(d.h, errors="coerce").notna() & r.notna()).astype(int)
    d["Places_count"], d["Rated_count"], d["Rating_sum"] = 1, r.notna().astype(int), r.fillna(0).astype(int)
    d["Bad_count"], d["Top_count"] = (r <= 2).astype(int), (r == 5).astype(int)
    k = ["Authority", "Part", "Business_type", "Chain", "Rating", "Year"]
    save(d.groupby(k)[["Places_count", "Rated_count", "Rating_sum", "Bad_count", "Top_count", "Scored_count", "Hygiene_sum", "Building_sum", "Management_sum"]].sum().reset_index(), "hygiene.csv")


globals()[what]()
