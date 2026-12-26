"""Round 22: the punctuality of the TGV."""
import pandas as pd
from pages1 import ch
from pages2 import heat

BAND = {"1 Under 14%": "#1FA055", "2 14 to 17%": "#A5C927", "3 17 to 20%": "#F6B40E", "4 20 to 25%": "#F2711C", "5 25% or more": "#C2185B"}
PARIS = {"Other": "#7A6FF0", "Paris Est": "#F2711C", "Paris Lyon": "#C2185B", "Paris Montparnasse": "#1FA055", "Paris Nord": "#0A7BC2"}          # alphabetical, as the dots of the bubble chart take the colours of the style
AXIS = {"North": "#0A7BC2", "East": "#F2711C", "South-East": "#C2185B", "Atlantic": "#1FA055", "Europe": "#7A6FF0", "Ouigo (low cost)": "#17B3C1"}
CAUSE = {"Outside causes": "#7A6FF0", "Tracks and signals": "#F2711C", "Traffic control": "#F6B40E", "The train itself": "#0A7BC2", "Station work": "#1FA055", "Passengers": "#E85AA0"}
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#0A7BC2", "#0A7BC2", "#1FA055", "#1FA055", "#1FA055", "#F2711C", "#F2711C", "#F2711C", "#C2185B", "#C2185B", "#C2185B", "#0A7BC2")))
L = dict(labels=False)
NOW = ["Period", ["Last 12 months"]]
SHARE = "Late on the line"


