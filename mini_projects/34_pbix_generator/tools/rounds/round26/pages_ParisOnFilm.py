"""Round 26: Paris on film again, as a wall of torn posters (data, measures and texts of round 18)."""
import runpy; from pathlib import Path
from pages1 import ch
import pandas as pd
old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round18" / "pages3.py"))["P"]["ParisOnFilm"]

BLACK, RED, BLUE, PINK, GREY = "#151413", "#DF2A1B", "#1F50B0", "#F2648C", "#A9A295"
BANDS = {"1 1 to 4 shoots": "#CFC8B8", "2 5 to 14": "#98917F", "3 15 to 39": BLACK, "4 40 or more": RED}
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "films.csv", keep_default_na=False)
    top = list(d.Place.value_counts().index[:16])
    emily = list(d[d.Title == "Emily In Paris"].Place.value_counts().index[:12])
    months = sorted(d.Month_name.unique())
    days = sorted(d.Weekday.unique())
    cities = sorted(x for x in d.District.unique() if x != "Outside Paris")
    titles = list(d[d.Title != "Not stated"].Title.value_counts().index[:300])
    one = lambda col, vals, best, hot, rest=BLACK: [col, {v: hot if v in best else rest for v in vals}]
    return [
        dict(key="map", tab="The set", title="Paris is a film set", free=[
            [452, 36, 780, 566, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Shoots in each block of about 450 metres", ranges=[[2.235, 2.436], [48.809, 48.908]], colors=BANDS, axes=False, title_size=15, chart_size=12, fx={"bubbles": {"bubbleSize": 4}})],
            [1010, 560, 220, 62, txt("Red blocks saw 40\nshoots or more.", 12)]]),
        dict(key="season", tab="Season", title="October is the month to shoot", free=[
            [50, 274, 580, 352, dict(ch("clusteredColumnChart", "Month_name", "Shoots", "Shoots by month, ten years together", colors=one("Month_name", months, ["10 Oct"], RED), sort=["c", "Month_name", "Ascending"], units=1), title_size=15, chart_size=12)],
            [700, 312, 534, 236, dict(ch("lineChart", "Month", "Shoots", "Month by month: April 2020 is missing", labels=False), title_size=15, chart_size=12)],
            [704, 556, 530, 66, txt("The city gave leave to 2,660 shoots in 2016 and\nto 1,092 in 2025. April 2020 had none: lockdown.", 13, bold=True)]]),
        dict(key="streets", tab="Streets", title="The favourite streets", free=[
            [42, 34, 660, 588, dict(ch("clusteredBarChart", "Place", "Shoots", "The 16 places with the most shoots", filter=["Place", top], colors=one("Place", top, ["Rue De Rivoli"], BLUE), units=1), title_size=17, chart_size=12.5)],
            [768, 400, 466, 226, dict(ch("clusteredColumnChart", "Weekday", "Shoots", "First day of the shoot: Monday beats Sunday 12 to 1", colors=one("Weekday", days, ["1 Monday"], BLUE), sort=["c", "Weekday", "Ascending"], units=1), title_size=14, chart_size=10.5)]]),
        dict(key="emily", tab="Emily", title="Emily and the others", free=[
            [12, 48, 370, 556, dict(ch("clusteredBarChart", "Place", "Shoots", "Where Emily in Paris was filmed", filter=["Title", ["Emily In Paris"]], also=["Place", emily], colors=one("Place", emily, ["Place De L'Estrapade"], PINK), units=1), title_size=15, chart_size=12)],
            [826, 78, 440, 536, dict(kind="rank", cols=["Title"], m=["Shoots", "Places"], bar="Shoots", title="Productions with the most shoots", filter=["Title", titles], size=11, title_size=15, chart_size=12)]]),
        dict(key="snail", tab="The snail", title="The city is a snail", free=[
            [660, 48, 574, 520, dict(ch("clusteredBarChart", "District", "Shoots", "Shoots by district (arrondissement)", filter=["District", cities], colors=one("District", cities, ["16 arrondissement"], RED), units=1), title_size=17, chart_size=12.5)],
            [664, 574, 560, 50, txt("The districts wind out from the middle like a shell. The 16th, in\nthe west, leads with 1,421 shoots in all.", 12)]]),
    ]


P = {"ParisOnFilm": dict(old, pages=pages, style="nouvelle_vague")}
