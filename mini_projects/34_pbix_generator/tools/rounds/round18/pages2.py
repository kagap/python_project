"""Round 18, part 2: lighthouses, skyscrapers, tsunamis and eruptions."""
import pandas as pd
from pages1 import ch, ratio

L = dict(labels=False)
WORLD = [[-180, 180], [-60, 82]]
LATLON = ["Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"]
rank = lambda cols, m, bar, title, **k: dict(kind="rank", cols=cols, m=m, bar=bar, title=title, **k)
heat = lambda r, c, m, title, n, first=130, **k: dict(kind="heat", cat=r, series=c, m=m, title=title, n=n, first=first, **k)


def wmap(title, series, colors, ranges=WORLD, **k):
    return dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series=series, title=title, ranges=ranges, colors=colors, **k)


def lights(clean):
    eras = ["1 Before 1800", "2 1800 to 1849", "3 1850 to 1899", "4 1900 to 1949", "5 1950 to 1999", "6 Since 2000"]
    bands = ["1 Up to 10 km", "2 10 to 20 km", "3 20 to 30 km", "4 30 to 40 km", "5 Over 40 km"]
    d = pd.read_csv(clean / "lights.csv")
    top = list(d[d.Era != "Not known"].Country.value_counts().index[:12])
    return [
        dict(key="overview", tab="Map", kpi=["Lighthouses", "Countries", "Median year", "Average light height (m)", "Average range (km)"], prec=["Average light height (m)", "Average range (km)"], rows=[
            [1, [[2.5, wmap("The coasts of the world drawn by lighthouses: a dot for each square of 1.5 degrees", "Cell_band", {"1 One light": "#6F86AB", "2 2 to 4": "#B9C6DC", "3 5 to 14": "#F4C95D", "4 15 or more": "#E4572E"})], [1, ch("clusteredBarChart", "Country", "Lighthouses", "Lighthouses in the data", units=1)]]]]),
        dict(key="time", tab="Building", title="When they were built", rows=[
            [1, [[1.6, ch("clusteredColumnChart", "Decade", "Lighthouses", "Lighthouses by the decade they were built", years=[1750, 2020], **L)], [1, ch("clusteredColumnChart", "Era", "Average tower (m)", "Average height of the tower (m)", filter=["Era", eras])]]],
            [1, [[1.6, heat("Country", "Era", "Lighthouses", "Who built when", [12, 6], filter=["Country", top], also=["Era", eras], size=9)], [1, rank(["Lighthouse", "Country"], ["Year built"], "Year built", "The oldest in the data", asc=True)]]]]),
        dict(key="light", tab="Light", title="How far they shine", rows=[
            [1, [[1, ch("clusteredColumnChart", "Light_band", "Lighthouses", "Lighthouses by range, if known", filter=["Light_band", bands], units=1)], [1, ch("clusteredBarChart", "Country", "Average range (km)", "Average range by country, 30 lights or more (km)", filter=["Country", [c for c in d[d.Range_km.notna()].Country.value_counts().index if (d[d.Range_km.notna()].Country == c).sum() >= 30]])]]],
            [1, [[1, ch("lineChart", "Light_band", "Average light height (m)", "The higher the light, the further it shines", filter=["Light_band", bands])], [1, rank(["Lighthouse", "Country"], ["Range (km)", "Light above the sea (m)"], "Range (km)", "The longest range")]]]]),
        dict(key="giants", tab="Giants", rows=[
            [1, [[1, rank(["Lighthouse", "Country"], ["Tower (m)", "Year built"], "Tower (m)", "The tallest towers")], [1, rank(["Lighthouse", "Country"], ["Light above the sea (m)", "Tower (m)"], "Light above the sea (m)", "The highest above the sea")]]]]),
        dict(key="countries", tab="Countries", rows=[
            [1, [[1.5, rank(["Country"], ["Lighthouses", "Median year", "Average tower (m)", "Average light height (m)", "Average range (km)"], "Lighthouses", "Countries")], [1, [ch("clusteredBarChart", "Country", "Built before 1850", "Lighthouses from before 1850", units=1), ch("clusteredBarChart", "Country", "Average tower (m)", "Average tower, countries with 30 towers or more (m)", filter=["Country", [c for c in d[d.Tower_m.notna()].Country.value_counts().index if (d[d.Tower_m.notna()].Country == c).sum() >= 30]])]]]]]),
    ]


