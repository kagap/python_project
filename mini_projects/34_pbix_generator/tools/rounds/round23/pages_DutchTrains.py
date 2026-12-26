"""Round 23: the disruptions of Dutch trains, as paintings of De Stijl."""
import pandas as pd
from pages1 import ch
from pages2 import heat

RED, BLUE, YELLOW, BLACK, WHITE = "#D7261E", "#1B4B9B", "#F7C600", "#111111", "#F7F4EA"
BIG = "Arial Black"
SEASON = ["Slippery rails", "Points failure", "Damaged overhead wires", "Collision", "Broken down train", "Stranded train", "Signal failure", "Power failure", "Lightning strike", "An animal on the railway track", "Weather circumstances"]
LONG = {"Broken down train": RED, "People on the track": BLACK, "Stranded train": BLACK, "An animal on the railway track": BLACK, "Damaged railway bridge": BLACK, "Level crossing failure": BLACK, "Power failure": BLACK, "Points failure": BLACK, "Tree on the track": BLACK, "Signal failure": BLACK, "Slippery rails": BLACK, "Collision": BLACK, "Lightning strike": BLACK, "Copper theft": BLACK, "Damaged overhead wires": BLUE}
BANDS = {"1 Under 250": "#5F7FB8", "2 250 to 499": "#A9BEE3", "3 500 to 999": "#FFFFFF", "4 1,000 to 1,999": YELLOW, "5 2,000 or more": "#FF4A3D"}


def kpi(m, size, color, align="left", **k):
    return dict(kind="kpi", m=m, size=size, color=color, font=BIG, label=False, align=align, **k)


def txt(text, size, ink, bold=True):
    return dict(kind="text", text=text, size=size, ink=ink, bold=bold)


def pages(clean):
    d = pd.read_csv(clean / "trains.csv", keep_default_na=False, low_memory=False)
    a = d[d.Part == "Disruption"]
    top = [c for c in a.Cause.value_counts().index if c not in ("Another cause", "Not given")][:10]
    return [
        dict(key="total", tab="Total", title="62,540 times trouble on the line", free=[
            [20, 94, 724, 252, kpi("Disruptions", 190, WHITE)],
            [34, 348, 690, 72, txt("disruptions of trains in the Netherlands,\n2011 to 2025", 20, WHITE)],
            [10, 452, 728, 200, ch("columnChart", "Year_no", "Disruptions", "", series="Part", legend=False, filter=["Part", ["Disruption"]], colors=["Part", {"Disruption": BLACK}], years=[2010, 2026], labels=False, ink=BLACK, muted=BLACK)],
            [784, 20, 360, 96, kpi("Median minutes", 60, WHITE)], [788, 122, 360, 64, txt("minutes: half of them were over\nin this time or less", 13, WHITE)],
            [784, 330, 360, 150, kpi("Share of broken down trains", 112, BLACK)], [788, 486, 360, 90, txt("began with a broken down\ntrain, the cause number one", 17, BLACK)]]),
        dict(key="causes", tab="Causes", title="Why the train is late", free=[
            [218, 6, 936, 648, dict(kind="treemap", cat="Cause", m="Disruptions", title="", also=["Cause", top], ink=WHITE)]]),
        dict(key="seasons", tab="Seasons", title="Winter breaks points, summer breaks signals", free=[
            [14, 104, 832, 450, heat("Cause", "Month_name", "Against its average month", "", [9, 12], filter=["Cause", SEASON], size=10, first=200, ink=BLACK)],
            [890, 330, 256, 110, kpi("Slippery rails in November", 66, WHITE)], [892, 446, 256, 200, txt("of all slippery rails\ncame in November,\nthe month of fallen leaves", 15, WHITE)]]),
        dict(key="length", tab="Length", title="How long it takes", free=[
            [20, 190, 392, 250, kpi("Broken down train, median minutes", 170, BLACK)],
            [26, 452, 380, 120, txt("minutes. A broken down train\nis the most common trouble,\nbut a short one", 17, BLACK)],
            [446, 56, 700, 416, ch("clusteredBarChart", "Cause", "Median minutes", "", filter=["Cause", list(LONG)], colors=["Cause", LONG], ink=BLACK, sort=["m", "Median minutes", "Ascending"])],
            [452, 504, 330, 90, kpi("Damaged wires, median hours", 54, WHITE)], [456, 596, 330, 60, txt("hours for damaged overhead wires", 12, WHITE)],
            [814, 504, 330, 90, kpi("Strike, median hours", 54, WHITE)], [818, 596, 330, 60, txt("hours for a strike", 12, WHITE)]]),
        dict(key="map", tab="Map", title="Rotterdam is in the middle of it", free=[
            [500, 24, 590, 626, dict(kind="map", cell="Station", m=["Map east", "Map north"], series="Station_band", title="", filter=["Part", ["Station"]], ranges=[[2.12, 4.5], [50.68, 53.53]], colors=BANDS, axes=False, ink=WHITE, muted=WHITE)],
            [18, 236, 380, 120, kpi("Disruptions that touched Rotterdam", 92, WHITE)], [24, 366, 380, 90, txt("disruptions touched\nRotterdam Centraal, more than\nany other station", 15, WHITE)]]),
    ]


