"""Round 26: visits to the US national parks again, as embroidered badges. Data, measures and texts come from round 20."""
import runpy
from pathlib import Path

import pandas as pd

from pages1 import ch
from pages2 import heat

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round20" / "pages_NationalParks.py"))["P"]["NationalParks"]
CREAM, INK, PINE, RUST, GOLD, NAVY = "#F4E9CE", "#26301F", "#1F5A3F", "#C2482A", "#EBAA2D", "#22365A"
RE = {"Alaska": "#3F7FB0", "Canyons and deserts": RUST, "East and South": "#3C9A5F", "Islands": "#C24A7C", "Pacific coast": "#2F9C9C", "Plains and lakes": GOLD, "Rocky Mountains": "#7E5AB0"}


def pages(clean):
    d = pd.read_csv(clean / "parks.csv")
    p = d.groupby(["Park", "Year_no"]).Visits_n.sum().unstack()
    y = p[2025].sort_values(ascending=False)
    g = (p[2025] / p[2019] - 1)[p[2019] >= 200000].sort_values()
    top, few, up, down = list(y.index[:10]), list(y.index[-9:]), list(g.index[-9:]), list(g.index[:9])
    same = lambda names, c: ["Park", {k: c for k in names}]
    show = ["Haleakala", "Everglades", "Saguaro", "Death Valley", "Joshua Tree", "Big Bend", "Zion", "Grand Canyon", "Great Smoky Mountains", "Yosemite", "Acadia", "Rocky Mountain", "Yellowstone", "Glacier", "Denali", "Katmai"]
    return [
        dict(key="parks", tab="Parks", free=[
            [604, 116, 376, 420, ch("clusteredBarChart", "Park", "Visits in 2025", "Visits in 2025", filter=["Park", top], colors=same(top, PINE), units=1)]]),
        dict(key="years", tab="Years", free=[
            [92, 214, 890, 454, ch("columnChart", "Year_no", "Visits", "Visits by year and part of the country, 1979 to 2025", series="Region", colors=["Region", RE], years=[1978, 2026], labels=False)]]),
        dict(key="seasons", tab="Seasons", free=[
            [44, 108, 646, 566, heat("Park", "Month_name", "Share of its year", "Each month's share of the year of a park, 2016 to 2025", [16, 12], first=150, filter=["Park", show], also=["Year_no", list(range(2016, 2026))], size=10)],
            [776, 372, 246, 222, ch("clusteredColumnChart", "Month_name", "Visits", "All parks by month, 2025", filter=["Year_no", [2025]], colors=["Month_name", {m: RUST if m[:2] == "07" else "#D9A184" for m in d.Month_name.unique()}], labels=False)]]),
        dict(key="change", tab="Change", free=[
            [44, 240, 436, 436, ch("clusteredBarChart", "Park", "Change 2019 to 2025", "2025 against 2019, parks with 200,000 visits in 2019", filter=["Park", up], colors=same(up, PINE))],
            [536, 112, 430, 392, ch("clusteredBarChart", "Park", "Change 2019 to 2025", "2025 against 2019, parks with 200,000 visits in 2019", filter=["Park", down], colors=same(down, RUST), sort=["m", "Change 2019 to 2025", "Ascending"])]]),
        dict(key="quiet", tab="Map", free=[
            [156, 50, 730, 408, dict(kind="bubble", cat="Park", m=["Longitude", "Latitude", "Visits in 2025"], series="Region", title="The parks of the 48 states: the bigger the dot, the more visits in 2025", ranges=[[-127, -65], [23.5, 50]], axes=False)],
            [48, 512, 1000, 180, dict(ch("clusteredColumnChart", "Park", "Visits in 2025", "The nine quietest parks: visits in 2025", filter=["Park", few], colors=same(few, GOLD), units=1, sort=["m", "Visits in 2025", "Descending"]), ink=CREAM)]]),
    ]


P = {"NationalParks": dict(old, pages=pages, style="merit_patch", about=old["about"] + " The numbers in the stitched lettering are totals of the whole table and do not follow a filter. The badges are drawn for this report and are not those of any park or organisation.")}