def towers(clean):
    d = pd.read_csv(clean / "towers.csv", keep_default_na=False)
    hb = ["1 Up to 100 m", "2 100 to 150 m", "3 150 to 200 m", "4 200 to 300 m", "5 Over 300 m"]
    ct = ["United States", "Japan", "China", "Canada", "United Arab Emirates", "Poland"]
    known = lambda c: [c, [v for v in d[c].value_counts().index if v not in ("Not stated", "")][:200]]
    return [
        dict(key="overview", tab="Map", kpi=["Skyscrapers", "Countries", "Tallest (m)", "Average height (m)", "Average floors"], prec=[], rows=[
            [1, [[2.2, wmap("Where the towers stand: a dot for each square of one degree", "Cell_band", {"1 One tower": "#8FA3B8", "2 2 to 5": "#3C6E9F", "3 6 to 20": "#E3A72F", "4 Over 20": "#D9572B"})], [1, ch("clusteredBarChart", "Country", "Skyscrapers", "Skyscrapers in the data", units=1)]]]]),
        dict(key="time", tab="Building", title="When they were built", rows=[
            [1, [[1.5, ch("columnChart", "Opened_year", "Skyscrapers", "Towers finished by year: the crisis, the war and the boom", years=[1900, 2026], **L)], [1, ch("clusteredColumnChart", "Decade", "Tallest (m)", "The tallest tower of each decade (m)", units=1)]]],
            [1, [[1.5, ch("hundredPercentStackedColumnChart", "Decade", "Skyscrapers", "Six countries: from America to Asia", series="Country", filter=["Country", ct], years=[1900, 2020], **L)], [1, ch("lineChart", "Decade", "Average height (m)", "Average height by decade (m)", years=[1900, 2020], **L)]]]]),
        dict(key="giants", tab="Giants", rows=[
            [1, [[1.5, rank(["Tower", "City", "Country"], ["Height (m)", "Floors", "Year finished"], "Height (m)", "The tallest")], [1, [rank(["Tower", "City"], ["Floors"], "Floors", "The most floors"), ch("clusteredBarChart", "Country", "Towers over 300 m", "Towers over 300 metres", units=1)]]]]]),
        dict(key="cities", tab="Cities", rows=[
            [1, [[1, ch("clusteredBarChart", "City", "Skyscrapers", "Cities with the most towers in the data", filter=known("City"), units=1)], [1.2, rank(["City", "Country"], ["Skyscrapers", "Tallest (m)", "Average height (m)", "Year finished, median"], "Tallest (m)", "Cities by the tallest tower", filter=known("City"))]]]]),
        dict(key="makers", tab="Architects", rows=[
            [1, [[1, ch("clusteredBarChart", "Architect", "Skyscrapers", "Architects and firms, if stated", filter=known("Architect"), units=1)], [1, [ch("clusteredBarChart", "Used_for", "Skyscrapers", "What for, if stated", filter=known("Used_for"), units=1), ch("clusteredColumnChart", "Height_band", "Skyscrapers", "By height, if known", filter=["Height_band", hb], units=1)]]]]]),
    ]


