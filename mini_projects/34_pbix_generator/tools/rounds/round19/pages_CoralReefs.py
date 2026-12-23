"""Round 19: heat stress at 214 coral reef regions."""
from pages1 import ch
from pages2 import LATLON, heat, rank, wmap

L = dict(labels=False)
LV = {"0 No stress": "#8FDDF0", "1 Watch": "#FFE45C", "2 Warning": "#FFB02E", "3 Alert level 1": "#FF6B4A", "4 Alert level 2": "#D92B4B", "5 Alert level 3": "#C04BC9", "6 Alert level 4": "#7A3FC4", "7 Alert level 5": "#2E2A8C"}
AR = {"Caribbean and Atlantic": "#0091B3", "East and Southeast Asia": "#2FA866", "Pacific islands": "#8A5BD6", "Indian Ocean": "#F2A900", "Australia": "#FF6B6B", "Red Sea and Gulf": "#F25FA6", "East Pacific": "#3F6FD9"}
MC = ["#0091B3", "#1FA8C9", "#2FA866", "#7DBB3C", "#F2A900", "#FF8C32", "#FF6B6B", "#F25FA6", "#D94FC0", "#8A5BD6", "#5F6BDD", "#3F6FD9"]


def pages(clean):
    mon = {f"{i + 1:02d} {m}": c for i, (m, c) in enumerate(zip(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], MC))}
    high = {k: v for k, v in LV.items() if k[0] in "34567"}
    return [
        dict(key="overview", tab="Map", kpi=["Reef regions", "Highest heat stress", "Region-years at alert level", "Regions at alert in 2024", "Regions with a record since 2023"], prec=["Highest heat stress"], rows=[
            [1, [[2.4, dict(wmap("The worst alert level each region has reached since 1986", "Record_level", high, ranges=[[-180, 180], [-40, 40]]), cell="Station")], [1, ch("clusteredBarChart", "Area", "Reef regions", "Reef regions by part of the world", units=1, colors=["Area", AR])]]]]),
        dict(key="years", tab="Years", rows=[
            [1.15, [[1, ch("columnChart", "Year", "Region-years", "The regions by the worst level of each year: 2024 has no equal", series="Year_level", colors=["Year_level", LV], years=[1986, 2026], **L)]]],
            [1, [[1, ch("lineChart", "Year", "Average yearly peak", "Average peak of the heat stress (degree heating weeks)", years=[1986, 2026], **L)], [1, ch("lineChart", "Year", "Warmer than usual (°C)", "Water warmer than the long-term usual (°C)", years=[1986, 2026], **L)]]]]),
        dict(key="areas", tab="Oceans", rows=[
            [1.1, [[1, heat("Area", "Period", "Share of years at alert level", "Share of the yearly records at alert level 1 or higher", [6, 9], first=170, size=11)]]],
            [1, [[1, ch("clusteredBarChart", "Area", "Average yearly peak", "Average yearly peak since 1986 (degree heating weeks)", colors=["Area", AR])], [1, ch("lineChart", "Year", "Average yearly peak", "Three seas and their peaks (degree heating weeks)", series="Area", filter=["Area", ["Caribbean and Atlantic", "Red Sea and Gulf", "Australia"]], colors=["Area", AR], years=[1986, 2026], **L)]]]]),
        dict(key="records", tab="Records", rows=[
            [1, [[1.2, rank(["Station", "Area"], ["Heat stress peak", "Years at alert level", "Record in"], "Heat stress peak", "The strongest heat stress of each region")], [1, [ch("clusteredColumnChart", "Record_year", "Regions with the record", "The year of the record: 2024 leads by far", units=1), ch("clusteredBarChart", "Record_level", "Reef regions", "Regions by their worst level so far", units=1, sort=["c", "Record_level", "Ascending"], colors=["Record_level", LV])]]]]]),
        dict(key="seasons", tab="Seasons", rows=[
            [1, [[1.5, heat("Month_name", "Area", "Share of days at alert level", "When the heat is dangerous: share of days at alert level 1 or higher", [11, 7], first=70, size=10)], [1, [ch("clusteredColumnChart", "Month_name", "Share of days at alert level", "Share of days at alert level by month", colors=["Month_name", mon]), ch("clusteredBarChart", "Area", "Average water (°C)", "Average temperature of the water (°C)", colors=["Area", AR])]]]]]),
    ]


P = {
    "CoralReefs": dict(csv="coral.csv", pages=pages, title="Coral reefs in hot water, 1986 to 2026", style="lagoon", rows="Month rows", dims="Area,Station,Year_level,Month_name,Period,Month_level,Record_level,Record_year", date="Date",
        about="Heat stress at 214 coral reef regions, measured from satellites. It says when the water was hot enough to put corals at risk, not whether they bleached or died: that needs divers, and it also depends on the species, the light and the past of the reef. The measure is the degree heating week: one degree Celsius above the usual warmest month for one week makes 1, summed over twelve weeks. From 4 the source gives alert level 1, from 8 level 2, from 12 level 3, from 16 level 4 and from 20 level 5, while the heat lasts. The value of a region is taken near its hottest pixels (the 90th percentile of the stress), so it speaks for the hotter part of a region and not for the average. The year is the calendar year, so a southern summer can count in two years; 2026 ends on 21 December. 1985 is left out because the measure starts in March of that year. The regions differ much in size, and the parts of the world are my own grouping by position. The dot on the map is the middle of the region.",
        source="NOAA Coral Reef Watch, daily 5 km satellite Regional Virtual Station time series data (https://coralreefwatch.noaa.gov/product/vs/data.php), College Park, Maryland, USA, updated daily, accessed on 23 December 2026; public domain, credit to NOAA Coral Reef Watch. Method: Skirving et al. 2020, Remote Sensing 12, 3856. Prepared: daily values joined into months, the peak and the level of each year, parts of the world added.",
        m=["Reef regions=DISTINCTCOUNT({T}[Station])|#,0", "Highest heat stress=MAX({T}[Dhw])|0.0", "Region-years at alert level=SUM({T}[Year_alert])|#,0", "Regions at alert in 2024=CALCULATE(SUM({T}[Year_alert]), {T}[Year_text] = 2024)|0", "Regions with a record since 2023=CALCULATE(SUM({T}[Record_row]), {T}[Record_year] >= 2023)|0"] + LATLON
          + ["Region-years=SUM({T}[Year_row])|#,0", "Average yearly peak=AVERAGE({T}[Year_peak])|0.0", "Warmer than usual (°C)=DIVIDE(SUMX({T}, {T}[Warmer] * {T}[Days_count]), SUM({T}[Days_count]))|0.00", "Share of years at alert level=DIVIDE(SUM({T}[Year_alert]), SUM({T}[Year_row]))|0%", "Heat stress peak=MAX({T}[Dhw])|0.0",
             "Years at alert level=SUM({T}[Year_alert])|0", "Record in=MAX({T}[Record_year])|0", "Regions with the record=SUM({T}[Record_row])|0", "Share of days at alert level=DIVIDE(SUM({T}[Alert_days]), SUM({T}[Days_count]))|0.0%", "Average water (°C)=DIVIDE(SUMX({T}, {T}[Sst] * {T}[Days_count]), SUM({T}[Days_count]))|0.0"]),
}
