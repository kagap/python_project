"""Round 26: marriages and divorces in Europe again, in paper lace (data, measures and texts of round 22)."""
import runpy
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "round18")]
import pandas as pd
from pages1 import ch

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_WeddingsEurope.py"))["P"]["WeddingsEurope"]
RASP, SAGE, PLUM, GREEN, GOLD, RUST = "#A8204E", "#7F986B", "#43182F", "#1F5A4C", "#D79A2B", "#D9744A"
REGION = {"Centre": GOLD, "East and Balkans": RUST, "North": GREEN, "South": RASP, "West": SAGE}
AGE = dict(zip(("1 Under 20", "2 20 to 24", "3 25 to 29", "4 30 to 34", "5 35 to 39", "6 40 and older"), ("#F0B79A", "#E08A6A", RASP, "#6E1F45", SAGE, GREEN)))
LA, EU, CY = ["Part", ["Latest"]], ["Part", ["European Union"]], ["Part", ["Country and year"]]
L = dict(labels=False)
up = ["c", "Year_no", "Ascending"]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "weddings.csv", keep_default_na=False, na_values=[""], low_memory=False)
    l = d[d.Part == "Latest"].set_index("Country")
    def ends(m, a, b):
        s = l[m].dropna().sort_values(ascending=False, kind="stable")
        return list(s.index[:a]) + list(s.index[-b:])
    reg = lambda n: ["Country", {c: REGION[l.Region[c]] for c in n}]
    wed, bride, div, out = ends("Marriage_rate", 6, 6), ends("Bride_age", 8, 8), ends("Divorce_rate", 6, 6), ends("Outside_pct", 7, 7)
    line = lambda **k: ["Country", k]
    return [
        dict(key="half", tab="Half", title="Half of the weddings are gone", free=[
            [192, 272, 360, 296, dict(ch("lineChart", "Year_no", ["EU marriages per 1,000 by year", "EU divorces per 1,000 by year"], "Per 1,000 people in the EU", filter=EU, years=[1964, 2024], sort=up, **L), title_size=14)],
            [768, 610, 210, 84, dict(kind="kpi", m="EU divorces per 1,000", size=30, color="#F3AE8B", ink="#FFFFFF", muted="#FFFFFF", label_size=11, prec=True)],
            [990, 610, 240, 84, dict(kind="kpi", m="EU births outside marriage (%)", size=30, color="#F3AE8B", ink="#FFFFFF", muted="#FFFFFF", label_size=11, prec=True)]]),
        dict(key="rush", tab="1989", title="The year the Swedes ran to the altar", free=[
            [440, 158, 660, 104, txt("In a single year the rate rose from 5.2 to 12.8 weddings per 1,000\npeople, and a year later it was 4.7. The rules for widows' pensions\nwere about to change. Hungary had a rush of its own, up to 7.4 in 2021.", 15, ink=PLUM)],
            [28, 332, 800, 326, dict(ch("lineChart", "Year_no", "Marriages per 1,000", "Weddings per 1,000 people, 1960 to 2024", series="Country", filter=CY, also=["Country", ["Sweden", "Poland", "Hungary", "Italy"]], colors=line(Sweden=RASP, Poland=GOLD, Hungary=GREEN, Italy=SAGE), years=[1960, 2024], sort=up, **L), title_size=14)],
            [850, 332, 410, 326, dict(ch("clusteredBarChart", "Country", "Marriages per 1,000, latest", "The most and the fewest, latest year", filter=LA, also=["Country", wed], colors=["Country", {c: RASP if i < 6 else SAGE for i, c in enumerate(wed)}]), title_size=14)]]),
        dict(key="brides", tab="Brides", title="Age at the first wedding", free=[
            [112, 266, 372, 440, dict(ch("clusteredBarChart", "Country", "Age of brides, latest", "Mean age at the first wedding", filter=LA, also=["Country", bride], colors=["Country", {c: RASP if i < 8 else SAGE for i, c in enumerate(bride)}]), title_size=14)],
            [624, 318, 600, 358, dict(ch("hundredPercentStackedColumnChart", "Year_no", "First marriages", "Poland: women who marry for the first time, by age", series="Age_group", filter=["Part", ["First marriages by age"]], also=["Country", ["Poland"]], colors=["Age_group", AGE], years=[1992, 2025], **L), title_size=14)]]),
        dict(key="divorce", tab="Divorce", title="After four years", free=[
            [96, 284, 580, 358, dict(ch("clusteredColumnChart", "Years_married", "Divorces in 2023 by year of marriage", "Divorces of 2023 by years married, 24 countries", filter=["Part", ["Divorces by single year"]], years=[0, 30], **L), title_size=14)],
            [796, 272, 420, 366, dict(ch("clusteredBarChart", "Country", "Divorces per 1,000, latest", "Per 1,000 people: the most and the fewest", filter=LA, also=["Country", div], colors=["Country", {c: RASP if i < 6 else SAGE for i, c in enumerate(div)}]), title_size=14)],
            [650, 104, 510, 90, txt("More couples divorce after four years of\nmarriage than after any other number of years.", 16, ink="#FCF6EA")]]),
        dict(key="children", tab="Children", title="Children without a wedding", free=[
            [40, 276, 540, 66, txt("of all children in the EU are born to parents who are not\nmarried. In 2000 it was 25%.", 16, ink=PLUM)],
            [36, 350, 520, 358, dict(ch("clusteredBarChart", "Country", "Births outside marriage, latest", "Births outside marriage, % of all births", filter=LA, also=["Country", out], colors=["Country", {c: RASP if i < 7 else SAGE for i, c in enumerate(out)}]), title_size=14)],
            [866, 376, 392, 332, dict(ch("lineChart", "Year_no", "Births outside marriage", "Hungary turned back (% of births)", series="Country", filter=CY, also=["Country", ["Sweden", "Hungary", "Italy", "Poland"]], colors=line(Sweden=RASP, Poland=GOLD, Hungary=GREEN, Italy=SAGE), years=[1960, 2024], sort=up, **L), title_size=14)]]),
    ]


GRID = " The regions were chosen by the author. The first picture sets the countries out on a simple grid made by the author; it is not an exact map."
assert GRID in old["about"]
P = {"WeddingsEurope": dict(old, pages=pages, style="lace_paper", about=old["about"].replace(GRID, " The regions in the table were chosen by the author. The change of the Swedish pension rules is background from general knowledge, not from these data."))}
UNUSED = ("West to east", "South to north", "Countries", "EU rate in 1964", "Divorces", "Mean age of brides")          # so that the list of measures fits on the page About
P["WeddingsEurope"]["m"] = [m for m in old["m"] if m.split("=")[0] not in UNUSED]
