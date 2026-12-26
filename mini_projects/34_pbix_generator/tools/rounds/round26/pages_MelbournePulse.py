"""Round 26: the walkers of Melbourne again, as an isometric city (data, measures and texts of round 18)."""
import runpy; from pathlib import Path
import pandas as pd
from pages1 import ch

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round18" / "pages3.py"))["P"]["MelbournePulse"]
A, WORK, REST = "People an hour", "Working day, people an hour", "Weekend, people an hour"
NAVY, TERRA, GUM, OCHRE, CREAM = "#1E2F4F", "#C8553D", "#6F9A82", "#E5A73B", "#F6E7C8"
MONTHS = "January,February,March,April,May,June,July,August,September,October,November,December".split(",")
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "melbourne.csv", keep_default_na=False, low_memory=False)
    rate = lambda q: q.People_count.sum() / q.Hours_count.sum()
    g = rate(d.groupby(["Weekday", "Hour"])).unstack()
    hk = rate(d.groupby(["Hour", "Day_kind"])).unstack()
    s = rate(d.groupby("Sensor")).sort_values(ascending=False)
    tops = list(s.index[:15])
    n = (d[d.Hour < 6].groupby("Sensor").People_count.sum() / d.groupby("Sensor").People_count.sum()).sort_values(ascending=False)
    m = rate(d.groupby("Date")).iloc[1:-1]                                         # without the two months that are not complete
    lo, hi = m.idxmin(), m.idxmax()
    name = lambda q: f"{MONTHS[int(q[5:7]) - 1]} {q[:4]}"
    w8, r8, w0, r0 = hk.loc[8, "Working day"], hk.loc[8, "Weekend"], hk.loc[0, "Working day"], hk.loc[0, "Weekend"]
    peak = g.stack().idxmax()
    print("MelbournePulse", dict(total=d.People_count.sum(), sensors=d.Sensor.nunique(), peak=(peak, g.stack().max()), eight=(w8, r8, w8 / r8), midnight=(w0, r0, r0 / w0), top=s[:3].to_dict(), months=(lo, m[lo], hi, m[hi]), night=n[:3].to_dict()))
    assert 3 <= w8 / r8 < 3.15 and 2.7 < r0 / w0 < 3
    bands = {"1 Under 150 an hour": "#FFF9EA", "2 150 to 400": OCHRE, "3 400 to 900": TERRA, "4 Over 900": NAVY}
    white = dict(ink=CREAM, muted=CREAM)
    return [
        dict(key="week", tab="Week", towers=g.values.tolist(), top=float(g.values.max()), free=[
            [640, 470, 480, 224, dict(ch("clusteredColumnChart", "Weekday", A, "People an hour by day of the week", units=1, colors=["Weekday", {x: TERRA if x[0] in "67" else NAVY for x in g.index}]), title_size=12)],
            [40, 206, 230, 74, dict(kind="kpi", m="People counted", size=24, color=TERRA, label_size=11)]]),
        dict(key="morning", tab="8 am", facts=dict(line1="For one walker at the weekend,", line2="there are three on a working day.", work=51, rest=17), free=[
            [40, 142, 1080, 466, dict(ch("clusteredColumnChart", "Hour", [WORK, REST], "People an hour at an average sensor, by hour of the day", units=1, labels=False), title_size=13)]]),
        dict(key="places", tab="Places", facts=dict(first=f"{s.iloc[0]:,.0f} an hour", what="walk past the west side of the Town Hall,", more="day and night together. It leads all 101 sensors."), free=[
            [54, 60, 588, 530, dict(ch("clusteredBarChart", "Sensor", A, "The fifteen busiest sensors, people an hour", filter=["Sensor", tops], units=1, colors=["Sensor", {x: TERRA if i == 0 else NAVY for i, x in enumerate(tops)}]), title_size=13)],
            [704, 188, 412, 432, dict(kind="map", cell="Sensor", m=["Longitude", "Latitude"], series="Busy_band", title="Where the sensors stand, by people an hour", ranges=[[144.925, 144.98], [-37.83, -37.79]], colors=bands, axes=False, title_size=12)]]),
        dict(key="months", tab="Months", facts=dict(big="Busy March, quiet June", small=f"{m[hi]:.0f} people an hour in {name(hi)}, {m[lo]:.0f} in {name(lo)}. June is winter here."), free=[
            [40, 150, 700, 440, dict(ch("clusteredColumnChart", "Month", A, "People an hour by month", units=1, labels=False), title_size=13)],
            [770, 330, 350, 260, dict(ch("lineChart", "Month", [WORK, REST], "Working days and weekends", labels=False), title_size=12)]]),
        dict(key="midnight", tab="Midnight", facts=dict(line=f"{r0:.0f} people an hour at the weekend, {w0:.0f} on a working day."), free=[
            [40, 164, 600, 250, dict(ch("clusteredColumnChart", "Hour", A, "People an hour from midnight to 6 in the morning", series="Day_kind", colors=["Day_kind", {"Working day": "#8FB3D9", "Weekend": "#E8745A"}], filter=["Hour", [0, 1, 2, 3, 4, 5]], units=1), **white)],
            [40, 426, 600, 270, dict(ch("clusteredBarChart", "Sensor", "Share at night", "Where the night counts most: share of people between midnight and 6", filter=["Sensor", list(n.index[:8])], colors=["Sensor", {x: "#FFD36B" for x in n.index[:8]}]), **white)]]),
    ]


ABOUT = old["about"] + " The towers of the first page and the numbers in the drawn headlines are drawn from all rows, so the filters do not change them."
P = {"MelbournePulse": dict(old, pages=pages, style="pulse_city", about=ABOUT)}
