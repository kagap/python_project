"""Round 22: the potholes of Chicago."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

BAND = {"1 Up to 100": "#8ECDF0", "2 101 to 500": "#1E88C9", "3 501 to 1,500": "#2E9E5B", "4 1,501 to 3,000": "#F5A800", "5 Over 3,000": "#D7263D"}
SEASON = {"Winter": "#1E88C9", "Spring": "#2E9E5B", "Summer": "#F5A800", "Autumn": "#D9480F"}
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#1E88C9", "#1E88C9", "#2E9E5B", "#2E9E5B", "#2E9E5B", "#F5A800", "#F5A800", "#F5A800", "#D9480F", "#D9480F", "#D9480F", "#1E88C9")))
WAIT = {"1 Within an hour": "#2E9E5B", "2 Within a day": "#8CC63F", "3 1 to 7 days": "#F5C400", "4 7 to 30 days": "#F28C28", "5 30 to 90 days": "#D7263D", "6 Over 90 days": "#7A4FB5"}
SIZE = {"1 One pothole": "#8ECDF0", "2 2 to 5": "#1E88C9", "3 6 to 10": "#2E9E5B", "4 11 to 20": "#F5C400", "5 21 to 50": "#F28C28", "6 Over 50": "#D7263D"}
SER = ["#1E88C9", "#F26A21", "#2E9E5B", "#D7263D", "#7A4FB5", "#E0A100", "#13A8A0", "#E0569B"]
WINTER = {f"Winter {y - 1}/{y % 100}": SER[y - 2019] for y in range(2019, 2027)}
L = dict(labels=False)
FULL = ["Span", ["2020 to 2026"]]


def pages(clean):
    d = pd.read_csv(clean / "potholes.csv", low_memory=False, keep_default_na=False)
    j = d[(d.Part == "Job") & (d.Area != "Not given")]
    j = j.assign(p=j.Potholes_n.astype(float), w=j.Wait_days.astype(float))
    a = j.groupby("Area").agg(p=("p", "sum"), w=("w", "median"))
    k = (a.p / d[d.Part == "Area"].set_index("Area").Sqkm.astype(float)).sort_values()
    slow = a.w.sort_values()
    job, win = ["Part", ["Job"]], ["Winter", list(WINTER)]
    ends = list(k.index[-9:]) + list(k.index[:8])
    return [
        dict(key="overview", tab="Map", kpi=["Potholes patched", "Repair jobs", "Potholes in an average job", "Most in one day", "Median days to repair"], prec=["Potholes in an average job", "Median days to repair"], rows=[
            [1, [[1.1, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Potholes patched in every square of about 600 metres", ranges=[[-87.93, -87.51], [41.64, 42.03]], colors=BAND, filter=["Cell_band", list(BAND)])],
                 [1.2, [ch("columnChart", "Year_no", "Potholes patched", "Potholes by year and season (2019 from late February)", series="Season", filter=job, colors=["Season", SEASON], years=[2018, 2027], **L),
                        ch("clusteredColumnChart", "Month_name", "Potholes patched", "March is the month of the pothole: 2020 to 2026", filter=job, also=FULL, units=1, colors=["Month_name", MONTH], sort=["c", "Month_name", "Ascending"])]]]]]),
        dict(key="winters", tab="Winters", title="After the frost", rows=[
            [1, [[1.2, dict(kind="bubble", cat="Winter", m=["Freeze and thaw days", "Potholes January to June"], series="Winter", title="Days with frost and thaw in a winter, and the potholes patched from January to June", filter=win, ranges=[[35, 85], [100000, 380000]])],
                 [1, ch("clusteredColumnChart", "Winter", "Freeze and thaw days", "Days that went below and above zero", filter=win, colors=["Winter", WINTER], sort=["c", "Winter", "Ascending"])]]],
            [1.1, [[1.5, heat("Year_no", "Month_name", "Potholes patched", "Potholes patched by month", [8, 12], filter=job, size=9, first=60)], [1, ch("clusteredColumnChart", "Month_name", "Freeze and thaw days in a month", "Frost and thaw days in an average month", filter=["Part", ["Weather month"]], colors=["Month_name", MONTH], sort=["c", "Month_name", "Ascending"])]]]]),
        dict(key="areas", tab="Areas", rows=[
            [1, [[1, ch("clusteredBarChart", "Area", "Potholes per square km", "Potholes per square kilometre: the 9 highest and the 8 lowest of 77 areas", filter=["Area", ends], colors=["Area", {x: "#D7263D" if x in k.index[-9:] else "#1E88C9" for x in ends}], units=1)],
                 [1.3, dict(kind="treemap", cat="Area", m="Potholes patched", title="Potholes patched: the 9 areas with the most", also=["Area", list(a.p.nlargest(9).index)])]]]]),
        dict(key="streets", tab="Streets", rows=[
            [1, [[1.2, rank(["Street"], ["Potholes patched", "Repair jobs", "Potholes in an average job"], "Potholes patched", "Streets with the most potholes, north and south or east and west together", filter=job)],
                 [1, [ch("clusteredColumnChart", "Size_band", "Repair jobs", "Jobs by the number of potholes", filter=job, colors=["Size_band", SIZE], units=1, sort=["c", "Size_band", "Ascending"]), ch("clusteredColumnChart", "Size_band", "Potholes patched", "Potholes by the size of the job", filter=job, colors=["Size_band", SIZE], units=1, sort=["c", "Size_band", "Ascending"])]]]]]),
        dict(key="waiting", tab="Waiting", title="How long a pothole waits", rows=[
            [1, [[1, ch("clusteredBarChart", "Area", "Median days to repair", "Median days from request to repair: the 8 slowest and the 8 fastest areas", filter=["Area", list(slow.index[-8:]) + list(slow.index[:8])], colors=["Area", {**{x: "#7A4FB5" for x in slow.index[-8:]}, **{x: "#2E9E5B" for x in slow.index[:8]}}])],
                 [1.2, [ch("clusteredColumnChart", "Month_name", "Median days to repair", "Median days by the month of the repair: quick in winter, slow in autumn", filter=job, colors=["Month_name", MONTH], sort=["c", "Month_name", "Ascending"]),
                        ch("hundredPercentStackedColumnChart", "Year_no", "Repair jobs", "Share of the jobs by waiting time", series="Wait_band", filter=job, colors=["Wait_band", WAIT], years=[2018, 2027], **L)]]]]]),
    ]


J = 'KEEPFILTERS({T}[Part] = "Job")'
A, N = f"CALCULATE(SUM({{T}}[Potholes_n]), {J})", f"CALCULATE(COUNTROWS({{T}}), {J})"
P = {"PotholesChicago": dict(csv="potholes.csv", pages=pages, title="Chicago patched 2.8 million potholes since 2019", style="asphalt", rows="Table rows", dims="Area,Street,Season,Month_name,Size_band,Wait_band,Year_no,Winter,Part",
    about="ABOUT", source="SOURCE",
    m=[f"Potholes patched={A}|#,0", f"Repair jobs={N}|#,0", f"Potholes in an average job=DIVIDE({A}, {N})|0.0", f"Most in one day=MAXX(CALCULATETABLE(VALUES({{T}}[Date]), {J}), {A})|#,0", f"Median days to repair=CALCULATE(MEDIAN({{T}}[Wait_days]), {J})|0.0",
       f"Potholes per square km=DIVIDE({A}, CALCULATE(SUM({{T}}[Sqkm]), ALLEXCEPT({{T}}, {{T}}[Area])))|#,0", "Freeze and thaw days=SUM({T}[Freeze_days])|0", "Potholes January to June=SUM({T}[Spring_potholes])|#,0", "Freeze and thaw days in a month=SUM({T}[Freeze_avg])|0.0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
P["PotholesChicago"]["about"] = ("Potholes patched by the city of Chicago, from 9 January 2019 to 22 December 2026: 2,824,299 potholes in 247,480 repair jobs. The records really start in late February 2019, so the first weeks of that year are missing. A job is one row of the city: a block on a day, with the number of holes that the crew filled there. "
    "These are repaired holes, not all holes: many repairs can mean bad roads, but also more crews or more calls. Longer streets and larger areas have more potholes; the page Areas also counts per square kilometre. The days to repair run from the request to the end of the job. In 23% of the jobs both are less than an hour apart, most likely because the crew wrote down a hole that it found itself, so the real wait after a call is longer than the median. 613 jobs have no position, and with those outside the outlines 1,280 jobs have no area; they count in the totals. "
    "Streets carry the name without the direction, so North and South Western Avenue are one street. A dot on the map is a square of about 600 metres. A frost and thaw day has a minimum below and a maximum above 0 degrees Celsius at O'Hare airport; a winter runs from August to July. In the eight winters the one with the fewest such days, 2024/25, was followed by the fewest potholes, but eight winters are few, the winter of 2021/22 does not fit well, and this does not prove the cause.")
P["PotholesChicago"]["source"] = ("Potholes Patched, City of Chicago, https://data.cityofchicago.org/d/wqdh-9gek, and the boundaries of the community areas, https://data.cityofchicago.org/d/igwz-8jzy; daily weather of Chicago O'Hare (USW00094846), Daily Summaries, NOAA National Centers for Environmental Information, https://www.ncei.noaa.gov/access/services/data/v1. Retrieved on 24 December 2026. "
    "Licence of the city data: see terms of use, https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html, which allow applications with this notice: This site provides applications using data that has been modified for use from its original source, www.cityofchicago.org, the official website of the City of Chicago. The City of Chicago makes no claims as to the content, accuracy, timeliness, or completeness of any of the data provided at this site. The data provided at this site is subject to change at any time. It is understood that the data provided at this site is being used at one's own risk. "
    "Weather: open data of the US government. Prepared: areas found from the positions, house numbers left out, bands and squares added.")
