"""Round 22: the dams of the USA."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

PURPOSE = {"Recreation": "#2F9E44", "Flood control": "#1C7ED6", "Farm and fire ponds": "#F2B705", "Irrigation": "#E8590C", "Water supply": "#12A5B8", "Wildlife ponds": "#D6336C", "Hydropower": "#7950F2", "Mine waste": "#A0622D", "Other": "#8796A5", "Not given": "#C3CCD3"}
REAL = [p for p in PURPOSE if p not in ("Not given", "Other")]
HAZ = {"1 High": "#D6336C", "2 Significant": "#F2A005", "3 Low": "#2F9E44", "4 Undetermined": "#A9B5BF"}
COND = {"1 Satisfactory": "#2F9E44", "2 Fair": "#F2B705", "3 Poor": "#E8590C", "4 Unsatisfactory": "#C2255C", "5 Not rated": "#A9B5BF"}
PERIOD = {"1 Before 1900": "#A0622D", "2 1900 to 1929": "#E8590C", "3 1930 to 1949": "#F2B705", "4 1950 to 1969": "#2F9E44", "5 1970 to 1989": "#12A5B8", "6 Since 1990": "#7950F2"}
DEC = dict(zip(["Before 1900"] + [f"{y}s" for y in range(1900, 2030, 10)], ["#A0622D"] + ["#E8590C"] * 3 + ["#F2B705"] * 2 + ["#2F9E44"] * 2 + ["#12A5B8"] * 2 + ["#7950F2"] * 4))
TALL = {"1 Under 15 feet": "#12A5B8", "2 15 to 24": "#2F9E44", "3 25 to 49": "#F2B705", "4 50 to 99": "#E8590C", "5 100 or more": "#D6336C"}
DECS = list(DEC)[1:]
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "dams.csv", low_memory=False, keep_default_na=False, na_values=[""])
    top = list(d.State.value_counts().index[:14])
    hi = d[d.Hazard == "1 High"]
    rated = hi[hi.Condition != "5 Not rated"].State.value_counts()
    rated = rated[rated >= 200].index
    ok = hi[hi.Condition != "5 Not rated"]
    rated = list((ok[ok.Condition.str[0].isin(["3", "4"])].State.value_counts() / ok.State.value_counts())[rated].nlargest(14).index)
    old = d[d.Year_built.notna()].State.value_counts()
    old = list(d[d.State.isin(old[old >= 300].index)].groupby("State").Year_built.median().nsmallest(12).index)
    risky = list((hi.State.value_counts() / d.State.value_counts())[lambda s: d.State.value_counts()[s.index] >= 100].nlargest(14).index)
    big = ["Height_band", ["5 100 or more"]]
    return [
        dict(key="overview", tab="Map", kpi=["Dams", "High hazard dams", "High hazard, poor condition", "Dams of 100 feet or more", "Median year built"], rows=[
            [1, [[1.75, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Main_purpose", title="What the dams are for: every square has the colour of its most common purpose", ranges=[[-125, -66], [24, 50]], colors=PURPOSE, filter=["Main_purpose", [p for p in PURPOSE if p != "Not given"]])],
                 [1, [ch("clusteredBarChart", "Purpose", "Dams", "Dams by main purpose", filter=["Purpose", list(PURPOSE)], colors=["Purpose", PURPOSE], units=1), ch("clusteredBarChart", "State", "Dams", "The ten states with the most dams", filter=["State", top[:10]], units=1)]]]]]),
        dict(key="purpose", tab="Purpose", title="What they are for", rows=[
            [1, [[1.5, heat("State", "Purpose", "Dams", "Dams by state and purpose, the 14 states with the most dams", [14, 10], filter=["State", top], size=9, first=105)], [1, ch("donutChart", "Purpose", "Million acre-feet", "Water they can hold: dams of 100 feet or more, million acre-feet", filter=big, colors=["Purpose", PURPOSE])]]],
            [0.8, [[1.5, ch("hundredPercentStackedColumnChart", "Decade", "Dams", "Share of new dams by purpose", series="Purpose", filter=["Decade", DECS], colors=["Purpose", PURPOSE], sort=["c", "Decade", "Ascending"], **L)], [1, ch("clusteredBarChart", "Purpose", "Median height (feet)", "Median height by purpose (feet)", filter=["Purpose", REAL], colors=["Purpose", PURPOSE], units=1)]]]]),
        dict(key="age", tab="Age", title="When they were built", rows=[
            [1, [[1, ch("columnChart", "Year_built", "Dams", "Dams by the year they were finished: the great wave of the 1960s", series="Period", colors=["Period", PERIOD], filter=["Period", list(PERIOD)], years=[1879, 2027], **L)]]],
            [1, [[1, ch("clusteredColumnChart", "Decade", "Dams", "Dams by decade", filter=["Decade", DECS], colors=["Decade", DEC], units=1, sort=["c", "Decade", "Ascending"])], [1, ch("clusteredBarChart", "State", "Median age (years)", "The oldest dams: median age, states with 300 dated dams or more", filter=["State", old], units=1)]]]]),
        dict(key="hazard", tab="Hazard", title="What would happen if they failed", rows=[
            [1, [[1, ch("clusteredBarChart", "State", "Share of high hazard dams", "Share of high hazard dams, states with 100 dams or more", filter=["State", risky], colors=["State", {s: "#D6336C" for s in risky}])],
                 [1, ch("clusteredBarChart", "State", "Poor or unsatisfactory", "High hazard dams rated poor or unsatisfactory, states with 200 rated or more", filter=["State", rated], colors=["State", {s: "#E8590C" for s in rated}])]]],
            [0.85, [[1, ch("clusteredColumnChart", "Condition", "High hazard dams", "Condition of the high hazard dams", colors=["Condition", COND], units=1, sort=["c", "Condition", "Ascending"])], [1, ch("hundredPercentStackedColumnChart", "Period", "Dams", "Hazard by building period: a third of the oldest are high", series="Hazard", filter=["Period", list(PERIOD)], colors=["Hazard", HAZ], sort=["c", "Period", "Ascending"], **L)],
                    [1, ch("hundredPercentStackedColumnChart", "Height_band", "Dams", "Hazard by height", series="Hazard", filter=["Height_band", list(TALL)], colors=["Hazard", HAZ], sort=["c", "Height_band", "Ascending"], **L)]]]]),
        dict(key="giants", tab="Giants", title="The giants: 100 feet or more", rows=[
            [1.15, [[1, rank(["Dam_name", "State", "Purpose"], ["Height (feet)"], "Height (feet)", "The tallest: mine waste next to famous walls", filter=big)], [1, rank(["Dam_name", "State"], ["Storage (acre-feet)", "Height (feet)"], "Storage (acre-feet)", "The ones that can hold the most water", filter=big)]]],
            [0.85, [[1, ch("clusteredColumnChart", "Purpose", "Dams", "Dams of 100 feet or more by purpose", filter=big, colors=["Purpose", PURPOSE], units=1)], [1, ch("columnChart", "Decade", "Dams", "Dams of 100 feet or more by decade and purpose, since 1900", series="Purpose", filter=big, also=["Decade", DECS], colors=["Purpose", PURPOSE], sort=["c", "Decade", "Ascending"], **L)]]]]),
    ]


HI = '{T}[Hazard] = "1 High"'
BAD = '{T}[Condition] IN {{"3 Poor", "4 Unsatisfactory"}}'.replace("{{", "{").replace("}}", "}")
P = {"DamsUSA": dict(csv="dams.csv", pages=pages, title="Behind the wall: 91,622 dams of the USA", style="spillway", rows="Dams", dims="Dam_name,State,Purpose,Owner,Dam_type,Hazard,Condition,Height_band,Decade,Period,Year_built",
    about="The dams in the National Inventory of Dams: 91,622 dams in 50 states, Puerto Rico and Guam. 1,010 extra structures that belong to a dam, such as side walls, were left out. The list is not complete. It takes every dam with a high or significant hazard, and low hazard dams only from a certain size: 25 feet high with more than 15 acre-feet of water, or more than 6 feet high with 50 acre-feet. One foot is 0.3 metres, one acre-foot is 1,233 cubic metres. High hazard means that a failure would probably cost lives. It says nothing about the condition of the dam or the chance of a failure. The class may change when houses are built below a dam. Poor condition on the first page means rated poor or unsatisfactory: 2,785 high hazard dams. 3,416 high hazard dams have no rating. States inspect and rate in their own way, so compare states with care. The year is missing for 18,848 dams and the purpose for 5,786, and 9,308 more have another purpose. The purpose is the main one, many dams have several. Heights and volumes are as published and some may be wrong. The page Giants uses dams of 100 feet or more. Mine waste dams hold wet waste from mines, and some are listed under other purposes. Storage is the largest volume, and one lake can have more than one dam. A dot on the map is a square of about 0.6 degrees. Alaska, Hawaii, Puerto Rico and Guam are not on the map but are counted. Names of small private dams were left out, because many are names of people.",
    source="National Inventory of Dams, U.S. Army Corps of Engineers (USACE), in the copy of Esri U.S. Federal Data, https://www.arcgis.com/home/item.html?id=a4c195b7a6b74f278ff43e5d60c6915d, version of November 2026, retrieved on 24 December 2026, licence CC BY 4.0 as stated on the page. Prepared: extra structures and names of small private dams left out, purposes given short names, heights and years put into groups, positions rounded to a grid.",
    m=[f"High hazard dams=CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({HI}))|#,0", f"High hazard, poor condition=CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({HI}), KEEPFILTERS({BAD}))|#,0", 'Dams of 100 feet or more=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Height_ft] >= 100))|#,0', "Median year built=MEDIAN({T}[Year_built])|0",
       f"Share of high hazard dams=DIVIDE(CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({HI})), COUNTROWS({{T}}))|0.0%", f"Poor or unsatisfactory=DIVIDE(CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({HI}), KEEPFILTERS({BAD})), CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({HI}), KEEPFILTERS({{T}}[Condition] <> \"5 Not rated\")))|0.0%",
       "Median age (years)=IF(COUNT({T}[Year_built]) > 0, 2026 - MEDIAN({T}[Year_built]))|0", "Median height (feet)=MEDIAN({T}[Height_ft])|0", "Height (feet)=MAX({T}[Height_ft])|#,0", "Storage (acre-feet)=MAX({T}[Storage_acre_feet])|#,0", "Million acre-feet=DIVIDE(SUM({T}[Storage_acre_feet]), 1000000)|#,0.0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
