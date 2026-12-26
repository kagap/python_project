"""Round 26: the rat inspections of New York again, as a linocut of the ground under a street (data and measures of round 21)."""
import runpy
import sys
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "round18")]
from pages1 import ch
from pages2 import heat

OLD = runpy.run_path(str(R / "round21" / "pages_RatsNYC.py"))
INK, PAPER, BRICK, OCHRE, GREEN, WOOD, MOULD = "#231A14", "#F4E6C4", "#B23C22", "#C98422", "#5F7A33", "#8A5A34", "#87994A"
BORO = {"Bronx": BRICK, "Brooklyn": OCHRE, "Manhattan": INK, "Queens": GREEN, "Staten Island": "#8E8468"}
YEAR = {"1 Under 10%": MOULD, "2 10 to 19%": OCHRE, "3 20 to 29%": BRICK}
BAND = {"1 Under 10%": "#6F8F45", "2 10 to 19%": "#B9B45A", "3 20 to 29%": "#F0B840", "4 30 to 39%": "#EE7F32", "5 40% or more": "#FF3E22"}
BAR = {"1 Under 10%": "#6F8F45", "2 10 to 19%": "#B9B45A", "3 20 to 29%": "#F0B840", "4 30 to 39%": "#EE7F32", "5 40% or more": "#E8351B"}
SIGN = {**dict.fromkeys(OLD["SIGN"], OCHRE), "Burrows": INK, "Droppings": WOOD, "Live rats": BRICK}
OUT = {"1 Passed": GREEN, "2 Failed, but no rat signs": OCHRE, "3 Rat signs again": BRICK, "4 No second visit found": "#CDB88C"}
MONTH = ["Part", ["Month"]]
up = lambda c: ["c", c, "Ascending"]


def pages(clean):
    d = pd.read_csv(clean / "rats.csv", low_memory=False, keep_default_na=False)
    x = d[d.Area_size.isin(["1,500 to 4,999", "5,000 or more"]) & d.Span.eq("2022 to 2026")].astype({"Area_rats": float, "Area_inspections": float})
    a = x.groupby("Neighbourhood")[["Area_rats", "Area_inspections"]].sum()
    s = (a.Area_rats / a.Area_inspections).sort_values()
    # names of more than 30 letters do not fit on the axis: two of the first seven are left out
    hi, lo = [n for n in s.index[::-1][:9] if len(n) <= 30][:5], list(s.index[:3])
    return [
        dict(key="street", tab="Street", title="Rats under the street", free=[
            [522, 206, 700, 424, dict(ch("columnChart", "Year_no", "Share with rat signs", "Share of inspections with signs of rats, by year", series="Year_band", filter=MONTH, colors=["Year_band", YEAR], years=[2009, 2027], labels=False), legend=False, title_size=14, chart_size=13, fx={"valueAxis": {"show": True, "gridlineShow": True, "gridlineColor": "#D9C59A"}})],
            [162, 472, 270, 212, dict(ch("clusteredBarChart", "Borough", "Share with rat signs", "By borough, all years", filter=["Borough", list(BORO)], colors=["Borough", BORO]), title_size=12, chart_size=13)]]),
        dict(key="years", tab="Years", title="Month by month", free=[
            [148, 30, 604, 662, dict(heat("Year_no", "Month_name", "Share with rat signs", "Share of inspections with signs of rats, month by month", [15, 12], first=52, size=11, filter=MONTH), title_size=13)],
            [816, 344, 420, 334, dict(ch("lineChart", "Year_no", "Share with rat signs", "Four boroughs rose, Staten Island hardly", series="Borough", filter=MONTH, colors=["Borough", BORO], years=[2009, 2027], labels=False), title_size=13, chart_size=12)]]),
        dict(key="map", tab="Map", title="Where the rats are found", free=[
            [630, 44, 633, 633, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Band", title="", ranges=[[-74.30, -73.66], [40.46, 40.945]], colors=BAND, filter=["Band", list(BAND)], ink=PAPER, muted=PAPER, axes=False, legend=False)],
            [156, 210, 336, 212, dict(ch("clusteredBarChart", "Band", "Squares on the map", "Squares by share with rat signs, 2022 to 2026", filter=["Band", list(BAND)], colors=["Band", BAR], sort=up("Band"), units=1), title_size=12, chart_size=13)],
            [156, 460, 360, 230, dict(ch("clusteredBarChart", "Neighbourhood", "Share in the area", "Five of the worst areas and the three best", filter=["Neighbourhood", hi + lo], also=["Span", ["2022 to 2026"]], colors=["Neighbourhood", {**dict.fromkeys(hi, BRICK), **dict.fromkeys(lo, GREEN)}]), title_size=12, chart_size=12)]]),
        dict(key="clues", tab="Clues", title="What gives the rats away", free=[
            [584, 48, 640, 326, dict(ch("clusteredBarChart", "Sign", "Share of rat finds with it", "Noted when signs of rats were found (one visit can have several)", filter=["Sign", list(SIGN)], colors=["Sign", SIGN]), title_size=13, chart_size=13)],
            [584, 450, 640, 234, dict(ch("lineChart", "Year_no", "Share of rat finds with it", "Fewer burrows, more droppings and rub marks", series="Sign", filter=["Sign", ["Burrows", "Droppings", "Runways and rub marks"]], colors=["Sign", {"Burrows": INK, "Droppings": WOOD, "Runways and rub marks": BRICK}], years=[2009, 2027], labels=False), title_size=13, chart_size=12)]]),
        dict(key="second", tab="Second visit", title="Rats found: what happened next", free=[
            [606, 56, 616, 270, dict(ch("hundredPercentStackedColumnChart", "Year_no", "Rat cases", "The next visit, by year of the first one (2026 is not finished)", series="Outcome", filter=["Outcome", list(OUT)], colors=["Outcome", OUT], years=[2009, 2027], labels=False), title_size=13, chart_size=12)],
            [606, 424, 616, 254, dict(ch("clusteredColumnChart", "Wait", "Still rat signs", "Waiting longer changes little: signs again, by the time between visits", filter=["Wait", list(OLD["WAIT"])], colors=["Wait", dict.fromkeys(OLD["WAIT"], BRICK)], sort=up("Wait")), title_size=13, chart_size=13)],
            [140, 318, 300, 72, dict(kind="kpi", m="Rat cases", size=30, color=INK, label_size=12)]]),
    ]


OP = OLD["P"]["RatsNYC"]
P = {"RatsNYC": dict(OP, pages=pages, style="sewer_section", m=OP["m"] + ['Squares on the map=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Map"))|#,0'])}
P["RatsNYC"]["about"] = OP["about"].replace("Neighbourhoods are compared from", "Of the 2,339 squares on it, 456 have rat signs in at least 40% of the inspections. Neighbourhoods are compared from").replace("No second visit found means", "Of the 266,866 cases with a second visit, 147,749 or 55% had rat signs again. No second visit found means")
