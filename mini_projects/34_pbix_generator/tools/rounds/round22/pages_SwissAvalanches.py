"""Round 22: avalanche accidents in Switzerland."""
from pages1 import ch
from pages2 import heat, rank

ACT = {"Ski tour": "#1C75D8", "Off-piste": "#F26B21", "Road, rail or path": "#8E44AD", "In a building": "#D62839", "Several at once": "#1AB0C9", "Not known": "#A9B4C6"}
OUT = {"1 Somebody died": "#D62839", "2 Buried, all survived": "#F2B90C", "3 Caught, not buried": "#1C75D8"}
ASPECT = {"1 North": "#1C75D8", "2 North-east": "#1AB0C9", "3 East": "#12936A", "4 South-east": "#8DB600", "5 South": "#F2B90C", "6 South-west": "#F26B21", "7 West": "#D62839", "8 North-west": "#8E44AD"}
RING = {f"Ring at {m} m": "#8A97AD" for m in ("1,000", "2,000", "3,000")}
ALT = {"1 Under 1,500 m": "#12936A", "2 1,500 to 1,999 m": "#8DB600", "3 2,000 to 2,499 m": "#F2B90C", "4 2,500 to 2,999 m": "#1AB0C9", "5 3,000 m or higher": "#1C75D8"}
LEVEL = {"1 Low": "#9BCB3C", "2 Moderate": "#F2C500", "3 Considerable": "#F28C1E", "4 High": "#D62839"}
SLOPE = dict(zip(["1 Under 30°", "2 30° to 35°", "3 35° to 40°", "4 40° to 45°", "5 Over 45°"], ["#12936A", "#F2B90C", "#F26B21", "#D62839", "#8E44AD"]))
BURY = {"1 Fully buried": "#D62839", "2 Not fully buried": "#1C75D8"}
MONTHS = "01 Oct,02 Nov,03 Dec,04 Jan,05 Feb,06 Mar,07 Apr,08 May,09 Jun,10 Jul,11 Aug,12 Sep".split(",")
WD = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")
CANT = dict(zip("Graubünden,Valais,Bern,Uri,St. Gallen,Ticino,Obwalden,Vaud".split(","), ["#8A5A2B", "#E2559B", "#12936A", "#F2B90C", "#8DB600", "#1AB0C9", "#7A8699", "#8E44AD"]))
L = dict(labels=False)
ALL, FAT = ["Part", ["Since 1970"]], ["Part", ["Deadly since 1936"]]


