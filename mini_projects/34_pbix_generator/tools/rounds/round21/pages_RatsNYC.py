"""Round 21: the rat inspections of New York."""
import pandas as pd
from pages1 import ch
from pages2 import heat

BORO = {"Bronx": "#FF8A3D", "Brooklyn": "#4CC9F0", "Manhattan": "#FFD23F", "Queens": "#B388FF", "Staten Island": "#7AE582"}          # the order of the style, which the bubbles take
BAND = {"1 Under 10%": "#3E8EDE", "2 10 to 19%": "#38D9A9", "3 20 to 29%": "#FFD23F", "4 30 to 39%": "#FF8A3D", "5 40% or more": "#FF4F8B"}
RES = {"1 Passed": "#38D9A9", "2 Failed, but no rat signs": "#FFD23F", "3 Rat signs": "#FF4F8B"}
OUT = {"1 Passed": "#38D9A9", "2 Failed, but no rat signs": "#FFD23F", "3 Rat signs again": "#FF4F8B", "4 No second visit found": "#6F6A99"}
SIGN = {"Burrows": "#FF8A3D", "Droppings": "#FFD23F", "Clutter and weeds": "#7AE582", "Garbage": "#B388FF", "Runways and rub marks": "#4CC9F0", "Gnawing marks": "#FF4F8B", "Live rats": "#F26BD8", "Mice": "#9FB4FF", "Tracks": "#38D9A9"}
ACT = {"Bait applied": "#FF4F8B", "Bait checked": "#4CC9F0", "Holes closed": "#FFD23F", "Clean-up": "#7AE582"}
WAIT = {"1 Within 2 weeks": "#38D9A9", "2 Weeks 3 and 4": "#7AE582", "3 Weeks 5 and 6": "#FFD23F", "4 Weeks 7 and 8": "#FF8A3D", "5 Weeks 9 to 12": "#FF4F8B", "6 Later": "#B388FF"}
L = dict(labels=False)
Y = [2009, 2027]


