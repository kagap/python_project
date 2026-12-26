"""Round 26: the dams of the USA again, in raw concrete. Measures and texts come from round 22."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch

import pandas as pd

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_DamsUSA.py"))
o = old["P"]["DamsUSA"]
INK, PALE, RUST, TEAL, SUN = "#16191B", "#FFFFFF", "#D9480F", "#0B6A6C", "#FFD43B"
BIG = "Arial Black"
DECS = ["Before 1900"] + old["DECS"]
MAP = {"Recreation": "#FFFFFF", "Flood control": "#0B2545", "Farm and fire ponds": "#FFD43B", "Irrigation": "#D9480F"}
OTHER = "#075E63"
kpi = lambda m, size, color, **k: dict(kind="kpi", m=m, size=size, color=color, font=BIG, label=False, **k)
txt = lambda t, size, ink=INK, **k: dict(kind="text", text=t, size=size, ink=ink, **k)
bar = lambda cat, m, title, hot, base, **k: ch("clusteredBarChart", cat, m, title, colors=[cat, {**base, **hot}], **k)


def pages(clean):
    d = pd.read_csv(clean / "dams.csv", low_memory=False, keep_default_na=False, na_values=[""])
    big = ["Height_band", ["5 100 or more"]]
    hi = d[(d.Hazard == "1 High") & (d.Condition != "5 Not rated")]
    n = hi.State.value_counts(); n = n[n >= 200].index
    rated = list((hi[hi.Condition.str[0].isin(["3", "4"])].State.value_counts() / hi.State.value_counts())[n].nlargest(12).index)
    y = d[d.Year_built.notna()]; c = y.State.value_counts()
    aged = list((2026 - y[y.State.isin(c[c >= 300].index)].groupby("State").Year_built.median()).nlargest(6).index)
    tall = d.nlargest(8, "Height_ft"); mud = set(tall[(tall.Purpose == "Mine waste") | tall.Dam_name.str.contains("Slurry")].Dam_name)
    full = list(d[d.Height_ft >= 100].nlargest(6, "Storage_acre_feet").Dam_name)
    purp = [p for p in old["PURPOSE"] if p != "Not given"]
    return [
        dict(key="overview", tab="Map", title="The wall", free=[
            [494, 126, 748, 420, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Main_purpose", title="", ranges=[[-125, -66], [24, 50]], colors={p: MAP.get(p, OTHER) for p in purp}, filter=["Main_purpose", purp], axes=False, legend=False)],
            [24, 456, 408, 176, txt("Every dot on the water is a square\nof about 0.6 degrees. Its colour is\nthe most common purpose of the\ndams in it. More than half of all dams\nwith a known year were built by 1965.", 16)]]),
        dict(key="purpose", tab="Purpose", title="What they are for", free=[
            [58, 168, 506, 462, bar("Purpose", "Dams", "Dams by main purpose", {"Recreation": TEAL}, {p: "#4A4F51" for p in purp}, filter=["Purpose", purp], units=1, title_size=13)],
            [682, 134, 560, 70, txt("Tall dams for flood control and hydropower hold\nmost of it. Those for recreation hold very little.", 17)],
            [708, 226, 516, 404, bar("Purpose", "Million acre-feet", "Water behind dams of 100 feet or more, million acre-feet", {"Recreation": TEAL}, {p: "#4A4F51" for p in purp}, filter=["Purpose", purp], also=big, title_size=12)]]),
        dict(key="age", tab="Age", title="When they were built", free=[
            [32, 176, 660, 56, txt("18,484 dams in one decade: one in four of all with a known year.", 16, bold=True)],
            [478, 24, 226, 90, kpi("Median year built", 54, INK)], [478, 112, 226, 56, txt("the middle year\nof the dams on show", 14)],
            [836, 8, 432, 222, bar("State", "Median age (years)", "The oldest dams: median age in years *", {}, {s: "#4A4F51" for s in aged}, filter=["State", aged], units=1, title_size=12)],
            [28, 250, 1224, 360, ch("columnChart", "Year_built", "Dams", "Dams by the year they were finished, since 1880", series="Decade", legend=False, colors=["Decade", {k: SUN if k == "1960s" else "#FFFFFF" for k in DECS}], filter=["Decade", DECS], years=[1879, 2027], labels=False, ink=PALE, title_size=14)],
            [820, 610, 450, 26, txt("* states with 300 dated dams or more", 10, PALE)]]),
        dict(key="hazard", tab="Risk", title="What would happen if they failed", free=[
            [30, 40, 400, 230, txt("If one of these\ndams failed,\npeople would\nprobably die.", 31, bold=True)],
            [30, 440, 230, 90, kpi("High hazard, poor condition", 50, "#8F2F0A")],
            [262, 452, 290, 84, txt("of them are rated poor or\nunsatisfactory. Another 3,416\nin all have no rating.", 14, bold=True)],
            [30, 536, 510, 80, txt("The big number counts all high hazard dams. The\nword is about the people below the dam. It does\nnot say that the dam is weak.", 14)],
            [600, 20, 660, 336, bar("State", "Poor or unsatisfactory", "Rated poor or unsatisfactory, share of the rated high hazard dams *", {"New Mexico": "#FF7A3D"}, {s: "#C9C5BC" for s in rated}, filter=["State", rated], ink=PALE, title_size=13)],
            [600, 368, 660, 226, ch("clusteredColumnChart", "Height_band", "Share of high hazard dams", "The higher the dam, the more often lives depend on it: share of high hazard, by height in feet", filter=["Height_band", list(old["TALL"])], colors=["Height_band", {t: "#FF7A3D" if t[0] in "45" else "#C9C5BC" for t in old["TALL"]}], sort=["c", "Height_band", "Ascending"], ink=PALE, title_size=12)],
            [600, 594, 660, 26, txt("* states with 200 rated high hazard dams or more", 10, PALE)]]),
        dict(key="giants", tab="Giants", title="The giants", free=[
            [40, 52, 776, 576, ch("clusteredColumnChart", "Dam_name", "Height (feet)", "The eight tallest dams, height in feet. Orange: they hold waste from mines", filter=["Dam_name", list(tall.Dam_name)], also=big, colors=["Dam_name", {t: RUST if t in mud else "#3C4143" for t in tall.Dam_name}], sort=["m", "Height (feet)", "Descending"], units=1, title_size=14)],
            [918, 200, 350, 130, txt("Thompson Mtis in Idaho holds\nback mine waste, not a lake.\nIt is listed as taller than\nthe Hoover Dam.", 17)],
            [912, 338, 356, 290, bar("Dam_name", "Million acre-feet it can hold", "Most water: million acre-feet", {}, {t: TEAL for t in full}, filter=["Dam_name", full], also=big, title_size=13)]]),
    ]


ab = o["about"].replace("Poor condition on the first page means", "Poor condition on the page Risk means")
assert ab != o["about"]
ab += " The water on the page Purpose counts only dams of 100 feet or more, because a few low structures, such as the Soo Locks, are listed with the volume of a whole lake. Orange on the page Giants marks dams listed under mine waste and dams with slurry in the name. The water level in the drawings is only decoration."
P = {"DamsUSA": dict(o, pages=pages, style="concrete_block", title="Behind the wall: 91,622 dams of the USA", about=ab, m=[q for q in o["m"] if not q.startswith(("Dams of 100", "Median height", "Storage"))] + ["Million acre-feet it can hold=DIVIDE(MAX({T}[Storage_acre_feet]), 1000000)|#,0.0"])}