def waves(clean):
    T, V = ["Kind", ["Tsunami"]], ["Kind", ["Volcanic eruption"]]
    vei = [f"VEI {i}" for i in range(8)]
    causes = ["Earthquake", "Earthquake, uncertain", "Earthquake and landslide", "Volcano", "Landslide", "Weather", "Explosion"]
    wb = ["1 Up to 0.5 m", "2 0.5 to 2 m", "3 2 to 5 m", "4 5 to 10 m", "5 10 to 30 m", "6 Over 30 m"]
    return [
        dict(key="overview", tab="Map", kpi=["Tsunamis", "Eruptions", "Deaths in tsunamis", "Deaths in eruptions", "Highest wave (m)"], rows=[
            [1, [[2.3, wmap("The ring of fire: a dot for each square of two degrees", "Kind", {"Tsunami": "#1B6CA8", "Volcanic eruption": "#D1495B"})], [1, ch("clusteredBarChart", "Country", "Events", "Events by country", series="Kind", units=1)]]]]),
        dict(key="tsunamis", tab="Tsunamis", rows=[
            [1, [[1.2, rank(["Event", "Country"], ["Deaths", "Wave (m)", "Magnitude"], "Deaths", "The deadliest tsunamis", filter=T)], [1, [ch("clusteredBarChart", "Cause", "Events", "What set them off, if known", filter=T, also=["Cause", causes], units=1), ch("clusteredColumnChart", "Wave_band", "Events", "How high they were, if measured", filter=T, also=["Wave_band", wb], units=1)]]]]]),
        dict(key="waves", tab="High waves", title="The highest waves", rows=[
            [1, [[1.2, rank(["Event", "Cause"], ["Wave (m)", "Deaths"], "Wave (m)", "The highest run-up on the shore", filter=T)], [1, [ch("clusteredBarChart", "Cause", "Median wave (m)", "Typical height by cause: landslides in narrow bays (m)", filter=T, also=["Cause", causes]), ch("clusteredBarChart", "Country", "Events", "Tsunamis by country", filter=T, units=1)]]]]]),
        dict(key="volcanoes", tab="Volcanoes", rows=[
            [1, [[1.2, rank(["Event", "Country"], ["Deaths", "Explosivity (VEI)"], "Deaths", "The deadliest eruptions", filter=V)], [1, [ch("clusteredColumnChart", "Vei_text", "Events", "Eruptions by explosivity, if known", filter=V, also=["Vei_text", vei], units=1), ch("clusteredBarChart", "Volcano_kind", "Events", "Kinds of volcano", filter=V, units=1)]]]]]),
        dict(key="time", tab="Time", rows=[
            [1, [[1, ch("columnChart", "Decade", "Events", "Events by decade since 1800: better records, not more waves", series="Kind", years=[1800, 2020], **L)]]],
            [1, [[1, ch("clusteredColumnChart", "Period", "Deaths", "Known deaths by period", series="Kind", units=1)], [1, ch("clusteredBarChart", "Country", "Deaths", "Known deaths by country", series="Kind", units=1)]]]]),
    ]


