"""Round 26: the wildfires of California as a screen print. Measures and texts come from round 20."""
import runpy
from pathlib import Path

import pandas as pd

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round20" / "pages_CaliforniaFires.py"))
INK, PLUM, WINE, RUST, ORANGE, SAND, SMOKE = "#1D1016", "#4A2238", "#7A2F3D", "#B5432E", "#E27B3A", "#F0B06A", "#F7E3C0"
F = "Tw Cen MT"
A = "Million acres burned"
DEC, KNOWN, MONTH = list(OLD["DEC"]), OLD["KNOWN"], list(OLD["MONTH"])
ERA = {"1 Before 1950": "#9A6C84", "2 1950 to 1979": "#C08A8C", "3 1980 to 1999": "#E0702F", "4 2000 to 2019": "#F6A94E", "5 Since 2020": "#FFF0C4"}


def ch(kind, cat, m, title, **kw):
    return dict(kind=kind, cat=cat, m=m, title=title, title_font=F, title_size=kw.pop("title_size", 13), **kw)


def text(t, size, ink, **kw):
    return dict(kind="text", text=t, size=size, ink=ink, font="Franklin Gothic Book", **kw)


def kpi(m, size, color, **kw):
    return dict(kind="kpi", m=m, size=size, color=color, font=F, label=False, **kw)


def pages(clean):
    d = pd.read_csv(clean / "fires.csv", keep_default_na=False, low_memory=False)
    top = list(d.nlargest(12, "Acres").Fire_label)
    unit = list(d.groupby("Unit").Acres.sum().nlargest(8).index)
    known = ["Month_started", MONTH]
    order = lambda c: ["c", c, "Ascending"]
    hot = lambda names, special: dict((n, special.get(n, PLUM)) for n in names)
    return [
        dict(key="seasons", tab="Seasons", free=[
            [506, 74, 700, 436, ch("clusteredColumnChart", "Decade", A, "Million acres burned, by decade", filter=["Decade", DEC], colors=["Decade", hot(DEC, {"2020s": "#D4501F"})], sort=order("Decade"), title_size=16)],
            [44, 340, 270, 90, kpi("Million acres since 2020", 60, SMOKE, prec=False)],
            [48, 428, 270, 70, text("million acres from 2020 to 2025.\nThe whole decade before had 6.9.", 14, INK, bold=True)]]),
        dict(key="map", tab="Map", free=[
            [620, 24, 580, 620, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_period", title="Colour: the period that burned the most of each square", title_font=F, title_size=13, ranges=[[-125, -114], [32, 42.5]], colors=ERA, ink=SMOKE, muted="#E3BFA0")],
            [44, 196, 420, 60, text("In 184 squares of the map the years since 2020\nburned more land than any other period.", 14, SMOKE)],
            [40, 280, 500, 350, dict(ch("clusteredBarChart", "Unit", A, "Million acres since 1878, by the unit in charge", filter=["Unit", unit], colors=["Unit", hot(unit, {u: ORANGE for u in unit})]), ink=SMOKE, muted="#E3BFA0")]]),
        dict(key="causes", tab="Causes", free=[
            [76, 166, 690, 392, ch("clusteredBarChart", "Cause", A, "Million acres burned, by known cause", filter=["Cause", KNOWN], colors=["Cause", hot(KNOWN, {"Lightning": "#D4501F", "Power lines": "#D4501F"})], title_size=16)],
            [800, 36, 220, 84, kpi("Acres, average power line fire", 52, RUST)],
            [804, 118, 330, 64, text("acres in the average fire from a power line,\nthe most of all known causes.", 13, INK, bold=True)],
            [86, 556, 660, 30, text("The cause is not known or only \"miscellaneous\" for 60% of all fires.", 13, INK, bold=True)]]),
        dict(key="giants", tab="Giants", free=[
            [38, 288, 270, 170, text("fires of 100,000 acres\nor more, out of 23,257.\nThey burned 25% of\nall the land, and 19\nof them came\nsince 2020.", 16, SMOKE)],
            [452, 76, 440, 496, ch("clusteredBarChart", "Fire_label", "Burned acres", "The twelve largest, in acres", filter=["Fire_label", top], also=["Size_band", ["6 100,000 or more"]], colors=["Fire_label", hot(top, {t: "#D4501F" for t in top if int(t[-4:]) >= 2020})], units=1, title_size=16)],
            [912, 200, 300, 372, ch("clusteredColumnChart", "Period", "Fires", "Giants by period", filter=["Size_band", ["6 100,000 or more"]], colors=["Period", hot(list(ERA), {"5 Since 2020": "#D4501F"})], sort=order("Period"), units=1)],
            [920, 84, 290, 100, text("Orange: since 2020.\nThe largest, August Complex, burned\nabout a million acres on its own.", 14, INK)]]),
        dict(key="season", tab="Months", free=[
            [66, 136, 1148, 268, ch("clusteredColumnChart", "Month_started", A, "Million acres by the month the fire started", filter=known, colors=["Month_started", hot(MONTH, {m: "#D4501F" for m in ("07 Jul", "08 Aug", "09 Sep")})], sort=order("Month_started"), title_size=14)],
            [84, 442, 700, 174, ch("clusteredColumnChart", "Month_started", "Fires", "Fires on the list, by month", filter=known, colors=["Month_started", hot(MONTH, {})], sort=order("Month_started"), units=1)],
            [830, 454, 350, 150, text("Fires that began in July, August or\nSeptember burned 75% of the land with\na known month. October has a third of\nthe fires of August, but they are\nalmost as large on average.", 14, INK)]]),
    ]


OP = OLD["P"]["CaliforniaFires"]
P = {"CaliforniaFires": dict(OP, pages=pages, style="ember_poster", m=OP["m"] + ['Acres, average power line fire=CALCULATE(AVERAGE({T}[Acres]), KEEPFILTERS({T}[Cause] = "Power lines"))|#,0'])}
