"""Round 22: the clean table of the French sports licences. python -I prep_FrenchSports.py RAW_DIR CLEAN_DIR"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "FrenchSports", Path(sys.argv[2])
YEARS = (2019, 2021, 2023)
# English names of the single-sport federations with more than 25,000 licences in 2023; the others are "Smaller sports"
SPORT = {"111": "Football", "123": "Tennis", "109": "Horse riding", "105": "Basketball", "115": "Handball", "117": "Judo", "132": "Golf", "119": "Swimming", "133": "Rugby", "113": "Gymnastics", "128": "Sailing", "101": "Athletics", "242": "Pétanque", "125": "Shooting", "229": "Karate", "245": "Hiking", "103": "Badminton", "124": "Table tennis",
         "129": "Volleyball", "221": "Diving", "135": "Climbing", "108": "Cycling, racing", "218": "Cycling, touring", "271": "Alpine clubs", "121": "Skiing", "139": "Dance", "249": "Lifesaving", "126": "Archery", "136": "Roller skating", "220": "Chess", "233": "Motorcycling", "106": "Boxing", "127": "Triathlon", "261": "Kickboxing", "212": "French boxing",
         "110": "Fencing", "122": "Taekwondo", "206": "Motor sport", "102": "Rowing", "211": "Boules, other", "107": "Canoeing", "202": "Flying", "209": "Clay shooting", "258": "Paragliding", "112": "Ice skating", "118": "Wrestling"}
AGE = ["01 to 4", "05 to 9", "10 to 14", "15 to 19", "20 to 24", "25 to 29", "30 to 34", "35 to 39", "40 to 44", "45 to 49", "50 to 54", "55 to 59", "60 to 64", "65 to 69", "70 to 74", "75 to 79", "80 and over"]
SRC = ["1 à 4", "5 à 9", "10 à 14", "15 à 19", "20 à 24", "25 à 29", "30 à 34", "35 à 39", "40 à 44", "45 à 49", "50 à 54", "55 à 59", "60 à 64", "65 à 69", "70 à 74", "75 à 79", "80 à 99"]
KIND = {"1": "One sport", "2": "One sport", "4": "Many sports", "5": "Disabled people", "6": "School and university"}
RECODE = {"134": "229", "219": "139", "222": "140", "252": "141", "401": "271"}          # the same federations (karate, dance, American football, squash, Alpine clubs) under a new code
STEP = 0.2


def read(y):
    d = pd.read_csv(RAW / f"lic-data-{y}.csv", sep=";", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    d["Code"] = d.Code.replace(RECODE)
    n = [c for c in d.columns if c.startswith(("F - ", "H - ", "NR - "))]
    d[n + ["Total"]] = d[n + ["Total"]].apply(pd.to_numeric)
    d["F"], d["H"] = d[[c for c in n if c[0] == "F"]].sum(axis=1), d[[c for c in n if c[0] == "H"]].sum(axis=1)
    d["Year_no"], d["Kind"], d["Sport"] = y, d.Code.str[0].map(KIND), d.Code.map(SPORT)
    d["Sport"] = d.Sport.fillna(d.Kind.map({"One sport": "Smaller sports"}).fillna(d.Kind))
    here = d["Statut géo"].str[0].eq("1")
    keys = ["Year_no", "Code", "Kind", "Sport", "Région"]
    a = d.assign(Place=here).groupby(keys + ["Place"], as_index=False)[["Total", "F", "H"]].sum()
    age = d.groupby(["Year_no", "Kind", "Sport"], as_index=False)[n].sum() if y == 2023 else None
    com = d[here & d.Kind.eq("One sport")].groupby(["Code Commune", "Commune", "Sport"], as_index=False).Total.sum() if y == 2023 else None
    print(y, d.Kind.isna().sum(), d.Total.sum(), flush=True)
    return a, age, com


if __name__ == "__main__":
    CLEAN.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        A, G, C = zip(*ex.map(read, YEARS))
    a = pd.concat(A)
    # licences by sport, region and year
    both = set.intersection(*[set(x.Code) for x in A])                          # federations that are in all three files
    a["In_all_years"] = a.Code.isin(both).map({True: "Yes", False: "No"})
    lic = a.groupby(["Year_no", "Kind", "Sport", "Région", "In_all_years"], as_index=False)[["Total", "F", "H"]].sum().rename(columns={"Région": "Region", "Total": "Licences_n", "F": "Women_n", "H": "Men_n"})
    lic["Part"] = "Licences"
    fed = a.groupby(["Year_no", "Code", "Kind"], as_index=False).Total.sum().query("Total > 0").groupby(["Year_no", "Kind"], as_index=False).size().rename(columns={"size": "Federations_n"})
    fed["Part"] = "Federations"
    com = json.loads((RAW / "communes.json").read_text(encoding="utf-8"))
    com = pd.DataFrame([dict(code=c["code"], dep=c["codeDepartement"], reg=c["codeRegion"], pop=c.get("population") or 0, lon=c["centre"]["coordinates"][0], lat=c["centre"]["coordinates"][1]) for c in com])
    REG = {"84": "Auvergne-Rhône-Alpes", "27": "Bourgogne-Franche-Comté", "53": "Bretagne", "24": "Centre-Val de Loire", "94": "Corse", "44": "Grand Est", "32": "Hauts-de-France", "11": "Île-de-France", "28": "Normandie", "75": "Nouvelle-Aquitaine", "76": "Occitanie", "52": "Pays de la Loire", "93": "Provence-Alpes-Côte d'Azur",
           "01": "Guadeloupe", "02": "Martinique", "03": "Guyane", "04": "La Réunion", "06": "Mayotte"}
    pop = com.assign(Region=com.reg.map(REG)).groupby("Region", as_index=False)["pop"].sum().rename(columns={"pop": "People_n"})
    pop["Part"] = "People"
    # ages, 2023
    g = G[2].melt(["Year_no", "Kind", "Sport"], var_name="c", value_name="Licences_n")
    g["Sex"] = g.c.str[0].map({"F": "Women", "H": "Men", "N": "Not given"})
    g["Age"] = g.c.str.split(" - ").str[1].str.replace(" ans", "").map(dict(zip(SRC, AGE))).fillna("Not given")
    ages = g[g.Licences_n > 0].drop(columns="c")
    ages["Part"] = "Ages"
    # the map, 2023: squares of 0.2 degrees; arrondissements of Paris, Lyon and Marseille count for the city
    c = C[2]
    code = c["Code Commune"].where(~c["Code Commune"].str.match("751"), "75056")
    code = code.where(~c["Code Commune"].str.match("6938"), "69123").where(~c["Code Commune"].str.match("132[01]"), "13055")
    c = c.assign(code=code).merge(com, on="code", how="left")
    print("licences without a position:", c[c.lat.isna()].Total.sum(), "of", c.Total.sum(), c[c.lat.isna()].Commune.unique()[:10])
    c = c[c.lat.between(41, 51.5) & c.lon.between(-6, 10)]
    c["x"], c["y"] = (c.lon / (STEP * 1.35)).round() * STEP * 1.35, (c.lat / STEP).round() * STEP
    q = c.groupby(["x", "y", "Sport"], as_index=False).Total.sum()
    q = q[q.Sport.ne("Smaller sports")]
    size = q.groupby(["x", "y"]).Total.transform("sum")
    q["share"] = q.Total / size
    q = q[size >= 100]
    first = q.sort_values("Total", ascending=False).groupby(["x", "y"]).head(1)
    second = q[q.Sport.ne("Football")].sort_values("Total", ascending=False).groupby(["x", "y"]).head(1)
    print("dots", len(second), "football first in", (first.Sport == "Football").sum(), first.Sport.value_counts().head(8).to_dict(), second.Sport.value_counts().to_dict())
    SHOW = list(second.Sport.value_counts().index[:9])
    dots = pd.DataFrame({"Part": "Map", "Lon": second.x.round(3), "Lat": second.y.round(3), "Leader": second.Sport.where(second.Sport.isin(SHOW), "Another sport"), "Sport": second.Sport, "Licences_n": second.Total})
    dots["Cell"] = "Square " + dots.Lat.map("{:.1f} N ".format) + dots.Lon.map("{:.1f} E".format)
    t = pd.concat([lic, fed, pop, ages, dots])
    t = t[["Part", "Year_no", "Kind", "Sport", "Region", "In_all_years", "Sex", "Age", "Licences_n", "Women_n", "Men_n", "People_n", "Federations_n", "Leader", "Cell", "Lon", "Lat"]]
    for k in ("Kind", "Sport", "Region", "In_all_years", "Sex", "Age", "Leader", "Cell"):
        t[k] = t[k].fillna("(not used)")
    t["Year_name"] = t.Year_no.map(lambda y: f"Year {int(y)}" if y == y else "(not used)")
    for k in ("Year_no", "Licences_n", "Women_n", "Men_n", "People_n", "Federations_n"):
        t[k] = t[k].astype("Int64")
    t.to_csv(CLEAN / "frenchsports.csv", index=False)
    print(len(t), t.groupby("Part").size().to_dict())
    x = lic[lic.Year_no == 2023]
    print(x.groupby("Kind").Licences_n.sum(), fed)
    p = lic.pivot_table(index="Sport", columns="Year_no", values=["Licences_n", "Women_n"], aggfunc="sum")
    p["ch"] = p["Licences_n", 2023] / p["Licences_n", 2019] - 1
    p["w19"], p["w23"] = p["Women_n", 2019] / p["Licences_n", 2019], p["Women_n", 2023] / p["Licences_n", 2023]
    print(p.sort_values("ch")[["ch", "w19", "w23"]].round(3).to_string())
    r = x[x.Kind == "One sport"].pivot_table(index="Sport", columns="Region", values="Licences_n", aggfunc="sum").div(pop.set_index("Region").People_n) * 1000
    print(r.dropna(axis=1, how="all").round(1).rename(columns=lambda s: s[:8]).to_string())
