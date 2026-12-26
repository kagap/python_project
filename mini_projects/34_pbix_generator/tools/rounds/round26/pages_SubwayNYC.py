"""Round 26: the New York subway again, on the tiled wall of an old station (data, measures and texts of round 19). First prep_SubwayNYC.py, after gen.py finish_fx.py."""
import runpy
import sys; from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch
from pages2 import heat

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round19" / "pages_SubwayNYC.py"))
LINE = OLD["LINE"]
INK, CREAM, TEAL, OCHRE, WINE = "#1B2A2E", "#FBF5E6", "#14655F", "#B4700F", "#8E2A3C"
txt = lambda t, size=14, ink=CREAM, **k: dict(kind="text", text=t, size=size, ink=ink, **k)
kpi = lambda m, size=26, color=CREAM: dict(kind="kpi", m=m, size=size, color=color, ink=CREAM, label=False, font="Arial")
flat = dict(general=dict(responsive=False))


def pages(clean):
    d = pd.read_csv(clean / "subway_short.csv", low_memory=False, keep_default_na=False)
    q = d[d.Part == "Day"].assign(n=lambda v: v.Riders_sum.astype(float))
    n = q.groupby("Stop").n.sum().sort_values(ascending=False)
    col = {s: LINE[c] for s, c in q.groupby("Stop").Line_colour.first().items()}
    pick = lambda s: ["Stop", {w: col[w] for w in s}]
    top, low = list(n.index[:16]), list(n.index[-9:])
    one = [c for c in LINE if c in set(q.Line_colour) and c not in ("Several colours", "Shuttle S")]
    D, R, F = ["Part", ["Day"]], ["Part", ["Rhythm"]], ["Part", ["Fare"]]
    two = ["Week_part", {"Monday to Friday": TEAL, "Weekend": OCHRE}]
    hours = lambda title, line=None, **k: dict(ch("lineChart", "Hour", "Riders in an hour", title, series="Week_part", filter=R, colors=two, years=[0, 23], labels=False, **({"also": ["Line_colour", [line]]} if line else {})), title_size=14, chart_size=13, fx=dict(flat, lineStyles=dict(strokeWidth=4)), **k)
    return [
        dict(key="rides", tab="Rides", free=[
            [726, 122, 508, 514, dict(kind="map", cell="Station", m=["Longitude", "Latitude"], series="Line_colour", title="", ranges=[[-74.225, -73.735], [40.56, 40.92]], colors=LINE, filter=D, axes=False, legend=False, fx=dict(bubbles=dict(bubbleSize=-3)))],
            [48, 372, 396, 264, dict(ch("clusteredBarChart", "Borough", "Riders", "Rides by borough", filter=D, units=1), title_size=15, chart_size=14, fx=dict(flat, dataPoint=dict(fill=TEAL), labels=dict(labelPosition="OutsideEnd"), valueAxis=dict(end=92000000)))],
            [486, 380, 196, 28, txt("On a working day", 16)], [486, 406, 196, 40, kpi("Riders on a working day")],
            [486, 458, 196, 28, txt("On a weekend day", 16)], [486, 484, 196, 40, kpi("Riders on a weekend day")],
            [486, 548, 200, 100, txt("November 2026, in all:\n108,198,516 rides at\n426 station complexes", 14)]]),
        dict(key="stations", tab="Stations", free=[
            [50, 42, 650, 594, dict(ch("clusteredBarChart", "Stop", "Riders", "The 16 busiest stations, rides in the month", filter=["Stop", top], colors=pick(top), units=1), title_size=16, chart_size=14, fx=dict(flat, categoryAxis=dict(maxMarginFactor=45)))],
            [756, 384, 478, 254, dict(ch("clusteredBarChart", "Stop", "Riders a day", "The quietest nine: riders a day", filter=["Stop", low], colors=pick(low), units=1), title_size=15, chart_size=12, fx=dict(flat, categoryAxis=dict(maxMarginFactor=50, innerPadding=20)))],
            [762, 309, 476, 50, txt("4,046,744 rides in all began here, at the Port Authority side too.\nBlack bars: lines of several colours meet.", 14)]]),
        dict(key="hours", tab="Hours", free=[
            [48, 134, 1188, 250, dict(heat("Weekday", "Hour_text", "Thousand riders in an hour", "Thousand riders who enter in an average hour", [7, 24], filter=R, first=134, size=13), title_size=15)],
            [48, 420, 740, 218, hours("Riders by hour: two peaks on weekdays, one hill at the weekend")],
            [840, 420, 390, 216, txt("The fullest hour of the week:\nTuesday at 17:00,\n460 thousand riders.\nThe emptiest:\nMonday at 2:00, 5 thousand.", 21)]]),
        dict(key="weekend", tab="Weekend", free=[
            [276, 40, 288, 292, hours("Stations of the L, riders by hour", "Grey L")],
            [276, 358, 288, 280, hours("Stations of the 4 5 6", "Green 4 5 6")],
            [656, 122, 578, 514, dict(ch("clusteredBarChart", "Line_colour", "Weekend against weekdays", "A weekend day as a share of a weekday, at stations with lines of one colour", filter=["Line_colour", one], colors=["Line_colour", LINE]), title_size=14, chart_size=15, fx=dict(flat, categoryAxis=dict(maxMarginFactor=40)))]]),
        dict(key="days", tab="Days", free=[
            [474, 224, 760, 414, dict(ch("columnChart", "Day_of_month", "Riders (million)", "Million riders on each day of November 2026", series="Day_kind", filter=D, colors=["Day_kind", {"Working day": TEAL, "Weekend": OCHRE, "Thanksgiving": WINE}]), title_size=15, chart_size=13, fx=dict(flat, categoryAxis=dict(innerPadding=10), labels=dict(color="#FFFFFF", labelPosition="InsideEnd")))],
            [48, 378, 382, 260, dict(ch("clusteredColumnChart", "Hour", "Student share", "Students, share of riders by hour", filter=F, years=[-1, 24], labels=False), title_size=15, chart_size=13, fx=dict(flat, dataPoint=dict(fill=TEAL), valueAxis=dict(show=True)))],
            [384, 128, 304, 72, txt("Thanksgiving, 26 November:\n1,276,214 riders in all, 31% of an\naverage working day (4,145,078).", 14)]]),
    ]


