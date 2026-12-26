"""Round 26: the skyscrapers again, as an architect's section drawing (data, measures and texts of round 18)."""
import runpy
import sys; from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch
from pages2 import rank, wmap

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round18" / "pages2.py"))["P"]["Skyscrapers"]
INK, RED, GREY = "#33383F", "#C8321F", "#6F7780"
txt = lambda t, size=14, **k: dict(kind="text", text=t, size=size, ink=INK, **k)
num = lambda m, size=40, **k: dict(kind="kpi", m=m, size=size, font="Century Gothic", label_size=14, **k)
some = lambda col, vals, hot: [col, {v: RED if v in hot else GREY for v in vals}]


def pages(clean):
    d = pd.read_csv(clean / "towers.csv", keep_default_na=False)
    known = lambda c, n: [v for v in d[c].value_counts().index if v not in ("Not stated", "")][:n]
    tall = ["4 200 to 300 m", "5 Over 300 m"]
    makers, cities = known("Architect", 12), known("City", 13)
    top = list(d[d.Height_m.ne("")].assign(h=lambda q: q.Height_m.astype(float)).query("h > 300").Country.value_counts().index[:7])
    trio = {"China": RED, "United States": INK, "United Arab Emirates": "#A9AFB4"}
    return [
        dict(key="spire", tab="Spire", free=[
            [252, 60, 1018, 604, dict(ch("clusteredColumnChart", "Decade", "Tallest (m)", "", filter=["Decade", list(range(1890, 2030, 10))], units=1), ink=RED, muted=INK,
                                      fx=dict(dataPoint=dict(fill=RED, fillTransparency=88, borderShow=True, borderColorMatchFill=True, borderSize=1), categoryAxis=dict(innerPadding=14), valueAxis=dict(start=0, end=880), padding=dict(left=0, right=0, top=0, bottom=0)))],
            [258, 226, 170, 96, num("Skyscrapers", 34)],
            [430, 226, 130, 96, num("Countries", 34)]]),
        dict(key="boom", tab="Boom", free=[
            [252, 250, 900, 452, dict(ch("clusteredColumnChart", "Opened_year", "Skyscrapers", "", years=[1899, 2027], labels=False, units=1), chart_size=16, fx=dict(dataPoint=dict(fill=INK, fillTransparency=20)))],
            [252, 190, 560, 60, txt("Crisis and war slowed the builders from 1933 to 1949.\nColumns: towers finished in each year, 1900 to 2026.", 15)]]),
        dict(key="giants", tab="Giants", free=[
            [252, 170, 640, 530, dict(ch("clusteredColumnChart", "Decade", "Skyscrapers", "Towers of 200 metres and more, by the decade they were finished", series="Country", filter=["Height_band", tall], also=["Country", list(trio)], colors=["Country", trio], units=1), title_size=16)],
            [910, 150, 356, 266, dict(ch("clusteredBarChart", "Country", "Towers over 300 m", "Over 300 metres: 68 of 142 in China", filter=["Country", top], colors=some("Country", top, ["China"]), units=1), title_size=15, chart_size=13)]]),
        dict(key="site", tab="Site plan", free=[
            [252, 96, 1016, 414, dict(wmap("", "Cell_band", {"1 One tower": "#A9AFB4", "2 2 to 5": "#7B828A", "3 6 to 20": INK, "4 Over 20": RED}, ranges=[[-165, 180], [-48, 66]]), chart_size=13)],
            [252, 520, 1016, 190, dict(ch("clusteredColumnChart", "City", "Skyscrapers", "Cities with the most towers in this list", filter=["City", cities], colors=some("City", cities, cities[:1]), units=1, sort=["m", "Skyscrapers", "Descending"]), title_size=14, chart_size=14, fx=dict(general=dict(responsive=False)))]]),
        dict(key="studio", tab="Architects", free=[
            [252, 214, 480, 490, dict(ch("clusteredBarChart", "Architect", "Skyscrapers", "Towers by architect or firm, if stated", filter=["Architect", makers], colors=some("Architect", makers, makers[:1]), units=1), title_size=16)],
            [752, 270, 512, 434, rank(["Tower", "Architect"], ["Height (m)"], "Height (m)", "The tallest with a known architect", filter=["Architect", [v for v in d[d.Height_m.ne("")].Architect.unique() if v != "Not stated"][:400]], size=13)]]),
    ]


P = {"Skyscrapers": dict(OLD, pages=pages, style="blueprint_tower")}
