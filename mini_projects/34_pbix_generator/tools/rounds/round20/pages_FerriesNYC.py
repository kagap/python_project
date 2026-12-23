"""Round 20: the NYC Ferry."""
import pandas as pd
from pages1 import ch
from pages2 import heat

ROUTE = {"East River": "#0072CE", "Astoria": "#FF6A13", "South Brooklyn": "#F5B700", "Rockaway": "#8031A7", "Soundview": "#00843D", "Rockaway-Soundview": "#E0569B", "St. George": "#E4002B", "Lower East Side": "#00A3AD", "Governors Island": "#8DB600", "Rockaway Reserve": "#6B7C93"}
BORO = {"Bronx": "#0072CE", "Brooklyn": "#E4002B", "Manhattan": "#F5B700", "Queens": "#00843D", "Staten Island": "#FF6A13"}          # the order of the style, which the dots of the map take
SEASON = {"Winter": "#0072CE", "Spring": "#00843D", "Summer": "#F5B700", "Autumn": "#FF6A13"}
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#0072CE", "#0072CE", "#00843D", "#00843D", "#00843D", "#F5B700", "#F5B700", "#F5B700", "#FF6A13", "#FF6A13", "#FF6A13", "#0072CE")))
WD = dict(zip("1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(","), ("#0072CE", "#00A3AD", "#00843D", "#8DB600", "#F5B700", "#FF6A13", "#E4002B")))
WP = {"Monday to Friday": "#0072CE", "Weekend": "#FF6A13"}
L = dict(labels=False)
BIG = [r for r in ROUTE if r not in ("Rockaway Reserve", "Governors Island", "Lower East Side")]


def pages(clean):
    d = pd.read_csv(clean / "ferries.csv", low_memory=False, keep_default_na=False)
    b = d[d.Part == "Landing"].drop_duplicates("Landing").set_index("Landing").Borough
    names = [x for x in b.index if x != "Not given"]
    pier = ["Landing", {n: BORO[b[n]] for n in names}]
    real, hrs = ["Landing", names], ["Part", ["Landing hours"]]
    return [
        dict(key="overview", tab="Harbour", kpi=["Boardings", "Landings", "Busiest day", "Summer day", "Winter day"], prec=[], rows=[
            [1, [[1.3, dict(kind="bubble", cat="Pier", m=["Longitude", "Latitude", "Boardings by landing"], series="Borough", title="The landings around the harbour: a bigger dot has more boardings (some names left out)", filter=real, ranges=[[-74.1, -73.8], [40.57, 40.83]])],
                 [1, [ch("clusteredBarChart", "Route", "Boardings", "Boardings by route, July 2017 to October 2026", colors=["Route", ROUTE], units=1), ch("clusteredColumnChart", "Season", "Boardings a day", "An average day by season", filter=["Season", list(SEASON)], colors=["Season", SEASON], units=1)]]]]]),
        dict(key="seasons", tab="Seasons", title="A summer boat", rows=[
            [1, [[1, heat("Year_no", "Month_name", "Boardings a day", "Boardings on an average day of the month", [10, 12], filter=["Part", ["Day"]], size=10, first=60)]]],
            [1, [[1, ch("clusteredColumnChart", "Month_name", "Boardings a day", "Average day by month, all years", filter=["Part", ["Day"]], colors=["Month_name", MONTH], units=1, sort=["c", "Month_name", "Ascending"])], [1, ch("columnChart", "Year_no", "Boardings", "Boardings by year and season (2017 from July, 2026 to October)", series="Season", filter=["Part", ["Day"]], colors=["Season", SEASON], years=[2016, 2027], **L)]]]]),
        dict(key="routes", tab="Routes", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Boardings", "Boardings by year and route", series="Route", filter=["Part", ["Day"]], colors=["Route", ROUTE], years=[2016, 2027], **L)]]],
            [1, [[1.4, heat("Route", "Month_name", "Boardings a day", "Average day by route and month, while the route was running", [7, 12], filter=["Part", ["Day"]], also=["Route", BIG], size=9, first=130)], [1, ch("clusteredBarChart", "Route", "Weekend day against a weekday", "A weekend day against a weekday: 200% is twice as many", filter=["Route", BIG], colors=["Route", ROUTE])]]]]),
        dict(key="landings", tab="Landings", rows=[
            [1, [[1, ch("clusteredBarChart", "Landing", "Boardings by landing", "Boardings by landing, coloured by borough", filter=real, colors=pier, units=1)],
                 [1, ch("clusteredBarChart", "Landing", "Share boarding before 10 on weekdays", "Weekday boardings before 10:00: where people live, and where they work", filter=real, colors=pier)]]]]),
        dict(key="rhythm", tab="Rhythm", title="The clock of the ferry, 2022 to 2026", rows=[
            [1, [[1, heat("Weekday", "Hour_text", "Boardings in an hour", "Boardings in an average hour", [7, 17], filter=["Part", ["Rhythm"]], also=["Hour_text", [f"{h:02d}" for h in range(6, 23)]], size=10, first=110)]]],
            [1, [[1.4, ch("lineChart", "Hour_no", "Boardings in an hour", "Two different days: by hour", series="Week_part", filter=["Part", ["Rhythm"]], colors=["Week_part", WP], sort=["c", "Hour_no", "Ascending"], years=[5, 23], **L)], [1, ch("clusteredColumnChart", "Weekday", "Boardings in a day", "Average day of the week", filter=["Part", ["Rhythm"]], colors=["Weekday", WD], units=1, sort=["c", "Weekday", "Ascending"])]]]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


DAYS = lambda extra="": f'CALCULATE(DISTINCTCOUNT({{T}}[Date]), KEEPFILTERS({{T}}[Part] = "Day"){extra})'
OWN = lambda w: f'CALCULATE(DISTINCTCOUNT({{T}}[Date]), KEEPFILTERS({{T}}[Part] = "Day"), KEEPFILTERS({{T}}[Week_part] = "{w}"))'
W = lambda w: f', KEEPFILTERS({{T}}[Week_part] = "{w}")'
SE = lambda x: f', {{T}}[Season] = "{x}"'
P = {"FerriesNYC": dict(csv="ferries.csv", pages=pages, title="New York by ferry: 55.7 million boardings", style="harbour", rows="Sum rows", dims="Route,Landing,Borough,Season,Month_name,Weekday,Week_part,Schedule,Year_no,Part",
    about="Everybody who boarded a boat of the NYC Ferry from 1 July 2017 to 31 October 2026: 55,707,990 boardings on ten routes at 25 landings. A boarding is not a passenger: people who change boats count twice, and the city also counts children who ride free and crew who are off duty. Only boarding is counted, so nothing is known about where people got off. The big orange Staten Island Ferry is another service and is not here. Averages of a day divide by the days with rows in the data; there are none for 1 February 2021 and for 29 January to 10 February 2026, and on three days in the winter of 2022 and 2026 all counts are zero. 2017 starts in July and 2026 ends in October. In 2020 and 2021 the pandemic kept people at home. Routes changed: the Lower East Side route ran from 2018 to 2020, St. George opened in 2021, and in December 2025 Rockaway and Soundview were joined into one route, so their numbers are not comparable over time. Piers a few steps apart in Dumbo, on Governors Island and in Midtown West were joined into one landing each. The page Rhythm and the share before 10:00 use the years 2022 to 2026. The dots of the landings were placed by hand and are approximate.",
    source="NYC Ferry Ridership, New York City Economic Development Corporation, NYC Open Data, https://data.cityofnewyork.us/d/t5n6-gx8c, retrieved on 23 December 2026; the page names no licence. Prepared: 3,101,082 hourly rows added up on the server by day, hour, route and landing, names of routes written out, boroughs and positions added.",
    m=[f"Boardings={s('Boardings_n', 'Day')}|#,0", 'Landings=CALCULATE(DISTINCTCOUNT({T}[Landing]), KEEPFILTERS({T}[Part] = "Landing"), KEEPFILTERS({T}[Landing] <> "Not given"))|0', f"Boardings a day=DIVIDE({s('Boardings_n', 'Day')}, {DAYS()})|#,0",
       f"Busiest day=MAXX(CALCULATETABLE(VALUES({{T}}[Date]), KEEPFILTERS({{T}}[Part] = \"Day\")), {s('Boardings_n', 'Day')})|#,0", f"Summer day=DIVIDE({s('Boardings_n', 'Day', SE('Summer'))}, {DAYS(SE('Summer'))})|#,0", f"Winter day=DIVIDE({s('Boardings_n', 'Day', SE('Winter'))}, {DAYS(SE('Winter'))})|#,0",
       f"Weekend day against a weekday=DIVIDE(DIVIDE({s('Boardings_n', 'Day', W('Weekend'))}, {OWN('Weekend')}), DIVIDE({s('Boardings_n', 'Day', W('Monday to Friday'))}, {OWN('Monday to Friday')}))|0%",
       f"Boardings by landing={s('Boardings_n', 'Landing')}|#,0", f"Share boarding before 10 on weekdays=DIVIDE({s('Boardings_n', 'Landing hours', ', KEEPFILTERS({T}[Schedule] = ' + chr(34) + 'Weekday' + chr(34) + '), KEEPFILTERS({T}[Hour_no] < 10)')}, {s('Boardings_n', 'Landing hours', ', KEEPFILTERS({T}[Schedule] = ' + chr(34) + 'Weekday' + chr(34) + ')')})|0.0%",
       f"Boardings in an hour=DIVIDE({s('Boardings_avg', 'Rhythm')}, CALCULATE(DISTINCTCOUNT({{T}}[Weekday]), KEEPFILTERS({{T}}[Part] = \"Rhythm\")))|#,0", f"Boardings in a day=DIVIDE({s('Boardings_avg', 'Rhythm')}, CALCULATE(DISTINCTCOUNT({{T}}[Weekday]), KEEPFILTERS({{T}}[Part] = \"Rhythm\")))|#,0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
