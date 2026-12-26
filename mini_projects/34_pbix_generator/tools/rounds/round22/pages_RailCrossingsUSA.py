"""Round 22: accidents at the level crossings of the USA."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

PERIOD = {"1 1975 to 1984": "#D7263D", "2 1985 to 1994": "#F08A24", "3 1995 to 2004": "#F2B705", "4 2005 to 2014": "#5B9A3C", "5 2015 to 2026": "#1F7A8C"}
BAND = {"1 Under 10": "#9DB8C9", "2 10 to 49": "#2F9BB0", "3 50 to 199": "#F2B705", "4 200 to 499": "#F0702E", "5 500 or more": "#B3123A"}
USER = {"Car": "#1F7A8C", "Truck": "#F08A24", "Truck with trailer": "#8A6B4F", "Pick-up": "#5B9A3C", "Pedestrian": "#D7263D", "Van": "#2F5DA8", "Motorcycle": "#C2559D", "Bus": "#F2B705", "Other or not given": "#A5ADB6"}
WARN = {"Gates": "#D7263D", "Flashing lights": "#F08A24", "Crossbuck sign": "#2F5DA8", "Stop sign": "#6A4C93", "No warning": "#5B9A3C", "Other": "#A5ADB6"}
ACT = {"Did not stop": "#D7263D", "Stopped on the crossing": "#F2B705", "Stopped, then went": "#5B9A3C", "Went around the gate": "#6A4C93", "Went through the gate": "#C2559D", "Other or not given": "#A5ADB6"}
HIT = {"Train hit the road user": "#1F7A8C", "Road user hit the train": "#F08A24"}
TRAIN = {"Freight train": "#F08A24", "Switching in a yard": "#5B9A3C", "Passenger train": "#D7263D", "Engines without cars": "#2F5DA8", "Work train or other": "#A5ADB6"}
SPEED = dict(zip("01 Under 10,02 10 to 19,03 20 to 29,04 30 to 39,05 40 to 49,06 50 to 59,07 60 to 69,08 70 or more".split(","), ("#5B9A3C", "#9CB83A", "#F2B705", "#F5A01F", "#F08A24", "#E85D2C", "#D7263D", "#8E1033")))
SKY = {"Clear": "#F2B705", "Cloudy": "#7C8894", "Rain": "#2F5DA8", "Snow or sleet": "#58B7D6", "Fog": "#C2559D"}
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#2F5DA8", "#2F5DA8", "#5B9A3C", "#5B9A3C", "#5B9A3C", "#F2B705", "#F2B705", "#F2B705", "#F08A24", "#F08A24", "#F08A24", "#2F5DA8")))
WP = {"Monday to Friday": "#1F7A8C", "Weekend": "#D7263D"}
L = dict(labels=False)
D100 = "Killed per 100 accidents"
part = lambda p: ["Part", [p]]


def pages(clean):
    d = pd.read_csv(clean / "crossings.csv", low_memory=False, keep_default_na=False)
    m = d[d.Part == "Main"].groupby("State").Accidents_n.apply(lambda s: s.astype(int).sum()).nlargest(12).index
    c = d[d.Part == "Crossings"].astype({"Open_crossings": int, "Accidents_5y": int})
    c = c[c.Open_crossings >= 1000]
    rate = c.assign(r=c.Accidents_5y / c.Open_crossings).nlargest(12, "r").State
    tint = lambda names: ["State", dict(zip(names, ["#D7263D", "#E85D2C", "#F08A24", "#F5A01F", "#F2B705", "#B8B52F", "#8DAE38", "#5B9A3C", "#2E9384", "#1F7A8C", "#2F5DA8", "#6A4C93"]))]
    return [
        dict(key="overview", tab="Map", kpi=["Accidents", "People killed", "People injured", "Accidents in 1978", "Accidents in 2025"], prec=[], rows=[
            [1, [[1.75, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Accidents since 1975 in each square of half a degree, where the position is known", ranges=[[-125, -66], [24, 50]], colors=BAND, filter=part("Map"))],
                 [1, [ch("clusteredBarChart", "State", "Accidents", "States with the most accidents since 1975", filter=["State", list(m)], colors=tint(m), units=1), ch("clusteredBarChart", "State", "Yearly accidents per 1,000 crossings", "Accidents a year per 1,000 open crossings, 2021 to 2025", filter=["State", list(rate)], colors=tint(rate))]]]]]),
        dict(key="years", tab="Years", title="A great fall, and then a standstill", rows=[
            [1.1, [[1, ch("columnChart", "Year_no", "Accidents", "Accidents by year: from 13,557 in 1978 to 1,933 in 2009, and little change since (2026 to September)", series="Period", filter=part("Main"), colors=["Period", PERIOD], years=[1974, 2027], **L)]]],
            [1, [[1, ch("lineChart", "Year_no", D100, "Killed per 100 accidents: fewer crashes, but more deadly ones", filter=part("Main"), years=[1974, 2027], **L)], [1, ch("hundredPercentStackedColumnChart", "Period", "Accidents", "Accidents by the main warning at the crossing: gates grow from one in nine to half", series="Warning", filter=part("Action"), colors=["Warning", WARN], sort=["c", "Period", "Ascending"], **L)]]]]),
        dict(key="users", tab="Road users", title="Who was on the crossing", rows=[
            [1, [[1, ch("clusteredBarChart", "Road_user", "Accidents", "Accidents by road user", filter=part("Users"), colors=["Road_user", USER], units=1)], [1, ch("clusteredBarChart", "Road_user", D100, "Killed per 100 accidents by road user", filter=part("Users"), colors=["Road_user", USER])]]],
            [1, [[1, ch("clusteredBarChart", "Action", "Accidents", "What the road user did", filter=part("Action"), colors=["Action", ACT], units=1)], [1.2, ch("hundredPercentStackedBarChart", "Warning", "Accidents", "What the road user did, by the main warning at the crossing", series="Action", filter=part("Action"), colors=["Action", ACT], **L)]]]]),
        dict(key="speed", tab="Speed", title="The speed of the train decides", rows=[
            [1, [[1, ch("clusteredColumnChart", "Train_speed", D100, "Killed per 100 accidents by the speed of the train (miles an hour)", filter=["Train_speed", list(SPEED)], colors=["Train_speed", SPEED], sort=["c", "Train_speed", "Ascending"])], [1, ch("clusteredColumnChart", "Train_speed", "Accidents", "Accidents by the speed of the train (miles an hour)", filter=["Train_speed", list(SPEED)], colors=["Train_speed", SPEED], units=1, sort=["c", "Train_speed", "Ascending"])]]],
            [1, [[1, ch("clusteredBarChart", "Train_kind", D100, "Killed per 100 accidents by kind of train", filter=part("Users"), colors=["Train_kind", TRAIN])], [1, ch("hundredPercentStackedColumnChart", "Light", "Accidents", "In the dark one in three ran into the train, not the other way round", series="Who_hit", filter=["Who_hit", list(HIT)], also=["Light", ["1 Day", "2 Dawn or dusk", "3 Dark"]], colors=["Who_hit", HIT], sort=["c", "Light", "Ascending"])],
                 [1.35, rank(["Crossing", "State"], ["Accidents", "People killed"], "Accidents", "Crossings with the most accidents: few people were killed there", filter=part("Hot spot"), size=9)]]]]),
        dict(key="clock", tab="Clock", title="The clock and the weather", rows=[
            [1.05, [[1, heat("Weekday", "Hour_text", "Accidents", "Accidents by weekday and hour, 1975 to 2026", [7, 24], filter=part("Clock"), size=9, first=90)]]],
            [1, [[1.2, ch("clusteredColumnChart", "Month_name", "Accidents", "Accidents by month: January is the worst", filter=part("Main"), colors=["Month_name", MONTH], units=1, sort=["c", "Month_name", "Ascending"])], [1, ch("clusteredColumnChart", "Week_part", D100, "Killed per 100 accidents: the weekend is deadlier", filter=part("Clock"), colors=["Week_part", WP])], [1.1, ch("clusteredBarChart", "Weather", "Accidents", "Accidents by weather", filter=["Weather", list(SKY)], colors=["Weather", SKY], units=1)]]]]),
    ]


main = lambda c, y="": f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "Main"){y})'
# every accident stands once in each part, so a sum is right inside one part only; without a part it is the part Main
tot = lambda c: f"IF(HASONEVALUE({{T}}[Part]), SUM({{T}}[{c}]), {main(c)})"
cross = lambda c: f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "Crossings"))'
P = {"RailCrossingsUSA": dict(csv="crossings.csv", pages=pages, title="Road meets railway: 251,926 accidents", style="crossbuck", rows="Table rows", dims="State,Period,Road_user,Train_kind,Action,Warning,Who_hit,Light,Train_speed,Weather,Weekday,Month_name,Year_no,Part",
    about="Every collision between a train and a road user at a level crossing in the USA that the railways reported to the Federal Railroad Administration, from January 1975 to September 2026: 251,926 reports, 25,523 people killed and 93,394 injured, in road vehicles, on foot and on the trains. The total of killed on the form has typing errors in the 1970s (60 for 6), so the killed and injured are added up from the separate boxes for road users, railway staff and passengers. When two railways reported the same accident it can be here twice; about 2,150 groups of reports share the crossing, the day and the minute. Since 2011 the form also marks suicides and attempted suicides; 669 reports have this mark and they are included. Pick-ups and vans have their own code only since 1997 and were in other groups before, so their totals are too low. The main warning is the first one on the form; a crossing can have several. The map has a dot for each square of half a degree and shows the 230,552 accidents of the 48 joined states whose crossing has a position in today's inventory; no dot means no accident with a known position. Accidents per 1,000 crossings divide the yearly average of 2021 to 2025 by the crossings on one level that are open in the inventory now, for states with 1,000 or more; they do not count the traffic. Speeds are often estimates. Only counts are shown, nothing about single persons.",
    source="Highway-Rail Grade Crossing Incident Data (Form 57), https://data.transportation.gov/d/7wn6-i5b9, and Crossing Inventory Data (Form 71) - Current, https://data.transportation.gov/d/m2f8-22s6, Federal Railroad Administration, US Department of Transportation, retrieved on 24 December 2026; licence as stated: Public Domain. Prepared: reports added up on the server, groups joined and renamed, positions of the crossings taken from the inventory and rounded to squares.",
    m=[f"Accidents={tot('Accidents_n')}|#,0", f"People killed={tot('Killed_n')}|#,0", f"People injured={tot('Injured_n')}|#,0", f"Accidents in 1978={main('Accidents_n', ', KEEPFILTERS({T}[Year_no] = 1978)')}|#,0", f"Accidents in 2025={main('Accidents_n', ', KEEPFILTERS({T}[Year_no] = 2025)')}|#,0",
       f"{D100}=DIVIDE({tot('Killed_n')}, {tot('Accidents_n')}) * 100|0.0", f"Yearly accidents per 1,000 crossings=DIVIDE({cross('Accidents_5y')} / 5, {cross('Open_crossings')}) * 1000|0.0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
