"""Round 21: glaciers."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

BAND = {"1 Over 1.5 m thinner": "#8E1652", "2 1 to 1.5 m": "#E5383B", "3 0.5 to 1 m": "#FF8C2B", "4 0.25 to 0.5 m": "#F7C531", "5 Up to 0.25 m": "#35B7A6", "6 Thicker": "#2F6FE0"}
SIGN = {"1 Loss over 1 m": "#8E1652", "2 Loss of 0.5 to 1 m": "#E5383B", "3 Loss under 0.5 m": "#FF9F45", "4 Gain": "#2F6FE0"}
MOVE = {"Retreat": "#E5383B", "No change": "#F7C531", "Advance": "#2F6FE0"}
REG = {"Alaska": "#2F6FE0", "Western Canada and US": "#E5383B", "Arctic Canada North": "#35B7A6", "Arctic Canada South": "#1D8A99", "Greenland edge": "#7AC74F", "Iceland": "#8E44C9", "Svalbard": "#17A8D8", "Scandinavia": "#F7C531", "Russian Arctic": "#5C6BC0", "Central Europe": "#FF8C2B", "Caucasus, Middle East": "#D6409F", "Central Asia": "#8D6E63",
       "North Asia": "#A1887F", "Southern Andes": "#2E9E4F", "New Zealand": "#C0CA33", "Antarctic islands": "#6C7A89", "Tropics": "#00897B", "South Asia West": "#B5651D", "South Asia East": "#AD1457"}
LINE = {"Aletsch (CH)": "#E5383B", "Rhone (CH)": "#FF8C2B", "Morteratsch (CH)": "#D6409F", "Pasterze (AT)": "#8E44C9", "Nigardsbreen (NO)": "#2F6FE0", "Briksdalsbreen (NO)": "#35B7A6"}
PER = ["2000 to 2004", "2005 to 2009", "2010 to 2014", "2015 to 2019"]
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "glaciers.csv", keep_default_na=False, low_memory=False)
    ref = d[d.Part == "Reference"]
    regs = sorted(ref.Region.unique())
    yy = [f"’{y % 100:02d}" for y in range(2000, 2026)]
    dec = [f"{y}s" for y in range(1890, 2030, 10)]
    ft = d[d.Part == "Front total"].assign(m=lambda t: pd.to_numeric(t.Metres))
    far = list(ft.nsmallest(14, "m").Glacier)
    bal = d[d.Part.isin(["Reference", "Other glaciers"])]
    long_ = list(bal.groupby("Glacier").size().nlargest(27).index)
    late = [x for x in dec if x >= "1960s"]
    fr = d[(d.Part == "Front") & d.Decade.isin(late)].assign(k=lambda t: pd.to_numeric(t.Fronts_n)).pivot_table(index="Region", columns="Decade", values="k", aggfunc="sum", fill_value=0)
    fregs = sorted(fr[(fr >= 10).all(axis=1)].index)          # a cell without a value would look like 0%
    sat = d[(d.Part == "Satellite") & (d.Period == "2000 to 2019")].assign(v=lambda t: pd.to_numeric(t.Volume_km3))
    sreg = list(sat.nsmallest(14, "v").Region)
    rl = sorted(d[d.Part == "Running total by region"].Line.unique())
    return [
        dict(key="overview", tab="World", kpi=["Glaciers seen from space", "Glaciers that got thinner", "Ice lost 2000 to 2019 (km³)", "Reference glaciers", "Balance in 2025 (m)"], prec=["Glaciers that got thinner", "Balance in 2025 (m)"], rows=[
            [1, [[1, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Change_band", title="How fast the ice got thinner, 2000 to 2019: a dot for each square with glaciers, metres of thickness a year", ranges=[[-180, 180], [-80, 85]], colors=BAND)]]]]),
        dict(key="balance", tab="Balance", title="Snow gained minus ice lost", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Mean balance (m)", "No year of gain since 1987: reference glaciers, mean of the regions (metres of water a year)", colors=["Sign_band", SIGN], series="Sign_band", filter=["Part", ["World year"]], years=[1969, 2026], **L)]]],
            [1, [[1, ch("lineChart", "Year_no", "Running total (m)", "Added up since 1970, mean of the regions (metres of water)", filter=["Part", ["Running total"]], years=[1970, 2025], **L)],
                 [1.3, ch("lineChart", "Year_no", "Running total (m)", "Added up since 1990 by region (metres of water)", series="Line", filter=["Part", ["Running total by region"]], colors=["Line", {r: REG[r] for r in rl}], years=[1990, 2025], **L)]]]]),
        dict(key="regions", tab="Regions", rows=[
            [1, [[1, heat("Region", "Year_text", "Balance (m)", "Reference glaciers: mean balance by region and year, 2000 to 2025 (metres of water; red = more loss, empty = not measured)", [12, 26], filter=["Part", ["Reference"]], also=["Year_text", yy], first=150, size=8)]]],
            [1.3, [[1.1, heat("Region", "Period", "Thickness a year (m)", "All glaciers from space: change of thickness, metres a year", [19, 4], filter=["Period", PER], first=150, size=8)],
                 [1, ch("clusteredBarChart", "Region", "Ice lost 2000 to 2019 (km³)", "The fourteen regions that lost the most ice, 2000 to 2019 (km³)", filter=["Region", sreg], colors=["Region", REG], units=1)]]]]),
        dict(key="fronts", tab="Fronts", title="Where the ice ends", rows=[
            [1, [[1.2, ch("hundredPercentStackedColumnChart", "Decade", "Front measurements", "Direction of the front by decade: most advances in the 1970s and 1980s", series="Move", filter=["Decade", dec], colors=["Move", MOVE], sort=["c", "Decade", "Ascending"], **L)],
                 [1, ch("lineChart", "Year_no", "Front since 1900 (km)", "Six well-measured glaciers: movement of the front since 1900 (km)", series="Line", filter=["Part", ["Front path"]], colors=["Line", LINE], years=[1900, 2025], **L)]]],
            [1, [[1.2, heat("Region", "Decade", "Share advancing", "Share of front measurements with an advance, regions with 10 or more in every decade", [len(fregs), len(late)], filter=["Region", fregs], also=["Decade", late], first=140, size=9)],
                 [1, ch("clusteredBarChart", "Glacier", "Retreat (km)", "The longest retreats in the database since 1850 (km)", filter=["Glacier", far], also=["Part", ["Front total"]], colors=["Glacier", {g: REG[r] for g, r in zip(ft.Glacier, ft.Region) if g in far}])]]]]),
        dict(key="glaciers", tab="Glaciers", title="The glaciers behind the numbers", rows=[
            [1, [[1, rank(["Glacier", "Region"], ["Years measured", "First year", "Mean yearly balance (m)"], "Years measured", "The longest series of yearly balance", filter=["Glacier", long_], size=9)],
                 [1.6, [ch("clusteredColumnChart", "Region", ["Winter gain (m)", "Summer loss (m)"], "Winter against summer, reference glaciers with both seasons (metres of water a year)", filter=["Part", ["Reference"]]),
                      dict(kind="bubble", cat="Glacier", m=["Winter gain (m)", "Summer loss (m)", "Years measured"], series="Region", title="Each reference glacier: winter gain across, summer loss up", filter=["Part", ["Reference"]])]]]]]),
    ]


s = lambda c, p, x="": f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{p}"){x})'
ALL20, FIVE = ', KEEPFILTERS({T}[Period] = "2000 to 2019")', ', KEEPFILTERS({T}[Period] <> "2000 to 2019")'
BAL = 'KEEPFILTERS({T}[Part] IN {"Reference", "Other glaciers"})'
P = {"Glaciers": dict(csv="glaciers.csv", pages=pages, title="Glaciers: 6,258 km³ of ice lost in twenty years", style="crevasse", rows="Count rows", dims="Region,Glacier,Country,Period,Decade,Move,Change_band,Sign_band,Line,Year_no,Part",
    about="Three ways of measuring glaciers, from one database. 1. Satellites: the change of thickness of 205,120 glaciers, nearly all outside the two ice sheets, from January 2000 to December 2019 (Hugonnet and others, 2021). Volume is the volume of ice and not its weight. Values of a single glacier are uncertain, so a small glacier shown as thicker may only be noise. On the map each dot is a square of 1.5 by 1 degrees. 2. Stakes and snow pits: the yearly balance is what a glacier gains from snow minus what it loses, in metres of water spread over its surface. The number of measured glaciers changes from year to year, so a plain average of all of them would mislead. The charts of trends use only the 61 reference glaciers of the World Glacier Monitoring Service, which have more than 30 years of measurements. The world value is the mean of the regions, so that the many glaciers of the Alps do not dominate. This set also grows: 35 of the glaciers and 8 regions have a value in 1970, 60 glaciers and 11 regions in 2025. Some regions have only one reference glacier: North Asia, the Tropics and the Southern Andes. The mean says how these glaciers did, not all the ice of the world. Many values of 2025 are preliminary. 3. Fronts: how far the end of a glacier moved. The shares by decade use measurements over three years or less, and one glacier counts once for each measurement. Before 1950 most of them come from Europe. Long retreats add measurements that do not overlap; several of these glaciers end in the sea or in a lake, where the front breaks off fast, and for some a part of the period was not measured.", source="WGMS (2026): Fluctuations of Glaciers (FoG) Database. World Glacier Monitoring Service (WGMS), Zurich, Switzerland. https://doi.org/10.5904/wgms-fog-2026-02-10. Retrieved on 23 December 2026 from https://wgms.ch/data_databaseversions/. Rights: open access under the requirement of correct citation, which corresponds to CC BY 4.0 by the data policy of the WGMS. Satellite data in it: Hugonnet et al. (2021), Nature 592, 726-731. List of reference glaciers: https://wgms.ch/products_ref_glaciers/. Prepared: squares, regions, decades, means and running totals calculated, names of glaciers tidied.",
    m=[f"Glaciers seen from space={s('Glaciers_n', 'Satellite', ALL20)}|#,0", f"Glaciers that got thinner=DIVIDE({s('Thinning_n', 'Satellite', ALL20)}, {s('Glaciers_n', 'Satellite', ALL20)})|0.0%", f"Ice lost 2000 to 2019 (km³)=-{s('Volume_km3', 'Satellite', ALL20)}|#,0",
       'Reference glaciers=CALCULATE(DISTINCTCOUNT({T}[Glacier]), KEEPFILTERS({T}[Part] = "Reference"))|0', f"Balance in 2025 (m)={s('Balance', 'World year', ', {T}[Year_no] = 2025')}|0.00",
       f"Mean balance (m)={s('Balance', 'World year')}|0.00", 'Running total (m)=CALCULATE(SUM({T}[Total]), KEEPFILTERS({T}[Part] IN {"Running total", "Running total by region"}))|0.0', 'Balance (m)=CALCULATE(AVERAGE({T}[Balance]), KEEPFILTERS({T}[Part] = "Reference"))|0.0',
       f"Thickness a year (m)=DIVIDE({s('Volume_km3', 'Satellite', FIVE)} * 1000, {s('Area_km2', 'Satellite', FIVE)} * 5)|0.00", f"Front measurements={s('Fronts_n', 'Front')}|#,0",
       f"Share advancing=IF({s('Fronts_n', 'Front')} >= 10, DIVIDE({s('Fronts_n', 'Front', ', KEEPFILTERS({T}[Move] = ' + chr(34) + 'Advance' + chr(34) + ')')} + 0, {s('Fronts_n', 'Front')}))|0%", f"Front since 1900 (km)=DIVIDE({s('Metres', 'Front path')}, 1000)|0.0", f"Retreat (km)=DIVIDE(-{s('Metres', 'Front total')}, 1000)|0.0",
       f"Years measured=CALCULATE(COUNT({{T}}[Balance]), {BAL})|0", f"First year=CALCULATE(MIN({{T}}[Year_no]), {BAL})|0", f"Mean yearly balance (m)=CALCULATE(AVERAGE({{T}}[Balance]), {BAL})|0.00", 'Winter gain (m)=CALCULATE(AVERAGE({T}[Winter]), KEEPFILTERS({T}[Part] = "Reference"))|0.0',
       'Summer loss (m)=-CALCULATE(AVERAGE({T}[Summer]), KEEPFILTERS({T}[Part] = "Reference"))|0.0', "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
