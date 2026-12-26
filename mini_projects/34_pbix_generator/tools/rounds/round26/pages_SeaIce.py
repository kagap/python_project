"""Round 26: the sea ice again, on one floe that shrinks from page to page. Measures and texts come from round 22."""
import runpy
import sys
from pathlib import Path

from pages1 import ch

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3]))
OLD = runpy.run_path(str(HERE.parents[1] / "round22" / "pages_SeaIce.py"))["P"]["SeaIce"]
BAND = {k: v[1] for k, v in runpy.run_path(str(HERE.parents[3] / "styles" / "melt_line.py"))["BANDS"].items()}
INK, RED, FOAM, SOFT = "#0A2740", "#E0392B", "#DCEFF6", "#A9CBDA"
DEC = {"1970s": "#A9C9D9", "1980s": "#6FA9C8", "1990s": "#3B82B2", "2000s": "#1C4E80", "2010s": "#F0886C", "2020s": "#D42E22"}
KIND = {"Record high": "#2A6FA8", "Record low": RED}
WATER = dict(ink=FOAM, muted=SOFT, title_size=12)                       # a chart in the dark water
ICE = dict(ink=INK, muted="#3F5B70", title_size=13)
part = lambda p: ["Part", [p]]
pole = lambda p: ["Pole", [p]]
text = lambda t, size=13, ink=FOAM, **k: dict(kind="text", text=t, size=size, ink=ink, **k)
kpi = lambda m, size, color, **k: dict(kind="kpi", m=m, size=size, color=color, font="Bahnschrift", label=False, **k)
Y, MONTHS, L = dict(years=[1978, 2027]), dict(years=[1, 13]), dict(labels=False)
SEAS = ["Barents Sea", "Kara Sea", "Chukchi Sea", "East Siberian Sea", "Laptev Sea", "Beaufort Sea", "Central Arctic"]