D = 'KEEPFILTERS({T}[Part] = "Disruption")'
med = lambda c: f'CALCULATE(MEDIAN({{T}}[Minutes]), {D}, {{T}}[Cause] = "{c}")'
P = {"DutchTrains": dict(csv="trains.csv", pages=pages, title="Dutch trains: 62,540 disruptions", style="de_stijl", rows="Data rows", dims="Cause_group,Cause,Year_no,Month_name,Station_band,Part", date="Date",
    about="Disruptions of the railway in the Netherlands from January 2011 to December 2025, as announced to travellers and collected by the site Rijden de Treinen: 62,540 of them. Each one has a cause, a beginning and an end. The site does not say here if every kind of trouble was written down equally well in all years, so the growth from 1,846 in 2011 to 6,676 in 2025 is a growth of announcements, not proof that the railway got three times worse. "
          "The causes are the English names of the site. Small ones were joined: strikes of different companies into Strike, people on or along the track into People on the track, causes with fewer than 100 cases into Another cause. Since 2020 the source calls accidents with people collisions, so both names are together in Collision here. "
          "Length is the time between the start and the end of the message; 111 disruptions have none and 548 last longer than a day, among them works and strikes, so the pages use the median: half are shorter, half are longer. A strike lasts 19.6 hours in the median, a broken down train 27 minutes. "
          "The page Seasons compares every month with the average month of the same cause: 200% is twice as many. Months are not corrected for their number of days. "
          "The page Map counts the disruptions whose stretch of line contains the station; 14,702 of the 62,540 name no stations and are missing there. A busy junction lies on many stretches, so its number is high also when nothing broke at the station itself. The stations abroad are left out.",
    source="Rijden de Treinen, open data, Train disruptions 2011 to 2025, https://www.rijdendetreinen.nl/en/open-data/disruptions, and Railway stations (September 2023), https://www.rijdendetreinen.nl/en/open-data/stations, retrieved on 24 December 2026, licence Creative Commons Attribution 4.0 (CC BY 4.0). Prepared: 15 yearly files put together, small causes joined, stations counted and placed on a flat map.",
    m=[f"Disruptions=CALCULATE(COUNTROWS({{T}}), {D})|#,0", f"Median minutes=CALCULATE(MEDIAN({{T}}[Minutes]), {D})|#,0", f'Share of broken down trains=DIVIDE(CALCULATE(COUNTROWS({{T}}), {D}, {{T}}[Cause] = "Broken down train"), CALCULATE(COUNTROWS({{T}}), {D}))|0%',
       f"Against its average month=DIVIDE(CALCULATE(COUNTROWS({{T}}), {D}), CALCULATE(COUNTROWS({{T}}), {D}, REMOVEFILTERS({{T}}[Month_name])) / 12)|0%",
       f'Slippery rails in November=DIVIDE(CALCULATE(COUNTROWS({{T}}), {D}, {{T}}[Cause] = "Slippery rails", {{T}}[Month_name] = "11 Nov"), CALCULATE(COUNTROWS({{T}}), {D}, {{T}}[Cause] = "Slippery rails"))|0%',
       f"Broken down train, median minutes={med('Broken down train')}|0", f"Damaged wires, median hours=DIVIDE({med('Damaged overhead wires')}, 60)|0.0", f"Strike, median hours=DIVIDE({med('Strike')}, 60)|0.0",
       'Disruptions that touched Rotterdam=CALCULATE(SUM({T}[Station_disruptions]), {T}[Station] = "Rotterdam Centraal")|#,0', "Disruptions at the station=SUM({T}[Station_disruptions])|#,0", "Map east=AVERAGE({T}[Map_x])|0.0", "Map north=AVERAGE({T}[Map_y])|0.0"])}
