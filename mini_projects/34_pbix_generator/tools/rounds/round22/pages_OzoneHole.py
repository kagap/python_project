"""Round 22: the ozone hole and the gases behind it."""
from pages1 import ch
from pages2 import heat, rank

BAND = {"1 Under 1 (no hole)": "#CFE3EE", "2 1 to 5": "#54C1E6", "3 5 to 10": "#2FAE74", "4 10 to 15": "#F7C325", "5 15 to 20": "#F58220", "6 20 to 25": "#E0306A", "7 Over 25": "#5B1FA6"}
DEC = {"1970s": "#7C8CA3", "1980s": "#1FA2C9", "1990s": "#2FAE74", "2000s": "#EFA900", "2010s": "#F2661F", "2020s": "#C2185B"}
CURVE = {k: v for k, v in DEC.items() if k != "1970s"}
GAS = {"CFC-12": "#5B1FA6", "CFC-11": "#1FA2C9", "Methyl chloride": "#2FAE74", "Methyl bromide": "#8BC34A", "Carbon tetrachloride": "#F7C325", "Methyl chloroform": "#C2185B", "Halons": "#F2661F", "CFC-113": "#1E5AA8", "HCFCs": "#00897B", "Other gases": "#7C8CA3"}
ZONE = ["1 South pole, 90-60\u00b0S", "2 60-30\u00b0S", "3 30-10\u00b0S", "4 Equator", "5 10-30\u00b0N", "6 30-60\u00b0N", "7 North pole, 60-90\u00b0N"]
L = dict(labels=False)
Y = dict(years=[1978, 2027])
SIZE = "Size (million km\u00b2)"


def pages(clean):
    part = lambda p: ["Part", [p]]
    return [
        dict(key="overview", tab="Hole", kpi=["Largest day (million km\u00b2)", "Lowest ozone (DU)", "Largest day of 2026", "Days over 20 in 2026", "Gas index 2024 (peak: 100)"], prec=["Largest day (million km\u00b2)", "Largest day of 2026", "Gas index 2024 (peak: 100)"], rows=[
            [1, [[1.7, dict(kind="map", cell="Cell", m=["Month of the year", "Calendar year"], series="Band", title="Every spring since 1979: size of the hole from August (8) to December (12), million km\u00b2", filter=part("Cell"), ranges=[[8, 13], [1978, 2027]], colors=BAND)],
                 [1, rank(["Year_label", "Largest_date"], ["Largest day"], "Largest day", "The largest days (million km\u00b2)", filter=part("Year"))]]]]),
        dict(key="size", tab="Size", title="The hole stopped growing around 2000", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Average size", "Average size from 7 September to 13 October (million km\u00b2); no data for 1995", series="Decade", filter=part("Year"), colors=["Decade", DEC], **Y)]]],
            [1, [[1.4, ch("columnChart", "Year_no", "Days over 20", "Days with a hole of over 20 million km\u00b2", series="Decade", filter=part("Year"), colors=["Decade", DEC], **Y)], [1, ch("clusteredColumnChart", "Decade", "Average size", "Average size by decade (million km\u00b2)", filter=["Decade", list(CURVE)], colors=["Decade", DEC])]]]]),
        dict(key="thin", tab="Thin air", title="How thin the ozone gets", rows=[
            [0.9, [[1.4, ch("lineChart", "Year_no", "Thinnest ozone", "The lowest value of each spring, September to December (Dobson units)", filter=part("Year"), **Y, **L)], [1, rank(["Year_label", "Thinnest_date"], ["Thinnest ozone"], "Thinnest ozone", "The thinnest days (Dobson units)", asc=True, filter=part("Year"))]]],
            [1, [[1, heat("Zone", "Month_name", "Average ozone (DU)", "Ozone since 2000 by zone and month (Dobson units)", [7, 12], filter=["Decade", ["2000s", "2010s", "2020s"]], also=part("Zone"), size=9, first=170)], [0.62, heat("Zone", "Decade", "October ozone (DU)", "October by decade (Dobson units)", [7, 5], filter=["Decade", list(CURVE)], also=part("Zone"), size=9, first=170)]]]]),
        dict(key="season", tab="Season", title="One spring of the hole", rows=[
            [1, [[1, ch("lineChart", "Month_pos", SIZE, "By decade, August (8) to December (12), million km\u00b2", series="Curve", filter=["Curve", list(CURVE)], colors=["Curve", CURVE], years=[8, 13], **L)],
                 [1, ch("lineChart", "Month_pos", SIZE, "The holes of 2002 and 2019 broke up early, 2026 stayed large (million km\u00b2)", series="Curve", filter=["Curve", ["2000s", "Year 2002", "Year 2019", "Year 2026"]], colors=["Curve", {"2000s": "#EFA900", "Year 2002": "#1FA2C9", "Year 2019": "#2FAE74", "Year 2026": "#C2185B"}], years=[8, 13], **L)]]],
            [0.8, [[1, ch("lineChart", "Month_pos", "Lowest ozone in the season (DU)", "Lowest ozone through the season, 2020s against the 1980s (Dobson units)", series="Curve", filter=["Curve", ["1980s", "2020s"]], colors=["Curve", CURVE], years=[8, 13], **L)],
                   [1, ch("columnChart", "Year_no", "Days over 10", "Days with a hole of over 10 million km\u00b2", series="Decade", filter=part("Year"), colors=["Decade", DEC], **Y)]]]]),
        dict(key="gases", tab="Gases", title="The gases leave slowly", rows=[
            [1, [[1, ch("lineChart", "Year_no", "In the air (ppt)", "CFCs in the air, world average (parts per trillion)", series="Gas", filter=part("Air"), colors=["Gas", {k: GAS[k] for k in ("CFC-11", "CFC-12", "CFC-113")}], years=[1976, 2027], **L)],
                 [1, ch("columnChart", "Year_no", "Chlorine and bromine (ppt)", "Chlorine and bromine over the Antarctic, by gas (ppt)", series="Gas", filter=part("Halogen"), colors=["Gas", GAS], years=[1991, 2025], full=True, **L)]]],
            [0.9, [[1, ch("clusteredBarChart", "Gas", "Change since 1994", "Change over the Antarctic by gas, 1994 to 2024", filter=part("Halogen"), colors=["Gas", GAS])],
                   [1, ch("lineChart", "Year_no", "Ozone-depleting gas index", "Index over the Antarctic: 100 is the peak, 0 is the level of 1980", filter=part("Index"), years=[1991, 2025], **L)]]]]),
    ]