def pages(clean):
    return [
        dict(key="calendar", tab="Calendar", free=[
            [85, 40, 640, 640, dict(kind="map", cell="Cell", m=["Across", "Up"], series="Band", title="", filter=part("Cell"), also=pole("Arctic"), ranges=[[-63, 63], [-63, 63]], colors=BAND, axes=False, legend=False)],
            [846, 172, 254, 112, text("Arctic ice, a ring for each year:\n1979 inside, 2026 at the edge.\nA dot is six days, compared with\n1981 to 2010.", 13)],
            [838, 462, 262, 226, dict(ch("lineChart", "Year_no", "Difference from the average", "Arctic, average of the year (million km²)", series="Pole", filter=part("Cell"), also=pole("Arctic"), colors=["Pole", {"Arctic": "#FF6A55"}], **Y, **L), legend=False, **dict(WATER, title_size=11))]]),
        dict(key="september", tab="September", free=[
            [395, 30, 612, 500, dict(ch("columnChart", "Year_no", "Smallest day", "Arctic ice on the smallest day of each year: 6.90 million km² in 1979, 4.57 in 2026", series="Decade", filter=part("Year"), also=pole("Arctic"), colors=["Decade", DEC], **Y, **L), **ICE)],
            [28, 172, 240, 112, kpi("Arctic smallest day", 80, "#FF6A55")],
            [24, 288, 256, 150, text("million km² on 16 September 2012,\nthe smallest day of all.\nSince 2007 no year has kept more\nthan 5.05. Before 2007 no year\nfell below 5.31.", 12.5)],
            [24, 462, 318, 236, dict(ch("lineChart", "Month_pos", "Ice (million km²)", "2012 and the 1980s, months 1 to 12 (million km²)", series="Curve", filter=["Curve", ["1980s", "Year 2012"]], also=pole("Arctic"), colors=["Curve", {"1980s": "#8CC6DA", "Year 2012": "#FF6A55"}], **MONTHS, **L), **dict(WATER, title_size=10))]]),
        dict(key="south", tab="South", free=[
            [455, 196, 562, 490, dict(ch("lineChart", "Month_pos", "Ice (million km²)", "Antarctic ice through the year, month 1 to 12 (million km²)", series="Curve", filter=["Curve", ["1980s", "Year 2014", "Year 2023"]], also=pole("Antarctic"), colors=["Curve", {"1980s": "#8FA9B8", "Year 2014": "#17508F", "Year 2023": RED}], **MONTHS, **L), **ICE)],
            [24, 172, 350, 116, text("20.20 million km² in September 2014:\nthe largest cover since 1978.\nIn February 2023 only 1.85 were left:\nthe smallest.", 13)],
            [24, 330, 330, 350, dict(ch("columnChart", "Year_no", "Smallest day", "Antarctic, smallest day: 2.91 in 1979, 2.56 in 2026", series="Pole", filter=part("Year"), also=pole("Antarctic"), colors=["Pole", {"Antarctic": "#FF6A55"}], **Y, **L), legend=False, **dict(WATER, title_size=11))]]),
        dict(key="records", tab="Records", free=[
            [84, 172, 278, 390, dict(ch("clusteredColumnChart", "Decade", "Days with the record", "Record days by decade", series="Kind", filter=part("Record"), also=pole("Arctic"), colors=["Kind", KIND], units=1, sort=["c", "Decade", "Ascending"]), **ICE)],
            [444, 182, 278, 390, dict(ch("clusteredColumnChart", "Decade", "Days with the record", "Record days by decade", series="Kind", filter=part("Record"), also=pole("Antarctic"), colors=["Kind", KIND], units=1, sort=["c", "Decade", "Ascending"]), **ICE)],
            [794, 246, 300, 82, text("For each day of the calendar one year\nsince 1979 holds the record high and\none the record low.", 12.5)],
            [796, 338, 296, 346, dict(ch("clusteredBarChart", "Year_label", "Record low days", "Arctic: years with the most record lows (days)", series="Pole", filter=["Year_label", OLD_TOP(clean)], also=pole("Arctic"), units=1, colors=["Pole", {"Arctic": "#FF6A55"}]), legend=False, **dict(WATER, title_size=11))]]),
        dict(key="seas", tab="Seas", free=[
            [472, 150, 530, 420, dict(ch("clusteredBarChart", "Region", "September change", "Ice in September, 2020s against the 1980s", filter=["Region", SEAS], colors=["Region", {s: RED if s == "Barents Sea" else "#5E9BC0" for s in SEAS}]), **ICE)],
            [24, 172, 350, 92, text("In September the Barents Sea has lost\n97% of the ice it had in the 1980s.\nThe Central Arctic has lost only 8%.", 13)],
            [24, 330, 350, 350, dict(ch("clusteredColumnChart", "Decade", "Against the 1980s", "All months together, 1980s = 100%", series="Region", filter=["Region", ["Barents Sea", "Central Arctic"]], colors=["Region", {"Barents Sea": "#FF6A55", "Central Arctic": "#8CC6DA"}], sort=["c", "Decade", "Ascending"]), **dict(WATER, title_size=11))]]),
    ]


def OLD_TOP(clean):
    import pandas as pd
    d = pd.read_csv(clean / "seaice.csv", low_memory=False, keep_default_na=False)
    d = d[(d.Part == "Record") & (d.Pole == "Arctic") & (d.Kind == "Record low")]
    return list(d.assign(n=d.Record_days.astype(int)).nlargest(8, "n").Year_label)


A = OLD["about"]
i, j = A.index("In the calendar every dot"), A.index("The page Records")
A = A[:i] + "In the calendar every dot is six days of one year, compared with the average of 1981 to 2010 for the same days; the year is the distance from the middle, the time of the year is the angle, clockwise from January. Every second year is turned by three days, so that the dots do not hide each other. " + A[j:] \
    + " The white floe on the five chart pages is drawn to one scale: its area is the Arctic ice on the lowest day of the year, averaged over one decade, from 7.0 million km² in the 1980s to 4.4 in the 2020s."
# every second year is turned by half a dot step (three days), so that the dots do not fall into spokes
TURN = "2 * PI() * (AVERAGE({T}[Month_pos]) - 1 + 0.0984 * MOD(ROUND(AVERAGE({T}[Year_no]), 0), 2)) / 12"        
P = {"SeaIce": dict(OLD, pages=pages, style="melt_line", about=A,
                    m=OLD["m"] + [f"Across=(AVERAGE({{T}}[Year_no]) - 1965) * SIN({TURN})|0.0", f"Up=(AVERAGE({{T}}[Year_no]) - 1965) * COS({TURN})|0.0"])}
