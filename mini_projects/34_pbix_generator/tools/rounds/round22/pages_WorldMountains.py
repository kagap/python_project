"""Round 22: mountains of the world."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank, wmap

BAND = {"1 under 500": "#2E9E5B", "2 from 500": "#8CBF26", "3 from 1,000": "#F2C230", "4 from 2,000": "#F58A1F", "5 from 3,000": "#E4432D", "6 from 4,000": "#D6246E", "7 from 5,000": "#8E3CC7", "8 from 6,000": "#3D5BD9", "9 from 7,000": "#12B0CC"}
HB = ["Height_band", BAND]
L = dict(labels=False)
MT, CO, RO = ["Part", ["Mountain"]], ["Part", ["Country"]], ["Part", ["Roof"]]


def pages(clean):
    d = pd.read_csv(clean / "mountains.csv", keep_default_na=False, low_memory=False)
    d["h"] = pd.to_numeric(d.Height_m)
    roof, e, t = d[d.Part == "Roof"].sort_values("h", ascending=False), d[d.Part == "Country"], d[d.Part == "Mountain"]
    tint = lambda x: ["Country", dict(zip(x.Country, x.Height_band.map(BAND)))]
    own = tint(roof)
    ultra = list(e[e.Ultra.astype(str) == "1"].Country.value_counts().index[:15])
    high = e[e.h >= 6000].Country.value_counts().index[:11]
    rich = [c for c in e.Country.value_counts().index[:14]]
    asc = e[pd.to_numeric(e.First_ascent) > 0].Country.value_counts().index[:10]
    lo = roof.tail(12)
    best = list(t[t.Ultra.astype(str) == "1"].assign(p=lambda x: pd.to_numeric(x.Prominence_m)).nlargest(13, "p").Mountain)
    return [
        dict(key="overview", tab="Base camp", kpi=["Mountains with a height", "Countries and territories", "Highest mountain (m)", "Main peaks over 8,000 m", "Mountains over 7,000 m"], rows=[
            [1, [[1.9, wmap("The mountains of the world: a dot for each square of two degrees, coloured by its highest mountain (m)", "Height_band", BAND, ranges=[[-182, 182], [-90, 84]]) | dict(filter=["Part", ["Map"]])],
                 [1, ch("columnChart", "Lat_band", "Highest mountain (m)", "The highest mountain at each latitude, from the South Pole (-90) to the north (m)", series="Height_band", filter=["Top", [1]], colors=HB, years=[-95, 85], **L)]]]]),
        dict(key="roofs", tab="Roofs", title="The roof of every country", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", "Highest point (m)", "The highest roofs: highest point of the country (m)", filter=["Country", list(roof.Country[:18])], also=RO, colors=own, units=1)],
                 [1, [ch("clusteredColumnChart", "Height_band", "Countries by roof", "Countries by the height of their highest point (m)", filter=RO, colors=HB, sort=["c", "Height_band", "Ascending"]),
                      rank(["Country", "Mountain"], ["Highest point (m)"], "Highest point (m)", "The lowest roofs", asc=True, filter=RO, also=["Country", list(lo.Country)], size=9)]]]]]),
        dict(key="alone", tab="Standing alone", title="Standing alone: prominence", rows=[
            [1, [[1.35, dict(kind="map", cell="Mountain", m=["Height (m)", "Prominence (m)"], series="Height_band", colors=BAND, title="Peaks with a prominence of 1,500 m or more: height to the right, prominence upwards (m)", filter=["Ultra", [1]], also=MT)],
                 [1, [rank(["Mountain", "Country"], ["Prominence (m)", "Height (m)"], "Prominence (m)", "The most prominent mountains", filter=["Mountain", best], also=["Ultra", [1]], size=9),
                      ch("clusteredBarChart", "Country", "Ultra-prominent peaks", "Peaks with a prominence of 1,500 m or more, by country", filter=["Country", ultra[:10]], colors=["Country", dict(zip(ultra, list(BAND.values()) * 2))])]]]]]),
        dict(key="climbs", tab="First climbs", title="Who was first on top, and when", rows=[
            [1, [[1.5, ch("columnChart", "Decade", "First ascents", "First ascents by decade and height of the mountain (m), if the year is recorded", series="Height_band", filter=MT, colors=HB, years=[1765, 2025], **L)],
                 [1, rank(["Mountain"], ["First climbed", "Height (m)"], "First climbed", "The 14 main peaks over 8,000 m were all first climbed from 1950 to 1964", filter=["Eight", [1]], also=MT, asc=True, size=9)]]],
            [0.8, [[1, ch("lineChart", "Decade", "Average height climbed (m)", "The average first ascent rose from about 3,100 m in the 1850s to 5,300 m in the 1950s", filter=MT, years=[1845, 1965], **L)],
                   [1, ch("clusteredBarChart", "Country", "First ascents by country", "Recorded first ascents by country of the mountain", filter=["Country", list(asc)], colors=["Country", dict(zip(asc, list(BAND.values()) * 2))])]]]]),
        dict(key="countries", tab="Countries", title="Countries and their mountains", rows=[
            [1, [[1.5, heat("Country", "Height_band", "Mountains by country", "Mountains in the list by country and height (m)", [14, 9], filter=["Country", rich], also=CO, first=130, size=9)],
                 [1, [ch("barChart", "Country", "Mountains by country", "Where the mountains over 6,000 m are", series="Height_band", filter=["Country", list(high)], also=["Height_band", ["8 from 6,000", "9 from 7,000"]], colors=HB, **L),
                      ch("hundredPercentStackedBarChart", "Country", "Mountains by country", "Six mountain countries: their mountains by height (m)", series="Height_band", filter=["Country", ["Bolivia", "Peru", "Switzerland", "Norway", "Japan", "New Zealand"]], colors=HB, **L)]]]]]),
    ]


C = lambda x, part, *f: f'CALCULATE({x}, KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
P = {"WorldMountains": dict(csv="mountains.csv", pages=pages, title="Mountains of the world: 104,744 with a height", style="basecamp", rows="Count rows", dims="Country,Height_band,Range,Decade,Part",
    about="All mountains, summits and volcanoes in Wikidata that give a height above the sea and a place on Earth: 104,744 on 24 December 2026. Wikidata is written by volunteers and filled from national lists, so the number of mountains in a country shows how well it is recorded, not how many mountains it has: Switzerland and Spain have long lists, other countries short ones. Hills are included if they are recorded as mountains. A mountain on a border counts once in the totals and once for each of its countries in the charts by country. Side peaks of a big mountain are listed too, so Mountains over 7,000 m includes them; the 14 main peaks over 8,000 m are those with a prominence of 500 m or more. Prominence is how far a mountain rises above the lowest pass that leads to a higher one; it is known for 14,638 of the mountains, and a value of 1,500 m or more makes a peak ultra-prominent. The list of these peaks is not complete. The chart by latitude uses steps of five degrees and only mountains with a prominence of 300 m or more or with pages in ten or more Wikipedia and sister projects. The highest point of a country comes from the entry of the country, includes its islands and territories far away, such as Greenland for Denmark, and can be a hill or a flat island. The year of the first ascent is recorded for only 1,193 mountains, mostly in Europe and North America, and often means the first known climb by visitors. Single heights and places can be wrong or differ from other sources.",
    source="Wikidata, https://www.wikidata.org, retrieved on 24 December 2026 through https://qlever.dev/wikidata and https://query.wikidata.org. Structured data in Wikidata are available under the Creative Commons CC0 License. Prepared: heights in metres; mountains on other planets, whole massifs and ranges, 2,782 entries with the same height within about 5 km of another one and two wrong heights removed; the wrong places of three mountains left out; prominence above the height left out; bands of height, squares for the map and short names of countries added.",
    m=[f"Mountains with a height={C('COUNTROWS({T})', 'Mountain')}|#,0", "Countries and territories=" + C("DISTINCTCOUNT({T}[Country])", "Country") + "|0", "Highest mountain (m)=" + C("MAX({T}[Height_m])", "Mountain") + "|#,0", "Main peaks over 8,000 m=" + C("COUNTROWS({T})", "Mountain", "{T}[Eight] = 1") + "|0",
       "Mountains over 7,000 m=" + C("COUNTROWS({T})", "Mountain", "{T}[Height_m] >= 7000") + "|0", "Highest point (m)=" + C("MAX({T}[Height_m])", "Roof") + "|#,0", "Countries by roof=" + C("COUNTROWS({T})", "Roof") + "|0",
       "Height (m)=" + C("MAX({T}[Height_m])", "Mountain") + "|#,0", "Prominence (m)=" + C("MAX({T}[Prominence_m])", "Mountain") + "|#,0", "Ultra-prominent peaks=" + C("COUNTROWS({T})", "Country", "{T}[Ultra] = 1") + "|0",
       "First ascents=" + C("COUNTROWS({T})", "Mountain", "{T}[First_ascent] > 0") + "|#,0", "First climbed=" + C("MIN({T}[First_ascent])", "Mountain") + "|0", "Average height climbed (m)=" + C("AVERAGE({T}[Height_m])", "Mountain", "{T}[First_ascent] > 0") + "|#,0",
       "First ascents by country=" + C("COUNTROWS({T})", "Country", "{T}[First_ascent] > 0") + "|0", "Mountains by country=" + C("COUNTROWS({T})", "Country") + "|#,0", "Longitude=AVERAGE({T}[Cell_lon])|0.0", "Latitude=AVERAGE({T}[Cell_lat])|0.0"])}
