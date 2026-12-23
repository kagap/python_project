"""Round 20: visits to the US national parks."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

L = dict(labels=False)
RE = {"Alaska": "#3E7CB8", "Canyons and deserts": "#E4572E", "East and South": "#2FA36B", "Islands": "#D9447F", "Pacific coast": "#17A2A2", "Plains and lakes": "#F2A51E", "Rocky Mountains": "#8A5CD0"}
MC = ["#5B8DEF", "#7A6FE0", "#3FB6C9", "#2FA36B", "#8CBF3F", "#F2C230", "#F29A1E", "#E4572E", "#C8401E", "#D9447F", "#9B5BB5", "#4C78A8"]
MO = {f"{i + 1:02d} {m}": c for i, (m, c) in enumerate(zip("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), MC))}
PE = {"1 1979 to 1989": "#8C6A4A", "2 1990s": "#17A2A2", "3 2000s": "#2E8BD8", "4 2010 to 2015": "#8A5CD0", "5 2016 to 2019": "#F2A51E", "6 Since 2020": "#E4572E"}
SIX = {"Yellowstone": "#F2A51E", "Yosemite": "#17A2A2", "Grand Canyon": "#E4572E", "Zion": "#D9447F", "Glacier": "#8A5CD0", "Acadia": "#2FA36B"}


def pages(clean):
    d = pd.read_csv(clean / "parks.csv")
    y = d[d.Year_no == 2025].groupby("Park").Visits_n.sum().sort_values(ascending=False)
    reg = d.drop_duplicates("Park").set_index("Park").Region.map(RE).to_dict()
    pick = lambda s: ["Park", {k: reg[k] for k in s}]
    p = d.groupby(["Park", "Year_no"]).Visits_n.sum().unstack()
    big = p[p[2019] >= 200000]
    g = (big[2025] / big[2019] - 1).sort_values()
    top, few, up, down = list(y.index[:12]), list(y.index[-12:]), list(g.index[-11:]), list(g.index[:11])
    show = ["Haleakala", "Everglades", "Dry Tortugas", "Saguaro", "Death Valley", "Joshua Tree", "Big Bend", "Zion", "Arches", "Grand Canyon", "Great Smoky Mountains", "Yosemite", "Shenandoah", "Acadia", "Rocky Mountain", "Yellowstone", "Glacier", "Denali", "Isle Royale", "Katmai"]
    return [
        dict(key="overview", tab="Trail map", kpi=["Visits in 2025", "Parks", "Visits since 1979", "Share of the ten busiest", "Parks with a record since 2020"], prec=["Share of the ten busiest"], rows=[
            [1, [[1.75, dict(kind="bubble", cat="Park", m=["Longitude", "Latitude", "Visits in 2025"], series="Region", title="The parks of the 48 states: the bigger the dot, the more visits", ranges=[[-126, -66], [24, 50]])],
                 [1, ch("clusteredBarChart", "Park", "Visits in 2025", "The twelve busiest parks", filter=["Park", top], colors=pick(top), units=1)]]]]),
        dict(key="seasons", tab="Seasons", title="When to go", rows=[
            [1, [[1.6, heat("Park", "Month_name", "Share of its year", "Twenty parks, each month's share of the park's year since 2016", [20, 12], first=150, filter=["Park", show], also=["Year_no", list(range(2016, 2026))], size=9)],
                 [1, [ch("clusteredColumnChart", "Month_name", "Visits", "Visits by month in 2025, all parks", filter=["Year_no", [2025]], colors=["Month_name", MO], **L), ch("clusteredColumnChart", "Busiest_month", "Parks", "Parks by their busiest month", colors=["Busiest_month", MO], units=1)]]]]]),
        dict(key="years", tab="Years", rows=[
            [1.1, [[1, ch("columnChart", "Year_no", "Visits", "Visits by year: a rise until 1997, a pause, the gap of 2020 and the record of 2024", series="Region", colors=["Region", RE], years=[1979, 2025], **L)]]],
            [1, [[1, ch("lineChart", "Year_no", "Visits", "Six famous parks", series="Park", filter=["Park", list(SIX)], colors=["Park", SIX], years=[1979, 2025], **L)], [1, ch("hundredPercentStackedColumnChart", "Year_no", "Visits", "The share of each part of the country", series="Region", colors=["Region", RE], years=[1979, 2025], **L)]]]]),
        dict(key="change", tab="Since 2019", title="Before and after the pandemic", rows=[
            [1, [[1, ch("clusteredBarChart", "Park", "Change 2019 to 2025", "Grew the most (parks with 200,000 visits in 2019)", filter=["Park", up], colors=pick(up))], [1, ch("clusteredBarChart", "Park", "Change 2019 to 2025", "Lost the most", filter=["Park", down], colors=pick(down), sort=["m", "Change 2019 to 2025", "Ascending"])],
                 [1, [ch("clusteredColumnChart", "Record_period", "Parks", "Parks by the time of their record year", colors=["Record_period", PE], units=1), ch("clusteredBarChart", "Region", "Change 2019 to 2025", "Change by part of the country", colors=["Region", RE])]]]]]),
        dict(key="quiet", tab="All parks", title="All 64 parks and the quiet ones", rows=[
            [1, [[1.7, rank(["Park", "State", "Region", "Busiest_month", "Record_year"], ["Visits in 2025", "Best year"], "Visits in 2025", "Every park with its busiest month and its record")], [1, ch("clusteredBarChart", "Park", "Visits in 2025", "The twelve quietest parks: five of them in Alaska", filter=["Park", few], colors=pick(few), units=1)]]]]),
    ]


V = "SUM({T}[Visits_n])"
P = {"NationalParks": dict(csv="parks.csv", pages=pages, title="America's national parks: 94 million visits", style="ranger", rows="Count rows", dims="Region,State,Park,Year_no,Month_name,Busiest_month,Record_year,Record_period",
    about="Recreation visits to the 64 national parks of the United States, month by month from 1979 to 2025, as the National Park Service publishes them. Only parks with the name national park are here, not the other 370 or so units (monuments, seashores, battlefields), which bring the whole system to 323 million visits in 2025. A visit is an entry, not a person: someone who drives into a park on three days counts three times. The parks count with road counters and formulas that change from time to time, and closed roads, broken counters and new methods can move a number without any change in the crowd, so treat big jumps of one park with care. Several parks became national parks after 1979 (Gateway Arch, Indiana Dunes, White Sands, New River Gorge, Chiricahua and others); the source gives their earlier years under today's name and so does this report. Seven parks start in the 1980s and American Samoa in 2002. The busiest month uses the years since 2016. Records are only records since 1979. A park in several states is shown in its main state, and the parts of the country are groups made for this report. Alaska, Hawaii, the Virgin Islands and American Samoa lie outside the map and are in all the other charts.",
    source="National Park Service, Visitor Use Statistics, Stats API (https://irmaservices.nps.gov/Stats/v1), and the centres of the park boundaries from the NPS Land Resources Division, retrieved on 23 December 2026. Works of the National Park Service are generally in the public domain. Prepared: parks chosen by name, regions, record year and busiest month added. This report is not made or endorsed by the National Park Service.",
    m=[f"Visits={V}|#,0", f"Visits in 2025=CALCULATE({V}, KEEPFILTERS({{T}}[Year_no] = 2025))|#,0", "Parks=DISTINCTCOUNT({T}[Park])|0", f"Visits since 1979={V}|#,0",
       f"Share of the ten busiest=DIVIDE(SUMX(TOPN(10, VALUES({{T}}[Park]), CALCULATE({V}, {{T}}[Year_no] = 2025), DESC), CALCULATE({V}, {{T}}[Year_no] = 2025)), CALCULATE({V}, {{T}}[Year_no] = 2025))|0%",
       "Parks with a record since 2020=CALCULATE(DISTINCTCOUNT({T}[Park]), KEEPFILTERS({T}[Record_year] >= 2020))|0", f"Share of its year=DIVIDE({V}, CALCULATE({V}, REMOVEFILTERS({{T}}[Month_name])))|0%",
       f"Change 2019 to 2025=DIVIDE(CALCULATE({V}, {{T}}[Year_no] = 2025), CALCULATE({V}, {{T}}[Year_no] = 2019)) - 1|+0%;-0%;0%", f"Best year=MAXX(VALUES({{T}}[Year_no]), CALCULATE({V}))|#,0",
       "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