def pages(clean):
    d = pd.read_csv(clean / "rats.csv", low_memory=False, keep_default_na=False)
    x = d[d.Area_size.isin(["1,500 to 4,999", "5,000 or more"]) & d.Span.eq("2022 to 2026")].astype({"Area_rats": float, "Area_inspections": float})
    a = x.groupby(["Neighbourhood", "Borough"])[["Area_rats", "Area_inspections"]].sum()
    s = (a.Area_rats / a.Area_inspections).sort_values()
    low, high = list(s.index[:12]), list(s.index[::-1][:12])
    col = lambda q: ["Neighbourhood", {n: BORO[b] for n, b in q}]
    late = ["Span", ["2022 to 2026"]]
    return [
        dict(key="overview", tab="Night map", kpi=["Inspections", "With rat signs", "Share with rat signs", "Share in 2021", "Share in 2026"], prec=["Share with rat signs", "Share in 2021", "Share in 2026"], rows=[
            [1, [[1.15, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Band", title="Share of inspections with rat signs, 2022 to 2026, in squares of 370 m", ranges=[[-74.26, -73.7], [40.49, 40.92]], colors=BAND, filter=["Band", list(BAND)])],
                 [1, [ch("columnChart", "Year_no", "Share with rat signs", "The share more than doubled from 2019 to 2021 and is falling since 2023", series="Year_band", filter=["Part", ["Month"]], colors=["Year_band", BAND], years=Y),
                      ch("clusteredBarChart", "Borough", "Share with rat signs", "Share of inspections with rat signs, 2010 to 2026", filter=["Borough", list(BORO)], colors=["Borough", BORO])]]]]]),
        dict(key="years", tab="Years", title="Seventeen years of inspections", rows=[
            [1.1, [[1.35, heat("Year_no", "Month_name", "Share with rat signs", "Share with rat signs by year and month (April 2020: no inspections)", [14, 12], first=55, size=8, filter=["Part", ["Month"]])],
                   [1, [ch("lineChart", "Year_no", "Share with rat signs", "Share with rat signs by borough", series="Borough", filter=["Part", ["Month"]], colors=["Borough", BORO], years=Y, **L),
                        ch("columnChart", "Year_no", "Inspections", "First inspections by result", series="Result_first", filter=["Part", ["Month"]], colors=["Result_first", RES], years=Y, **L)]]]]]),
        dict(key="places", tab="Places", title="Neighbourhoods, 2022 to 2026", rows=[
            [1, [[1, ch("clusteredBarChart", "Neighbourhood", "Share in the area", "Most rat signs: share of inspections", filter=["Neighbourhood", [n for n, _ in high]], also=late, colors=col(high))],
                 [1, ch("clusteredBarChart", "Neighbourhood", "Share in the area", "Fewest rat signs: share of inspections", filter=["Neighbourhood", [n for n, _ in low]], also=late, colors=col(low), sort=["m", "Share in the area", "Ascending"])]]],
            [1, [[1, dict(kind="bubble", cat="Neighbourhood", m=["Inspections in the area", "Share in the area", "Rat finds in the area"], series="Borough", title="More inspections do not mean more rats: inspections (across) and share with rat signs (up), from 5,000 inspections", filter=["Area_size", ["5,000 or more"]], also=late)]]]]),
        dict(key="signs", tab="Clues", title="What gives the rats away", rows=[
            [1, [[1, ch("clusteredBarChart", "Sign", "Share of rat finds with it", "Clues noted when rat signs were found: one visit can have many", filter=["Sign", list(SIGN)], colors=["Sign", SIGN])],
                 [1.1, heat("Sign", "Borough", "Share of rat finds with it", "Clues by borough", [9, 5], first=150, size=10, filter=["Sign", list(SIGN)])]]],
            [1, [[1, ch("lineChart", "Year_no", "Share of rat finds with it", "Clues by year, as a share of the visits with rat signs", series="Sign", filter=["Sign", list(SIGN)[:6]], colors=["Sign", SIGN], years=Y, **L)]]]]),
        dict(key="second", tab="Second visit", title="Rats found: what happened next", rows=[
            [1, [[0.8, ch("donutChart", "Outcome", "Rat cases", "The next visit after rat signs", colors=["Outcome", OUT], filter=["Outcome", list(OUT)])],
                 [1.3, ch("hundredPercentStackedColumnChart", "Year_no", "Rat cases", "The next visit, by year of the first one (2026 is not finished)", series="Outcome", filter=["Outcome", list(OUT)], colors=["Outcome", OUT], years=Y, **L)]]],
            [1, [[1, ch("clusteredColumnChart", "Wait", "Still rat signs", "Waiting longer changes little: rat signs again, by the time until the second visit", filter=["Wait", list(WAIT)], colors=["Wait", WAIT], sort=["c", "Wait", "Ascending"])],
                 [1, ch("columnChart", "Year_no", "Work visits", "Work by the city: visits by year", series="Action", filter=["Action", list(ACT)], colors=["Action", ACT], years=Y, **L)]]]]),
    ]


def s(c, extra=""):
    return f"CALCULATE(SUM({{T}}[{c}]){extra})" if extra else f"SUM({{T}}[{c}])"


YR = lambda y: f", KEEPFILTERS({{T}}[Year_no] = {y})"
SEEN = ', KEEPFILTERS({T}[Outcome] <> "4 No second visit found")'
AGAIN = ', KEEPFILTERS({T}[Outcome] = "3 Rat signs again")'
P = {"RatsNYC": dict(csv="rats.csv", pages=pages, title="Rat patrol: 2.2 million inspections in New York", style="sewer", rows="Sum rows", dims="Borough,Neighbourhood,Year_no,Month_name,Result_first,Sign,Outcome,Wait,Action,Span,Part",
    about="Rat inspections of the New York health department from 1 January 2010 to 20 December 2026: 2,169,400 first inspections. A first inspection follows a complaint or is part of a planned check of a whole neighbourhood. An inspection counts as one with rat signs when it failed for rat activity: fresh droppings, burrows, runways, gnawing marks, tracks or live rats. The number of inspections depends on where the city sends its inspectors, so it says nothing about the number of rats. That is why the report shows shares. Shares have a limit too: in 2020 and 2021 there were far fewer inspections, and the mix of complaints and planned checks can change from year to year and from place to place. A place that was not inspected is not a place without rats, as the city itself points out. The map shows the years 2022 to 2026 in squares of about 370 m, only squares with at least 15 inspections on 5 or more lots; no address is shown. Neighbourhoods are compared from 1,500 inspections in 2022 to 2026. The page Second visit follows 325,037 cases with rat signs and a lot number to the next visit of the same case. No second visit found means that none is in the data; for 2026 many are still to come. One visit can have many clues, so their shares add up to more than 100%. Garbage, clutter and mice are other problems noted on the same visit. Inspections before 2010 were left out, because the data hold only a part of 2009, and so were rows without a date.",
    source="Rodent Inspection, New York City Department of Health and Mental Hygiene, NYC Open Data, https://data.cityofnewyork.us/d/p937-wjvj, retrieved on 23 December 2026; the page names no licence. Prepared: added up on the server by month, borough, neighbourhood, square and clue; first and second visits joined by the number of the case; no addresses.",
    m=[f"Inspections={s('Inspections_n')}|#,0", f"With rat signs={s('Rats_n')}|#,0", "Share with rat signs=DIVIDE(SUM({T}[Rats_n]), SUM({T}[Inspections_n]))|0.0%", f"Share in 2021=DIVIDE({s('Rats_n', YR(2021))}, {s('Inspections_n', YR(2021))})|0.0%", f"Share in 2026=DIVIDE({s('Rats_n', YR(2026))}, {s('Inspections_n', YR(2026))})|0.0%",
       f"Inspections in the area={s('Area_inspections')}|#,0", f"Rat finds in the area={s('Area_rats')}|#,0", "Share in the area=DIVIDE(SUM({T}[Area_rats]), SUM({T}[Area_inspections]))|0.0%",
       'Share of rat finds with it=DIVIDE(SUM({T}[Sign_n]), CALCULATE(SUM({T}[Sign_n]), REMOVEFILTERS({T}[Sign]), {T}[Sign] = "Any"))|0.0%', f"Rat cases={s('Cases_n')}|#,0", f"Still rat signs=DIVIDE({s('Cases_n', AGAIN)}, {s('Cases_n', SEEN)})|0.0%", f"Work visits={s('Action_n')}|#,0",
       "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
