"""Round 23: the highest floods of American rivers."""
import pandas as pd
from pages1 import ch

ERA = {"1 Before 1930": "#5A3218", "2 1930 to 1959": "#C27A3A", "3 1960 to 1989": "#58A6BC", "4 Since 1990": "#0F4F70"}
WHITE, PALE = "#FFFFFF", "#E3F1F5"
LEES = "Colorado River at Lees Ferry, AZ"
TWO = ["Red River of the North at Grand Forks, ND", "Minnesota River at Mankato, MN", "Mississippi River at Vicksburg, MS", "Willamette River at Salem, OR", "Columbia River at The Dalles, OR", LEES, "Arkansas River at Syracuse, KS", "Arkansas River at Garden City, KS"]


def text(t, size=14, **k):
    return dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "RiverFloodsUSA.csv", keep_default_na=False)
    r = d[d.Record == "Yes"]
    month = list(r[r.Flood_month != "Not known"].Flood_month.value_counts().index[:8])
    wild = list(r.assign(t=r.Times_median.astype(float)).nlargest(10, "t").Gauge)
    basins = sorted(b for b in d.Basin.unique() if b != "Tennessee")
    yes = ["Record", ["Yes"]]
    return [
        dict(key="record", tab="Record", title="The record", free=[
            [440, 20, 820, 540, dict(kind="map", cell="Gauge", m=["Longitude", "Latitude"], series="Record_era", colors=ERA, ranges=[[-125.5, -66], [24.5, 50]], filter=yes, title="", axes=False)],
            [186, 260, 250, 120, text("Each dot is a gauge that has\nmeasured a river for decades.\nIts colour tells when the river\nran highest.", 12)],
            [905, 572, 350, 70, text("cubic feet of water a second: the Mississippi\nat Vicksburg, 17 May 2011, the largest\npeak in the data", 12, bold=True)]]),
        dict(key="march", tab="March 1913", title="March 1913", free=[
            [590, 40, 670, 520, ch("clusteredColumnChart", "Flood_month", "Gauges with their record", "", filter=["Flood_month", month], also=yes, units=1, sort=["m", "Gauges with their record", "Descending"], colors=["Flood_month", {m: "#7A4526" if m == "March 1913" else "#C27A3A" for m in month}], muted=WHITE)],
            [186, 150, 390, 60, text("Months in which the most gauges\nreached the highest flow they ever had", 13)],
            [186, 626, 1040, 60, text("24 of the 28 gauges stand in the basin of the Ohio: on the Wabash, the Great Miami, the Muskingum, the Scioto.\nMore than a century later nothing measured there has been higher.", 14, ink=WHITE)]]),
        dict(key="season", tab="Season", title="The season", free=[
            [570, 40, 680, 560, dict(kind="heat", cat="Basin", series="Month_name", m="Share of the yearly peaks", title="Share of the yearly peaks by basin and month", filter=["Basin", basins], also=["Month_name", sorted(m for m in d.Month_name.unique() if m != "Not known")], n=[17, 12], first=150, size=9)],
            [186, 130, 360, 60, text("Snow, rain and hurricanes keep\ntheir own calendars.", 14)],
            [186, 500, 340, 180, text("May has 17% of all yearly peaks,\njust ahead of June.\n\nIn the Upper Colorado, May and June\nhave 79%: melting snow.\nCalifornia floods in winter.", 14, ink=WHITE)]]),
        dict(key="wild", tab="Wild", title="Wild rivers", free=[
            [180, 330, 1070, 370, ch("clusteredBarChart", "Gauge", "Record against the usual peak", "The record flood as a multiple of the usual yearly peak (the median)", filter=["Gauge", wild], also=yes, colors=["Gauge", {g: "#F3C891" if i == 0 else "#BFE0E8" for i, g in enumerate(wild)}], ink=WHITE, muted=WHITE, units=1, title_size=13)],
            [186, 146, 560, 80, text("On 31 May 1935 the South Fork Republican River in Nebraska carried\n416 times the water of its usual yearly peak.", 13)]]),
        dict(key="dams", tab="Dams", title="Dams", free=[
            [180, 262, 630, 440, ch("clusteredColumnChart", "Year_no", "Highest flow", "Colorado River at Lees Ferry: highest flow of the year, cubic feet a second", series="Dam_code", filter=["Gauge", [LEES]], colors=["Dam_code", {"Not marked": "#F3C891", "Regulated": "#BFE0E8"}], years=[1920, 2027], labels=False, ink=WHITE, muted=WHITE, title_size=12)],
            [830, 262, 430, 440, ch("clusteredBarChart", "Gauge", "Change of the usual peak", "Usual peak since 1990 against before 1950", filter=["Gauge", TWO], colors=["Gauge", {g: "#F3C891" for g in TWO}], ink=WHITE, muted=WHITE, title_size=12)],
            [600, 164, 640, 80, text("The usual yearly peak at Lees Ferry since the dam upstream began to hold the water\nback in 1963, against the years before. Not every river shrank: the Red River of the\nNorth at Grand Forks now peaks more than twice as high.", 12, ink=WHITE)]]),
    ]


