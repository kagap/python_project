"""Round 26: the meteors of 2025 again, as a long exposure of the night sky (data and texts of round 21)."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import heat

R = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_MeteorShowers.py"))
OLD, PART, TWO, MONTH = R["P"]["MeteorShowers"], R["PART"], R["TWO"], R["MONTH"]
SRC = dict(R["SRC"], **{"No known shower": "#5C69B8", "Another shower": "#B9C3EA"})
TEN = [k for k in SRC if k not in ("Another shower", "No known shower")]
FIVE = {k: SRC[k] for k in R["FIVE"]}
BAND = {"1 Under 20 km/s": "#6F9BFF", "2 20 to 29": "#4CC9F0", "3 30 to 39": "#8CF08C", "4 40 to 49": "#FFD93D", "5 50 to 59": "#FF9A4D", "6 60 or more": "#FF6B95"}
DUEL = {k: SRC[k] for k in TWO[1]}


def pages(clean):
    d = pd.read_csv(clean / "meteors.csv", keep_default_na=False, low_memory=False); d.Meteors_n = pd.to_numeric(d.Meteors_n).fillna(0)
    b = d[d.Part.eq("By day")]; day = b.groupby(["Month_name", "Day_text"]).Meteors_n.sum(); two = day.nlargest(2); assert set(two.index) == {("12 Dec", "13"), ("12 Dec", "14")}
    hour = d[d.Part.eq("Hour")]; late = hour[pd.to_numeric(hour.Night_hour) >= 0].Meteors_n.sum() / hour.Meteors_n.sum(); assert .65 < late < .68
    x = b[b.Source.isin(TWO[1])].copy()
    for c in ("Speed_sum", "Fireballs_n"):
        x[c] = pd.to_numeric(x[c])
    g = x.groupby("Source")[["Meteors_n", "Speed_sum", "Fireballs_n"]].sum(); v = g.Speed_sum / g.Meteors_n; fb = g.Fireballs_n * 1000 / g.Meteors_n
    assert 7.5 < fb["Perseids"] / fb["Geminids"] < 8.5 and v["Perseids"] > 1.7 * v["Geminids"]
    share = b[b.Source.ne("No known shower")].groupby("Month_name").Meteors_n.sum() / b.groupby("Month_name").Meteors_n.sum(); assert share.max() < .5 and round(share["02 Feb"], 2) == .06
    num = dict(all=f"{int(b.Meteors_n.sum()):,}")
    small = dict(labels=False)
    return [
        dict(key="sky", tab="Sky", num=num, free=[
            [624, 36, 580, 580, dict(kind="map", cell="Cell", m=["Round the pole", "From the pole"], series="Source", title="", ranges=[[-170, 170], [-170, 170]], colors=SRC, filter=PART("Sky"), axes=False, legend=False)],
            [36, 252, 500, 384, ch("clusteredBarChart", "Source", "Meteors", "Ten famous showers, in the colours of the map", filter=["Source", TEN], colors=["Source", SRC], units=1)]]),
        dict(key="nights", tab="Nights", free=[
            [60, 160, 1160, 296, heat("Month_name", "Day_text", "Thousand meteors", f"Thousand meteors on each day of 2025 (UTC). 13 and 14 December: {int(two.sum()):,} together", [12, 31], filter=PART("By day"), size=10, first=70)],
            [60, 464, 820, 174, ch("clusteredColumnChart", "Month_name", "Share from a known shower", "Share of meteors that belong to a known shower", filter=PART("By day"), colors=["Month_name", {k: "#5FF0CF" if k in ("08 Aug", "12 Dec") else "#8D99CC" for k in MONTH}], sort=["c", "Month_name", "Ascending"])],
            [910, 500, 320, 110, dict(kind="text", text="Even in December more than half\nof the meteors belong to no known\nshower. In February it is 94 in 100.", size=14)]]),
        dict(key="duel", tab="Duel", free=[
            [44, 262, 300, 90, dict(kind="text", text="Fast and bright: eight times\nas many fireballs.\nBest day: 12 August.", size=15)],
            [936, 262, 300, 90, dict(kind="text", text="Slower, but there are more\nof them.\nBest day: 14 December.", size=15, align="right")],
            [400, 190, 236, 170, ch("clusteredColumnChart", "Source", "Average speed (km/s)", "Average speed (km/s)", filter=TWO, colors=["Source", DUEL])],
            [650, 190, 236, 170, ch("clusteredColumnChart", "Source", "Fireballs in 1,000 meteors", "Fireballs in 1,000 meteors", filter=TWO, colors=["Source", DUEL])],
            [44, 366, 1192, 272, ch("lineChart", "Peak_day", "Meteors around the peak", "Meteors by day; 0 is the best day of each shower", series="Source", filter=PART("Duel"), colors=["Source", DUEL], years=[-9, 7], **small)]]),
        dict(key="speed", tab="Speed", free=[
            [262, 24, 980, 380, dict(kind="map", cell="Cell", m=["Across", "Up"], series="Speed_band", title="The sky seen from the moving Earth, in degrees: we fly towards 0, and there the meteors are fastest", ranges=[[-180, 180], [-80, 90]], colors=BAND, filter=PART("Earth view"))],
            [262, 416, 560, 222, ch("columnChart", "Speed_no", "Meteors by speed and light", "Meteors by speed (km/s): two humps, slow and fast", series="Big_five", filter=PART("Speed"), colors=["Big_five", FIVE], years=[8, 76], **small)],
            [850, 416, 392, 222, ch("clusteredColumnChart", "Speed_band", "Average seconds of light", "Slow ones shine longer: average seconds", filter=PART("Speed"), also=["Speed_band", list(BAND)], colors=["Speed_band", BAND])]]),
        dict(key="midnight", tab="Midnight", free=[
            [276, 240, 728, 398, ch("columnChart", "Night_hour", "Meteors by hour", "Meteors by hours from midnight, local solar time", series="Big_five", filter=PART("Hour"), colors=["Big_five", FIVE], years=[-7, 7], **small)],
            [36, 420, 220, 200, dict(kind="text", text="In the evening a meteor has\nto catch up with the Earth.\nIn the morning we meet it\nhead on, so more of them\nshine, and faster.", size=13)],
            [1020, 380, 236, 256, ch("lineChart", "Night_hour", "Speed without showers (km/s)", "Speed without showers (km/s)", filter=PART("Hour"), also=["Hour_text", ["18:00", "19:00", "20:00", "21:00", "22:00", "23:00", "00:00", "01:00", "02:00", "03:00", "04:00", "05:00"]], years=[-6, 5], **small)]]),
    ]


P = {"MeteorShowers": dict(OLD, pages=pages, style="long_exposure", about=OLD["about"] + " On the first page the sky is drawn flat around its north pole: the distance from the middle is the distance from the pole, so the southern sky is stretched. The headlines and the sentences beside the charts are for all the data and do not follow the filters.",
    m=OLD["m"] + ["Round the pole=AVERAGEX({T}, (90 - {T}[Y]) * COS({T}[X] * PI() / 180))|0.0", "From the pole=AVERAGEX({T}, (90 - {T}[Y]) * SIN({T}[X] * PI() / 180))|0.0"])}
