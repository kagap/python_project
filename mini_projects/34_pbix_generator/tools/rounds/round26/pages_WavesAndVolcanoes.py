"""Round 26: tsunamis and eruptions again, as a risograph print in two inks. Data, measures and texts come from round 18."""
import runpy
from pathlib import Path

import pandas as pd

from pages1 import ch

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round18" / "pages2.py"))["P"]["WavesAndVolcanoes"]
PAPER, BLUE, ORANGE, DARK = "#F6F0E1", "#1C2B93", "#FF5C2B", "#1B1023"
T, V = ["Kind", ["Tsunami"]], ["Kind", ["Volcanic eruption"]]
txt = lambda text, size=13, ink=BLUE, **k: dict(kind="text", title="", text=text, size=size, ink=ink, **k)
one = lambda c: ["Kind", {"Tsunami": c, "Volcanic eruption": c}]


def bars(kind, cat, m, title, colour, ink, **k):
    return dict(ch(kind, cat, m, title, series="Kind", colors=one(colour), **k), legend=False, ink=ink)


def pages(clean):
    d = pd.read_csv(clean / "waves.csv", keep_default_na=False)
    for c in ("Wave_m", "Deaths_count"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    t, v = d[d.Kind.eq("Tsunami")], d[d.Kind.ne("Tsunami")]
    high, dead, burnt = list(t.nlargest(10, "Wave_m").Event), list(t.nlargest(10, "Deaths_count").Event), list(v.nlargest(6, "Deaths_count").Event)
    where = list(d.Country.value_counts().index[:12])
    decades = [q for q in range(1900, 2030, 10)]
    return [
        dict(key="both", tab="Both", free=[
            [34, 344, 450, 326, bars("columnChart", "Decade", "Events", "Tsunamis by decade, 1900 to 2026", PAPER, PAPER, filter=T, also=["Decade", decades], units=1, years=[1894, 2026])],
            [728, 440, 436, 232, bars("columnChart", "Decade", "Events", "Eruptions by decade, 1900 to 2026", BLUE, DARK, filter=V, also=["Decade", decades], units=1, years=[1894, 2026])],
            [40, 674, 640, 34, txt("Records reach back to about 4360 BC. The two charts have their own scales; the 2020s are not over.", 10, PAPER)]]),
        dict(key="waves", tab="Waves", free=[
            [170, 176, 600, 420, bars("clusteredBarChart", "Event", "Wave (m)", "The ten highest run-ups on the shore (m)", BLUE, BLUE, filter=T, also=["Event", high], units=1)],
            [858, 250, 312, 100, txt("Rock fell into a narrow bay and the\nwater ran up the slope. Slides like\nthat make the highest waves, but\nonly close by.", 13, PAPER)],
            [856, 372, 312, 290, bars("clusteredBarChart", "Cause", "Median wave (m)", "Typical height by cause (median, m)", ORANGE, PAPER, filter=T, also=["Cause", ["Earthquake", "Earthquake and landslide", "Volcano", "Landslide", "Weather"]])]]),
        dict(key="toll", tab="Toll", free=[
            [650, 60, 520, 480, bars("clusteredBarChart", "Event", "Deaths", "The deadliest tsunamis: deaths", ORANGE, PAPER, filter=T, also=["Event", dead], units=1)],
            [656, 560, 220, 100, dict(kind="kpi", m="Deaths in tsunamis", size=40, color=PAPER, ink=PAPER)],
            [890, 566, 290, 110, txt("Deaths are known for only 282 of the\n2,895 tsunamis, so this is a lower\nlimit. Old numbers are estimates.", 12, PAPER)]]),
        dict(key="fire", tab="Fire", free=[
            [40, 226, 720, 460, bars("clusteredColumnChart", "Vei_text", "Events", "", BLUE, DARK, filter=V, also=["Vei_text", [f"VEI {i}" for i in range(8)]], units=1)],
            [800, 132, 370, 260, bars("clusteredBarChart", "Event", "Deaths", "The deadliest eruptions: deaths (Pelee: several in 1902)", ORANGE, BLUE, filter=V, also=["Event", burnt], units=1)],
            [800, 540, 370, 130, txt("VEI measures how explosive an eruption is.\nEach step is about ten times stronger.\nThe list holds harmful or very large\neruptions only, so most small ones are missing.", 13, DARK)]]),
        dict(key="ring", tab="Ring", free=[
            [24, 16, 1140, 480, dict(kind="map", cell="Cell", m=["Longitude from the Atlantic", "Latitude"], series="Kind", title="A dot is a square of two degrees with a tsunami source or an eruption, the Pacific in the middle", ranges=[[-30, 330], [-62, 84]],
                                     colors={"Tsunami": BLUE, "Volcanic eruption": ORANGE}, axes=False)],
            [36, 552, 1130, 162, dict(ch("columnChart", "Country", "Events", "", series="Kind", filter=["Country", where], colors=["Kind", {"Tsunami": PAPER, "Volcanic eruption": ORANGE}], units=1, sort=["m", "Events", "Descending"]), ink=PAPER)]]),
    ]


P = {"WavesAndVolcanoes": dict(old, pages=pages, style="lava_wave",
    about=old["about"] + " The strength of an eruption is known for 746 of the 903. The numbers in the drawn lettering are totals of the whole table and do not follow a filter.",
    m=old["m"] + ["Longitude from the Atlantic=AVERAGEX({T}, IF({T}[Lon] < -30, {T}[Lon] + 360, {T}[Lon]))|0.0"])}
