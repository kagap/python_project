"""Round 23: hail in the USA as a page of a comic book."""
import pandas as pd
from pages1 import ch
from pages2 import heat

BAND = {"1 None": "#FFFFFF", "2 One to 9": "#FFD60A", "3 Ten to 29": "#F47B20", "4 Thirty or more": "#E3242B"}
GROUP = {"1 Under 1 inch": "#3DB7E4", "2 From 1 to 2 inches": "#FFD60A", "3 Of 2 inches or more": "#E3242B"}
SIZE = dict(zip("0.75 in Penny,0.88 in Nickel,1.00 in Quarter,1.25 in Half dollar,1.50 in Ping pong ball,1.75 in Golf ball,2.00 in Hen egg,2.50 in Tennis ball,2.75 in Baseball,3.00 in Large apple,4.00 in Softball,4.50 in Grapefruit".split(","), ("#0B72B9",) * 3 + ("#3DB7E4",) * 2 + ("#0B72B9",) + ("#E3242B",) * 6))
HOUR = {f"{h:02d} h": "#E3242B" if 15 <= h <= 19 else "#F47B20" if 12 <= h <= 21 else "#0B72B9" for h in range(24)}
REP = ["Part", ["Reports"]]
INK = "#111111"


def pages(clean):
    d = pd.read_csv(clean / "hail.csv", usecols=["State_in_order", "State"], keep_default_na=False)
    steps = sorted(x for x in d.State_in_order.unique() if x != "(all)")
    big = ["Texas", "Kansas", "Oklahoma", "Nebraska", "South Dakota", "Colorado", "Missouri", "Iowa"]
    text = lambda t, **k: dict(kind="text", text=t, **k)
    return [
        dict(key="overview", tab="1 Map", title="Hail!", free=[
            [30, 142, 846, 552, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="", ranges=[[-125, -66], [24, 50]], colors=BAND, axes=False, legend=False, filter=["Part", ["Squares"]])],
            [958, 462, 264, 62, dict(kind="kpi", m="Hail reports", size=40, color="#E3242B", font="Impact", align="center", label=False)],
            [968, 524, 244, 48, text("reports of hail, 1955 to 2025", size=14, bold=True, align="center")]]),
        dict(key="sizes", tab="2 Sizes", title="Coins, eggs, baseballs", free=[
            [44, 262, 1192, 262, dict(ch("clusteredColumnChart", "Size_class", "Reports by size", "", filter=["Size_class", list(SIZE)], colors=["Size_class", SIZE], units=1), axes=False)],
            [632, 48, 180, 76, dict(kind="kpi", m="Share of four sizes", size=56, color="#E3242B", font="Impact", align="center", label=False)],
            [622, 118, 200, 38, text("of reports use 4 sizes", size=13, bold=True, align="center")],
            [954, 98, 302, 84, text("People do not measure ice. They say penny, nickel, quarter or golf ball.", size=15, bold=True)]]),
        dict(key="hours", tab="3 Hours", title="5 pm", free=[
            [300, 150, 950, 350, dict(ch("clusteredColumnChart", "Hour_text", "Hail reports", "", filter=REP, colors=["Hour_text", HOUR], units=1, sort=["c", "Hour_text", "Ascending"]))],
            [82, 576, 386, 104, text("More than half of all reports\ncome between 3 pm and 8 pm,\nCentral Standard Time.", size=16, bold=True, align="center")],
            [590, 538, 662, 162, dict(ch("clusteredColumnChart", "Month_name", "Hail reports", "Reports by month: May and June bring 45%", filter=REP, units=1, sort=["c", "Month_name", "Ascending"]))]]),
        dict(key="states", tab="4 States", title="The hail marches north", free=[
            [28, 100, 836, 596, dict(heat("State_in_order", "Month_name", "Share of the reports of the state", "Share of the reports of each state by month, 24 states with most reports", [24, 12], filter=["State_in_order", steps], size=9, first=130), title_size=12)],
            [956, 132, 280, 140, text("April in Alabama,\nMay in Texas,\nJune in Nebraska,\nJuly in North Dakota.", size=17, bold=True, align="center")],
            [916, 480, 342, 220, dict(ch("clusteredBarChart", "State", "Reports of 2 inches or more", "Stones of 2 inches or more", filter=["State", big], units=1), title_size=13)]]),
        dict(key="years", tab="5 Years", title="More hail, or more eyes?", free=[
            [26, 212, 806, 484, dict(ch("columnChart", "Year_no", "Hail reports", "Reports by year and size of the stone", series="Size_group", filter=REP, colors=["Size_group", GROUP], years=[1954, 2026], labels=False), title_size=14)],
            [966, 164, 240, 84, dict(kind="kpi", m="Big stones in 2023", size=62, color="#E3242B", font="Impact", align="center", label=False)],
            [986, 250, 200, 66, text("reports of 2 inches or\nmore in 2023: a record", size=14, bold=True, align="center")],
            [906, 420, 350, 200, text("344 reports in 1955,\n17,760 in 2008.\n\nToday many more people look, call and send photos. The count of reports is not the count of storms.", size=17, bold=True, ink="#FFFFFF")]]),
    ]


