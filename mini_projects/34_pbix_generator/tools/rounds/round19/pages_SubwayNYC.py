"""Round 19: the New York subway in November 2026."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

LINE = {"Red 1 2 3": "#EE352E", "Green 4 5 6": "#00933C", "Purple 7": "#B933AD", "Blue A C E": "#0039A6", "Orange B D F M": "#FF6319", "Lime G": "#6CBE45", "Brown J Z": "#996633", "Grey L": "#8E9194", "Yellow N Q R W": "#FCCC0A", "Shuttle S": "#4D4F53", "Staten Island Railway": "#00A3E0", "Several colours": "#1A1A1A"}
BORO = {"Manhattan": "#0039A6", "Brooklyn": "#FF6319", "Queens": "#B933AD", "Bronx": "#00933C", "Staten Island": "#00A3E0"}
DAY = {"Working day": "#0039A6", "Weekend": "#FF6319", "Thanksgiving": "#B933AD"}
FARE = {"Full Fare": "#0039A6", "Students": "#00933C", "Seniors & Disability": "#B933AD", "Fair Fare": "#FF6319", "Other": "#FCCC0A", "Employee": "#EE352E", "MetroCard, any": "#8E9194"}
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "subway.csv", low_memory=False)
    q = d[d.Part == "Day"]
    n = q.groupby("Station").Riders_sum.sum().sort_values(ascending=False)
    col = {s: LINE[c] for s, c in q.groupby("Station").Line_colour.first().items()}
    pick = lambda s: ["Station", {w: col[w] for w in s}]
    top, low = list(n.index[:22]), list(n.index[-20:])
    one = [c for c in LINE if c in set(q.Line_colour) and c != "Several colours"]
    D, F = ["Part", ["Day"]], ["Part", ["Fare"]]
    return [
        dict(key="overview", tab="Map", kpi=["Riders", "Station complexes", "Riders on a working day", "Riders on a weekend day", "Riders on Thanksgiving"], prec=[], rows=[
            [1, [[1.7, dict(kind="map", cell="Station", m=["Longitude", "Latitude"], series="Line_colour", title="Stations in the colours of their lines, black where several colours meet", ranges=[[-74.1, -73.74], [40.56, 40.92]], colors=LINE, filter=D)],
                 [1, [ch("clusteredBarChart", "Borough", "Riders", "Riders by borough", colors=["Borough", BORO], units=1), ch("clusteredColumnChart", "Busy_band", "Station complexes", "Stations by riders a day", filter=D, units=1)]]]]]),
        dict(key="stations", tab="Stations", rows=[
            [1, [[1.1, ch("clusteredBarChart", "Station", "Riders", "The busiest stations", filter=["Station", top], colors=pick(top), units=1)], [1, ch("clusteredBarChart", "Station", "Riders a day", "The quietest stations: riders a day", filter=["Station", low], colors=pick(low), units=1)]]]]),
        dict(key="rhythm", tab="Rhythm", rows=[
            [1, [[1.2, heat("Hour_text", "Weekday", "Riders in an hour", "The week of the subway: riders entering in an average hour", [24, 7], filter=["Part", ["Rhythm"]], first=70, size=8)],
                 [1, [ch("lineChart", "Hour", "Riders in an hour", "Two different days: riders by hour", series="Week_part", filter=["Part", ["Rhythm"]], colors=["Week_part", {"Monday to Friday": "#0039A6", "Weekend": "#FF6319"}], sort=["c", "Hour", "Ascending"], **L),
                      ch("clusteredColumnChart", "Weekday", "Riders in a day", "Riders in an average day", filter=["Part", ["Rhythm"]], units=1, sort=["c", "Weekday", "Ascending"], colors=["Weekday", dict(zip(["1 Monday", "2 Tuesday", "3 Wednesday", "4 Thursday", "5 Friday", "6 Saturday", "7 Sunday"], ["#EE352E", "#FF6319", "#FCCC0A", "#00933C", "#00A3E0", "#0039A6", "#B933AD"]))])]]]]]),
        dict(key="lines", tab="Lines", title="By the colour of the line", rows=[
            [1, [[1, ch("clusteredBarChart", "Line_colour", "Riders", "Riders at stations with one colour", filter=["Line_colour", one], colors=["Line_colour", LINE], units=1)], [1, ch("clusteredBarChart", "Line_colour", "Riders per station a day", "Riders a day at an average station", filter=["Line_colour", one], colors=["Line_colour", LINE], units=1)]]],
            [1, [[1, ch("clusteredBarChart", "Line_colour", "Weekend against weekdays", "A weekend day as a share of a weekday: where people also go out", filter=["Line_colour", one], colors=["Line_colour", LINE])], [1, ch("clusteredBarChart", "Line_colour", "Share from 7 to 9 in the morning", "Share of riders entering from 7:00 to 9:59: where people live", filter=["Line_colour", one], colors=["Line_colour", LINE])]]]]),
        dict(key="days", tab="Days", title="Days and fares", rows=[
            [1, [[1, ch("columnChart", "Day_of_month", "Riders", "November 2026 day by day", series="Day_kind", filter=D, colors=["Day_kind", DAY], units=1, **L)]]],
            [1, [[1, ch("clusteredBarChart", "Fare", "Riders by fare", "Riders by fare", filter=F, colors=["Fare", FARE], units=1)], [1.2, ch("hundredPercentStackedColumnChart", "Hour", "Riders by fare", "Who rides when: students at 7 in the morning and after school", series="Fare", filter=F, colors=["Fare", FARE], **L)]]]]),
    ]


D, R, F = '{T}[Part] = "Day"', '{T}[Part] = "Rhythm"', '{T}[Part] = "Fare"'
s = lambda c, *f: f"CALCULATE(SUM({{T}}[{c}])" + "".join(f", KEEPFILTERS({q})" for q in f) + ")"
kind = lambda k: f'DIVIDE({s("Riders_sum", D, chr(123) + "T" + chr(125) + "[Day_kind] = " + chr(34) + k + chr(34))}, CALCULATE(DISTINCTCOUNT({{T}}[Date]), {D}, {{T}}[Day_kind] = "{k}", ALL({{T}})))|#,0'
day = lambda p, k: f'DIVIDE({s("Riders_avg", R, chr(123) + "T" + chr(125) + "[Week_part] = " + chr(34) + p + chr(34))}, {k})'
P = {"SubwayNYC": dict(csv="subway.csv", pages=pages, title="The New York subway: 108 million rides in November 2026", style="express", rows="Sum rows", dims="Borough,Line_colour,Station,Services,Weekday,Week_part,Day_kind,Busy_band,Fare,Part",
    about="Everybody who entered the New York subway and the Staten Island Railway in November 2026: 108,198,516 rides at 426 station complexes, hour by hour. The MTA counts entries by payment, so people who did not pay are missing, and nobody is counted when they get off or change trains. Colours are those of the subway map and come from the letters in the name of the station. At a complex where lines of several colours meet, 120 of the 426, the riders cannot be split between the lines, because the data only say which station was entered; so the page Lines compares only stations with a single colour and says nothing about the total of a line. Nearly half of all rides (46%) start at the stations with several colours. Averages for a weekday or an hour divide by the number of such days in the month; the averages Monday to Friday include Thanksgiving, 26 November, and the quiet day after. A working day in the numbers of the first page leaves out Thanksgiving. Fares are known for the whole network and by borough, not by station, in this report. One month does not show the seasons.",
    source="MTA Subway Hourly Ridership: Beginning 2025, Metropolitan Transportation Authority, on the open data site of New York State (data.ny.gov, 5wq4-mkjj), retrieved on 23 December 2026; the page names no licence. Prepared: 1,334,417 hourly rows added up by station, day, hour and fare; the cable car to Roosevelt Island left out, colours of the lines added.",
    m=[f"Riders={s('Riders_sum', D)}|#,0", f"Station complexes=CALCULATE(DISTINCTCOUNT({{T}}[Station_no]), KEEPFILTERS({D}))|0", "Riders on a working day=" + kind("Working day"), "Riders on a weekend day=" + kind("Weekend"), "Riders on Thanksgiving=" + kind("Thanksgiving"),
       f"Riders a day=DIVIDE({s('Riders_sum', D)}, 30)|#,0", f"Riders per station a day=DIVIDE({s('Riders_sum', D)}, 30 * CALCULATE(DISTINCTCOUNT({{T}}[Station_no]), KEEPFILTERS({D})))|#,0",
       f"Riders in an hour=DIVIDE({s('Riders_avg', R)}, CALCULATE(DISTINCTCOUNT({{T}}[Weekday]), KEEPFILTERS({R})) * CALCULATE(DISTINCTCOUNT({{T}}[Hour]), KEEPFILTERS({R})))|#,0", f"Riders in a day=DIVIDE({s('Riders_avg', R)}, CALCULATE(DISTINCTCOUNT({{T}}[Weekday]), KEEPFILTERS({R})))|#,0",
       f"Weekend against weekdays=DIVIDE({day('Weekend', 2)}, {day('Monday to Friday', 5)})|0.0%", f"Share from 7 to 9 in the morning=DIVIDE({s('Riders_avg', R, '{T}[Hour] >= 7 && {T}[Hour] <= 9')}, {s('Riders_avg', R)})|0.0%",
       f"Riders by fare={s('Riders_sum', F)}|#,0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
