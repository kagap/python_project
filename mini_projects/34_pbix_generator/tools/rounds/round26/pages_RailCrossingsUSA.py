"""Round 26: accidents at the level crossings of the USA again, on a highway at dusk with sign plates (data and measures of round 22)."""
import runpy
import sys
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "round18")]
from pages1 import ch

OLD = runpy.run_path(str(R / "round22" / "pages_RailCrossingsUSA.py"))
INK, CREAM, YEL, RED, WHITE = "#17161F", "#FBF1DC", "#FFC629", "#E0312B", "#FFFFFF"
D100, part = "Killed per 100 accidents", lambda p: ["Part", [p]]
L = dict(labels=False)
BAND = {"1 Under 10": "#5C6FA8", "2 10 to 49": "#A9B9E8", "3 50 to 199": "#FFC629", "4 200 to 499": "#FF8A3C", "5 500 or more": "#FF4A3A"}
SPEED = dict(zip("01 Under 10,02 10 to 19,03 20 to 29,04 30 to 39,05 40 to 49,06 50 to 59,07 60 to 69,08 70 or more".split(","), (INK,) * 7 + ("#B3201B",)))
LIGHT = {"1 Day": YEL, "2 Dawn or dusk": "#F07B3F", "3 Dark": "#9DB9E8"}
HIT = {"Road user hit the train": "#A8271D", "Train hit the road user": "#2F4A63"}
WARN = {"Gates": "#D3241D", "Flashing lights": INK, "Crossbuck sign": "#FFFFFF", "Stop sign": "#2B5F8C", "No warning": "#8A7440", "Other": "#B9A673"}
ACT = {"Went around the gate": "#D3241D", "Went through the gate": "#D3241D", "Did not stop": INK, "Stopped, then went": INK, "Stopped on the crossing": INK}
USERS = ["Pedestrian", "Motorcycle", "Van", "Car", "Truck with trailer"]


def pages(clean):
    d = pd.read_csv(clean / "crossings.csv", low_memory=False, keep_default_na=False)
    top = list(d[d.Part == "Main"].astype({"Accidents_n": int}).groupby("State").Accidents_n.sum().nlargest(8).index)
    c = d[d.Part == "Crossings"].astype({"Open_crossings": int, "Accidents_5y": int}); c = c[c.Open_crossings >= 1000]
    rate = list(c.assign(r=c.Accidents_5y / c.Open_crossings).nlargest(5, "r").State)
    night, sign = dict(ink=CREAM, muted="#E9DDC6"), dict(ink=WHITE, muted=WHITE)
    one = lambda names, colour: dict.fromkeys(names, colour)
    return [
        dict(key="crossing", tab="Crossing", title="Road meets rail", free=[
            [590, 196, 170, 58, dict(kind="kpi", m="People killed", size=25, color=WHITE, ink=CREAM, muted=CREAM, label_size=11)],
            [770, 196, 170, 58, dict(kind="kpi", m="People injured", size=25, color=WHITE, ink=CREAM, muted=CREAM, label_size=11)],
            [582, 258, 672, 226, dict(ch("columnChart", "Year_no", "Accidents", "Accidents by year: 13,557 in 1978, 2,274 in 2025 (2026 to September)", filter=part("Main"), colors=["Part", {"Main": YEL}], full=True, years=[1974, 2027], **L), title_size=13, **night)]]),
        dict(key="map", tab="Map", title="Lights on the map", free=[
            [352, 20, 912, 588, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Accidents since 1975 in each square of half a degree, where the position is known", ranges=[[-125, -66], [24, 50]], colors=BAND, filter=part("Map"), title_size=13, axes=False, **night)],
            [36, 114, 290, 238, dict(ch("clusteredBarChart", "State", "Accidents", "Accidents, 1975 to 2026", filter=["State", top], colors=["State", one(top, YEL)], units=1), title_size=11, **sign)],
            [36, 458, 290, 134, dict(ch("clusteredBarChart", "State", "Yearly accidents per 1,000 crossings", "A year per 1,000 crossings, 2021 to 2025", filter=["State", rate], colors=["State", one(rate, YEL)]), title_size=11, **sign)]]),
        dict(key="speed", tab="Speed", title="The speed of the train", free=[
            [396, 24, 862, 566, dict(ch("clusteredColumnChart", "Train_speed", D100, "Killed per 100 accidents, by the speed of the train in miles an hour", filter=["Train_speed", list(SPEED)], colors=["Train_speed", SPEED], sort=["c", "Train_speed", "Ascending"]), title_size=17, muted=INK)],
            [54, 398, 302, 194, dict(ch("clusteredBarChart", "Road_user", D100, "Killed per 100: five road users", filter=part("Users"), also=["Road_user", USERS], colors=["Road_user", dict(one(USERS, INK), Pedestrian="#B3201B")]), title_size=12, muted=INK)]]),
        dict(key="night", tab="Night", title="In the dark", free=[
            [60, 140, 684, 390, dict(ch("columnChart", "Hour_text", "Accidents", "Accidents by the hour of the day and the light", series="Light", filter=part("Clock"), also=["Light", list(LIGHT)], colors=["Light", LIGHT], full=True, sort=["c", "Hour_text", "Ascending"], **L), title_size=15, **night)],
            [846, 304, 420, 228, dict(ch("hundredPercentStackedBarChart", "Light", "Accidents", "Who hit whom, by the light", series="Who_hit", filter=["Who_hit", list(HIT)], also=["Light", list(LIGHT)], colors=["Who_hit", HIT], sort=["c", "Light", "Ascending"], **L), title_size=13, muted=INK)]]),
        dict(key="gates", tab="Gates", title="At the gate", free=[
            [52, 226, 690, 376, dict(ch("hundredPercentStackedColumnChart", "Period", "Accidents", "Accidents by the main warning at the crossing", series="Warning", filter=part("Action"), colors=["Warning", WARN], sort=["c", "Period", "Ascending"], **L), title_size=15, muted=INK)],
            [784, 250, 444, 330, dict(ch("clusteredBarChart", "Action", D100, "Killed per 100 accidents, by what the road user did", filter=["Action", list(ACT)], colors=["Action", ACT]), title_size=13, muted=INK)]]),
    ]


P = {"RailCrossingsUSA": dict(OLD["P"]["RailCrossingsUSA"], pages=pages, style="signal_lamp")}
