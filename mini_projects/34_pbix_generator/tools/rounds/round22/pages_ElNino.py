"""Round 22: El Nino and La Nina."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

PH = {"El Nino": "#D7263D", "La Nina": "#1B98E0", "Neutral": "#F9A620"}
BAND = {"1 Strong cold, -1.5 or less": "#123C8C", "2 Cold, -1.5 to -1": "#1B7FD0", "3 Cool, -1 to -0.5": "#7CC4EE", "4 Near normal": "#E9DDBF", "5 Warm, 0.5 to 1": "#FFC247", "6 Very warm, 1 to 1.5": "#F98E2B", "7 Hot, 1.5 to 2": "#E5482D", "8 Very hot, 2 or more": "#8E0F2F"}
RACE = {"1972-73": "#0B7A75", "1982-83": "#1B98E0", "1997-98": "#6A4C93", "2015-16": "#F9A620", "2023-24": "#8DB600", "2026 so far": "#D7263D"}
REG = {"Nino 1+2 (coast of Peru)": "#D7263D", "Nino 3 (east)": "#F46036", "Nino 3.4 (middle)": "#F9A620", "Nino 4 (west)": "#0B7A75"}
STR = {"1 Weak": "#FFC247", "2 Moderate": "#F98E2B", "3 Strong": "#E5482D", "4 Very strong": "#8E0F2F"}
COOL = {"1 Weak": "#7CC4EE", "2 Moderate": "#1B98E0", "3 Strong": "#1B5FB0", "4 Very strong": "#123C8C"}
AFTER = {"El Nino within a year": "#D7263D", "La Nina within a year": "#1B98E0", "Over a year without an episode": "#F9A620"}
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "elnino.csv", low_memory=False, keep_default_na=False)
    e = d[d.Part == "Episode"].copy()
    e["a"] = e.Oni.astype(float).abs()
    top = lambda p, n: e[e.Phase.eq(p)].nlargest(n, "a")
    hot, cold = top("El Nino", 12), top("La Nina", 12)
    shade = lambda t, pal: ["Episode", {r.Episode: pal[r.Strength] for r in t.itertuples()}]
    ep, sea = ["Part", ["Episode"]], ["Part", ["Season"]]
    since82 = [x for x in d[d.Part == "Region month"].Episode.unique() if x.startswith("El Nino")]
    return [
        dict(key="overview", tab="Ocean", title="The warm and the cold Pacific", kpi=["Latest index", "Record before 2026", "El Nino episodes", "La Nina episodes", "Time in an episode"], prec=["Time in an episode"], rows=[
            [1, [[1, dict(kind="map", cell="Cell", m=["Year", "Month"], series="Band", title="77 years of the Oceanic Nino Index: a dot for each season, January at the bottom (1), December on top (12)", filter=sea, ranges=[[1949, 2027.5], [0, 13]], colors=BAND)]]],
            [0.62, [[1, ch("columnChart", "Year_no", "Seasons", "Seasons of each year inside an episode of El Nino or La Nina", series="Phase", filter=sea, also=["Phase", ["El Nino", "La Nina"]], colors=["Phase", PH], years=[1949, 2027], **L)]]]]),
        dict(key="events", tab="Episodes", title="The strongest episodes", rows=[
            [1.25, [[1, ch("clusteredBarChart", "Episode", "Peak index", "The twelve strongest El Ninos (peak, degrees C)", filter=["Episode", list(hot.Episode)], also=ep, colors=shade(hot, STR))],
                    [1, ch("clusteredBarChart", "Episode", "Peak index", "The twelve strongest La Ninas (peak, degrees C)", filter=["Episode", list(cold.Episode)], also=ep, colors=shade(cold, COOL), sort=["m", "Peak index", "Ascending"])]]],
            [1, [[1.35, ch("clusteredColumnChart", "Episode", ["Peak index", "Peak of the relative index"], "2026 leads in the old index, but not in the new one, which takes out the warming of all the tropics", filter=["Episode", list(hot.Episode[:7])], also=ep)],
                 [1, ch("columnChart", "Peak_season", "Episodes", "Nearly all episodes peak around the end of the year", series="Phase", filter=ep, colors=["Phase", PH], sort=["c", "Peak_season", "Ascending"])]]]]),
        dict(key="race", tab="Race", title="2026 against the giants", rows=[
            [1.1, [[1, ch("lineChart", "Step_no", "Index in the race", "The index from January of the first year (month 1) to June of the next (month 18)", series="Racer", filter=["Part", ["Race"]], colors=["Racer", RACE], years=[1, 18], sort=["c", "Step_no", "Ascending"], **L)]]],
            [1, [[1, ch("lineChart", "Week_no", "Weekly anomaly", "Week by week: the middle of the Pacific in four big years", series="Racer", filter=["Part", ["Week"]], also=["Region", ["Nino 3.4 (middle)"]], colors=["Racer", RACE], years=[1, 53], sort=["c", "Week_no", "Ascending"], **L)],
                 [1, ch("lineChart", "Week_no", "Weekly anomaly", "2026 by region: the coast of Peru is the hottest", series="Region", filter=["Part", ["Week"]], also=["Racer", ["2026 so far"]], colors=["Region", REG], years=[1, 53], sort=["c", "Week_no", "Ascending"], **L)]]]]),
        dict(key="regions", tab="Regions", title="Four pieces of the Pacific", rows=[
            [1.2, [[1.1, heat("Episode", "Region", "Hottest month", "No two El Ninos are alike: hottest month by region, since 1982", [len(since82), 4], filter=["Part", ["Region month"]], also=["Episode", since82], size=9, first=150)],
                   [1, ch("clusteredBarChart", "Region", ["Hottest month", "Coldest month"], "The coast of Peru swings the most (degrees C from normal)", filter=["Part", ["Region month"]])]]],
            [0.9, [[1, ch("lineChart", "Year_no", "Yearly anomaly", "Yearly average by region, 1982 to November 2026", series="Region", filter=["Part", ["Region month"]], colors=["Region", REG], years=[1982, 2026], sort=["c", "Year_no", "Ascending"], **L)]]]]),
        dict(key="seesaw", tab="Seesaw", title="Sea, air and what comes next", rows=[
            [1.15, [[1.25, dict(kind="map", cell="Cell", m=["Ocean index", "Air pressure index"], series="Phase", colors=PH, title="A warm sea goes with a low air pressure index (across: ocean index, up: Southern Oscillation Index)", filter=sea, ranges=[[-2.5, 3], [-4, 4]])],
                    [1, ch("hundredPercentStackedColumnChart", "Season", "Seasons", "Episodes are most common from October to February, least in April", series="Phase", filter=sea, colors=["Phase", PH], sort=["c", "Season", "Ascending"], **L)]]],
            [0.85, [[1, ch("hundredPercentStackedBarChart", "Phase", "Seasons", "Twelve months later: the phase now, and a year on", series="Year_later", filter=sea, also=["Year_later", list(PH)], colors=["Year_later", PH])],
                    [1, ch("barChart", "Phase", "Episodes", "What followed the end of an episode", series="Afterwards", filter=ep, also=["Afterwards", list(AFTER)], colors=["Afterwards", AFTER])]]]]),
    ]


s = lambda agg, c, part, x="": f'CALCULATE({agg}({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){x})'
n = lambda part, x="": f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Part] = "{part}"){x})'
q = lambda c, v: f', KEEPFILTERS({{T}}[{c}] = "{v}")'
P = {"ElNino": dict(csv="elnino.csv", pages=pages, title="El Nino and La Nina since 1950", style="trade_winds", rows="Data rows", dims="Phase,Episode,Season,Band,Strength,Region,Decade,Year_no,Part",
    about="", source="", m=[f"Latest index={s('SUM', 'Oni', 'Season', q('Cell', '2026 SON'))}|0.00", f"Record before 2026={s('MAX', 'Oni', 'Season', ', KEEPFILTERS({T}[Year_no] < 2026)')}|0.00", f"El Nino episodes={n('Episode', q('Phase', 'El Nino'))}|0", f"La Nina episodes={n('Episode', q('Phase', 'La Nina'))}|0",
       f"Time in an episode=DIVIDE({n('Season', ', KEEPFILTERS({T}[Phase] <> ' + chr(34) + 'Neutral' + chr(34) + ')')}, {n('Season')})|0%", f"Seasons={n('Season')}|0", f"Episodes={n('Episode')}|0",
       f"Peak index={s('AVERAGE', 'Oni', 'Episode')}|0.00", f"Peak of the relative index={s('AVERAGE', 'Roni', 'Episode')}|0.00", f"Index in the race={s('AVERAGE', 'Oni', 'Race')}|0.00", f"Weekly anomaly={s('AVERAGE', 'Anom', 'Week')}|0.0",
       f"Hottest month={s('MAX', 'Anom', 'Region month')}|0.0", f"Coldest month={s('MIN', 'Anom', 'Region month')}|0.0", f"Yearly anomaly={s('AVERAGE', 'Anom', 'Region month')}|0.00", f"Ocean index={s('AVERAGE', 'Oni', 'Season')}|0.00", f"Air pressure index={s('AVERAGE', 'Soi', 'Season')}|0.00",
       f"Year={s('AVERAGE', 'Year_no', 'Season')}|0", f"Month={s('AVERAGE', 'Month_no', 'Season')}|0"])}
P["ElNino"]["about"] = ("The Oceanic Nino Index (ONI) is the temperature of the sea in the middle of the Pacific (region Nino 3.4) against the normal of its time, in degrees C, as an average of three months; DJF is December to February, and a season stands under the year of its middle month. "
    "An episode here is at least five seasons in a row at +0.5 or more (El Nino) or at -0.5 or less (La Nina). The two-decimal values of the file are used, so the list can differ a little from the tables of NOAA. There are 922 seasons, from December 1949 to November 2026, with 23 El Ninos and 20 La Ninas; the first La Nina had begun before the data start and the last El Nino is still going. "
    "In 2026 the index stood at 2.73 in September to November, more than the 2.59 of 2015. NOAA now uses another index for its official statements, the Relative ONI, which takes out the warming of the whole tropics; there 2026 has reached 2.15 so far, less than 1982-83, 1997-98 and 2015-16. "
    "The four regions come from another data set (OISST, monthly from 1982 and weekly to the week of 16 December 2026) with the normal of 1991 to 2020, so their numbers are not equal to the ONI. The Southern Oscillation Index compares the air pressure of Tahiti and Darwin; here it is the average of three months, from 1951. What came after an episode counts the next one if it began within twelve months. The colours, strength names (weak under 1, moderate under 1.5, strong under 2) and bands are only for reading. This is not a forecast and not an official product of NOAA.")
P["ElNino"]["source"] = ("NOAA National Weather Service, Climate Prediction Center, index files oni.ascii.txt, RONI.ascii.txt, sstoi.indices, wksst9120.for and soi, https://www.cpc.ncep.noaa.gov/data/indices/, retrieved on 24 December 2026. Licence: NWS web pages are in the public domain unless noted otherwise (https://www.weather.gov/disclaimer). Prepared: episodes found by rule, seasons grouped into bands, three-month averages of the air pressure index.")
