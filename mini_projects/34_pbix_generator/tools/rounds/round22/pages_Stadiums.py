"""Round 22: the stadiums of the world."""
import pandas as pd
from pages1 import ch
from pages2 import WORLD, heat, rank

SPORT = {"American football": "#FF9F45", "Athletics": "#FF6B6B", "Baseball": "#C69BFF", "Cricket": "#5AB8FF", "Football": "#4DE38A", "Indoor arena": "#5FE3E0", "Not given": "#7C88B3", "Other": "#F58FD0", "Rugby": "#FFD23F"}
MORE = {k: v for k, v in SPORT.items() if k not in ("Not given", "Other")} | {"Tennis": "#D6F25C"}
CONT = {"Africa": "#FFD23F", "Asia": "#FF6B6B", "Europe": "#5AB8FF", "North America": "#FF9F45", "Oceania": "#C69BFF", "South America": "#4DE38A"}
BAND = {"2 40,000 to 49,999": "#5AB8FF", "3 50,000 to 59,999": "#4DE38A", "4 60,000 to 79,999": "#FFD23F", "5 80,000 and more": "#FF6B6B"}
RAIN = ["#FFD23F", "#4DE38A", "#FF6B6B", "#5AB8FF", "#FF9F45", "#C69BFF", "#5FE3E0", "#F58FD0"]
USE, BIG = ["Part", ["In use"]], ["Big", [1]]
part = lambda x: ["Part", [x]]


def pages(clean):
    d = pd.read_csv(clean / "stadiums.csv", low_memory=False, keep_default_na=False)
    u = d[(d.Part == "In use") & (d.Big.astype(str) == "1")]
    cc = u.groupby("Country").Continent.first()
    top = list(u.Country.value_counts().index[:14])
    club = u[u.Capacity >= 100000].set_index("Stadium").Sport
    race = list(d[d.Part == "Race track"].nlargest(10, "Capacity").Stadium)
    plan = d[d.Part == "Planned"]
    pc = list(plan.Country.value_counts().index[:12])
    pcc = plan.groupby("Country").Continent.first()
    dec = [f"{y}s" for y in range(1950, 2030, 10)]
    town = u[u.Town_ratio.astype(str).ne("") & (pd.to_numeric(u.Population).between(1, 250000))]
    spr = [s for s in ("Football", "American football", "Cricket", "Baseball", "Rugby", "Athletics")]
    return [
        dict(key="overview", tab="Floodlights", kpi=["Big stadiums", "Countries", "Places for people", "Holding 100,000 or more", "Average capacity"], rows=[
            [1, [[2.3, dict(kind="map", cell="Stadium", m=["Longitude", "Latitude"], series="Sport", title="608 stadiums for 40,000 people or more, coloured by their main sport", ranges=WORLD, colors=SPORT, filter=USE, also=BIG)],
                 [1, ch("clusteredBarChart", "Country", "Big stadiums", "Countries with the most, coloured by continent", filter=["Country", top], colors=["Country", {c: CONT[cc[c]] for c in top}], units=1)]]]]),
        dict(key="giants", tab="Giants", rows=[
            [1, [[1.25, rank(["Stadium", "Country", "Sport"], ["Capacity of the stadium"], "Capacity of the stadium", "The biggest stadiums in use", filter=USE, also=BIG, size=9)],
                 [1, [ch("clusteredBarChart", "Stadium", "Capacity of the stadium", f"The {len(club)} for 100,000 people: {(club == 'American football').sum()} are for American college football", filter=["Stadium", list(club.index)], colors=["Stadium", {k: SPORT[v] for k, v in club.items()}], units=1),
                      ch("clusteredBarChart", "Stadium", "Race track capacity", "Race tracks, past and present, are bigger still", filter=["Stadium", race], colors=["Stadium", {r: RAIN[i % 8] for i, r in enumerate(race)}], units=1)]]]]]),
        dict(key="sports", tab="Sports", title="Who fills the seats", rows=[
            [1, [[1.3, heat("Continent", "Sport", "Big stadiums", "Big stadiums by continent and main sport", [6, 9], first=110, size=9)],
                 [1, ch("clusteredBarChart", "Sport", "Average of the 20 biggest", "The 20 biggest venues of each sport: average capacity", filter=["Sport", list(MORE)], colors=["Sport", MORE], units=1)]]],
            [1, [[1, ch("hundredPercentStackedBarChart", "Sport", "Big stadiums", "Size of the big stadiums by main sport", series="Size_band", filter=["Sport", spr], also=["Size_band", list(BAND)], colors=["Size_band", BAND], labels=False)],
                 [1, dict(kind="treemap", cat="Country", m="Places for people", title="Places in big stadiums, by country")]]]]),
        dict(key="towns", tab="Small towns", title="Big stadium, small town", rows=[
            [1, [[1, rank(["Stadium", "Country"], ["Capacity of the stadium", "People living there", "Places per inhabitant"], "Places per inhabitant", "29 stadiums have more places than their town has people", filter=USE, also=BIG, size=9)],
                 [1, dict(kind="map", cell="Stadium", m=["People living there", "Capacity of the stadium"], series="Sport", title="Town size (across) and stadium size (up)", ranges=[[0, 250000], [35000, 115000]], colors=SPORT, filter=["Stadium", list(town.Stadium)], also=USE)]]]]),
        dict(key="time", tab="Old and new", title="Switched off, and still to come", rows=[
            [1, [[1, ch("clusteredColumnChart", "Decade", "Closed stadiums", "Closed stadiums in the lists, by decade", filter=["Decade", dec], colors=["Decade", {x: RAIN[i % 8] for i, x in enumerate(dec)}], sort=["c", "Decade", "Ascending"], units=1)],
                 [1.2, rank(["Stadium", "Country"], ["Capacity then", "Closed in"], "Capacity then", "The biggest that are gone", filter=part("Closed"), size=9)]]],
            [1, [[1, ch("clusteredBarChart", "Country", "Planned stadiums", "Planned or being built, coloured by continent", filter=["Country", pc], colors=["Country", {c: CONT[pcc[c]] for c in pc}], units=1)],
                 [1.2, rank(["Stadium", "Country"], ["Planned capacity", "Planned opening"], "Planned capacity", "The biggest plans (no year: not known yet)", filter=part("Planned"), size=9)]]]]),
    ]