OLDP = OLD["P"]["SubwayNYC"]
P = {"SubwayNYC": dict(OLDP, csv="subway_short.csv", pages=pages, style="subway_tile",
    about=OLDP["about"].replace("the page Lines compares", "the page Weekend compares").replace("the numbers of the first page leaves", "the first page and on the page Days leaves").replace(
        "One month does not show the seasons.", "Weekend rides fell sharply at a few stations: 77 St had 20,013 riders on Sunday 1 November and between 1,771 and 3,270 on the other weekend days. The data do not say why, so the low weekend share of the 4, 5 and 6 may hold for this month only. The one station of the shuttle with its own colour is left out of the chart of weekends. One month does not show the seasons."),
    source=OLDP["source"] + " Long names of three stations shortened on the axes.",
    m=OLDP["m"] + [next(m for m in OLDP["m"] if m.startswith("Riders in an hour=")).replace("Riders in an hour=DIVIDE(", "Thousand riders in an hour=DIVIDE(0.001 * ").replace("|#,0", "|0"),
                   'Riders (million)=DIVIDE(CALCULATE(SUM({T}[Riders_sum]), KEEPFILTERS({T}[Part] = "Day")), 1000000)|0.0',
                   'Student share=DIVIDE(CALCULATE(SUM({T}[Riders_sum]), KEEPFILTERS({T}[Part] = "Fare"), KEEPFILTERS({T}[Fare] = "Students")), CALCULATE(SUM({T}[Riders_sum]), KEEPFILTERS({T}[Part] = "Fare")))|0%'])}
