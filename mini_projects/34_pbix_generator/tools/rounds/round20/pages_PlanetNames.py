"""Round 20: names on planets and moons."""
import pandas as pd
from pages1 import ch
from pages2 import LATLON, heat, rank

WORLD = {"Moon": "#8C8FA3", "Mars": "#D9573F", "Venus": "#E8A33D", "Mercury": "#8C6B4F", "Moons of Jupiter": "#C2497D", "Moons of Saturn": "#7A5CC4", "Moons of Uranus and Neptune": "#2F7FC1", "Asteroids and moons of Mars": "#1F9E8F", "Pluto and its moons": "#7C9A2E"}
THEME = {"Gods and myths": "#7A5CC4", "Scientists and scholars": "#2F7FC1", "Artists and writers": "#C2497D", "Towns": "#D9573F", "First names": "#F2A7A0", "Places and nature on Earth": "#7C9A2E", "Older map names": "#8C6B4F", "Astronauts and explorers": "#1F9E8F",
         "Epics and fiction": "#E8A33D", "Nearby features": "#C9BFA5", "Other": "#A9AFB5"}
FORM = {"Craters": "#2F7FC1", "Mountains and volcanoes": "#D9573F", "Valleys, canyons and cracks": "#1F9E8F", "Plains, seas and lands": "#E8A33D", "Ridges and cliffs": "#7A5CC4", "Coronae, round volcanic rings": "#C2497D", "Bright and dark patches": "#8C6B4F", "Other forms": "#9FB07A"}
DEC = ["1930s", "1950s", "1960s", "1970s", "1980s", "1990s", "2000s", "2010s", "2020s"]
RAIN = ["#D9573F", "#2F7FC1", "#E8A33D", "#7A5CC4", "#1F9E8F", "#C2497D", "#7C9A2E", "#8C6B4F"]


MARS = ["World", ["Mars"]]


def pages(clean):
    d = pd.read_csv(clean / "planetnames.csv")
    cult = [c for c in d.Culture.value_counts().index if c != "Not given"][:18]
    return [
        dict(key="overview", tab="Worlds", kpi=["Names", "Worlds", "Named after people", "Craters", "New since 2020"], rows=[
            [1, [[1, ch("clusteredBarChart", "World", "Names", "Names by world", colors=["World", WORLD], units=1)],
                 [1.7, ch("hundredPercentStackedBarChart", "World", "Names", "Every world has its theme: what the names come from", series="Theme", colors=["Theme", THEME], labels=False)]]]]),
        dict(key="maps", tab="Mars", title="Mars, every name a dot", rows=[
            [1.5, [[2.4, dict(kind="map", cell="Feature", m=["Longitude", "Latitude"], series="Theme", title="Mars: small craters carry the names of towns, large ones those of scientists", ranges=[[-180, 180], [-90, 90]], colors=THEME, filter=MARS)],
                   [1, ch("clusteredBarChart", "Theme", "Median size (km)", "Mars: median size by theme (km)", colors=["Theme", THEME], filter=MARS, units=1)]]],
            [1, [[1, heat("World", "Form", "Names", "Which world has what", [9, 8], first=190, size=8)]]]]),
        dict(key="people", tab="People", title="Whose names are they?", rows=[
            [1, [[1, ch("clusteredBarChart", "Culture", "Names", "Countries and cultures behind the names", filter=["Culture", cult], colors=["Culture", {c: RAIN[i % 8] for i, c in enumerate(cult)}], units=1)],
                 [1.6, [ch("clusteredBarChart", "Theme", "Names", "What the names come from", colors=["Theme", THEME], units=1),
                        heat("World", "Continent", "Share of the world's names", "Continents behind the names, share for each world", [9, 7], first=180, size=8, filter=["Continent", ["Europe", "Asia", "North America", "Africa", "Oceania", "South and Central America"]])]]]]]),
        dict(key="years", tab="Years", title="When the names were approved", rows=[
            [1, [[1, ch("columnChart", "Decade", "Names", "Names approved by decade: every new probe brings a new map to fill", series="World", colors=["World", WORLD], sort=["c", "Decade", "Ascending"], labels=False, filter=["Decade", DEC])]]],
            [1, [[1, rank(["Name_and_origin", "Body", "Type"], ["Year of approval"], "Year of approval", "The newest names", filter=["Year_approved", [2026]], size=9)]]]]),
        dict(key="size", tab="Giants", title="From boulders to continents", rows=[
            [1, [[1.2, rank(["Name_and_origin", "Body"], ["Diameter (km)"], "Diameter (km)", "The largest craters", filter=["Name_and_origin", list(d[d.Type == "Crater"].nlargest(21, "Size_km").Name_and_origin)], also=["Type", ["Crater"]], size=9)],
                 [1, [heat("World", "Size_band", "Names", "Names by size of the feature", [9, 8], first=180, size=8), ch("clusteredBarChart", "Form", "Median size (km)", "Median size by kind of feature (km)", colors=["Form", FORM], units=1)]]]]]),
    ]


P = {"PlanetNames": dict(csv="planetnames.csv", pages=pages, title="Names on other worlds: 9,054 places in space", style="orrery", rows="Name rows", dims="World,Body,Theme,Form,Culture,Continent,Decade,Size_band,Type",
    about="Every official name of a feature on a planet, a moon, a dwarf planet or an asteroid, as approved by the International Astronomical Union: 9,054 names on 50 bodies. Two groups were left out: 7,064 lettered craters of the Moon (Hevelius B and the like), which only repeat the name of a neighbour, and 12 rows that the source lists twice. Earth is not in the gazetteer. The number of names shows where probes took good pictures, not how rich a world is. The themes (scientists, gods, towns and so on) were assigned by the author with keyword rules from the note on the origin of each name, so a few are wrong, and 610 names fit no theme. Named after people counts the names whose origin note gives years or a century of life; first names and people without dates are not in it. Countries and cultures are those of the source, with ancient ones next to modern states; the parts of the United Kingdom, the Soviet Union and Russia, and the Czech lands and Slovakia were joined. Sizes are missing for 334 features, and for long shapes the size is the length. On the map of Mars the longitude runs from -180 to 180 degrees with the prime meridian in the middle.",
    source="Gazetteer of Planetary Nomenclature, International Astronomical Union (IAU) Working Group for Planetary System Nomenclature, hosted by the USGS Astrogeology Science Center, planetarynames.wr.usgs.gov, centre points of 50 bodies downloaded on 23 December 2026. The site states that everything in the gazetteer is in the public domain. Prepared: groups of worlds, kinds of feature, themes, decades and size bands added.",
    m=["Names=COUNTROWS({T})|#,0", "Worlds=DISTINCTCOUNT({T}[Body])|0", "Named after people=SUM({T}[Person])|#,0", 'Craters=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Form] = "Craters"))|#,0', "New since 2020=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Year_approved] >= 2020))|#,0"] + LATLON
      + ["Share of the world's names=DIVIDE(COUNTROWS({T}), CALCULATE(COUNTROWS({T}), ALL({T}[Continent])))|0%", "Year of approval=MAX({T}[Year_approved])|0", "Diameter (km)=MAX({T}[Size_km])|#,0.0",
         "Median size (km)=CALCULATE(MEDIAN({T}[Size_km]), KEEPFILTERS({T}[Size_known] = 1))|#,0"])}