R = lambda extra="": f'CALCULATE(SUM({{T}}[Reports_n]), KEEPFILTERS({{T}}[Part] = "Reports"){extra})'
BIG = ', KEEPFILTERS({T}[Size_group] = "3 Of 2 inches or more")'
P = {"HailUSA": dict(csv="hail.csv", pages=pages, title="Hail over America, 1955 to 2025", style="comic_strip", rows="Data rows", dims="State,Month_name,Hour_text,Size_group,Size_class,Year_no,Part",
    about="Every hail report in the severe weather database of the Storm Prediction Center, part of the National Weather Service of the USA, from 1955 to 2025: 414,347 reports. A report is one place where somebody told the weather service about hail, so one storm can give many reports, and hail that fell where nobody lives is often missing. That is why the yearly number grew from 344 in 1955 to 17,760 in 2008: the count follows people, phones and spotters as well as the weather. It must not be read as a trend in the climate. The limit for a severe hail report rose from 0.75 inch to 1 inch in 2010, so stones under 1 inch are 46% of the reports before that year and 23% after it; some smaller stones are still in the data. The size is the widest stone in the report, in inches (1 inch is 2.54 cm). It is mostly an estimate made by comparing the stone with a coin or a ball: 83% of all reports have exactly the size of a penny (0.75), a nickel (0.88), a quarter (1.00) or a golf ball (1.75). A stone between two sizes is counted with the smaller one. Seven reports before 1973 give 8 inches or more that nobody can check, among them 9.99 inches in Indiana in 1961 and 9 inches in Arkansas in 1972; the 8 inches in South Dakota on 23 July 2010 are the largest value since then. All hours are Central Standard Time, also in other time zones and in summer, so on the east coast the clock on the wall showed one or two hours more. The map has a dot for every square of 0.6 degrees with a report in the 48 connected states; the colour counts the reports of 2 inches or more. 827 rows that look like copies of another row were kept.",
    source="Severe Weather Database, hail reports 1955 to 2025, NOAA Storm Prediction Center, https://www.spc.noaa.gov/wcm/, retrieved on 24 December 2026; public domain according to the National Weather Service disclaimer (https://www.weather.gov/disclaimer). Names of the sizes: https://www.weather.gov/boi/hailsize. Prepared: 25 files joined, reports added up by state, year, month, hour and size, names of the states written out. This report is not an official product of the National Weather Service.",
    m=[f"Hail reports={R()}|#,0", f"Reports by size={R()}|#,0", f"Reports of 2 inches or more={R(BIG)}|#,0", f"Share of four sizes=DIVIDE({R(', KEEPFILTERS({T}[Reported_as] <> ' + chr(34) + 'Another size' + chr(34) + ')')}, {R()})|0%",
       f"Share of the reports of the state=DIVIDE({R()}, CALCULATE(SUM({{T}}[Reports_n]), KEEPFILTERS({{T}}[Part] = \"Reports\"), REMOVEFILTERS({{T}}[Month_name])))|0%", f"Big stones in 2023={R(BIG + ', KEEPFILTERS({T}[Year_no] = 2023)')}|#,0", "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
