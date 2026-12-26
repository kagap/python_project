"""Round 26: the stolen bicycles of Toronto again, as notices on a hoarding (data, measures and texts of round 21)."""
import runpy; from pathlib import Path
import pandas as pd
from pages1 import ch

q = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_BikeTheftsToronto.py"))
old, PAINT, FULL, MAKES = q["P"]["BikeTheftsToronto"], q["PAINT"], q["FULL"], q["MAKES"]
INK, RED = "#141414", "#D3202B"
BAND = {"1 One or two": "#FFFFFF", "2 3 to 9": "#3E9A4B", "3 10 to 29": "#1D5A33", "4 30 to 99": "#141414", "5 100 or more": RED}
one = lambda c, v, hot=(), base=INK: [c, {x: RED if x in hot else base for x in v}]


def pages(clean):
    d = pd.read_csv(clean / "bikes.csv", keep_default_na=False, low_memory=False)
    n, back = len(d), int((d.Status == "Recovered").sum())
    full = d[d.Year_no < 2026].Month_stolen.value_counts()
    jul, feb, black, home = full["07 Jul"], full["02 Feb"], (d.Colour == "Black").mean(), (d.At_home == "At home").mean()
    top = d.Neighbourhood.value_counts().index[0]
    soon = d.Reported_after.isin(["1 Same day", "2 Next day"]).mean()
    print("BikeTheftsToronto", dict(n=n, back=back, share=back / n, july=jul, feb=feb, times=jul / feb, black=black, home=home, top=top, soon=soon))
    assert full.idxmax() == "07 Jul" and full.idxmin() == "02 Feb" and 6 < jul / feb < 6.5 and .33 < black < .34 and .45 < home < .46 and .0095 < back / n < .0105 and .55 < soon < .6
    y, months, hours = list(range(2014, 2027)), sorted(full.index), sorted(d.Hour_no.unique().tolist())
    makes, place = MAKES[:10], list(d.Place.unique())
    return [
        dict(key="missing", tab="Missing", facts=dict(back=f"only {back} in all came back!"), free=[
            [74, 466, 350, 136, dict(kind="kpi", m="Bikes", size=140, color=INK, font="Impact", label=False)],
            [872, 58, 346, 526, dict(ch("clusteredBarChart", "Year_no", "Bikes", "Bikes by year (2026 to September)", colors=one("Year_no", y), units=1, sort=["c", "Year_no", "Ascending"]), title_size=11)]]),
        dict(key="where", tab="Where", facts=dict(a="almost half", b="taken at home"), free=[
            [58, 116, 790, 484, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="One dot is a square of about 360 metres, by the bikes stolen there", filter=["Cell_band", list(BAND)], ranges=[[-79.705, -79.04], [43.575, 43.845]], colors=BAND, axes=False, title_size=12)],
            [904, 72, 320, 516, dict(ch("clusteredBarChart", "Place", "Bikes", "The kind of place", units=1, colors=one("Place", place, ["Apartment building", "House", "Shed, yard or garage"])), title_size=13)]]),
        dict(key="when", tab="When", facts=dict(lines=["is the worst month: six", "times as many bikes go", "as in February.", "Lock it twice."]), free=[
            [440, 48, 780, 310, dict(ch("clusteredColumnChart", "Month_stolen", "Bikes", "Stolen bikes by month, reports of 2014 to 2025", filter=FULL, colors=one("Month_stolen", months, ["07 Jul"]), units=1, sort=["c", "Month_stolen", "Ascending"]), title_size=14)],
            [440, 372, 780, 226, dict(ch("clusteredColumnChart", "Hour_no", "Bikes", "By hour of the theft: six in the evening leads (0 and 12 are often a guess)", units=1, labels=False, colors=one("Hour_no", hours, [18])), title_size=12)]]),
        dict(key="describe", tab="Which", facts=dict(lines=["One stolen bike in three", "is black. No other colour", "comes close."]), free=[
            [512, 46, 420, 554, dict(ch("clusteredBarChart", "Colour", "Bikes", "Every bar in the colour of its bikes", filter=["Colour", list(PAINT)], colors=["Colour", PAINT], units=1), title_size=13)],
            [978, 92, 248, 500, dict(ch("clusteredBarChart", "Make", "Bikes", "The makes named most", filter=["Make", makes], colors=one("Make", makes), units=1), title_size=12)]]),
        dict(key="found", tab="Found", facts=dict(one="one in 100", sum=f"{back} of {n:,} bikes are marked as recovered.", rest="One bike here stands for 414 in the list."), free=[
            [680, 46, 544, 252, dict(ch("clusteredColumnChart", "Year_no", "Bikes recovered", "Recovered bikes by year of the report", colors=one("Year_no", y, y), units=1), title_size=13)],
            [682, 344, 542, 256, dict(ch("clusteredColumnChart", "Reported_after", "Bikes", "How long until the police were told", colors=one("Reported_after", sorted(d.Reported_after.unique())), units=1, sort=["c", "Reported_after", "Ascending"]), title_size=13)]]),
    ]


P = {"BikeTheftsToronto": dict(old, pages=pages, style="missing_poster", about=old["about"] + " The numbers in the drawn headlines count all rows, so the filters do not change them. The notices are drawn, no real bike or owner is shown.")}