F = lambda c, v: f'KEEPFILTERS({{T}}[{c}] = "{v}")'
Q = lambda f, c, p, x="": f'CALCULATE({f}({{T}}[{c}]), {F("Part", p)}{x})'
HAL = lambda y: Q("SUM", "Halogen_ppt", "Halogen", f", {{T}}[Year_no] = {y}")
P = {"OzoneHole": dict(csv="ozone.csv", pages=pages, title="The ozone hole since 1979, day by day", style="sunscreen", rows="Sum rows", dims="Decade,Zone,Gas,Band,Month_name,Year_no,Part",
    about="The ozone layer over the south of the Earth, measured by satellites on 16,574 days from 1 January 1979 to 21 December 2026. The hole is the area south of 40 degrees south where the ozone column is under 220 Dobson units; 100 units would be a layer of pure ozone one millimetre thick. NASA has no data for the spring of 1995, and few days for 1993 and 1994, so their counts of days are too low. Gaps in the pictures of the satellites are filled for the area, never for the lowest value. The average size is the mean of the days from 7 September to 13 October. In the calendar every dot is three days. The hole grew until about 2000 and has not grown since, but it changes a lot with the weather: 2002 and 2019 were small because warm air broke the hole early, and 2026 had the largest average since 2015. The average size was 22.5 million km² in 1996 to 2005 and 20.2 in 2016 to 2025, but the large hole of 2026 shows that this is not yet a sure recovery. The lowest value of a spring is taken from September to December. The satellites measure only in sunlight, so in the dark months the values of the two polar zones lean towards the lower latitudes. Chlorine and bromine reach the ozone layer years after they leave the ground: the index of NOAA, 100 at its peak in 2001 and 2002, was 71.6 in 2024, its latest year here. Bromine counts more in it than chlorine because it destroys more ozone. CFC-113 ends in 2025, and the values of 2026 are averages of January to June. All numbers can be revised by NASA and NOAA.",
    source="NASA Ozone Watch, NASA Goddard Space Flight Center, https://ozonewatch.gsfc.nasa.gov, text files of the page Meteorology (hole area, minimum ozone, ozone by latitude; satellites TOMS, OMI and OMPS); NASA says that its content is generally not subject to copyright in the United States and asks to be named as the source. NOAA Global Monitoring Laboratory, https://gml.noaa.gov: Dutton, G. S. et al. (2026), combined CFC-11 (https://doi.org/10.15138/BVQ6-2S69), CFC-12 and CFC-113 data, version of June 2026, and the table of the Ozone Depleting Gas Index 2024, https://gml.noaa.gov/odgi/; made freely available to the public. All retrieved on 24 December 2026. Prepared: averages by season, decade and zone, days counted.",
    m=[f"Largest day (million km\u00b2)={Q('MAX', 'Area_mkm2', 'Day')}|0.0", f"Lowest ozone (DU)={Q('MIN', 'Lowest_DU', 'Day')}|0", f"Largest day of 2026={Q('MAX', 'Area_mkm2', 'Day', ', KEEPFILTERS({T}[Year_no] = 2026)')}|0.0",
       f"Days over 20 in 2026={Q('SUM', 'Days20', 'Year', ', KEEPFILTERS({T}[Year_no] = 2026)')}|0", f"Gas index 2024 (peak: 100)={Q('SUM', 'Odgi', 'Index', ', KEEPFILTERS({T}[Year_no] = 2024)')}|0.0", "Month of the year=AVERAGE({T}[Month_pos])|0.0", "Calendar year=AVERAGE({T}[Year_no])|0",
       f"Largest day={Q('MAX', 'Largest', 'Year')}|0.0", f"Average size={Q('AVERAGE', 'Season_mean', 'Year')}|0.0", f"Days over 20={Q('SUM', 'Days20', 'Year')}|0", f"Days over 10={Q('SUM', 'Days10', 'Year')}|0", f"Thinnest ozone={Q('MIN', 'Thinnest', 'Year')}|0",
       f"Average ozone (DU)={Q('AVERAGE', 'Ozone_DU', 'Zone')}|0", f"October ozone (DU)={Q('AVERAGE', 'Ozone_DU', 'Zone', ', ' + F('Month_name', '10 Oct'))}|0", f"{SIZE}={Q('AVERAGE', 'Area_mkm2', 'Curve')}|0.0", f"Lowest ozone in the season (DU)={Q('AVERAGE', 'Lowest_DU', 'Curve')}|0",
       f"In the air (ppt)={Q('AVERAGE', 'Ppt', 'Air')}|0.0", f"Chlorine and bromine (ppt)={Q('SUM', 'Halogen_ppt', 'Halogen')}|#,0", f"Change since 1994=DIVIDE({HAL(2024)}, {HAL(1994)}) - 1|0%", f"Ozone-depleting gas index={Q('AVERAGE', 'Odgi', 'Index')}|0.0"])}
