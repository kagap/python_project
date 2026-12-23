"""Round 21: the shared bikes of Jersey City and Hoboken. The name of the brand is only in the source, as the licence of the data asks."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

CITY = {"Jersey City": "#FF6B4A", "Hoboken": "#00A59B", "Between the two cities": "#8E5BD0"}
TWO = {k: CITY[k] for k in ("Jersey City", "Hoboken")}
RIDER = {"Members": "#3D5AFE", "Casual riders": "#FFB400"}
BIKE = {"Electric": "#6FAF00", "Classic": "#E8418C"}
WAY = {"Bikes taken": "#E8418C", "Bikes returned": "#00A59B"}
BAND = {"1 Under 5,000 trips": "#FFD27A", "2 5,000 to 8,000": "#FF9F45", "3 8,000 to 12,000": "#E8418C", "4 12,000 or more": "#3D5AFE", "5 Station": "#1F2A44"}
LEN = {"1 Under 5 minutes": "#FFB400", "2 5 to 10": "#FF6B4A", "3 10 to 20": "#E8418C", "4 20 to 45": "#8E5BD0", "5 45 or more": "#3D5AFE"}
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#3D5AFE", "#3D5AFE", "#6FAF00", "#6FAF00", "#6FAF00", "#FFB400", "#FFB400", "#FFB400", "#FF6B4A", "#FF6B4A", "#FF6B4A", "#3D5AFE")))
L = dict(labels=False)
DAY, NOW = ["Part", ["Day"]], ["Period", ["2024 to 2026"]]
HOURS = [f"{h:02d}h" for h in range(5, 24)]
HCOL = {h: "#E8418C" if h < "10h" else "#FFB400" if h < "16h" else "#8E5BD0" if h < "20h" else "#3D5AFE" for h in HOURS}


def pages(clean):
    d = pd.read_csv(clean / "jcbikes.csv", low_memory=False, keep_default_na=False)
    s = d[d.Part == "Station"].copy()
    for c in ("Trips_n", "Am_in", "Am_out"):
        s[c] = s[c].astype(int)
    s["net"] = s.Am_in - s.Am_out
    s = s.sort_values("net")
    tide = list(s.Station.iloc[:9]) + list(s.Station.iloc[-9:])
    tidec = {n: "#00A59B" if v > 0 else "#E8418C" for n, v in zip(s.Station, s.net) if n in tide}
    top = s.nlargest(12, "Trips_n")
    big = s[s.Trips_n >= 10000].assign(e=lambda q: q.Electric_n.astype(int) / q.Trips_n).sort_values("e")
    el = list(big.Station.iloc[:8]) + list(big.Station.iloc[-8:])
    col = lambda names: ["Station", {n: CITY[c] for n, c in zip(s.Station, s.City) if n in names}]
    years = list(range(2016, 2027))
    return [
        dict(key="overview", tab="Map", kpi=["Trips", "Trips in 2025", "Busiest day", "Electric since 2024", "Median minutes in 2026"], prec=["Median minutes in 2026"], rows=[
            [1, [[1.35, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Link_band", title="The 200 busiest links between two stations, both ways, January 2024 to November 2026", ranges=[[-74.115, -74.005], [40.695, 40.76]], colors=BAND, filter=["Part", ["Web"]])],
                 [1, [ch("clusteredBarChart", "Station", "Trips from the station", "The 12 busiest stations by trips started, since 2024", filter=["Station", list(top.Station)], colors=col(list(top.Station)), units=1),
                      ch("columnChart", "Year_no", "Trips", "Trips by year (2015 from 21 September, 2026 to November)", series="City", filter=DAY, colors=["City", TWO], years=[2014, 2027], **L)]]]]]),
        dict(key="growth", tab="Growth", title="Eleven years of growth", rows=[
            [0.98, [[1, heat("Year_no", "Month_name", "Trips a day", "Trips on an average day of the month: May 2021 brought the bikes to Hoboken", [11, 12], filter=DAY, also=["Year_no", years], size=10, first=70)]]],
            [1, [[1, ch("columnChart", "Year_no", "Stations", "Stations with trips in the year, by name", series="City", colors=["City", TWO], filter=["Part", ["Stations in a year"]], years=[2014, 2027], **L)],
                 [1, ch("lineChart", "Year_no", "Share of casual riders", "Share of casual riders: highest in 2021", filter=DAY, years=[2015, 2026])],
                 [1, ch("lineChart", "Year_no", "Median minutes", "Median minutes of a trip: long rides in 2020", filter=["Part", ["Typical year"]], years=[2015, 2026])]]]]),
        dict(key="clock", tab="Clock", rows=[
            [0.8, [[1, heat("Weekday", "Hour_text", "Trips in an hour", "Trips in an average hour, 2024 to 2026: two rush hours, and a long Saturday afternoon", [7, 19], filter=NOW, also=["Hour_text", HOURS], size=10, first=110)]]],
            [1, [[1, ch("lineChart", "Hour_no", "Trips in an hour", "Average day by hour: members commute", series="Rider", filter=NOW, colors=["Rider", RIDER], years=[0, 23], **L)],
                 [1, ch("clusteredColumnChart", "Hour_text", "Share of the day", "2019: the morning peak", filter=["Period", ["2019, before the pandemic"]], also=["Hour_text", HOURS], colors=["Hour_text", HCOL], sort=["c", "Hour_text", "Ascending"], **L)],
                 [1, ch("clusteredColumnChart", "Hour_text", "Share of the day", "April to December 2020: it was gone", filter=["Period", ["2020, April to December"]], also=["Hour_text", HOURS], colors=["Hour_text", HCOL], sort=["c", "Hour_text", "Ascending"], **L)]]]]),
        dict(key="tide", tab="Tide", title="The tide of the bikes, 2024 to 2026", rows=[
            [1, [[1.05, ch("clusteredBarChart", "Station", "Bikes gained in a morning", "Returned less taken on a weekday, 6:00 to 10:00: bikes flow to the trains and the river", filter=["Station", tide], colors=["Station", tidec])],
                 [1, [ch("lineChart", "Hour_no", "Bikes in an hour", "Grove St PATH on a weekday: bikes come in the morning and leave in the evening", series="Way", filter=["Station", ["Grove St PATH"]], also=["Part", ["Tide"]], colors=["Way", WAY], years=[0, 23], **L),
                      ch("lineChart", "Hour_no", "Bikes in an hour", "Hamilton Park on a weekday: the other way round", series="Way", filter=["Station", ["Hamilton Park"]], also=["Part", ["Tide"]], colors=["Way", WAY], years=[0, 23], **L)]],
                 [1, rank(["Link"], ["Trips there", "Trips back"], "Trips there", "The busiest links, the stronger way first", size=9)]]]]),
        dict(key="bikes", tab="Bikes", title="Electric or classic, 2024 to 2026", rows=[
            [1, [[1, ch("clusteredBarChart", "Station", "Electric share", "Electric share of trips: the lowest and the highest eight stations", filter=["Station", el], colors=["Station", {n: BIKE["Classic"] if i < 8 else BIKE["Electric"] for i, n in enumerate(el)}])],
                 [1, [ch("hundredPercentStackedColumnChart", "Month_name", "Trips", "Electric and classic by month", series="Bike", filter=["Bike", list(BIKE)], also=DAY, colors=["Bike", BIKE], sort=["c", "Month_name", "Ascending"], **L),
                      ch("hundredPercentStackedBarChart", "Rider", "Trips", "Who rides what", series="Bike", filter=["Bike", list(BIKE)], also=DAY, colors=["Bike", BIKE])]],
                 [1, [ch("clusteredColumnChart", "Trip_length", "Trips", "Trips by length: most are under ten minutes", filter=["Bike", list(BIKE)], also=DAY, colors=["Trip_length", LEN], units=1, sort=["c", "Trip_length", "Ascending"]),
                      ch("clusteredBarChart", "Bike", "Median speed (km/h)", "Median speed in a straight line (km/h)", filter=["Part", ["Typical bike"]], colors=["Bike", BIKE])]]]]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


KNOWN = ', KEEPFILTERS({T}[Year_no] >= 2024)'
P = {"JerseyCityBikes": dict(csv="jcbikes.csv", pages=pages, title="Jersey City by shared bike: 7.1 million trips", style="pedal", rows="Sum rows", dims="City,Rider,Bike,Trip_length,Station,Link,Year_no,Month_name,Weekday,Period,Part",
    about="Trips on shared bikes that started in Jersey City and Hoboken, New Jersey, from 21 September 2015 to 30 November 2026: 7,137,585 trips. Trips that started in New York City are not here. Hoboken joined in May 2021. The operator already took out trips by its staff. For this report, 13,676 double rows, 61,835 trips under one minute and 685 trips that started elsewhere or without a station were removed too. Electric or classic is shown only from January 2024. Before that the label of the bike cannot be trusted: it says 5% electric in December 2023 and 61% one month later. Members have a membership; casual riders do not. The operator changed these names in 2021. The map shows straight lines between stations, not the streets that people took. It shows the 200 busiest pairs of stations; both ways count together. The dots of the lines only draw the link. Speed is also in a straight line, for trips over 300 metres and under two hours, so the real speed is higher. Stations are counted by name, so a station that was renamed counts twice in that year. The page Tide compares bikes returned and taken; bikes that the staff moved are not in the data. 0.4% of the trips since 2024 have no end station. Weekdays include public holidays. All tables hold sums; there is no single trip and no rider in this report.",
    source="Citi Bike trip histories (files JC, September 2015 to November 2026), Lyft Bikes and Scooters, LLC, https://citibikenyc.com/system-data, retrieved on 23 December 2026. Data licence agreement: https://citibikenyc.com/data-sharing-policy; it allows the data as source material in analyses and reports published for non-commercial purposes, and not as a stand-alone dataset. This is an independent, non-commercial report. It is not affiliated with, approved, endorsed or sponsored by the operator or its sponsor. Prepared: 135 monthly files added up by day, hour, station and link.",
    m=[f"Trips={s('Trips_n', 'Day')}|#,0", f"Trips in 2025={s('Trips_n', 'Day', ', KEEPFILTERS({T}[Year_no] = 2025)')}|#,0", f"Busiest day=MAXX(CALCULATETABLE(VALUES({{T}}[Date]), KEEPFILTERS({{T}}[Part] = \"Day\")), {s('Trips_n', 'Day')})|#,0",
       f"Electric since 2024=DIVIDE({s('Trips_n', 'Day', KNOWN + ', KEEPFILTERS({T}[Bike] = ' + chr(34) + 'Electric' + chr(34) + ')')}, {s('Trips_n', 'Day', KNOWN)})|0.0%",
       'Median minutes in 2026=CALCULATE(MAX({T}[Minutes_mid]), KEEPFILTERS({T}[Part] = "Typical year"), KEEPFILTERS({T}[Year_no] = 2026))|0.0', f"Trips a day=DIVIDE({s('Trips_n', 'Day')}, CALCULATE(DISTINCTCOUNT({{T}}[Date]), KEEPFILTERS({{T}}[Part] = \"Day\")))|#,0",
       f"Stations={s('Stations_n', 'Stations in a year')}|0", f"Share of casual riders=DIVIDE({s('Trips_n', 'Day', ', KEEPFILTERS({T}[Rider] = ' + chr(34) + 'Casual riders' + chr(34) + ')')}, {s('Trips_n', 'Day')})|0%", 'Median minutes=CALCULATE(MAX({T}[Minutes_mid]), KEEPFILTERS({T}[Part] = "Typical year"))|0.0',
       f"Trips in an hour=DIVIDE({s('Trips_avg', 'Clock')}, CALCULATE(DISTINCTCOUNT({{T}}[Weekday]), KEEPFILTERS({{T}}[Part] = \"Clock\"), REMOVEFILTERS({{T}}[Rider]), REMOVEFILTERS({{T}}[Hour_no])))|#,0", f"Share of the day=DIVIDE({s('Trips_avg', 'Clock')}, {s('Trips_avg', 'Clock', ', REMOVEFILTERS({T}[Hour_no]), REMOVEFILTERS({T}[Hour_text])')})|0.0%",
       f"Trips from the station={s('Trips_n', 'Station')}|#,0", f"Bikes gained in a morning=DIVIDE({s('Am_in', 'Station')} - {s('Am_out', 'Station')}, 761)|0.0", f"Bikes in an hour={s('Trips_avg', 'Tide')}|0.0", f"Trips there={s('There_n', 'Link')}|#,0", f"Trips back={s('Back_n', 'Link')}|#,0",
       f"Electric share=DIVIDE({s('Electric_n', 'Station')}, {s('Trips_n', 'Station')})|0%", 'Median speed (km/h)=CALCULATE(MAX({T}[Speed_mid]), KEEPFILTERS({T}[Part] = "Typical bike"))|0.0', "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
