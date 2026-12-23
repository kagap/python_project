"""Round 21: 5,000 years of solar eclipses."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

KIND = {"1 Total": "#FFD23F", "2 Annular": "#FF6B4A", "3 Hybrid": "#FF6FC8", "4 Partial": "#4CB8FF"}
SEASON = {"1 December to February": "#5AB0FF", "2 March to May": "#5FE08A", "3 June to August": "#FF5D6C", "4 September to November": "#FFB52E", "5 Coast line": "#434A7C"}
FOUR = {k: v for k, v in SEASON.items() if k[0] != "5"}
COUNT = {"2 eclipses": "#4CB8FF", "3 eclipses": "#5FE08A", "4 eclipses": "#FFB52E", "5 eclipses": "#FF5D6C"}
L = dict(labels=False)
K = ["Kind", KIND]
CORE = ["1 Total", "2 Annular", "3 Hybrid"]
PAL = ["#FFD23F", "#5FE08A", "#FF6B4A", "#4CB8FF", "#FF6FC8", "#B78CFF", "#34E0C2", "#FFB52E", "#FF5D6C", "#A6E84B"]


def pages(clean):
    d = pd.read_csv(clean / "eclipses.csv", keep_default_na=False, low_memory=False)
    e = d[d.Part == "Eclipse"].copy()
    e["Year_no"] = e.Year_no.astype(int)
    c = e[e.Kind.isin(CORE)]
    nxt = list(c[c.Year_no.between(2027, 2045)].Eclipse)
    land = c[c.Year_no.between(1001, 3000) & c.Country.ne("Open sea")].Country.value_counts().index[:14]
    bands = [x for x in sorted(e.Duration_band.unique()) if x[0] in "01"]
    mm = [x for x in sorted(e.Millennium.unique())]
    long_a = list(c[c.Kind.eq("2 Annular")].assign(m=lambda q: pd.to_numeric(q.Minutes)).nlargest(12, "m").Eclipse)
    long_t = list(c[c.Kind.eq("1 Total")].assign(m=lambda q: pd.to_numeric(q.Minutes)).nlargest(12, "m").Eclipse)
    live = ["Saros_now", ["Running in 2026"]]
    best = list(e[e.Saros_now.eq(live[1][0]) & e.Kind.eq("1 Total")].Saros_name.value_counts().index[:8])
    return [
        dict(key="overview", tab="Map", kpi=["Eclipses", "Total eclipses", "Annular eclipses", "Longest totality (min)", "Years with five eclipses"], prec=["Longest totality (min)"], rows=[
            [1, [[1.75, dict(kind="map", cell="Eclipse", m=["Longitude", "Latitude"], series="Season", title="Where each total eclipse since the year 1 was greatest: summer in the north is red, winter is blue", ranges=[[-180, 180], [-90, 90]], filter=["Map_dot", ["Yes"]], colors=SEASON)],
                 [1, [ch("clusteredBarChart", "Kind", "Eclipses", "Four kinds of eclipse", filter=["Kind", list(KIND)], colors=K, units=1),
                      ch("hundredPercentStackedColumnChart", "Month_name", "Eclipses", "Total eclipses favour May to August (years 1001 to 3000)", series="Kind", filter=["Millennium", mm[3:]], colors=K, **L)]]]]]),
        dict(key="centuries", tab="Centuries", title="Fifty centuries", rows=[
            [1.1, [[1, ch("columnChart", "Century", "Eclipses", "Eclipses by century: -2000 is the 20th century BCE, 0 starts with the year 1, 2000 is our century", series="Kind", filter=["Kind", list(KIND)], colors=K, sort=["c", "Century", "Ascending"], **L)]]],
            [1, [[1.5, ch("columnChart", "Century", "Hybrid eclipses", "Hybrid eclipses come in waves: 25 in the busiest century, none in the emptiest", series="Kind", filter=["Kind", ["3 Hybrid"]], colors=K, sort=["c", "Century", "Ascending"], **L)],
                 [1, ch("clusteredColumnChart", "Year_count", "Years", "Every year has at least two eclipses, 25 years have five", filter=["Year_count", list(COUNT)], colors=["Year_count", COUNT], units=1)]]]]),
        dict(key="duration", tab="Duration", title="How long the dark lasts", rows=[
            [1.1, [[1.15, dict(kind="map", cell="Eclipse", m=["Moon against the Sun", "Central minutes"], series="Kind", title="Minutes in the middle of the path by the size of the Moon against the Sun (1 = the same), years 1001 to 3000", ranges=[[0.9, 1.085], [0, 12.6]], filter=["Dot_duration", ["Yes"]], colors={k: KIND[k] for k in CORE})],
                   [1, ch("lineChart", "Century", "Longest of the century (min)", "The longest total and annular eclipse of each century (min)", series="Kind", filter=["Kind", CORE[:2]], colors=K, years=[-2000, 2900], full=True, sort=["c", "Century", "Ascending"], **L)]]],
            [1, [[1, rank(["Eclipse", "Duration"], ["Longest (min)"], "Longest (min)", "The longest total eclipses: 2186 is the record", filter=["Eclipse", long_t])], [1, rank(["Eclipse", "Duration"], ["Longest (min)"], "Longest (min)", "The longest annular eclipses", filter=["Eclipse", long_a])],
                 [1.15, ch("columnChart", "Duration_band", "Eclipses", "Eclipses by minutes in the middle of the path (02 to 03 = from 2 to under 3)", series="Kind", filter=["Duration_band", bands], colors=K, **L)]]]]),
        dict(key="saros", tab="Saros", title="The Saros families", rows=[
            [1.7, [[1, dict(kind="map", cell="Eclipse", m=["Year", "Saros number"], series="Kind", title="The 40 families alive in 2026, one row each (Saros 117 at the bottom, 156 on top): born partial, central in the middle, partial at the end", ranges=[[780, 3010], [116, 157]], filter=live, colors=KIND)]]],
            [1, [[1.2, ch("clusteredColumnChart", "Saros_length", "Saros series", "How many eclipses a family has: 69 to 87, most often 72", filter=["Part", ["Eclipse"]], units=1, sort=["c", "Saros_length", "Ascending"])],
                 [1, rank(["Saros_name"], ["First year in the list", "Last year in the list", "Eclipses", "Total eclipses"], "Total eclipses", "The eight families alive in 2026 with the most total eclipses", filter=["Saros_name", best])]]]]),
        dict(key="next", tab="Next", title="What comes next", rows=[
            [1, [[1.35, rank(["Eclipse", "Kind", "Duration", "Country"], ["Catalogue number"], "Catalogue number", "Total, annular and hybrid eclipses from 2027 to 2045 and the place where each is greatest", filter=["Eclipse", nxt], asc=True)],
                 [1, [ch("columnChart", "Decade", "Eclipses", "Eclipses by decade, 1900s to 2090s", series="Kind", filter=["Decade", [int(x) for x in range(1900, 2100, 10)]], colors=K, sort=["c", "Decade", "Ascending"], **L),
                      ch("barChart", "Country", "Eclipses", "On land: countries of today under the greatest point, years 1001 to 3000", series="Kind", filter=["Country", list(land)], also=["Millennium", mm[3:]], colors=K, **L)]]]]]),
    ]


E = 'KEEPFILTERS({T}[Part] = "Eclipse")'
P = {"SolarEclipses": dict(csv="eclipses.csv", pages=pages, title="Solar eclipses: 11,898 in five thousand years", style="corona", rows="Count rows", dims="Eclipse,Kind,Millennium,Season,Month_name,Zone,Country,Duration_band,Year_count,Saros_name,Part",
    about="Every eclipse of the Sun from the year -1999 (2000 BCE) to 3000, as calculated by Fred Espenak and Jean Meeus: 11,898 eclipses. In a total eclipse the Moon covers the Sun, in an annular one it is too small and leaves a ring, a hybrid one changes between the two along its path, and in a partial one the middle of the shadow misses the Earth. Dates up to 4 October 1582 are in the Julian calendar, later ones in the Gregorian; the months and seasons in the charts are in the Gregorian calendar for all years. The year 0 of astronomers is 1 BCE, so -1999 is 2000 BCE. A century is named by the number before its first year: 2000 means 2001 to 2100. The dot on the map is the place of the greatest eclipse, where the axis of the shadow passes closest to the centre of the Earth. It is one point of a path thousands of kilometres long, so the country in the lists is not the only one that sees the eclipse, and it is the country of today, on a simplified map. For most of these eclipses the point lies in the open sea. The minutes are for the central line at that place; 94 total and annular eclipses only graze the Earth and have no central line. The slowing rotation of the Earth is known only roughly for ancient times and for the far future, so the longitudes there can be wrong by many degrees. A Saros is a family of eclipses that follow each other after 18 years and 11 days; families that began before -1999 or end after 3000 are cut in the list, and the chart of their size uses the full number given by the source. This report is not a guide to safe viewing: never look at the Sun without protection.",
    source='Eclipse Predictions by Fred Espenak and Jean Meeus (NASA\'s GSFC). Five Millennium Catalog of Solar Eclipses: -1999 to +3000, https://eclipse.gsfc.nasa.gov/SEcat5/SEcatalog.html, file with Besselian elements, retrieved on 23 December 2026; the page says: "Permission is freely granted to reproduce this data when accompanied by an acknowledgment". Coast lines and countries: Natural Earth (naturalearthdata.com), public domain. Prepared: labels, seasons, bands and the country under the greatest eclipse.',
    m=["Eclipses=SUM({T}[N])|#,0", 'Total eclipses=CALCULATE(SUM({T}[N]), KEEPFILTERS({T}[Kind] = "1 Total"))|#,0', 'Annular eclipses=CALCULATE(SUM({T}[N]), KEEPFILTERS({T}[Kind] = "2 Annular"))|#,0', 'Hybrid eclipses=CALCULATE(SUM({T}[N]), KEEPFILTERS({T}[Kind] = "3 Hybrid"))|#,0',
       'Longest totality (min)=CALCULATE(MAX({T}[Minutes]), KEEPFILTERS({T}[Kind] = "1 Total"))|0.00', "Longest of the century (min)=MAX({T}[Minutes])|0.00", "Longest (min)=MAX({T}[Minutes])|0.00", "Central minutes=AVERAGE({T}[Minutes])|0.00", 'Years=CALCULATE(DISTINCTCOUNT({T}[Year_no]), ' + E + ")|#,0", 'Years with five eclipses=CALCULATE(DISTINCTCOUNT({T}[Year_no]), KEEPFILTERS({T}[Year_count] = "5 eclipses"))|0',
       "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0", "Moon against the Sun=AVERAGE({T}[Size_ratio])|0.000", "Year=AVERAGE({T}[Year_no])|0", "Saros number=AVERAGE({T}[Saros])|0", "Saros series=CALCULATE(DISTINCTCOUNT({T}[Saros]), " + E + ")|0",
       "First year in the list=MIN({T}[Year_no])|0", "Last year in the list=MAX({T}[Year_no])|0", "Catalogue number=MIN({T}[Catalogue_no])|0", "Path width (km)=AVERAGE({T}[Path_km])|#,0"])}
