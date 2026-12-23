"""Round 20: the wildfires of California since 1878."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

ERA = {"1 Before 1950": "#5CC8FF", "2 1950 to 1979": "#6FD08C", "3 1980 to 1999": "#FFD23F", "4 2000 to 2019": "#FF8A3D", "5 Since 2020": "#FF4D7E"}
DEC = {"1910s": "#5CC8FF", "1920s": "#5CC8FF", "1930s": "#5CC8FF", "1940s": "#5CC8FF", "1950s": "#6FD08C", "1960s": "#6FD08C", "1970s": "#6FD08C", "1980s": "#FFD23F", "1990s": "#FFD23F", "2000s": "#FF8A3D", "2010s": "#FF8A3D", "2020s": "#FF4D7E"}
CAUSE = {"Lightning": "#FFD23F", "Arson": "#FF4D7E", "Equipment": "#5CC8FF", "Power lines": "#B98CFF", "Campfire": "#6FD08C", "Vehicle": "#F36BC0", "Burning of debris": "#C98A4B", "Smoking": "#9FE3D6", "Playing with fire": "#FF8A3D", "Escaped planned burn": "#E8E27A", "Another cause": "#8FA3C7", "Miscellaneous": "#A994B5", "Not known": "#6E5C7C"}
SIZE = {"1 Under 10 acres": "#5CC8FF", "2 10 to 99": "#6FD08C", "3 100 to 999": "#FFD23F", "4 1,000 to 9,999": "#FFA62B", "5 10,000 to 99,999": "#FF6B3D", "6 100,000 or more": "#FF4D7E"}
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#5CC8FF", "#6FB9FF", "#7FD9C0", "#6FD08C", "#C5D94F", "#FFD23F", "#FFA62B", "#FF7A3D", "#FF5C6C", "#F36BC0", "#B98CFF", "#8F9CFF")))
AG = dict(zip(("US Forest Service", "CAL FIRE", "Contract counties", "Bureau of Land Management", "National Park Service", "Another or not given", "Military", "Local departments"), ("#6FD08C", "#FF7A3D", "#FFD23F", "#B98CFF", "#5CC8FF", "#8FA3C7", "#F36BC0", "#FF5C6C")))
KNOWN = [c for c in CAUSE if c not in ("Not known", "Miscellaneous")]
L = dict(labels=False)


def pages(clean):
    return [
        dict(key="overview", tab="Map", kpi=["Fires", "Million acres burned", "Million acres since 2020", "Giant fires", "Giant fires since 2020"], prec=["Million acres burned", "Million acres since 2020"], rows=[
            [1, [[1.25, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_period", title="Where it burned: every square has the colour of the period that burned the most of it", ranges=[[-125, -114], [32, 42.5]], colors=ERA)],
                 [1, [ch("clusteredColumnChart", "Decade", "Million acres burned", "Million acres by decade: six seasons of the 2020s beat every whole decade", filter=["Decade", list(DEC)], colors=["Decade", DEC], sort=["c", "Decade", "Ascending"]),
                      ch("clusteredBarChart", "Cause", "Million acres burned", "Million acres by known cause", filter=["Cause", KNOWN], colors=["Cause", CAUSE])]]]]]),
        dict(key="years", tab="Years", rows=[
            [1.1, [[1, ch("columnChart", "Year_burned", "Million acres burned", "Million acres burned in a year", series="Period", colors=["Period", ERA], years=[1909, 2026], **L)]]],
            [1, [[1, ch("columnChart", "Decade", "Fires", "Fires on the list by size: small ones were seldom drawn in the past", series="Size_band", filter=["Decade", list(DEC)], colors=["Size_band", SIZE], sort=["c", "Decade", "Ascending"], **L)], [1, ch("hundredPercentStackedColumnChart", "Decade", "Burned acres", "Share of the burned area by size of the fire", series="Size_band", filter=["Decade", list(DEC)], colors=["Size_band", SIZE], sort=["c", "Decade", "Ascending"], **L)]]]]),
        dict(key="causes", tab="Causes", rows=[
            [1, [[1, ch("clusteredBarChart", "Cause", "Fires", "Fires by known cause", filter=["Cause", KNOWN], colors=["Cause", CAUSE], units=1)], [1, ch("clusteredBarChart", "Cause", "Acres in an average fire", "Acres in an average fire", filter=["Cause", KNOWN], colors=["Cause", CAUSE], units=1)]]],
            [1, [[1.6, ch("hundredPercentStackedColumnChart", "Decade", "Burned acres", "Share of the burned area by cause: before 1980 mostly not known or miscellaneous", series="Cause", filter=["Decade", list(DEC)], colors=["Cause", CAUSE], sort=["c", "Decade", "Ascending"], **L)], [1, ch("clusteredBarChart", "Agency", "Million acres burned", "Million acres by the agency in charge", colors=["Agency", AG])]]]]),
        dict(key="giants", tab="Giants", title="The giants: fires of 100,000 acres or more", rows=[
            [1, [[1.35, rank(["Fire_label", "Cause"], ["Burned acres"], "Burned acres", "The 47 largest fires", filter=["Size_band", ["6 100,000 or more"]])],
                 [1, [ch("clusteredColumnChart", "Period", "Fires", "Giants by period: 19 of 47 since 2020", filter=["Size_band", ["6 100,000 or more"]], colors=["Period", ERA], units=1), ch("clusteredColumnChart", "Size_band", "Share of all burned area", "Share of the burned area by size of the fire", colors=["Size_band", SIZE])]]]]]),
        dict(key="season", tab="Season", title="When they start", rows=[
            [1, [[1, ch("clusteredColumnChart", "Month_started", "Million acres burned", "Million acres by the month the fire started", filter=["Month_started", list(MONTH)], colors=["Month_started", MONTH], sort=["c", "Month_started", "Ascending"])], [1, ch("clusteredColumnChart", "Month_started", "Fires", "Fires by the month they started", filter=["Month_started", list(MONTH)], colors=["Month_started", MONTH], units=1, sort=["c", "Month_started", "Ascending"])]]],
            [1.1, [[1.5, heat("Decade", "Month_started", "Fires", "Fires on the list by decade and month", [8, 12], filter=["Month_started", list(MONTH)], also=["Decade", ["1950s", "1960s", "1970s", "1980s", "1990s", "2000s", "2010s", "2020s"]], size=9, first=70)], [1, ch("clusteredBarChart", "Size_band", "Median days until contained", "Median days until contained, by size", colors=["Size_band", SIZE], sort=["c", "Size_band", "Ascending"])]]]]),
    ]


A = "SUM({T}[Acres])"
P = {"CaliforniaFires": dict(csv="fires.csv", pages=pages, title="California burning: 23,257 wildfires since 1878", style="wildfire", rows="Fires", dims="Fire_label,Cause,Agency,Unit,Decade,Period,Size_band,Month_started,Year_burned",
    about="Every wildfire in California whose outline is in the state's database of fire perimeters, from 1878 to 2025: 23,257 fires and 44.6 million acres (an acre is 0.4 hectares). The list is not complete, and the state itself asks for care with statistics: old records were lost, and small fires were often not drawn. So the number of fires in the past cannot be compared with today, and the rising count of small fires is mostly better record keeping. The area is safer, because big fires make most of it: 778 fires of 10,000 acres or more burned 69% of all acres. Still, outlines of old fires are rough, and land that burned twice counts twice. The 2020s have only six seasons, 2020 to 2025. A few fires crossed into neighbouring states and are counted whole. The cause is not known or listed as miscellaneous for 60% of the fires. The month is missing for 5,308 fires, mostly old ones, and the day of containment for more than half. On the map a dot is a square of 0.15 degrees at the centre of the fires in it. 77 fires without a year were left out. Giant fires means 100,000 acres or more.",
    source="California Fire Perimeters (all), version firep25_1 of April 2026, CAL FIRE, Fire and Resource Assessment Program, with the US Forest Service, the Bureau of Land Management, the National Park Service and others, https://www.arcgis.com/home/item.html?id=c3c10388e3b24cec8a954ba10458039d, retrieved on 23 December 2026; the page names no licence, only a disclaimer: the state gives no warranty for the accuracy of the data. Prepared: attributes and the centre of every fire, without the outlines.",
    m=[f"Burned acres={A}|#,0", f"Million acres burned=DIVIDE({A}, 1000000)|0.0", f"Million acres since 2020=DIVIDE(CALCULATE({A}, KEEPFILTERS({{T}}[Year_burned] >= 2020)), 1000000)|0.0", "Giant fires=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Acres] >= 100000))|0", "Giant fires since 2020=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Acres] >= 100000), KEEPFILTERS({T}[Year_burned] >= 2020))|0",
       f"Acres in an average fire=DIVIDE({A}, COUNTROWS({{T}}))|#,0", f"Share of all burned area=DIVIDE({A}, CALCULATE({A}, REMOVEFILTERS({{T}}[Size_band])))|0.0%", "Median days until contained=MEDIAN({T}[Days_burning])|0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
