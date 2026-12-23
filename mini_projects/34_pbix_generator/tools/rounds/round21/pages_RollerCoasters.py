"""Round 21: roller coasters and amusement parks in Wikidata."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

REG = {"North America": "#2F6FED", "Europe": "#FF8A1F", "East Asia": "#E5305F", "Australia and New Zealand": "#8B4FE0", "South and Southeast Asia": "#12A594", "Middle East, Africa, Central Asia": "#C79A00", "Latin America": "#3FA34D"}
BUILD = {"Steel": "#2F6FED", "Wood": "#B5651D", "Wood and steel": "#E5305F", "Not stated": "#B9B4C9"}
CELL = {"1 Parks, no coaster listed": "#B7A9D9", "2 One roller coaster": "#12A594", "3 Two to four": "#FF8A1F", "4 Five or more": "#E5305F"}
PARK = {"Amusement park": "#FF8A1F", "Theme park": "#E5305F", "Water park": "#2F6FED", "Animal park": "#3FA34D", "Travelling fair": "#8B4FE0", "Another kind": "#B9B4C9"}
PUSH = {"Faster than a fall from its height": "#E5305F", "Slower than a fall from its height": "#2F6FED"}
FACT = dict(zip(("Country", "Place on the map", "Steel or wood", "Maker", "Park", "Opening year", "Length", "Height", "Speed"), ("#3FA34D", "#3FA34D", "#12A594", "#12A594", "#2F6FED", "#C79A00", "#FF8A1F", "#E5305F", "#8B4FE0")))
DEC = [f"{y}s" for y in range(1900, 2030, 10)]
PAL = ["#E5305F", "#FF8A1F", "#C79A00", "#3FA34D", "#12A594", "#2F6FED", "#8B4FE0", "#D94FB5", "#B5651D", "#5C6BC0"]
L = dict(labels=False)
C, K = ["Kind", ["Roller coaster"]], ["Kind", ["Park"]]


def pages(clean):
    d = pd.read_csv(clean / "coasters.csv", keep_default_na=False, low_memory=False)
    c = d[d.Kind.eq("Roller coaster")]
    top = lambda q, n: [v for v in c[q].value_counts().index if v != "Not known"][:n]
    makers, land, parks = top("Maker", 14), top("Country", 13), top("Park", 16)
    where = c.drop_duplicates("Park").set_index("Park").Region
    wland = {x: REG[c[c.Country.eq(x)].Region.iloc[0]] for x in land}
    five = {m: PAL[i % 10] for i, m in enumerate(makers)}
    regions = ["Region", list(REG)]
    v24 = d[d.Kind.eq("Visitors") & d.Year_no.astype(str).eq("2024")].astype({"Visitors_n": int}).nlargest(15, "Visitors_n")
    v24c = {n: REG[r] for n, r in zip(v24.Name, v24.Region)}
    return [
        dict(key="overview", tab="Map", kpi=["Roller coasters", "Parks", "Countries with a coaster", "Tallest (m)", "Fastest (km/h)"], rows=[
            [1, [[1.75, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Where Wikidata knows coasters and parks: a dot for each square of one degree", ranges=[[-170, 180], [-56, 72]], colors=CELL, filter=["Cell_band", list(CELL)])],
                 [1, [ch("clusteredBarChart", "Country", "Roller coasters", "Almost half of the listed coasters are in the United States", filter=["Country", land], colors=["Country", wland], units=1),
                      ch("clusteredBarChart", "Fact", "Share known", "What Wikidata knows about its coasters", filter=["Fact", list(FACT)], colors=["Fact", FACT])]]]]]),
        dict(key="years", tab="Years", title="When they opened", rows=[
            [1, [[1, ch("columnChart", "Year_opened", "Roller coasters", "Coasters by opening year, for the 38% with a known year", series="Region", filter=regions, colors=["Region", REG], years=[1900, 2027], **L)]]],
            [1, [[1, ch("columnChart", "Decade", "Parks", "Parks by the decade they opened, if known", series="Region", filter=["Decade", DEC], also=regions, colors=["Region", REG], sort=["c", "Decade", "Ascending"], **L)],
                 [1, ch("hundredPercentStackedColumnChart", "Decade", "Roller coasters", "Wood or steel, by decade of opening", series="Build", filter=["Decade", ["1920s", "1970s", "1980s", "1990s", "2000s", "2010s", "2020s"]], also=["Build", ["Steel", "Wood", "Wood and steel"]], colors=["Build", BUILD], sort=["c", "Decade", "Ascending"], **L)]]]]),
        dict(key="makers", tab="Makers", title="Who builds them", rows=[
            [1, [[1, ch("clusteredBarChart", "Maker", "Roller coasters", "Coasters by maker, if known", filter=["Maker", makers], colors=["Maker", five], units=1)],
                 [1.35, [heat("Maker", "Region", "Roller coasters", "Where the makers' coasters stand", [10, 4], filter=["Maker", makers[:10]], also=["Region", ["North America", "Europe", "East Asia", "Australia and New Zealand"]], size=10, first=150),
                         ch("hundredPercentStackedBarChart", "Region", "Roller coasters", "Wooden coasters are mostly North American", series="Build", filter=["Region", ["North America", "Europe", "East Asia", "Australia and New Zealand"]], colors=["Build", BUILD], **L)]]]]]),
        dict(key="records", tab="Records", title="High, fast and long", rows=[
            [1.15, [[1.25, dict(kind="map", cell="Name", m=["Tallest (m)", "Fastest (km/h)"], series="Push", colors=PUSH, title="Height (m, across) and speed (km/h, up): red ones are faster than a fall from their height", filter=["Push", list(PUSH)], ranges=[[0, 170], [0, 260]])],
                     [1, rank(["Name", "Country"], ["Fastest (km/h)", "Tallest (m)"], "Fastest (km/h)", "The fastest in the data", filter=C)]]],
            [1, [[1, ch("clusteredBarChart", "Name", "Tallest (m)", "The tallest in the data (m)", filter=["Name", list(c.assign(h=pd.to_numeric(c.Height_m)).nlargest(10, "h").Name)], also=C, colors=["Name", dict(zip(c.assign(h=pd.to_numeric(c.Height_m)).nlargest(10, "h").Name, PAL))], units=1)],
                 [1, ch("clusteredBarChart", "Name", "Longest (m)", "The longest in the data (m)", filter=["Name", list(c.assign(h=pd.to_numeric(c.Length_m)).nlargest(10, "h").Name)], also=C, colors=["Name", dict(zip(c.assign(h=pd.to_numeric(c.Length_m)).nlargest(10, "h").Name, PAL))], units=1)]]]]),
        dict(key="parks", tab="Parks", title="The parks around them", rows=[
            [1, [[1, [ch("clusteredBarChart", "Name", "Million visitors", "Million visitors in 2024", filter=["Name", list(v24c)], also=["Year_no", [2024]], colors=["Name", v24c])]],
                 [1, [ch("clusteredColumnChart", "Year_no", "Million visitors", "36 parks with a number for every year: visitors in millions", filter=["Panel", ["Every year 2019 to 2024"]], also=["Year_no", list(range(2019, 2025))], years=[2018, 2025]),
                      dict(kind="treemap", cat="Park_type", m="Parks", title="Parks in the data by kind")]],
                 [1, ch("clusteredBarChart", "Park", "Roller coasters", "Parks with the most listed coasters", filter=["Park", parks], colors=["Park", {p: REG[where[p]] for p in parks}], units=1)]]]]),
    ]


R = lambda k, x: f'CALCULATE({x}, KEEPFILTERS({{T}}[Kind] = "{k}"))'
P = {"RollerCoasters": dict(csv="coasters.csv", pages=pages, title="Roller coasters: 1,386 rides and 2,838 parks in Wikidata", style="coaster", rows="Rows of the table", dims="Name,Kind,Country,Region,Park,Maker,Build,Park_type,Decade,Push",
    about="Roller coasters and amusement parks that have an entry in Wikidata, the free database that volunteers write: 1,386 coasters and 2,838 parks. This is not a list of all coasters in the world, and nobody checked it as a whole. It has 639 coasters for the United States but only 42 for China, so the map shows where volunteers were busy as well as where coasters stand. Much is missing: 98% of the coasters have a country, 69% a maker, 38% an opening year, 17% a length, 16% a height and 11% a speed. Records are therefore records in these data: Steel Dragon 2000 in Japan, for example, has no height or speed here. Closed rides stay in the data. A coaster without a country got that of its park. The opening year is the day of opening, or else the start or the founding date. Feet and miles per hour were turned into metres and kilometres per hour. Two Danish coasters had height and length in each other's place, which was put right; two heights that did not fit the speed (Crazy Bats and Nid des Marsupilamis) were left out; four coasters with two entries were joined, and five entries that are a plan, a model, a work of art or a temporary show were left out, as were seven parks that were only planned. A coaster is faster than a fall from its height if its speed is more than the square root of 2 x 9.81 x height; that needs a launch or a drop that ends lower than the ground at the station. Parks are what Wikidata puts under amusement parks: water parks, some zoos and travelling fairs too. Visitors are the numbers in Wikidata, whose sources differ from park to park; the 36 parks are those with a number for each year from 2019 to 2024.",
    source="Wikidata, https://www.wikidata.org, query service https://query.wikidata.org, retrieved on 23 December 2026, Creative Commons CC0 (public domain). Prepared: entries of the classes roller coaster (Q204832) and amusement park (Q194195) and their subclasses, units converted, names of makers shortened, countries put into regions, kinds of parks put into groups.",
    m=["Roller coasters=" + R("Roller coaster", "COUNTROWS({T})") + "|#,0", "Parks=" + R("Park", "COUNTROWS({T})") + "|#,0", 'Countries with a coaster=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Kind] = "Roller coaster"), KEEPFILTERS({T}[Country] <> "Not known"))|0',
       "Tallest (m)=" + R("Roller coaster", "MAX({T}[Height_m])") + "|0", "Fastest (km/h)=" + R("Roller coaster", "MAX({T}[Speed_kmh])") + "|0", "Longest (m)=" + R("Roller coaster", "MAX({T}[Length_m])") + "|#,0",
       "Share known=DIVIDE(SUM({T}[Known_n]), SUM({T}[Asked_n]))|0%", "Million visitors=DIVIDE(SUM({T}[Visitors_n]), 1000000)|0.0", "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