Q = lambda x, *f: f"CALCULATE({x}" + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
U, B = '{T}[Part] = "In use"', "{T}[Big] = 1"
CAP = "SUM({T}[Capacity])"
P = {"Stadiums": dict(csv="stadiums.csv", pages=pages, title="Stadiums of the world: 608 giants", style="floodlight", rows="Count rows", dims="Country,Continent,Sport,Size_band,Decade,Part",
    about="Stadiums that hold 40,000 people or more, as they stand in Wikipedia's lists of stadiums by capacity: 608 stadiums in 98 countries. Such lists are written by volunteers. They can be out of date or miss a stadium, and capacities differ: for one match or another, with or without standing places, before or after a rebuild. If lists disagree, the general list of stadiums comes first. One stadium with several names or spellings was joined into one row, partly by rules and partly by hand; a few doubles or wrong joins may remain. The main sport is the first sport that the lists name; many stadiums have more than one, and 31 have none given. The page Sports also uses smaller venues from the lists of each sport for its chart of the 20 biggest, where a venue counts in every sport that is named for it. Smaller venues are not complete, so they are not counted anywhere else. Race tracks are shown only for comparison; their numbers may include places to stand. The map puts each stadium in the middle of its town, not at its true spot; stadiums of one town are moved apart, and five have no position. The page Small towns divides the capacity by the people of the place that the list names. This place can be a small village or suburb inside a big city area, so a high number does not mean an empty stadium. Districts of cities are left out where they could be seen. The list of closed stadiums names 244, of any size, and is far from complete. Of the 247 plans, 107 give no opening year, and many plans never become a building.", source="Wikipedia (en.wikipedia.org), 18 lists of stadiums by capacity, among them https://en.wikipedia.org/wiki/List_of_stadiums_by_capacity, by the Wikipedia contributors, licence CC BY-SA 4.0; this data keeps that licence. Towns, positions and populations: GeoNames, https://www.geonames.org, licence CC BY 4.0. Both retrieved on 24 December 2026. Prepared: tables read from the text of the pages, names of one stadium joined, countries and sports put under one name, towns matched with GeoNames, bands of size added.",
    m=[f"Big stadiums={Q('COUNTROWS({T})', U, B)}|#,0", f"Countries={Q('DISTINCTCOUNT({T}[Country])', U, B)}|0", f"Places for people={Q(CAP, U, B)}|#,0", f"Holding 100,000 or more={Q('COUNTROWS({T})', U, '{T}[Capacity] >= 100000')}|0", f"Average capacity={Q('AVERAGE({T}[Capacity])', U, B)}|#,0",
       f"Capacity of the stadium={Q('MAX({T}[Capacity])', U)}|#,0", "Race track capacity=" + Q("MAX({T}[Capacity])", '{T}[Part] = "Race track"') + "|#,0", "Average of the 20 biggest=" + Q("AVERAGE({T}[Capacity])", '{T}[Part] = "Sport"', "{T}[Sport_rank] <= 20", "{T}[Sport_rank] > 0") + "|#,0",
       f"People living there={Q('MAX({T}[Population])', U)}|#,0", f"Places per inhabitant={Q('MAX({T}[Town_ratio])', U)}|0.0", "Closed stadiums=" + Q("COUNTROWS({T})", '{T}[Part] = "Closed"') + "|0", "Capacity then=" + Q("MAX({T}[Capacity])", '{T}[Part] = "Closed"') + "|#,0", "Closed in=" + Q("MAX({T}[Year_no])", '{T}[Part] = "Closed"') + "|0",
       "Planned stadiums=" + Q("COUNTROWS({T})", '{T}[Part] = "Planned"') + "|0", "Planned capacity=" + Q("MAX({T}[Capacity])", '{T}[Part] = "Planned"') + "|#,0", "Planned opening=" + Q("MAX({T}[Year_no])", '{T}[Part] = "Planned"') + "|0", "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
