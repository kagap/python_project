"""Round 17: clean tables for the six reports from the pickles of load.py. python prep.py RAW OUT dogs|rescues|wars|himalaya|strikes|trees"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT, what = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
MONTHS = ["01 Jan", "02 Feb", "03 Mar", "04 Apr", "05 May", "06 Jun", "07 Jul", "08 Aug", "09 Sep", "10 Oct", "11 Nov", "12 Dec"]
DAYS = ["1 Monday", "2 Tuesday", "3 Wednesday", "4 Thursday", "5 Friday", "6 Saturday", "7 Sunday"]


def save(x, name):
    x.to_csv(OUT / name, index=False, encoding="utf-8", lineterminator="\n", date_format="%Y-%m-%d")
    print(name, x.shape, list(x.columns))


# the 42 neighbourhoods of the city health department, by ZIP code
HOODS = """Bronx|Central Bronx:10453 10457 10460;Bronx Park and Fordham:10458 10467 10468;High Bridge and Morrisania:10451 10452 10456;Hunts Point and Mott Haven:10454 10455 10459 10474;Kingsbridge and Riverdale:10463 10471;Northeast Bronx:10466 10469 10470 10475;Southeast Bronx:10461 10462 10464 10465 10472 10473
Brooklyn|Central Brooklyn:11212 11213 11216 11233 11238;Bay Ridge and Bensonhurst:11209 11214 11228;Borough Park:11204 11218 11219 11230;Canarsie and Flatlands:11234 11236 11239;Coney Island and Sheepshead Bay:11223 11224 11229 11235;Downtown Brooklyn and Park Slope:11201 11205 11215 11217 11231;Flatbush:11203 11210 11225 11226;East New York:11207 11208;Greenpoint and Williamsburg:11211 11222 11249;Sunset Park:11220 11232;Bushwick:11206 11221 11237
Manhattan|Central Harlem:10026 10027 10030 10037 10039;Chelsea and Clinton:10001 10011 10018 10019 10020 10036;East Harlem:10029 10035;Gramercy Park and Murray Hill:10010 10016 10017 10022;Greenwich Village and Soho:10012 10013 10014;Lower Manhattan:10004 10005 10006 10007 10038 10280 10282;Lower East Side:10002 10003 10009;Upper East Side:10021 10028 10044 10065 10075 10128;Upper West Side:10023 10024 10025 10069;Inwood and Washington Heights:10031 10032 10033 10034 10040
Queens|Northeast Queens:11361 11362 11363 11364;Flushing:11354 11355 11356 11357 11358 11359 11360;Fresh Meadows:11365 11366 11367;Jamaica:11412 11423 11432 11433 11434 11435 11436;Astoria and Long Island City:11101 11102 11103 11104 11105 11106 11109;Forest Hills and Ridgewood:11374 11375 11379 11385;Rockaways:11691 11692 11693 11694 11695 11697;Southeast Queens:11001 11004 11005 11040 11411 11413 11422 11426 11427 11428 11429;Southwest Queens:11414 11415 11416 11417 11418 11419 11420 11421;Elmhurst and Corona:11368 11369 11370 11372 11373 11377 11378
Staten Island|North Shore:10301 10302 10303 10304 10305 10310;Mid-Island:10314;South Shore:10306 10307 10308 10309 10312"""


SAME_BREED = {"Bull Dog, French": "French Bulldog", "Bull Dog, English": "Bulldog", "English Bulldog": "Bulldog", "Bull Dog, American": "American Bulldog", "American Bull Dog": "American Bulldog", "German Shepherd": "German Shepherd Dog", "Pitbull": "Pit Bull"}


def dogs():
    d = pd.read_pickle(RAW / "dogs/dogs.pkl")
    key = ["animalname", "animalgender", "animalbirth", "breedname", "zipcode"]
    d["animalname"] = d.animalname.str.strip().str.upper()
    d = d.sort_values(["extract_year", "licenseissueddate"])
    first = d.groupby(key, dropna=False).licenseissueddate.transform("min")
    d["First"] = first
    d = d.drop_duplicates(key, keep="last")
    zips = {z: (b.split("|")[0], h.split(":")[0]) for b in HOODS.splitlines() for h in b.split("|")[1].split(";") for z in h.split(":")[1].split()}
    d["Borough"] = d.zipcode.map(lambda z: zips.get(z, ("Outside or unknown",))[0])
    d["Neighbourhood"] = d.zipcode.map(lambda z: zips.get(z, ("", "Outside or unknown"))[1])
    n = d.animalname
    bad = n.str.fullmatch(r"(UNKNOWN|NAME NOT PROVIDED|NAME|NONE|NO NAME|N/?A|NOT PROVIDED|UNKNOW|DOG|PUPPY|TEST|UNNAMED|TBD|X+|\W*|.)") | n.str.contains(r"\d")
    bad = bad | n.isin(["NOT", "NO NAME", "NONAME", "NOTHING"]) | n.str.startswith("UNKNOWN", na=False)          # NOT is what is left of "not provided"
    d["Name"] = np.where(bad, "No name given", n.str.title().str.replace("'S", "'s"))
    b = d.breedname.str.strip()
    b = b.str.replace("American Pit Bull Mix / Pit Bull Mix", "Pit Bull Crossbreed").str.replace("American Pit Bull Terrier/Pit Bull", "Pit Bull")
    cross = b.str.contains(r"cross|\bmix\b", case=False)
    base = b.str.replace(r"\s*(crossbreed|cross|\bmix\b)\s*", "", regex=True, case=False).str.strip(" ,/")
    base = base.str.title().str.replace("'S", "'s").replace(SAME_BREED).str.replace(r"^(Poodle|Schnauzer|Dachshund)\b.*", r"\1", regex=True).replace({"Miniature Schnauzer": "Schnauzer", "": "Not stated"})
    d["Kind"] = np.where(b.str.lower().isin(["unknown", "", "not provided", "not"]), "Not stated", np.where(cross, "Crossbreed", "Pure breed"))
    d["Breed"] = np.where(d.Kind == "Not stated", "Not stated", base)
    y = pd.to_numeric(d.animalbirth, errors="coerce")
    d["Birth_year"] = y.where((y >= 1995) & (y <= 2025)).astype("Int64")
    d["Birth_band"] = pd.cut(y, [1994, 2004, 2009, 2014, 2019, 2025], labels=["1 Before 2005", "2 2005 to 2009", "3 2010 to 2014", "4 2015 to 2019", "5 2020 to 2025"]).astype(str).replace("nan", "6 Unknown").fillna("6 Not known")
    d["Sex"] = d.animalgender.map({"M": "Male", "F": "Female"}).fillna("Not stated")
    d["First_year"] = d.First.str[:4].astype(int)
    d["Active"] = np.where(d.extract_year == d.extract_year.max(), "In the newest list", "Only in older lists")
    g = d.groupby(["Borough", "Neighbourhood", "Breed", "Kind", "Name", "Sex", "Birth_year", "Birth_band", "First_year", "Active"], dropna=False).size().rename("Dogs_count").reset_index()
    save(g, "dogs.csv")


def rescues():
    a = pd.read_pickle(RAW / "lfb/animals.pkl")
    group = a.AnimalGroupParent.str.strip().str.capitalize()
    group = group.replace({"Pigeon": "Bird", "Budgie": "Bird", "Lamb": "Sheep", "Bull": "Cow"})
    group = group.where(~group.str.startswith("Unknown"), "Not recorded")
    small = ["Rabbit", "Snake", "Hamster", "Ferret", "Hedgehog", "Lizard", "Fish", "Tortoise", "Rat"]
    farm = ["Cow", "Sheep", "Goat"]
    t = pd.to_datetime(a.DateTimeOfCall)
    cost = pd.to_numeric(a["IncidentNotionalCost(£)"], errors="coerce")
    b = a.Borough.fillna("Not recorded").str.strip().str.title().str.replace(" And ", " and ").str.replace(" Upon ", " upon ")
    boroughs = set(b.value_counts()[lambda s: s > 40].index)
    x = pd.DataFrame({
        "Date": t.dt.normalize(), "Hour": t.dt.hour, "Hour_block": pd.cut(t.dt.hour, [-1, 5, 8, 11, 14, 17, 20, 23], labels=["1 00 to 05", "2 06 to 08", "3 09 to 11", "4 12 to 14", "5 15 to 17", "6 18 to 20", "7 21 to 23"]).astype(str),
        "Weekday": t.dt.weekday.map(lambda i: DAYS[i]), "Season": t.dt.month.map(lambda m: ["1 Winter", "2 Spring", "3 Summer", "4 Autumn"][m % 12 // 3]),
        "Animal": group, "Animal_group": np.where(group.isin(small), "Small pets and others", np.where(group.isin(farm), "Farm animals", group)),
        "Rescue_type": a.SpecialServiceTypeCategory.map({"Animal rescue from height": "From a height", "Animal rescue from below ground": "From below ground", "Animal rescue from water": "From water", "Other animal assistance": "Trapped or other help"}),
        "Place": a.PropertyCategory.str.strip().replace({"Outdoor Structure": "Outdoor structure", "Non Residential": "Other building", "Road Vehicle": "Vehicle", "Dwelling": "Home", "Other Residential": "Other building"}),
        "Property": a.PropertyType.str.strip(), "Borough": b.where(b.isin(boroughs), "Outside London"), "Station": a.StnGroundName,
        "What_happened": a.FinalDescription.astype(str).str.strip().str.capitalize().str.slice(0, 120).replace({"Redacted": "(withheld by the source)"}),
        "Cost_gbp": cost, "Engine_hours": pd.to_numeric(a.PumpHoursTotal, errors="coerce"),
        "East_km": a.Easting_rounded / 1000, "North_km": a.Northing_rounded / 1000})
    x["Cell"] = (x.East_km // 1).astype(int).astype(str) + "-" + (x.North_km // 1).astype(int).astype(str)
    x["Calendar"] = t.dt.month.map(lambda m: MONTHS[m - 1])
    x["Cell_band"] = pd.cut(x.groupby("Cell").Cell.transform("size"), [0, 4, 9, 19, 9999], labels=["1 One to four", "2 Five to nine", "3 Ten to nineteen", "4 Twenty and over"]).astype(str)
    save(x.sort_values("Date"), "rescues.csv")


def wars():
    g = pd.read_pickle(RAW / "ucdp/ged.pkl")
    c = g.country.str.replace(r"\s*\((?:Zaire|Burma|North Yemen|Soviet Union|Kampuchea|Rhodesia|Swaziland)[^)]*\)", "", regex=True)
    name = g.conflict_name.fillna(g.dyad_name).str.replace(": Government", " (government)", regex=False).str.replace(" (Zaire)", "", regex=False).str.replace(" (North Yemen)", "", regex=False).str.replace(" (Ceylon)", "", regex=False).str.replace(" (Soviet Union)", "", regex=False)
    x = pd.DataFrame({"Date": pd.to_datetime(g.date_start.str[:7] + "-01"), "Region": g.region, "Country": c,
                      "Violence": g.type_of_violence.map({1: "War with a state", 2: "Between armed groups", 3: "Attacks on civilians"}), "Conflict": name,
                      "Lat": np.floor(g.latitude / 2) * 2 + 1, "Lon": np.floor(g.longitude / 2) * 2 + 1, "Events_count": 1, "Deaths_best": g.best, "Deaths_low": g.low, "Deaths_high": g.high,
                      "Civilians": g.deaths_civilians, "Unknown_side": g.deaths_unknown})
    x["Decade"] = pd.cut(x.Date.dt.year, [1988, 1999, 2009, 2019, 2026], labels=["1989 to 1999", "2000 to 2009", "2010 to 2019", "2020 to 2025"]).astype(str)
    x["Date"] = pd.to_datetime(g.year.astype(str) + "-" + x.Date.dt.month.astype(str).str.zfill(2) + "-01")      # the year of the source, also for events that run over New Year
    x["Cell"] = x.Lat.astype(str) + ";" + x.Lon.astype(str)
    x["Cell_band"] = pd.cut(x.groupby("Cell").Deaths_best.transform("sum"), [-1, 99, 999, 9999, 1e9], labels=["1 Under 100 deaths", "2 100 to 999", "3 1,000 to 9,999", "4 10,000 and over"]).astype(str)
    k = ["Date", "Decade", "Region", "Country", "Violence", "Conflict", "Cell", "Cell_band", "Lat", "Lon"]
    save(x.groupby(k, dropna=False)[["Events_count", "Deaths_best", "Deaths_low", "Deaths_high", "Civilians", "Unknown_side"]].sum().reset_index(), "wars.csv")


CAUSE = {"1": "Altitude sickness", "2": "Exhaustion", "3": "Exposure and cold", "4": "Fall", "5": "Crevasse", "6": "Icefall collapse", "7": "Avalanche", "8": "Falling rock or ice", "9": "Disappearance", "10": "Other illness", "11": "Other", "12": "Unknown"}


def himalaya():
    m, e, p = (pd.read_pickle(RAW / f"himalaya/{t}.pkl") for t in ("members", "exped", "peaks"))
    m = m[m.MYEAR.astype(int) > 0]
    pk = p.set_index("PEAKID")
    h = m.PEAKID.map(pk.HEIGHTM).astype(int)
    host = e.drop_duplicates(["EXPID", "YEAR"]).set_index(["EXPID", "YEAR"]).HOST
    hs = pd.Series([host.get(k, "0") for k in zip(m.EXPID, m.MYEAR)], index=m.index)
    yes = lambda c: m[c].eq("T")
    age = pd.to_numeric(m.CALCAGE, errors="coerce").where(lambda s: s > 0)
    nation = m.CITIZEN.str.split("/").str[0].str.strip().replace({"USSR": "Soviet Union", "W Germany": "Germany", "S Korea": "South Korea", "N Korea": "North Korea", "": "Not recorded", "?": "Not recorded"})
    dh = m.DEATHHGTM.astype(int)
    above = ~(yes("BCONLY") | yes("NOTTOBC"))
    x = pd.DataFrame({
        "Climb_year": m.MYEAR.astype(int), "Decade": (m.MYEAR.astype(int) // 10 * 10).clip(lower=1940).map(lambda d: "1905 to 1949" if d == 1940 else f"{d}s"),
        "Season": m.MSEASON.map({"1": "1 Spring", "2": "2 Summer", "3": "3 Autumn", "4": "4 Winter"}),
        "Expedition": m.EXPID + "-" + m.MYEAR, "Peak": m.PEAKID.map(pk.PKNAME), "Height_m": h,
        "Height_class": pd.cut(h, [0, 5999, 6999, 7999, 9000], labels=["4 Under 6,000 m", "3 6,000 to 6,999 m", "2 7,000 to 7,999 m", "1 8,000 m and over"]).astype(str),
        "Region": m.PEAKID.map(pk.REGION).map({"1": "Kangchenjunga", "2": "Khumbu and Makalu", "3": "Langtang", "4": "Manaslu and Ganesh", "5": "Annapurna", "6": "Dhaulagiri", "7": "Far west"}),
        "Side": hs.map({"1": "Nepal", "2": "China", "3": "India"}).fillna("Not recorded"), "Nation": nation,
        "Role": np.where(yes("HIRED"), "Hired staff", "Paying or club member"), "Sex": m.SEX.map({"M": "Men", "F": "Women"}).fillna("Not recorded"), "Age": age.astype("Int64"),
        "Age_band": pd.cut(age, [0, 19, 29, 39, 49, 59, 99], labels=["1 Under 20", "2 20 to 29", "3 30 to 39", "4 40 to 49", "5 50 to 59", "6 60 and over"]).astype(str).replace("nan", "7 Unknown"),
        "Above_camp": above.astype(int), "Summit_count": (yes("MSUCCESS") & above).astype(int), "Oxygen": np.where(yes("MO2USED"), "With bottled oxygen", "Without"),
        "Death_count": yes("DEATH").astype(int), "Death_above": (yes("DEATH") & above).astype(int),
        "Death_cause": np.where(yes("DEATH"), m.DEATHTYPE.map(CAUSE).fillna("Unknown"), "Survived"),
        "Death_height": np.where(~yes("DEATH"), "Survived", pd.cut(dh.where(dh > 0), [0, 4999, 5999, 6999, 7999, 9000], labels=["1 Under 5,000 m", "2 5,000 to 5,999 m", "3 6,000 to 6,999 m", "4 7,000 to 7,999 m", "5 8,000 m and over"]).astype(str)),
    }).replace({"Death_height": {"nan": "6 Not recorded"}})
    x["Age_band"] = x.Age_band.where(x.Age_band.ne("nan") & x.Age_band.notna(), "7 Not known")
    x["Death_height"] = x.Death_height.where(x.Death_height.ne("nan") & x.Death_height.notna(), "6 Height not known")
    x = x.sort_values(["Climb_year", "Expedition"]).drop(columns="Age")
    x["Expedition"] = pd.factorize(x.Expedition)[0] + 1          # a running number: the source has no licence for reuse, so nothing here leads back to a person
    save(x, "himalaya.csv")


def strikes():
    f = pd.read_pickle(RAW / "faa/strikes.pkl").drop_duplicates("INDEX_NR")
    n = lambda c: pd.to_numeric(f[c], errors="coerce")
    d = pd.to_datetime(f.INCIDENT_DATE)
    port = f.AIRPORT.str.strip()
    short = {"INTL": "International", "ARPT": "", "AIRPORT": "", "NATL": "National", "FLD": "Field", "RGNL": "Regional", "MUNI": "Municipal"}
    nice = {a: re.sub(r"\s+", " ", " ".join(short.get(w, w.title()) for w in a.split())).strip().replace("O'Hare", "O'Hare") for a in port.unique()}
    top = set(port[~port.isin(["UNKNOWN", ""])].value_counts().index[:80])
    sp = f.SPECIES.str.strip()
    unk = sp.str.startswith("Unknown") | sp.eq("")
    mammal = f.SPECIES_ID.astype(str).str.match(r"^[123]")          # the codes of birds start with a letter
    h = n("HEIGHT")
    cost = (n("COST_REPAIRS_INFL_ADJ").fillna(0) + n("COST_OTHER_INFL_ADJ").fillna(0))
    big = cost >= 1_000_000
    label = np.where(big, f.INCIDENT_DATE + " " + f.OPERATOR.str.title() + ", " + f.AIRCRAFT.astype(str), "Smaller or no cost")
    hr = pd.to_numeric(f.TIME.str[:2], errors="coerce")
    x = pd.DataFrame({
        "Date": d.dt.to_period("M").dt.start_time, "Calendar": d.dt.month.map(lambda m: MONTHS[m - 1]), "Airport": np.where(port.isin(top), port.map(nice), np.where(port.eq("UNKNOWN") | port.eq(""), "Airport not known", "Other airports")), "State": f.STATE.replace("", "Not known"),
        "Species": np.where(unk, "Not identified", sp), "Animal_kind": np.where(unk, "Not identified", np.where(mammal, "Mammal or other", "Bird")), "Animal_size": f.SIZE.replace("", "Not known"),
        "Phase": f.PHASE_OF_FLIGHT.replace({"": "Not known", "Take-off Run": "2 Take-off run", "Climb": "3 Climb", "En Route": "4 En route", "Descent": "5 Descent", "Approach": "6 Approach", "Landing Roll": "7 Landing roll"}),
        "Time_of_day": f.TIME_OF_DAY.replace({"": "Not known", "Dawn": "1 Dawn", "Day": "2 Day", "Dusk": "3 Dusk", "Night": "4 Night"}),
        "Height_band": np.where(h.isna(), "Not known", pd.cut(h, [-1, 0, 500, 1500, 3500, 10000, 60000], labels=["1 On the ground", "2 Up to 500 ft", "3 501 to 1,500 ft", "4 1,501 to 3,500 ft", "5 3,501 to 10,000 ft", "6 Over 10,000 ft"]).astype(str)),
        "Damaged": np.where(f.INDICATED_DAMAGE == 1, "Damage", "No damage reported"), "Costly_strike": label, "Strikes_count": 1, "Damage_count": f.INDICATED_DAMAGE, "Cost_usd": cost.round(), "Injured": n("NR_INJURIES").fillna(0).astype(int), "Killed": n("NR_FATALITIES").fillna(0).astype(int)})
    keep = {"2 Take-off run", "3 Climb", "4 En route", "5 Descent", "6 Approach", "7 Landing roll", "Not known"}
    x["Phase"] = x.Phase.where(x.Phase.isin(keep), "8 Parked, taxi and other")
    k = [c for c in x.columns if c not in ("Strikes_count", "Damage_count", "Cost_usd", "Injured", "Killed")]
    save(x.groupby(k)[["Strikes_count", "Damage_count", "Cost_usd", "Injured", "Killed"]].sum().reset_index(), "strikes.csv")


KIND = """Platanus:Plane Aesculus:Horse_chestnut Tilia:Lime Acer:Maple Styphnolobium:Pagoda_tree Prunus:Cherry_and_plum Quercus:Oak Fraxinus:Ash Celtis:Hackberry Pinus:Pine Pyrus:Pear Carpinus:Hornbeam Corylus:Turkish_hazel
Malus:Apple Populus:Poplar Taxus:Yew Ulmus:Elm Gleditsia:Honey_locust Robinia:Black_locust Betula:Birch Fagus:Beech Magnolia:Magnolia Cercis:Judas_tree Paulownia:Paulownia Ostrya:Hop_hornbeam Juglans:Walnut Ginkgo:Ginkgo
Chamaecyparis:False_cypress Cedrus:Cedar Liriodendron:Tulip_tree Lagerstroemia:Crape_myrtle Koelreuteria:Golden_rain_tree Liquidambar:Sweetgum Zelkova:Zelkova Alnus:Alder Toona:Chinese_toon Parrotia:Persian_ironwood
Ailanthus:Tree_of_heaven Pterocarya:Wingnut Morus:Mulberry Cupressus:Cypress Amelanchier:Serviceberry Ligustrum:Privet Cornus:Dogwood Crataegus:Hawthorn Catalpa:Catalpa Sorbus:Rowan Albizia:Silk_tree Ilex:Holly Salix:Willow
Thuja:Thuja Gymnocladus:Coffee_tree Trachycarpus:Palm Olea:Olive Picea:Spruce Castanea:Sweet_chestnut Metasequoia:Dawn_redwood Sequoia:Sequoia Sequoiadendron:Sequoia Abies:Fir Ficus:Fig"""
KIND = {a: b.replace("_", " ") for a, b in (w.split(":") for w in KIND.split())}


def trees():
    t = pd.read_pickle(RAW / "paris/trees.pkl")
    kind = t.genre.map(KIND).fillna("Other kinds").where(t.genre.ne("Non spécifié") & t.genre.notna(), "Not stated")
    sp = t.espece.fillna("sp.").str.strip()
    latin = (t.genre.fillna("Not stated") + " " + sp.where(~sp.isin(["sp.", "n. sp."]), "(species not given)")).where(kind.ne("Not stated"), "Not stated")
    a = t.arrondissement
    no = a.str.extract(r"PARIS (\d+)E")[0].fillna("0").astype(int)
    suffix = no.map(lambda i: {1: "1st", 2: "2nd", 3: "3rd"}.get(i, f"{i}th"))
    district = (suffix + " district").where(no > 0, a.map({"BOIS DE VINCENNES": "Bois de Vincennes", "BOIS DE BOULOGNE": "Bois de Boulogne", "SEINE-SAINT-DENIS": "Seine-Saint-Denis", "VAL-DE-MARNE": "Val-de-Marne", "HAUTS-DE-SEINE": "Hauts-de-Seine"}).fillna(a))
    high = t.hauteurenm.where(t.hauteurenm.between(1, 45))         # 0 means not measured; three trees of over 45 m are typing errors
    girth = t.circonferenceencm.where(t.circonferenceencm.between(1, 800))
    lat, lon = (t.geo_point_2d.str.split(",").str[i].astype(float) for i in (0, 1))
    la, lo = np.floor(lat / 0.0018), np.floor(lon / 0.00274)       # blocks of about 200 by 200 metres
    x = pd.DataFrame({"Tree": kind, "Species": latin, "District": district,
                      "Place": t.domanialite.map({"Alignement": "Street", "Jardin": "Park or garden", "CIMETIERE": "Cemetery", "DASCO": "School", "PERIPHERIQUE": "Ring road", "DJS": "Sports ground", "DFPE": "Nursery"}).fillna("Other"),
                      "Stage": t.stadedeveloppement.map({"Jeune (arbre)": "1 Young", "Jeune (arbre)Adulte": "2 Young adult", "Adulte": "3 Adult", "Mature": "4 Mature"}).fillna("5 Not stated"),
                      "Height_band": pd.cut(high, [0, 5, 10, 15, 20, 25, 45], labels=["1 Up to 5 m", "2 6 to 10 m", "3 11 to 15 m", "4 16 to 20 m", "5 21 to 25 m", "6 Over 25 m"]).astype(object).fillna("7 Not measured"),
                      "Remarkable": np.where(t.remarquable.eq("OUI"), "Yes", "No"),
                      "Address": np.where(t.remarquable.eq("OUI"), t.adresse.str.split(" / ").str[0].str.title(), "(only for remarkable trees)"),
                      "Cell": la.astype(int).astype(str) + "-" + lo.astype(int).astype(str), "Lat": ((la + 0.5) * 0.0018).round(5), "Lon": ((lo + 0.5) * 0.00274).round(5)})
    top = x.groupby("Cell").Tree.agg(lambda s: s.value_counts().index[0])
    five = ["Plane", "Horse chestnut", "Lime", "Maple", "Pagoda tree"]
    x["Main_tree"] = x.Cell.map(top).where(lambda s: s.isin(five), "Another tree")
    k = list(x.columns)
    x = x.assign(Trees_count=1, Height_sum=high.fillna(0), Height_n=high.notna().astype(int), Girth_sum=girth.fillna(0), Girth_n=girth.notna().astype(int), Height_top=high, Girth_top=girth)
    how = {c: "sum" for c in ("Trees_count", "Height_sum", "Height_n", "Girth_sum", "Girth_n")} | {"Height_top": "max", "Girth_top": "max"}
    x = x.groupby(k).agg(how).reset_index()
    for c in ("Height_sum", "Girth_sum", "Height_top", "Girth_top"):
        x[c] = x[c].astype("Int64")
    save(x, "trees.csv")
    print("cells", x.Cell.nunique(), "trees", x.Trees_count.sum())


if __name__ == "__main__":
    globals()[what]()