R = 'KEEPFILTERS({T}[Record] = "Yes")'
MED = lambda c: f"CALCULATE(MEDIAN({{T}}[Flow]), KEEPFILTERS({{T}}[Year_no] {c}))"
P = {"RiverFloodsUSA": dict(csv="RiverFloodsUSA.csv", pages=pages, title="High water: the worst floods of American rivers", style="water_level", rows="Yearly peaks", dims="Gauge,Basin,Record_era,Dam_code,Year_no,Month_name,Flood_month,Record",
    about="The highest flow of each year at 624 river gauges in the United States: 63,252 yearly peaks. A gauge is included when it drains at least 2,000 square miles, has 80 or more yearly peaks in the catalogue and at least one since 2023. Several gauges can stand on the same river, so one flood can set many records. Flow is in cubic feet a second; one cubic foot is 28 litres. The record of a gauge is its highest flow in the data; if two years are equal, the first counts. The usual yearly peak is the median of all yearly peaks of the gauge. The years start at different times: a few floods before the gauges were estimated from old marks and reports, the oldest from 1683, and most series start between 1890 and 1945. A record is therefore the highest known flow and not the highest ever. The Survey uses water years, which run from October to September, so a calendar year can hold two peaks or none. 1,362 peaks without a flow were left out. For some peaks the month is not known. Regulated means that the Survey marks the peak as affected by dams or diversions; peaks without this mark can still be affected. The newest values are provisional. The report measures water and not damage, and it says nothing about the cause of a change.",
    source="Peak Streamflow for the Nation, U.S. Geological Survey, National Water Information System, https://nwis.waterdata.usgs.gov/usa/nwis/peak, retrieved on 24 December 2026. The Survey states that data it produces are in the U.S. public domain and asks for credit. Prepared: gauges chosen from the catalogue of sites, names of gauges written out, basins named after the two-digit hydrologic regions, medians and records calculated.",
    m=["Gauges=DISTINCTCOUNT({T}[Gauge])|#,0", f"Gauges with their record=CALCULATE(COUNTROWS({{T}}), {R})|0", "Share of the yearly peaks=DIVIDE(COUNTROWS({T}), CALCULATE(COUNTROWS({T}), REMOVEFILTERS({T}[Month_name])))|0%",
       f"Record against the usual peak=CALCULATE(MAX({{T}}[Times_median]), {R})|#,0", "Highest flow=MAX({T}[Flow])|#,0", "Usual yearly peak=MEDIAN({T}[Flow])|#,0",
       f"Change of the usual peak=DIVIDE({MED('>= 1990')}, {MED('< 1950')}) - 1|+0%;-0%;0%", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
