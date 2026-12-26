"""Round 22: speed and red light cameras in Chicago."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

SPEED, RED = "Speed camera", "Red light camera"
KIND = {RED: "#FF4B4B", SPEED: "#36C5F0"}
BAND = {"1 Under 5 a day": "#9BE7FF", "2 5 to 19": "#36C5F0", "3 20 to 49": "#3DDC84", "4 50 to 99": "#FFC72C", "5 100 or more": "#FF4B4B"}
RULE = {"1 Before 1 March 2021": "#36C5F0", "2 Since 1 March 2021": "#FF8A3D"}
GROUP = {"1 Top 10% of the cameras": "#FF4B4B", "2 Next 15%": "#FF8A3D", "3 Next 25%": "#FFC72C", "4 The other half": "#36C5F0"}
START = {"Started in 2023": "#FFC72C", "Started in 2025": "#FF7AC6"}
WD = dict(zip("1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(","), ("#36C5F0", "#3DDC84", "#9BE7FF", "#B388FF", "#FFC72C", "#FF4B4B", "#FF8A3D")))
L = dict(labels=False)
CITY = [[-87.86, -87.51], [41.64, 42.03]]


def pages(clean):
    d = pd.read_csv(clean / "cameras.csv", low_memory=False, keep_default_na=False)
    m = d[(d.Part == "Camera month") & (d.Kind == SPEED)]
    top = list(m.assign(v=m.Violations_n.astype(float)).groupby("Area").v.sum().nlargest(10).index)
    days = sorted(x for x in d.Day_label.unique() if x != "(all)")
    dots = lambda k, t: dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Band", title=t, ranges=CITY, colors=BAND, filter=["Kind", [k]], also=["Band", list(BAND)])
    sp, rd, span = ["Kind", [SPEED]], ["Kind", [RED]], ["Span", ["2022 to 2025"]]
    return [
        dict(key="overview", tab="Map", kpi=["Speed violations", "Red light violations", "Speed cameras", "Red light cameras", "Most by one camera in a day"], prec=[], rows=[
            [1, [[1.1, dots(SPEED, "Speed cameras near schools and parks: average violations a day since March 2021")],
                 [1.2, [ch("columnChart", "Year_no", "Violations", "Violations by year (2014 from July, 2026 not complete)", series="Kind", colors=["Kind", KIND], years=[2013, 2027], **L),
                         ch("clusteredBarChart", "Area", "Violations by camera", "Speed violations: the ten areas with the most", filter=sp, also=["Area", top], colors=["Area", {a: "#36C5F0" for a in top}], units=1)]]]]]),
        dict(key="rule", tab="The 6 mph rule", title="The 6 mph rule: tickets from 6 miles an hour over the limit, not 10", rows=[
            [1, [[1, ch("columnChart", "Day_label", "Violations", "Overnight, 1,451 speed violations a day became 12,036: 15 February to 14 March 2021", series="Rule", filter=sp, also=["Day_label", days], colors=["Rule", RULE], sort=["c", "Day_label", "Ascending"], **L)]]],
            [1.15, [[1.5, heat("Year_no", "Month_name", "Violations per camera a day", "Speed violations per camera and day", [13, 12], filter=sp, also=["Part", ["Camera month"]], size=9, first=60)],
                    [1, ch("lineChart", "Year_no", "Violations per camera a day", "Violations per camera and day: down since 2021, but not to the old level", series="Kind", filter=["Part", ["Camera month"]], colors=["Kind", KIND], years=[2014, 2026], **L)]]]]),
        dict(key="cameras", tab="Cameras", rows=[
            [1, [[1.25, rank(["Camera", "Area"], ["Violations by camera", "Violations per camera a day"], "Violations by camera", "Speed cameras with the most violations", filter=sp, size=9)],
                 [1.25, rank(["Camera", "Area"], ["Violations by camera", "Violations per camera a day"], "Violations by camera", "Red light cameras with the most violations", filter=rd, size=9)],
                 [1, [dots(RED, "Red light cameras: violations a day since March 2021"), ch("hundredPercentStackedBarChart", "Kind", "Violations by camera", "A tenth of the speed cameras saw 43% of the violations", series="Camera_group", filter=["Part", ["Camera month"]], colors=["Camera_group", GROUP])]]]]]),
        dict(key="fresh", tab="New cameras", title="New cameras: the first months bring the most", rows=[
            [1.1, [[1, ch("lineChart", "Months_on", "Violations per camera a day", "Speed violations per camera and day, by months since the camera started", series="Started", filter=["Started", list(START)], colors=["Started", START], years=[1, 42], sort=["c", "Months_on", "Ascending"], **L)]]],
            [1, [[1.2, rank(["Day_text", "Camera"], ["Violations on the day"], "Violations on the day", "The 100 busiest days of one speed camera", filter=["Part", ["Record day"]], size=10)],
                 [1, ch("columnChart", "Year_no", "Cameras by first year", "Speed cameras by the year of their first data", series="Kind", colors=["Kind", KIND], filter=sp, years=[2013, 2027], units=1)]]]]),
        dict(key="calendar", tab="Calendar", title="Calendar: average days, 2022 to 2025", rows=[
            [1, [[1, heat("Weekday", "Month_name", "Violations a day", "Red light violations on an average day", [7, 12], filter=rd, also=span, size=9, first=90)], [1, heat("Weekday", "Month_name", "Violations a day", "Speed violations on an average day", [7, 12], filter=sp, also=span, size=9, first=90)]]],
            [1, [[1, ch("clusteredColumnChart", "Weekday", "Violations a day", "Red lights: Saturday is the worst day", filter=rd, also=span, colors=["Weekday", WD], units=1, sort=["c", "Weekday", "Ascending"])],
                 [1, ch("clusteredColumnChart", "Weekday", "Violations a day", "Speeding: fewer cameras report at weekends", filter=sp, also=span, colors=["Weekday", WD], units=1, sort=["c", "Weekday", "Ascending"])]]]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


K = lambda k: f', KEEPFILTERS({{T}}[Kind] = "{k}")'
N = lambda k="": f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Part] = "Camera"){k})'
P = {"SpeedCamerasChicago": dict(csv="cameras.csv", pages=pages, title="Chicago on camera: 29 million violations since 2014", style="flashbulb", rows="Sum rows", dims="Kind,Camera,Area,Year_no,Month_name,Weekday,Rule,Camera_group,Started,Part",
    about="Violations recorded by the speed cameras and the red light cameras of Chicago: 21,650,574 for speed from 1 July 2014 to 28 October 2026, and 7,305,274 for red lights from 1 July 2014 to 10 December 2026. The newest days are not complete: after 22 October 2026 only some speed cameras have data. A violation is not always a ticket: the city lists all violations that were checked, also when no ticket was sent. It is not the number of cars or drivers, and nothing is known about how fast they were or how much traffic passed. From 1 March 2021 the city fined drivers from 6 miles an hour over the limit in the safety zones. The number of violations jumped on that day, so years before and after cannot be compared. Speed cameras stand near schools and parks. Those at schools work only on school days from 7:00 to 19:00, so fewer cameras report at weekends, in holidays and in 2020. Violations per camera and day divide by the days on which a camera has a row in the data. New cameras are speed cameras with first data in 2023 or 2025; their first month is left out, and only 10 to 18 cameras (2023) or 24 to 49 cameras (2025) stand behind each point. The line of 2025 rises again because the first cameras of that year reached their second summer, and speeding is highest in summer. Fewer violations at a camera do not prove that drivers slow down elsewhere. The first year of a camera is the first year in this data, and older cameras show 2014. 295 violations have no camera number and are missing in the pages by camera. The colour of a dot on the maps is the average since March 2021; 66 cameras without data since then and 6 without a position are not on the maps.",
    source="Speed Camera Violations, https://data.cityofchicago.org/d/hhkd-xvj4, Red Light Camera Violations, https://data.cityofchicago.org/d/spqx-js37, and the boundaries of the community areas, https://data.cityofchicago.org/d/igwz-8jzy, City of Chicago; the rule of 2021 from the page of the city on the Children's Safety Zone Program. Retrieved on 24 December 2026. Licence: see terms of use, https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html, which allow applications with this notice: This site provides applications using data that has been modified for use from its original source, www.cityofchicago.org, the official website of the City of Chicago. The City of Chicago makes no claims as to the content, accuracy, timeliness, or completeness of any of the data provided at this site. The data provided at this site is subject to change at any time. It is understood that the data provided at this site is being used at one's own risk. Prepared: 1,696,051 daily rows added up on the server by day, camera and month; community areas found from the positions.",
    m=[f"Violations={s('Violations_n', 'Day')}|#,0", f"Speed violations={s('Violations_n', 'Day', K(SPEED))}|#,0", f"Red light violations={s('Violations_n', 'Day', K(RED))}|#,0", f"Speed cameras={N(K(SPEED))}|0", f"Red light cameras={N(K(RED))}|0",
       'Most by one camera in a day=CALCULATE(MAX({T}[Violations_n]), KEEPFILTERS({T}[Part] = "Record day"))|#,0', f"Violations by camera={s('Violations_n', 'Camera month')}|#,0", f"Violations per camera a day=DIVIDE({s('Violations_n', 'Camera month')}, {s('Camera_days', 'Camera month')})|0.0",
       f"Violations a day=DIVIDE({s('Violations_n', 'Day')}, CALCULATE(DISTINCTCOUNT({{T}}[Date]), KEEPFILTERS({{T}}[Part] = \"Day\")))|#,0", f"Violations on the day={s('Violations_n', 'Record day')}|#,0", f"Cameras by first year={N()}|0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