def pages(clean):
    return [
        dict(key="overview", tab="Slopes", kpi=["Accidents", "People caught", "Fully buried", "Deaths", "Deaths in 100 caught"], prec=["Deaths in 100 caught"], rows=[
            [1, [[2.1, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_worst", title="Avalanches that caught people since 1970: a dot for each square of 2 km, coloured by its worst accident", ranges=[[5.95, 10.6], [45.75, 47.45]], colors=OUT, filter=ALL)],
                 [1, [ch("clusteredBarChart", "Activity", "Accidents", "Where the people were", filter=ALL, colors=["Activity", ACT], units=1),
                      ch("clusteredBarChart", "Canton", "Accidents", "Accidents by canton", filter=["Canton", list(CANT)], also=ALL, colors=["Canton", CANT], units=1)]]]]]),
        dict(key="compass", tab="Compass", title="The compass of danger", rows=[
            [1, [[1.35, dict(kind="map", cell="Rose_dot", m=["East and west", "North and south"], series="Rose_colour", title="Each dot is a deadly avalanche since 1936: north is up, summits in the middle, grey rings at 3,000, 2,000 and 1,000 m", ranges=[[-5.2, 5.2], [-3.9, 3.9]], colors=ASPECT | RING, filter=["Rose_colour", list(ASPECT) + list(RING)])],
                 [1, [ch("clusteredColumnChart", "Aspect", "Accidents", "North-facing slopes lead: accidents since 1970 by direction of the slope", filter=["Aspect", list(ASPECT)], also=ALL, colors=["Aspect", ASPECT], sort=["c", "Aspect", "Ascending"], units=1),
                      ch("clusteredBarChart", "Altitude_band", "Accidents", "Accidents since 1970 by altitude of the start", filter=["Altitude_band", list(ALT)], also=ALL, colors=["Altitude_band", ALT], sort=["c", "Altitude_band", "Ascending"], units=1)]]]]]),
        dict(key="winters", tab="Winters", title="Deaths by winter since 1936", rows=[
            [1, [[1, ch("columnChart", "Winter_end", "Deaths since 1936", "Deaths by winter (the year in which it ends) and place: 99 people died in the winter of 1950/51", series="Activity", filter=FAT, colors=["Activity", ACT], years=[1936, 2026], **L)]]],
            [1, [[1, ch("hundredPercentStackedColumnChart", "Decade", "Deaths since 1936", "Deaths in buildings and on roads became rare", series="Activity", filter=FAT, colors=["Activity", ACT], sort=["c", "Decade", "Ascending"], **L)],
                 [1.2, heat("Weekday", "Month_name", "Accidents", "Accidents since 1970 by weekday and month: weekends in winter", [7, 8], filter=["Weekday", WD], also=["Month_name", MONTHS[1:9]], size=10, first=110)]]]]),
        dict(key="danger", tab="Danger", title="Danger level and slope, accidents since 1970", rows=[
            [1, [[1, ch("clusteredColumnChart", "Danger_level", "Accidents", "Most accidents come at level 3 of 5, not at the highest levels", filter=["Danger_level", list(LEVEL)], also=ALL, colors=["Danger_level", LEVEL], sort=["c", "Danger_level", "Ascending"], units=1)],
                 [1, ch("clusteredColumnChart", "Slope", "Accidents", "Accidents by steepness, where it is known", filter=["Slope", list(SLOPE)], also=ALL, colors=["Slope", SLOPE], sort=["c", "Slope", "Ascending"], units=1)],
                 [1, ch("clusteredColumnChart", "Slope", "Deaths in 100 caught", "Deaths in 100 people caught, by steepness", filter=["Slope", list(SLOPE)], also=ALL, colors=["Slope", SLOPE], sort=["c", "Slope", "Ascending"])]]],
            [1, [[1.3, heat("Aspect", "Danger_level", "Accidents", "Accidents by direction of the slope and danger level", [8, 4], filter=["Danger_level", list(LEVEL)], also=["Aspect", list(ASPECT)], size=9, first=120)],
                 [1, ch("hundredPercentStackedColumnChart", "Danger_level", "Accidents", "How accidents end at each level", series="Outcome", filter=["Danger_level", list(LEVEL)], also=ALL, colors=["Outcome", OUT], sort=["c", "Danger_level", "Ascending"], **L)]]]]),
        dict(key="survival", tab="Survival", title="Caught, buried, saved: since 1970", rows=[
            [1, [[1, ch("clusteredColumnChart", "Single", "Died when caught alone", "One person caught: being fully buried decides", filter=["Single", list(BURY)], also=ALL, colors=["Single", BURY], sort=["c", "Single", "Ascending"])],
                 [1.6, ch("clusteredColumnChart", "Decade", "Died when caught alone", "One person caught, by decade of the winter: fully buried or not", series="Single", filter=["Single", list(BURY)], also=ALL, colors=["Single", BURY], sort=["c", "Decade", "Ascending"])]]],
            [1, [[1.2, ch("columnChart", "Decade", "Accidents", "Accidents by outcome: many more harmless ones are in the data today", series="Outcome", filter=ALL, colors=["Outcome", OUT], sort=["c", "Decade", "Ascending"], **L)],
                 [1, ch("clusteredBarChart", "Activity", "Deaths", "Deaths since 1970 by place", filter=["Activity", ["Ski tour", "Off-piste", "Road, rail or path", "In a building"]], also=ALL, colors=["Activity", ACT], units=1)],
                 [1.2, rank(["Municipality", "Canton"], ["Accidents", "Deaths"], "Accidents", "Municipalities with the most accidents", filter=ALL, size=9)]]]]),
    ]


X = lambda c, p="Since 1970", *f: f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{p}")' + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
N = 'CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Since 1970")'
ONE = '{T}[Caught_n] = 1'
P = {"SwissAvalanches": dict(csv="swissavalanches.csv", pages=pages, title="Swiss avalanches: 4,868 accidents since 1970", style="powder", rows="Count rows", dims="Activity,Canton,Danger_level,Aspect,Altitude_band,Outcome,Decade,Month_name,Part",
    about="Snow avalanches in Switzerland that caught at least one person: 4,868 known accidents from October 1970 to May 2025, with 9,167 people caught, 2,411 of them fully buried, and 1,351 deaths. A second list goes back to 1936 but holds only the 1,419 accidents with a death (2,166 deaths). A winter runs from October to September; the chart by winter uses the year in which it ends, while decades go by the year in which it starts, so the 1930s and the 2020s are not complete. The data only know reported accidents. Small ones without injuries were probably reported less often in the past, so more accidents do not have to mean more avalanches, and the share of people who died can fall for the same reason. The danger level is the forecast of the avalanche bulletin; it is known for 2,928 accidents, all since the winter of 2004/05, and nobody can read a risk from it here, because the data do not say how many days had each level or how many people were outside. Level 5 has no accident in the data. The steepness is known for 2,648 accidents. Deaths when caught alone use only accidents with one person caught, because the data do not say who of a group was buried. Accidents with an unclear date are left out of the months and weekdays. On the page Compass the direction of a dot is one of eight; the dots are spread out a little inside it. Exact dates and positions were removed: the map uses squares of about 2 km, and there are no data about persons.",
    source="WSL Institute for Snow and Avalanche Research SLF: Avalanche accidents in Switzerland since 1970/71, and Fatal avalanche accidents in Switzerland since 1936/37 (files updated on 15 December 2025), EnviDat, https://www.envidat.ch/dataset/avalanche-accidents-in-switzerland-since-1970-71 and https://www.envidat.ch/dataset/fatal-avalanche-accidents-in-switzerland-since-1936-37, retrieved on 24 December 2026, licence CC BY 4.0. Prepared: spellings of cantons joined, bands, decades, outcomes, map squares and the compass picture added.",
    m=[f"Accidents={N})|#,0", f"People caught={X('Caught_n')}|#,0", f"Fully buried={X('Buried_n')}|#,0", f"Deaths={X('Dead_n')}|#,0", f"Deaths in 100 caught=100 * DIVIDE({X('Dead_n')}, {X('Caught_n')})|0.0", f"Deaths since 1936={X('Dead_n', 'Deadly since 1936')}|#,0",
       f"Died when caught alone=DIVIDE({X('Dead_n', 'Since 1970', ONE)}, {N}, KEEPFILTERS({ONE})))|0%", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00", "East and west=AVERAGE({T}[Rose_x])|0.0", "North and south=AVERAGE({T}[Rose_y])|0.0"])}
