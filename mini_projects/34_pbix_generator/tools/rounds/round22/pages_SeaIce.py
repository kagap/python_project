"""Round 22: the sea ice of the Arctic and the Antarctic."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

BAND = {"1 Over 2 less": "#A3123A", "2 1 to 2 less": "#E8503A", "3 0.5 to 1 less": "#F9A65A", "4 Near the average": "#D5DEE6", "5 0.5 to 1 more": "#5DB4E5", "6 Over 1 more": "#1F4FB5"}
DEC = {"1970s": "#6B7C93", "1980s": "#1F4FB5", "1990s": "#12A5B8", "2000s": "#3FA34D", "2010s": "#F2A100", "2020s": "#E8503A"}
CURVE = {k: v for k, v in DEC.items() if k != "1970s"}
POLE = {"Arctic": "#E8503A", "Antarctic": "#1F4FB5"}
SEAS = {"Baffin Bay": "#1F4FB5", "Barents Sea": "#E8503A", "Beaufort Sea": "#F2A100", "Bering Sea": "#12A5B8", "Canadian islands": "#8E44AD", "Central Arctic": "#9FB7C9", "Chukchi Sea": "#3FA34D", "East Siberian Sea": "#D6337F", "Greenland Sea": "#7BC043", "Gulf of St Lawrence": "#6D4C41", "Hudson Bay": "#5DB4E5", "Kara Sea": "#A3123A", "Laptev Sea": "#F9C74F", "Sea of Okhotsk": "#5C6BC0"}
NORTH = {"Central Arctic": "#9FB7C9", "Canadian islands": "#8E44AD", "Hudson, Baffin": "#1F4FB5", "Barents and Kara": "#E8503A", "Laptev, East Siberian": "#D6337F", "Beaufort, Chukchi": "#F2A100", "Greenland": "#3FA34D", "Southern seas": "#12A5B8"}
SOUTH = {"Bellingshausen and Amundsen": "#E8503A", "Indian Ocean side": "#F2A100", "Pacific Ocean side": "#3FA34D", "Ross Sea": "#12A5B8", "Weddell Sea": "#1F4FB5"}
L = dict(labels=False)
Y = dict(years=[1978, 2027])
MONTHS = dict(years=[1, 13])


def pages(clean):
    part = lambda p: ["Part", [p]]
    pole = lambda p: ["Pole", [p]]
    dots = lambda p, title: dict(kind="map", cell="Cell", m=["Month of the year", "Calendar year"], series="Band", title=title, filter=part("Cell"), also=pole(p), ranges=[[1, 13], [1978, 2027]], colors=BAND)
    return [
        dict(key="overview", tab="Ice calendar", kpi=["Arctic smallest day", "Arctic largest day", "Antarctic smallest day", "Antarctic largest day", "Days measured"], prec=["Arctic smallest day", "Arctic largest day", "Antarctic smallest day", "Antarctic largest day"], rows=[
            [1, [[1.5, dots("Arctic", "The Arctic since 1979: ice against the 1981-2010 average, month 1 to 12 (million km²)")],
                 [1, [ch("lineChart", "Year_no", "Difference from the average", "Average difference of the year (million km²)", series="Pole", filter=part("Cell"), colors=["Pole", POLE], **Y, **L),
                      ch("clusteredColumnChart", "Decade", "Difference from the average", "Average difference by decade (million km²)", series="Pole", filter=part("Cell"), also=["Decade", list(CURVE)], colors=["Pole", POLE])]]]]]),
        dict(key="arctic", tab="Arctic", title="Arctic: every decade less ice", rows=[
            [1, [[1.25, ch("lineChart", "Month_pos", "Ice (million km\u00b2)", "Ice through the year by decade, month 1 to 12 (million km\u00b2)", series="Curve", filter=part("Curve"), also=pole("Arctic"), colors=["Curve", CURVE | {"Year 2012": "#0B2239"}], **MONTHS, **L)],
                 [1, rank(["Year_label", "Low_date"], ["Smallest day"], "Smallest day", "The smallest day of each year (million km\u00b2)", asc=True, filter=part("Year"), also=pole("Arctic"))]]],
            [0.85, [[1, ch("columnChart", "Year_no", "Smallest day", "The smallest day of the year (million km\u00b2)", series="Decade", filter=part("Year"), also=pole("Arctic"), colors=["Decade", DEC], **Y)]]]]),
        dict(key="antarctic", tab="Antarctic", title="Antarctic: a record high, then a fall", rows=[
            [1, [[1.35, dots("Antarctic", "The Antarctic since 1979: ice against the 1981-2010 average, month 1 to 12 (million km²)")],
                 [1, [ch("lineChart", "Month_pos", "Ice (million km²)", "2014 against 2023, and the 1980s (million km²)", series="Curve", filter=["Curve", ["1980s", "Year 2014", "Year 2023"]], also=pole("Antarctic"), colors=["Curve", {"1980s": "#6B7C93", "Year 2014": "#1F4FB5", "Year 2023": "#A3123A"}], **MONTHS, **L),
                      ch("lineChart", "Year_no", "Largest day", "The largest day of each year (million km²)", filter=part("Year"), also=pole("Antarctic"), **Y, **L),
                      ch("lineChart", "Year_no", "Smallest day", "The smallest day of each year (million km²)", filter=part("Year"), also=pole("Antarctic"), **Y, **L)]]]]]),
        dict(key="records", tab="Records", title="Who holds the records of the 365 days", rows=[
            [1, [[1, ch("clusteredColumnChart", "Decade", "Days with the record", "Arctic: every record low is from 2010 or later", series="Kind", filter=part("Record"), also=pole("Arctic"), colors=["Kind", {"Record high": "#1F4FB5", "Record low": "#E8503A"}], units=1)],
                 [1, ch("clusteredColumnChart", "Decade", "Days with the record", "Antarctic: the highs of the 2010s, the lows of the 2020s", series="Kind", filter=part("Record"), also=pole("Antarctic"), colors=["Kind", {"Record high": "#1F4FB5", "Record low": "#E8503A"}], units=1)]]],
            [1, [[1, ch("clusteredBarChart", "Year_label", "Record low days", "Arctic: years with the most record lows", filter=["Year_label", top(clean, "Arctic")], also=pole("Arctic"), units=1)],
                 [1, dict(kind="treemap", cat="Year_label", m="Antarctic record low days", title="Antarctic: 2023 holds 261 of the 365 record lows", filter=part("Record"), also=["Year_label", top(clean, "Antarctic")[:5]])]]]]),
        dict(key="regions", tab="Regions", title="Sea by sea", rows=[
            [1.35, [[1, heat("Region", "Decade", "Against the 1980s", "Average ice against the 1980s; (S) is the Antarctic", [19, 5], filter=part("Region"), size=9, first=190)],
                    [1.25, ch("columnChart", "Month_name", "Ice by region (million km\u00b2)", "Arctic in the 2020s: which seas freeze and melt (million km\u00b2)", series="Region", filter=part("Region 2020s"), also=pole("Arctic"), colors=["Region", NORTH], sort=["c", "Month_name", "Ascending"], full=True, **L)]]],
            [0.75, [[1, ch("clusteredBarChart", "Region", "September change", "Arctic seas in September: 2020s against the 1980s", filter=["Region", ["Barents Sea", "Kara Sea", "Chukchi Sea", "East Siberian Sea", "Laptev Sea", "Beaufort Sea", "Central Arctic"]], colors=["Region", SEAS])],
                    [1.25, ch("columnChart", "Month_name", "Ice by region (million km\u00b2)", "Antarctic in the 2020s (million km\u00b2)", series="Region", filter=part("Region 2020s"), also=pole("Antarctic"), colors=["Region", SOUTH], sort=["c", "Month_name", "Ascending"], full=True, **L)]]]]),
    ]


def top(clean, pole):
    d = pd.read_csv(clean / "seaice.csv", low_memory=False, keep_default_na=False)
    d = d[(d.Part == "Record") & (d.Pole == pole) & (d.Kind == "Record low")]
    return list(d.assign(n=d.Record_days.astype(int)).nlargest(8, "n").Year_label)


F = lambda c, v: f'KEEPFILTERS({{T}}[{c}] = "{v}")'
DAY = lambda f, p: f'CALCULATE({f}({{T}}[Extent_mkm2]), {F("Part", "Day")}, {F("Pole", p)})'
REG = lambda x="": f'CALCULATE(SUM({{T}}[Region_km2]), {F("Part", "Region")}{x})'
SEP = lambda d: f'CALCULATE(SUM({{T}}[Region_km2]), {F("Part", "Region")}, {F("Month_name", "09 Sep")}, {{T}}[Decade] = "{d}")'
P = {"SeaIce": dict(csv="seaice.csv", pages=pages, title="Sea ice at both poles, day by day since 1978", style="polarbear", rows="Sum rows", dims="Pole,Decade,Region,Kind,Band,Month_name,Year_no,Part",
    about="Sea ice extent in the Arctic and the Antarctic from 26 October 1978 to 22 December 2026, measured by satellites with passive microwave sensors: 15,939 days for each pole. Extent is the area of all squares of about 25 by 25 km with at least 15% ice, so it is larger than the area of the ice itself, and it says nothing about thickness. Until August 1987 there is a value for every second day, and 3 December 1987 to 12 January 1988 is missing. The records use single days; the data centre announces averages of five days, so its numbers differ a little (3.34 here for the lowest day of 2012). In the calendar every dot is six days of one year, compared with the average of 1981 to 2010 for the same days. The page Records asks which year since 1979 holds the lowest and the highest value of each of the 365 calendar days; 29 February is left out, and years up to 1987 had only half as many chances. The 1980s are 1980 to 1989, the 2020s end in December 2026. Regions are monthly averages of values that are themselves five-day averages. Since 1 January 2025 the values come from another sensor (AMSR2). On 17 October 2026 a part of the Antarctic (0.38 million km\u00b2) was not seen by the satellite.",
    source="Fetterer, F., Knowles, K., Meier, W. N., Savoie, M., Windnagel, A. K. and Stafford, T. (2025), Sea Ice Index, Version 4, data set G02135, National Snow and Ice Data Center, Boulder, https://doi.org/10.7265/a98x-0f50, daily, regional and climatology files, retrieved on 24 December 2026. The page asks users to cite the data set; the policy of the centre says that most of its data are government-funded and in the public domain. Prepared: differences from the average, records by calendar day, averages by decade and region.",
    m=[f"Arctic smallest day={DAY('MIN', 'Arctic')}|0.00", f"Arctic largest day={DAY('MAX', 'Arctic')}|0.00", f"Antarctic smallest day={DAY('MIN', 'Antarctic')}|0.00", f"Antarctic largest day={DAY('MAX', 'Antarctic')}|0.00",
       f"Days measured=CALCULATE(DISTINCTCOUNT({{T}}[Date]), {F('Part', 'Day')})|#,0", "Month of the year=AVERAGE({T}[Month_pos])|0.0", f"Difference from the average=CALCULATE(AVERAGE({{T}}[Difference]), {F('Part', 'Cell')})|0.00", "Calendar year=AVERAGE({T}[Year_no])|0",
       f"Ice (million km\u00b2)=CALCULATE(AVERAGE({{T}}[Extent_mkm2]), {F('Part', 'Curve')})|0.00", f"Smallest day=CALCULATE(MIN({{T}}[Low]), {F('Part', 'Year')})|0.00", f"Largest day=CALCULATE(MAX({{T}}[High]), {F('Part', 'Year')})|0.00",
       f"Days with the record=CALCULATE(SUM({{T}}[Record_days]), {F('Part', 'Record')})|#,0", f"Record low days=CALCULATE(SUM({{T}}[Record_days]), {F('Part', 'Record')}, {F('Kind', 'Record low')})|#,0",
       f"Antarctic record low days=CALCULATE(SUM({{T}}[Record_days]), {F('Part', 'Record')}, {F('Kind', 'Record low')}, {F('Pole', 'Antarctic')})|#,0",
       f"Against the 1980s=DIVIDE({REG()}, {REG(', {T}[Decade] = ' + chr(34) + '1980s' + chr(34))})|0%", f"Ice by region (million km\u00b2)=CALCULATE(SUM({{T}}[Region_km2]), {F('Part', 'Region 2020s')}) / 1000000|0.00",
       f"September change=DIVIDE({SEP('2020s')}, {SEP('1980s')}) - 1|0%"])}