WIKI = "Wikidata (https://www.wikidata.org), query service, licence CC0 1.0, retrieved on 23 December 2026. Prepared: "
P = {
    "Lighthouses": dict(csv="lights.csv", pages=lights, title="Lighthouses of the world", style="beacon", rows="Lighthouse rows", dims="Country,Era,Light_band,Cell_band,Lighthouse,Decade",
        about="Lighthouses that Wikidata knows with a position: 9,616. Volunteers and imports from national registers fill Wikidata, so the number of a country says how well it is described as much as how many lights it has: Sweden and Finland are there with thousands of small lights, while Indonesia or Russia are thin. The year of building is known for 6,452 lights, the height of the tower for 3,978, the height of the light above the sea for 7,102 and the range for 6,557; averages use only those. The year may be that of the first or of the present tower. Towers that would be much taller than their own light were taken as errors. Heights in feet and ranges in nautical miles were turned into metres and kilometres. A square on the map is 1.5 by 1.5 degrees. The countries are those of today, and a light in the hands of two countries is under one of them.",
        source=WIKI + "one row for each lighthouse, units converted, impossible values removed, squares and bands added.",
        m=["Lighthouses=COUNTROWS({T})|#,0", 'Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), {T}[Country] <> "Not stated")|0', "Median year=MEDIAN({T}[Built_year])|0", "Average light height (m)=AVERAGE({T}[Focal_m])|0.0", "Average range (km)=AVERAGE({T}[Range_km])|0.0", "Average tower (m)=AVERAGE({T}[Tower_m])|0.0"] + LATLON
          + ["Year built=MIN({T}[Built_year])|0", "Range (km)=MAX({T}[Range_km])|0.0", "Light above the sea (m)=MAX({T}[Focal_m])|0.0", "Tower (m)=MAX({T}[Tower_m])|0.0", "Built before 1850=CALCULATE(COUNTROWS({T}), {T}[Built_year] > 0 && {T}[Built_year] < 1850)|#,0"]),
    "Skyscrapers": dict(csv="towers.csv", pages=towers, title="Skyscrapers of the world", style="highrise", rows="Tower rows", dims="Country,City,Architect,Used_for,Height_band,Decade,Cell_band,Gone,Tower",
        about="Skyscrapers that Wikidata knows with a position and a year: 3,165, finished up to 2026. It is a list kept by volunteers and not a full register: the United States is described well, while China has far more towers than the 235 here, so countries and cities should not be ranked by their number alone. The height is known for 1,349 towers and the number of floors for 2,701; averages use only those. The heights are what Wikidata gives, sometimes to the roof and sometimes to the tip, so the order can differ from official lists. The year is that of the opening, or of the building if the opening is not given. Towers that are planned or have no year are left out. A tower within about 11 km from the centre of one of a hundred big cities is counted with that city, because the source often gives a district; elsewhere the name is that of the source. A few towers that were stopped, never built or listed twice were removed. A square on the map is one by one degree.",
        source=WIKI + "one row for each tower, units converted, doubtful heights removed, districts joined with cities.",
        m=["Skyscrapers=COUNTROWS({T})|#,0", 'Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), {T}[Country] <> "Not stated")|0', "Tallest (m)=MAX({T}[Height_m])|#,0", "Average height (m)=AVERAGE({T}[Height_m])|0", "Average floors=AVERAGE({T}[Floors_count])|0"] + LATLON
          + ["Height (m)=MAX({T}[Height_m])|0.0", "Floors=MAX({T}[Floors_count])|0", "Year finished=MIN({T}[Opened_year])|0", "Year finished, median=MEDIAN({T}[Opened_year])|0", "Towers over 300 m=CALCULATE(COUNTROWS({T}), {T}[Height_m] > 300)|0"]),
    "WavesAndVolcanoes": dict(csv="waves.csv", pages=waves, title="Tsunamis and volcanic eruptions: six thousand years", style="tidal", rows="Event rows", dims="Kind,Country,Cause,Period,Certainty,Volcano_kind,Vei_text,Wave_band,Decade,Event",
        about="Tsunamis and significant volcanic eruptions in the historical databases of the US National Centers for Environmental Information, from about 4360 BC to 2026. The volcano list is not every eruption: it holds those that killed people, did damage of about a million dollars, had an explosivity (VEI) of 6 or more, or caused a tsunami or an earthquake. Tsunamis that the source calls erroneous were left out; the doubtful ones are in, with their certainty as a filter. The deaths are those of the wave or of the eruption itself where the source separates them, and are known for only 282 tsunamis and 455 eruptions, so the sums are a lower limit; old numbers are estimates. An eruption that caused a tsunami is in both lists, with its own number of deaths in each. The wave is the highest point that the water reached, which in a narrow bay after a landslide can be hundreds of metres. The rise over time comes from better records. The country is where the source of the event was. Some entries look odd (a 500 m wave at Krakatau in 1930, for example) and are shown as the source gives them.",
        source="NCEI/WDS Global Historical Tsunami Database (doi:10.7289/V5PN93H7) and Global Significant Volcanic Eruptions Database (doi:10.7289/V5JW8BSH), National Geophysical Data Center / World Data Service, NOAA National Centers for Environmental Information, retrieved on 23 December 2026. Prepared: both lists joined, codes turned into words, periods and bands added.",
        m=["Events=COUNTROWS({T})|#,0", 'Tsunamis=CALCULATE(COUNTROWS({T}), {T}[Kind] = "Tsunami")|#,0', 'Eruptions=CALCULATE(COUNTROWS({T}), {T}[Kind] = "Volcanic eruption")|#,0', "Deaths=SUM({T}[Deaths_count])|#,0", 'Deaths in tsunamis=CALCULATE(SUM({T}[Deaths_count]), {T}[Kind] = "Tsunami")|#,0',
           'Deaths in eruptions=CALCULATE(SUM({T}[Deaths_count]), {T}[Kind] = "Volcanic eruption")|#,0', "Highest wave (m)=MAX({T}[Wave_m])|#,0", "Wave (m)=MAX({T}[Wave_m])|#,0.0", "Median wave (m)=MEDIAN({T}[Wave_m])|0.0", "Magnitude=MAX({T}[Quake_magnitude])|0.0", "Explosivity (VEI)=MAX({T}[Vei])|0"] + LATLON),
}
