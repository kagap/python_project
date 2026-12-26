"""Round 22: lakes of the world."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank, wmap

SIZE = dict(zip(["1 Under 0.2 km\u00b2", "2 0.2 to 0.5 km\u00b2", "3 0.5 to 1 km\u00b2", "4 1 to 10 km\u00b2", "5 10 to 100 km\u00b2", "6 100 to 1,000 km\u00b2", "7 Over 1,000 km\u00b2"], ["#F6C445", "#F58A3C", "#E0453A", "#C2428F", "#6F55C9", "#2478C8", "#0B8F87"]))
ELEV = dict(zip(["1 Below 0 m", "2 0 to 200 m", "3 200 to 500 m", "4 500 to 1,000 m", "5 1,000 to 2,000 m", "6 2,000 to 4,000 m", "7 Over 4,000 m"], ["#2478C8", "#0B8F87", "#5BAA3A", "#F6C445", "#F58A3C", "#E0453A", "#6F55C9"]))
CELL = {"1 1 to 9 lakes": "#A9D8D0", "2 10 to 49": "#5BB8C4", "3 50 to 199": "#2478C8", "4 200 to 999": "#F6C445", "5 1,000 to 4,999": "#F58A3C", "6 5,000 or more": "#D42A2A"}
CONT = {"Africa": "#F6C445", "Asia": "#E0453A", "Europe": "#2478C8", "North America": "#0B8F87", "Oceania": "#C2428F", "South America": "#F58A3C"}
RAIN = ["#D42A2A", "#0B8F87", "#F58A3C", "#2478C8", "#5BAA3A", "#C2428F", "#E0A800", "#6F55C9"]
ALL, BIG = ["Part", ["All lakes"]], ["Part", ["Large lake"]]
L = dict(labels=False)
each = lambda col, v: [col, {x: RAIN[i % 8] for i, x in enumerate(v)}]


def pages(clean):
    d = pd.read_csv(clean / "lakes.csv", keep_default_na=False, low_memory=False)
    for c in ("Area_km2", "Water_km3", "Depth_m", "Elevation_m", "Winding", "Lakes_n"):
        d[c] = pd.to_numeric(d[c])
    a, b = d[d.Part == "All lakes"], d[d.Part == "Large lake"]
    n = a.groupby("Country").Lakes_n.sum().drop("Other countries").nlargest(12).index
    area, water = b.nlargest(14, "Area_km2").Lake, b.nlargest(8, "Water_km3").Lake
    deep = b[(b.Depth_from == "Reported") & (b.Kind != "Reservoir")].nlargest(10, "Depth_m").Lake
    own = {x: RAIN[i % 8] for i, x in enumerate(dict.fromkeys([*area, *water, *deep]))}
    real = b[b.Area_km2 >= 100]
    top = real[real.Kind != "Reservoir"].nlargest(14, "Elevation_m").Lake
    low = real[real.Elevation_m <= -29].Lake
    wind = b[(b.Kind != "Reservoir") & ~b.Lake.str.contains("No name|Reservoir")].nlargest(12, "Winding").Lake
    h = a.groupby(["Country", "Height_band"]).Lakes_n.sum().unstack(fill_value=0)
    mix = ["Canada", "Russia", "United States", "China", "Sweden", "Brazil", "Norway", "Argentina", "Bolivia", "Peru", "Finland", "Kazakhstan"]
    return [
        dict(key="overview", tab="Jetty", kpi=["Lakes", "Surface (km\u00b2)", "Water (km\u00b3)", "Lakes in Canada", "Water in the Caspian Sea"], rows=[
            [1, [[2.2, wmap("Where the lakes are: a dot for each square of three degrees, coloured by the number of lakes in it", "Cell_band", CELL, ranges=[[-180, 180], [-60, 86]]) | dict(filter=["Part", ["Map"]])],
                 [1, ch("clusteredBarChart", "Country", "Lakes", "Countries with the most lakes of 0.1 km\u00b2 or more", filter=["Country", list(n)], colors=each("Country", n), units=1)]]]]),
        dict(key="giants", tab="Giants", title="The giants", rows=[
            [1, [[1, ch("clusteredBarChart", "Lake", "Surface (km\u00b2)", "The largest lakes by surface (km\u00b2)", filter=["Lake", list(area)], also=BIG, colors=["Lake", own], units=1)],
                 [1, [ch("clusteredBarChart", "Lake", "Water (km\u00b3)", "The most water: Baikal has almost twice as much as Superior (km\u00b3)", filter=["Lake", list(water)], also=BIG, colors=["Lake", own], units=1),
                      ch("clusteredBarChart", "Lake", "Average depth (m)", "The deepest on average, where a depth was reported (m)", filter=["Lake", list(deep)], also=BIG, colors=["Lake", own])]]]]]),
        dict(key="sizes", tab="Small and big", title="Many small ones, few big ones", rows=[
            [1, [[1.5, ch("hundredPercentStackedBarChart", "What", "Share of all lakes", "Lakes under 0.5 km\u00b2 are 74% of all lakes; those over 1,000 km\u00b2 hold 91% of the water", series="Size", filter=["Part", ["Share"]], colors=["Size", SIZE], sort=["c", "What", "Ascending"], **L)],
                 [1, ch("clusteredColumnChart", "Size", "Lakes", "Lakes by size", filter=ALL, colors=["Size", SIZE], sort=["c", "Size", "Ascending"], units=1)]]],
            [1, [[1, rank(["Lake", "Country"], ["Times a circle", "Shore (km)"], "Times a circle", "The most winding shores: how many times longer than the shore of a round lake", filter=["Lake", list(wind)], also=BIG, size=9)],
                 [1, heat("Country", "Size", "Lakes", "Lakes by country and size", [11, 7], filter=["Country", list(n[:11])], also=ALL, first=95, size=8)]]]]),
        dict(key="north", tab="The north", title="A northern thing", rows=[
            [1, [[1, ch("columnChart", "Lat_band", "Lakes", "79% of all lakes lie north of 50\u00b0 N: lakes by latitude, from south (-60) to north (80)", series="Continent", filter=ALL, colors=["Continent", CONT], years=[-65, 85], **L)]]],
            [1, [[1.5, ch("columnChart", "Lat_band", "Surface (km\u00b2)", "Surface of the lakes by latitude (km\u00b2)", series="Continent", filter=ALL, colors=["Continent", CONT], years=[-65, 85], **L)],
                 [1, ch("clusteredBarChart", "Continent", "Average size (km\u00b2)", "Average size of a lake (km\u00b2), with Russia and the Caspian Sea in Europe", filter=["Continent", list(CONT)], colors=["Continent", CONT])]]]]),
        dict(key="heights", tab="High and low", rows=[
            [1, [[1, ch("clusteredColumnChart", "Height_band", "Lakes", "Lakes by height above the sea", filter=ALL, colors=["Height_band", ELEV], sort=["c", "Height_band", "Ascending"], units=1)],
                 [1.25, ch("hundredPercentStackedBarChart", "Country", "Lakes", "Twelve countries: their lakes by height above the sea", series="Height_band", filter=["Country", mix], also=ALL, colors=["Height_band", ELEV], **L)]]],
            [1, [[1.2, rank(["Lake", "Country"], ["Height above the sea (m)", "Surface (km\u00b2)"], "Height above the sea (m)", "The highest lakes of 100 km\u00b2 or more", filter=["Lake", list(top)], also=BIG, size=9)],
                 [1, rank(["Lake", "Country"], ["Height above the sea (m)"], "Height above the sea (m)", "The lowest lakes of 100 km\u00b2 or more", filter=["Lake", list(low)], also=BIG, asc=True, size=9)]]]]),
    ]


BL = '{T}[Part] IN {"All lakes", "Large lake"}'
ONE = lambda c: f'IF(ISFILTERED({{T}}[Lake]), CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "Large lake")), CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "All lakes")))'
A = lambda c, *f: f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "All lakes")' + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
B = lambda x: f'CALCULATE({x}, KEEPFILTERS({{T}}[Part] = "Large lake"))'
P = {"WorldLakes": dict(csv="lakes.csv", pages=pages, title="Lakes of the world: 1.43 million", style="canoe", rows="Count rows", dims="Country,Continent,Size,Height_band,Kind,Part",
    about="All 1,427,688 lakes of the database HydroLAKES with a surface of at least 0.1 square kilometres (10 hectares), fresh and salt, with 6,687 reservoirs. Smaller lakes are not in the data. The outlines come from maps and satellite pictures of different years, for a large part from February 2000: lakes that shrank or grew since then have their old size, and the Large Aral Sea is shown far bigger than it is today. The maps for Canada are more detailed than those for northern Russia, so the two countries cannot be compared exactly. The water of a lake is mostly an estimate: volume and depth were reported for 6,989 lakes, among them the largest ones, and calculated by a model from the shape of the land for all others. Depth here means the average depth, not the deepest point. A lake on a border belongs to one country in the data, for example Superior to the United States and Victoria to Uganda; only the Caspian Sea was given its own label. All of Russia, with Siberia, is in Europe in the data. The height above the sea comes from an elevation model and can be some metres wrong. A lake that crosses a line of latitude is placed at the point where its water flows out. The map uses squares of three degrees, which are smaller near the poles. How winding a shore is compares its length with the shore of a round lake of the same surface.",
    source="HydroLAKES version 1.0, Messager, M.L., Lehner, B., Grill, G., Nedeva, I., Schmitt, O. (2016): Estimating the volume and age of water stored in global lakes using a geo-statistical approach, Nature Communications 7: 13603, https://www.hydrosheds.org/products/hydrolakes, retrieved on 24 December 2026, licensed under Creative Commons Attribution (CC-BY) 4.0. Prepared: lakes added up by country, size, height and latitude; lakes of 50 square kilometres or more listed one by one; short names of countries, labels for lakes without a name and squares for the map added.",
    m=[f"Lakes={ONE('Lakes_n')}|#,0", f"Surface (km\u00b2)={ONE('Area_km2')}|#,0", f"Water (km\u00b3)={ONE('Water_km3')}|#,0",
       "Lakes in Canada=DIVIDE(" + A("Lakes_n", '{T}[Country] = "Canada"') + ", " + A("Lakes_n") + ")|0.0%", "Water in the Caspian Sea=DIVIDE(" + A("Water_km3", '{T}[Country] = "Caspian Sea (shared)"') + ", " + A("Water_km3") + ")|0.0%",
       f"Average size (km\u00b2)=DIVIDE({A('Area_km2')}, {A('Lakes_n')})|0.0", "Share of all lakes=SUM({T}[Share_of_all])|0.0%", "Average depth (m)=" + B("MAX({T}[Depth_m])") + "|#,0", "Times a circle=" + B("MAX({T}[Winding])") + "|0.0", "Shore (km)=" + B("SUM({T}[Shore_km])") + "|#,0",
       "Height above the sea (m)=" + B("MAX({T}[Elevation_m])") + "|#,0", "Longitude=AVERAGE({T}[Cell_lon])|0.0", "Latitude=AVERAGE({T}[Cell_lat])|0.0"])}