def pages(clean):
    d = pd.read_csv(clean / "tgv.csv", low_memory=False, keep_default_na=False)
    x = d[(d.Part == "Line") & (d.Period == "Last 12 months")].copy()
    x[["Late_n", "Run_n"]] = x[["Late_n", "Run_n"]].astype(float)
    g = x.groupby(["Line", "Paris_station"], as_index=False)[["Late_n", "Run_n"]].sum()
    g = g.assign(s=g.Late_n / g.Run_n).sort_values("s")
    col = ["Line", {a: PARIS[b] for a, b in zip(g.Line, g.Paris_station)}]
    part = lambda p: ["Part", [p]]
    causes = ["Cause", list(CAUSE)]
    far = ["Paris to " + c for c in ("Lille", "Strasbourg", "Lyon", "Marseille", "Nice", "Montpellier", "Bordeaux", "Toulouse", "Nantes", "Rennes", "Brest", "Geneva", "Frankfurt", "Barcelona")]
    some = ["Paris to " + c for c in ("Reims", "Lille", "Arras", "Metz", "Lyon", "Bordeaux", "Marseille", "Annecy", "Grenoble", "Brest", "Frankfurt", "Stuttgart", "Zurich", "Toulouse", "Nice", "Barcelona", "Italy")] + ["Lyon to Marseille", "Lille to Marseille", "Rennes to Lyon"]          # some without Paris, so that the colours stay the same
    return [
        dict(key="overview", tab="Star of lines", kpi=["On time in 2026", "On time in 2025, same months", "Left on time in 2026", "Worst month", "Lines in the last 12 months"], prec=["On time in 2026", "On time in 2025, same months", "Left on time in 2026", "Worst month"], rows=[
            [1, [[1.25, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Late_band", title="Share of trains that came late, October 2025 to September 2026", ranges=[[-5.2, 10.2], [41.0, 51.6]], colors=BAND, filter=["Late_band", list(BAND)])],
                 [1, [ch("clusteredColumnChart", "Year_no", "On time, January to September", "The first nine months of each year: 2026 is the worst", filter=part("Country"), years=[2014, 2027]),
                      ch("clusteredColumnChart", "Month_name", "On time", "June and July are the weakest months, 2015 to 2026", filter=part("Country"), colors=["Month_name", MONTH], sort=["c", "Month_name", "Ascending"])]]]]]),
        dict(key="years", tab="Calendar", title="On time, month by month", rows=[
            [1.35, [[1, heat("Year_no", "Month_name", "On time", "Share of trains on time: green months are good, pale ones are bad", [12, 12], filter=part("Country"), size=10, first=60)]]],
            [1, [[1, ch("lineChart", "Date", ["On time", "Left on time"], "On time at the last station, and on time at the start", filter=part("Country"), **L)]]]]),
        dict(key="axes", tab="Axes", title="Six groups of trains", rows=[
            [1, [[1.5, ch("lineChart", "Year_no", "On time", "On time by year (average of the months; 2026 to September)", series="Axis", filter=["Axis", list(AXIS)], colors=["Axis", AXIS], years=[2015, 2026], **L)],
                 [1, ch("clusteredBarChart", "Axis", "On time in 2026", "On time, January to September 2026", filter=["Axis", list(AXIS)], colors=["Axis", AXIS])]]],
            [1, [[1.5, heat("Axis", "Year_no", "Left on time", "Trains that left their first station on time", [6, 12], filter=["Axis", list(AXIS)], size=10, first=120)],
                 [1, ch("clusteredBarChart", "Axis", "Left on time in 2026", "Left on time, January to September 2026", filter=["Axis", list(AXIS)], colors=["Axis", AXIS])]]]]),
        dict(key="lines", tab="Lines", title="Lines, October 2025 to September 2026", rows=[
            [1, [[1.2, dict(kind="bubble", cat="Line", m=["Trip in minutes", SHARE, "Trains that ran"], series="Paris_station", title="Twenty lines: trip time in minutes and share of late trains; a bigger dot has more trains", filter=["Line", some], also=NOW)],
                 [1, [ch("clusteredBarChart", "Line", SHARE, "Most often late", filter=["Line", list(g.Line.tail(11))], also=NOW, colors=col), ch("clusteredBarChart", "Line", SHARE, "Least often late", filter=["Line", list(g.Line.head(11))], also=NOW, colors=col, sort=["m", SHARE, "Ascending"])]]]]]),
        dict(key="causes", tab="Causes", title="Why trains were late, 2018 to April 2026", rows=[
            [1, [[1.2, ch("hundredPercentStackedColumnChart", "Year_no", "Late trains by cause", "Causes of late trains by year", series="Cause", filter=causes, colors=["Cause", CAUSE], years=[2017, 2027], **L)],
                 [1, ch("clusteredBarChart", "Cause", "Share of the cause", "All years together", filter=causes, colors=["Cause", CAUSE])]]],
            [1.15, [[1, heat("Line", "Cause", "Share of the cause", "Causes on fourteen lines from Paris", [14, 6], filter=["Line", far], also=causes, size=9, first=150)],
                    [1, heat("Month_name", "Cause", "Share of the cause", "Causes by month of the year", [12, 6], filter=causes, size=9, first=70)]]]]),
    ]



def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


# the average of the months: the axes have their own rows, so the country is used unless an axis is chosen
def ot(c, extra=""):
    pick = lambda p: f'CALCULATE(AVERAGE({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{p}"){extra})'
    return f'IF(HASONEVALUE({{T}}[Axis]) && SELECTEDVALUE({{T}}[Axis]) <> "(all)", {pick("Axis")}, {pick("Country")})'


NINE = ', KEEPFILTERS({T}[Month_name] <= "09 Sep")'
Y = lambda y: f", KEEPFILTERS({{T}}[Year_no] = {y})"
N = ', KEEPFILTERS({T}[Period] = "Last 12 months")'
P = {"FastTrainsFrance": dict(csv="tgv.csv", pages=pages, title="French fast trains: one in six came late in 2026", style="bullet", rows="Sum rows", date="Date", dims="Line,Paris_station,Direction,Axis,Cause,Late_band,Period,Month_name,Year_no,Part",
    about="How often the French high speed trains (TGV) come on time. A train is on time when it reaches its last station less than 5 minutes late on a trip of under 1.5 hours, less than 10 minutes on a trip of 1.5 to 3 hours, and less than 15 minutes on a longer trip. A train left on time when it left its first station less than 1 minute late. The figures of the country and of the six groups (axes) run from January 2015 to September 2026; Ouigo starts in December 2015 and has no figure for April 2020. For a year we show the plain average of its months, not weighted by the number of trains. The figures of the lines start in January 2018. One train can count on several lines, so the lines must not be added up to a figure for the country, and we do not do that. A cancelled train is not a late train. We left out 73 of 12,907 monthly rows of lines, because no train ran or the numbers do not fit together, most of them in the lockdown of April 2020. The numbers of delays of 15, 30 and 60 minutes are wrong in the source for early 2025, so they are not used. Causes: the source gives the share of each cause for each line and month; we weighted the shares with the number of late trains. In May 2026 the shares jump: tracks and traffic control fall from about 20% to about 5% each and station work rises. This looks like a new way of counting, so the page Causes ends in April 2026. On the map the lines are straight, not the real tracks, and the line to Italy ends in Milan.",
    source="Régularité mensuelle TGV globale, par axe and par liaisons (AQST), SNCF Open Data, https://ressources.data.sncf.com/explore/dataset/regularite-mensuelle-tgv-aqst/, retrieved on 24 December 2026. Licence: Open Database License (ODbL). Positions of the French stations: Gares de voyageurs, SNCF, ODbL. Prepared: names of stations shortened, groups and causes translated, causes weighted, dots along the lines computed. The table in this report is offered under the ODbL too.",
    m=[f"On time={ot('On_time')}|0.0%", f"Left on time={ot('Left_on_time')}|0.0%", f"On time in 2026={ot('On_time', Y(2026))}|0.0%", f"On time in 2025, same months={ot('On_time', Y(2025) + NINE)}|0.0%", f"On time, January to September={ot('On_time', NINE)}|0.0%", f"Left on time in 2026={ot('Left_on_time', Y(2026))}|0.0%",
       'Worst month=CALCULATE(MIN({T}[On_time]), KEEPFILTERS({T}[Part] = "Country"))|0.0%', f'Lines in the last 12 months=CALCULATE(DISTINCTCOUNT({{T}}[Line]), KEEPFILTERS({{T}}[Part] = "Line"){N})|0',
       f"Late on the line=DIVIDE({s('Late_n', 'Line')}, {s('Run_n', 'Line')})|0.0%", f"Trains that ran={s('Run_n', 'Line')}|#,0", f"Trip in minutes=DIVIDE({s('Minutes_n', 'Line')}, {s('Run_n', 'Line')})|0",
       f"Late trains by cause={s('Cause_n', 'Cause')}|#,0", f"Share of the cause=DIVIDE({s('Cause_n', 'Cause')}, CALCULATE(SUM({{T}}[Cause_n]), REMOVEFILTERS({{T}}[Cause]), KEEPFILTERS({{T}}[Part] = \"Cause\")))|0%",
       "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
