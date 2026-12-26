"""Round 26: first names of children in Poland as a painted poster. The measures and texts are those of round 21."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import rank

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_PolishFirstNames.py"))["P"]["PolishFirstNames"]
L = dict(labels=False)
WINE, TEAL, INK = "#84213A", "#1E6A6C", "#231A1C"
SEX = {"Girls": WINE, "Boys": TEAL}
PAL = ["#84213A", "#C4495B", "#D9897B", "#D39A2D", "#F0CB73", "#8A7B3A", "#A9B79A", "#1E6A6C", "#5FA39B", "#4B5D8A", "#5F3A5C", "#231A1C"]
Y = [1999, 2026]


def pages(clean):
    d = pd.read_csv(clean / "firstnames.csv", keep_default_na=False, dtype=str)
    p = d[d.Part.eq("Poland")].assign(n=lambda q: pd.to_numeric(q.Children_n))
    top = lambda s: list(p[p.Sex.eq(s) & p.Year_no.eq("2025")].nlargest(10, "n").First_name)
    one = lambda name, sex, y: f"{int(p[p.First_name.eq(name) & p.Sex.eq(sex) & p.Year_no.eq(y)].n.sum()):,}"
    bar = lambda s: dict(ch("clusteredBarChart", "First_name", f"{s} born in 2025", f"{s} born in 2025", filter=["First_name", top(s)], colors=["First_name", dict.fromkeys(top(s), SEX[s])], units=1), also=["Sex", [s]], title_size=15)
    letters = dict(zip(sorted(x for x in p[p.Sex.eq("Girls")].First_letter.unique() if x != "other"), PAL)) | {"other": "#D8CBAF"}
    reg = d[d.Part.eq("Region")].groupby("Region").Favourite_boy.first()
    rest = reg[reg != "Nikodem"]
    assert dict(rest) == {"Mazowieckie": "Jan", "Pomorskie": "Leon", "Wielkopolskie": "Leon"}, dict(rest)
    assert top("Girls")[0] == "Zofia" and top("Boys")[0] == "Nikodem"
    g = p[p.Sex.eq("Girls")]
    part = lambda y: f"{g[g.Year_no.eq(str(y))].n.nlargest(10).sum() / g[g.Year_no.eq(str(y))].n.sum() * 100:.0f}%"
    q = d[d.Part.eq("Region") & d.Sex.eq("Girls")].assign(n=lambda v: pd.to_numeric(v.Children_n))
    five = list(q.groupby("First_name").n.sum().nlargest(5).index)
    pol = dict(also=["Part", ["Poland"]])
    return [
        dict(key="overview", tab="Name day", facts=dict(a=["Natalia, girls", f"2000: {one('Natalia', 'Girls', '2000')}", f"2025: {one('Natalia', 'Girls', '2025')}"], b=["Nikodem, boys", f"2000: {one('Nikodem', 'Boys', '2000')}", f"2025: {one('Nikodem', 'Boys', '2025')}"]), free=[
            [646, 186, 600, 350, dict(ch("lineChart", "Year_no", "Children", "Children given the name in a year", series="First_name", filter=["First_name", ["Natalia", "Nikodem"]], colors=["First_name", {"Natalia": WINE, "Nikodem": TEAL}], years=Y, **L, **pol), title_size=13)],
            [652, 640, 270, 64, dict(kind="kpi", m="Children counted", size=26, color=INK, label_size=11)],
            [946, 640, 270, 64, dict(kind="kpi", m="Different names", size=26, color=INK, label_size=11)]]),
        dict(key="topten", tab="Top ten", free=[
            [186, 124, 390, 350, bar("Girls")], [844, 124, 390, 350, bar("Boys")],
            [186, 536, 1046, 160, dict(ch("lineChart", "Year_no", "Share of the top ten names", f"Share of children with a top ten name: {part(2000)} of girls in 2000, {part(2025)} in 2025", series="Sex", filter=["Part", ["Poland"]], colors=["Sex", SEX], years=Y, **L), title_size=13)]]),
        dict(key="fashion", tab="Fashion", facts=dict(a=["Leon, boys:", f"{one('Leon', 'Boys', '2000')} in 2000,", f"{one('Leon', 'Boys', '2025')} in 2025"], b=["Natalia, girls:", f"{one('Natalia', 'Girls', '2000')} in 2000,", f"{one('Natalia', 'Girls', '2025')} in 2025"]), free=[
            [498, 128, 734, 554, dict(kind="bubble", cat="Dot_name", m=["Per 1,000 in 2000 to 2002", "Per 1,000 in 2023 to 2025"], series="Sex", title="High on the left: came into fashion. Low on the right: went out", filter=["Part", ["Change"]], ranges=[[0, 95], [0, 50]], title_size=14)]]),
        dict(key="letters", tab="Letters", free=[
            [184, 122, 666, 254, dict(ch("lineChart", "Year_no", "Average letters in a name", "Average letters in a name: since 2011 girls have the shorter ones", series="Sex", filter=["Part", ["Poland"]], colors=["Sex", SEX], years=Y, **L), title_size=13)],
            [184, 418, 666, 270, dict(ch("hundredPercentStackedColumnChart", "Year_no", "Children", "Girls by first letter: K, N and W give way to L, Z and H", series="First_letter", filter=["Sex", ["Girls"]], colors=["First_letter", letters], years=Y, **L, **pol), title_size=13)]]),
        dict(key="regions", tab="Regions", facts=dict(a=[f"in {int((reg == 'Nikodem').sum())} of 16 voivodeships.", "Mazowieckie picks Jan, Pomorskie and", "Wielkopolskie pick Leon."]), free=[
            [296, 118, 420, 420, dict(kind="bubble", cat="Region", m=["Longitude", "Latitude", "Children in the region"], series="Favourite_boy", title="The first name for boys, 2023 to 2025", filter=["Part", ["Region"]], ranges=[[13.6, 24.6], [49.0, 54.9]], axes=False, title_size=13)],
            [852, 208, 384, 290, dict(rank(["First_name", "Region"], ["Times the Polish average"], "Times the Polish average", "Local favourites: 60 children or more", filter=["Local", ["Local"]], size=9), title_size=13)],
            [852, 508, 384, 176, dict(ch("clusteredBarChart", "First_name", "Children with the name", "The five first names for girls, all regions, 2023 to 2025", filter=["First_name", five], colors=["First_name", dict.fromkeys(five, WINE)], units=1), also=["Sex", ["Girls"]], title_size=12)]]),
    ]


ABOUT = OLD["about"].replace("In the first heat maps the year before a name is", "In the table of details the year before a name (Best_year_and_name) is")
assert ABOUT != OLD["about"]
P = {"PolishFirstNames": dict(OLD, about=ABOUT, pages=pages, style="name_day")}
